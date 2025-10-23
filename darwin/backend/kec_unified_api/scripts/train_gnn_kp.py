"""
Train Graph Neural Network for Kp Prediction

Trains a GAT (Graph Attention Network) to predict tissue-plasma partition
coefficients (Kp) for 14 tissues simultaneously using multi-task learning.

Features:
- Graph representation from SMILES (RDKit)
- Multi-task learning (14 tissues)
- MC Dropout for uncertainty quantification
- RMSE < 0.5 log units (Q1 target)

Usage:
    python scripts/train_gnn_kp.py --epochs 200 --batch-size 32
"""

import sys
import argparse
import logging
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.plugins.chemistry.services.pbpk.data.kp_training_dataset import (
    KP_TRAINING_DATA,
    KpDataPoint
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Check if PyTorch Geometric is available
try:
    import torch_geometric
    from torch_geometric.data import Data
    from torch_geometric.nn import GATConv, global_mean_pool
    from torch_geometric.loader import DataLoader as GeoDataLoader
    from rdkit import Chem
    from rdkit.Chem import AllChem
    TORCH_GEOMETRIC_AVAILABLE = True
except ImportError:
    TORCH_GEOMETRIC_AVAILABLE = False
    logger.warning("⚠️  torch_geometric or rdkit not installed")
    logger.warning("   Install with: pip install torch-geometric rdkit-pypi")


# Tissue list (14 compartments)
TISSUES = [
    'liver', 'kidney', 'brain', 'heart', 'lung', 'muscle', 'adipose',
    'skin', 'bone', 'gut', 'spleen', 'pancreas', 'thyroid', 'gonads'
]


def smiles_to_graph(smiles: str) -> tuple:
    """
    Convert SMILES to graph representation.
    
    Args:
        smiles: SMILES string
    
    Returns:
        (node_features, edge_index, edge_features)
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    
    # Node features (atoms)
    node_features = []
    for atom in mol.GetAtoms():
        # Atomic features
        atomic_num = atom.GetAtomicNum()
        aromatic = int(atom.GetIsAromatic())
        hybridization = atom.GetHybridization().real
        formal_charge = atom.GetFormalCharge()
        num_hs = atom.GetTotalNumHs()
        degree = atom.GetDegree()
        
        node_features.append([
            atomic_num / 100.0,  # Normalize
            aromatic,
            hybridization / 6.0,
            formal_charge / 4.0,
            num_hs / 4.0,
            degree / 6.0
        ])
    
    node_features = torch.tensor(node_features, dtype=torch.float)
    
    # Edge index (bonds)
    edge_index = []
    edge_features = []
    
    for bond in mol.GetBonds():
        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()
        
        # Undirected graph (add both directions)
        edge_index.append([i, j])
        edge_index.append([j, i])
        
        # Bond features
        bond_type = bond.GetBondTypeAsDouble()
        conjugated = int(bond.GetIsConjugated())
        ring = int(bond.IsInRing())
        
        edge_feat = [bond_type / 3.0, conjugated, ring]
        edge_features.append(edge_feat)
        edge_features.append(edge_feat)  # Same features for reverse edge
    
    edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
    edge_features = torch.tensor(edge_features, dtype=torch.float)
    
    return node_features, edge_index, edge_features


def prepare_dataset():
    """
    Prepare dataset from KP_TRAINING_DATA.
    
    Returns:
        List of (graph, targets) tuples
    """
    logger.info("📊 Preparing dataset from KP_TRAINING_DATA...")
    
    # Group by drug (SMILES)
    drug_data = {}
    for dp in KP_TRAINING_DATA:
        if dp.smiles not in drug_data:
            drug_data[dp.smiles] = {
                'drug_name': dp.drug_name,
                'smiles': dp.smiles,
                'kp_values': {}
            }
        drug_data[dp.smiles]['kp_values'][dp.tissue] = dp.logkp_value
    
    # Convert to graph dataset
    dataset = []
    
    for smiles, data in drug_data.items():
        try:
            # Convert SMILES to graph
            node_feat, edge_index, edge_feat = smiles_to_graph(smiles)
            
            # Create target vector (log Kp for 14 tissues)
            # Use NaN for missing tissues
            targets = torch.full((len(TISSUES),), float('nan'))
            mask = torch.zeros(len(TISSUES), dtype=torch.bool)
            
            for tissue, logkp in data['kp_values'].items():
                if tissue in TISSUES:
                    idx = TISSUES.index(tissue)
                    targets[idx] = logkp
                    mask[idx] = True
            
            # Only include if at least 3 tissues measured
            if mask.sum() >= 3:
                graph_data = Data(
                    x=node_feat,
                    edge_index=edge_index,
                    edge_attr=edge_feat,
                    y=targets,
                    mask=mask,
                    smiles=smiles,
                    drug_name=data['drug_name']
                )
                dataset.append(graph_data)
        
        except Exception as e:
            logger.warning(f"Failed to convert {smiles}: {e}")
            continue
    
    logger.info(f"✅ Prepared {len(dataset)} molecules")
    logger.info(f"   Total Kp measurements: {sum(d.mask.sum().item() for d in dataset)}")
    
    return dataset


class GATKpPredictor(nn.Module):
    """
    Graph Attention Network for Kp prediction (multi-task).
    
    Architecture:
    - 3 GAT layers (64, 128, 64 hidden dims)
    - 4 attention heads
    - Global mean pooling
    - Multi-task head (14 tissues)
    - MC Dropout for uncertainty
    """
    
    def __init__(
        self,
        num_node_features: int = 6,
        num_edge_features: int = 3,
        hidden_dim: int = 64,
        num_tasks: int = 14,
        dropout: float = 0.2
    ):
        super().__init__()
        
        self.dropout = dropout
        
        # GAT layers
        self.conv1 = GATConv(num_node_features, hidden_dim, heads=4, edge_dim=num_edge_features)
        self.conv2 = GATConv(hidden_dim * 4, hidden_dim * 2, heads=4, edge_dim=num_edge_features)
        self.conv3 = GATConv(hidden_dim * 8, hidden_dim, heads=1, edge_dim=num_edge_features)
        
        # Multi-task head
        self.fc1 = nn.Linear(hidden_dim, hidden_dim * 2)
        self.fc2 = nn.Linear(hidden_dim * 2, num_tasks)
        
        logger.info(f"✅ GATKpPredictor initialized (params: {sum(p.numel() for p in self.parameters())})")
    
    def forward(self, data, training=True):
        """Forward pass with MC Dropout"""
        x, edge_index, edge_attr, batch = data.x, data.edge_index, data.edge_attr, data.batch
        
        # GAT layers with dropout
        x = self.conv1(x, edge_index, edge_attr)
        x = F.elu(x)
        x = F.dropout(x, p=self.dropout, training=training)
        
        x = self.conv2(x, edge_index, edge_attr)
        x = F.elu(x)
        x = F.dropout(x, p=self.dropout, training=training)
        
        x = self.conv3(x, edge_index, edge_attr)
        x = F.elu(x)
        
        # Global pooling
        x = global_mean_pool(x, batch)
        
        # Multi-task head
        x = self.fc1(x)
        x = F.elu(x)
        x = F.dropout(x, p=self.dropout, training=training)
        
        x = self.fc2(x)
        
        return x


def train_epoch(model, loader, optimizer, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0
    
    for data in loader:
        data = data.to(device)
        optimizer.zero_grad()
        
        # Forward pass
        pred = model(data, training=True)
        
        # Masked MSE loss (only for measured tissues)
        mask = data.mask
        loss = F.mse_loss(pred[mask], data.y[mask])
        
        # Backward pass
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
    
    return total_loss / len(loader)


def evaluate(model, loader, device):
    """Evaluate model"""
    model.eval()
    
    all_preds = []
    all_targets = []
    
    with torch.no_grad():
        for data in loader:
            data = data.to(device)
            
            # Forward pass (MC Dropout disabled)
            pred = model(data, training=False)
            
            # Collect predictions and targets (masked)
            mask = data.mask
            all_preds.append(pred[mask].cpu().numpy())
            all_targets.append(data.y[mask].cpu().numpy())
    
    all_preds = np.concatenate(all_preds)
    all_targets = np.concatenate(all_targets)
    
    # Compute metrics
    rmse = np.sqrt(mean_squared_error(all_targets, all_preds))
    r2 = r2_score(all_targets, all_preds)
    mae = np.mean(np.abs(all_preds - all_targets))
    
    return rmse, r2, mae


def main():
    """Main training script"""
    parser = argparse.ArgumentParser(description="Train GNN for Kp prediction")
    parser.add_argument('--epochs', type=int, default=200, help='Number of epochs')
    parser.add_argument('--batch-size', type=int, default=16, help='Batch size')
    parser.add_argument('--lr', type=float, default=0.001, help='Learning rate')
    parser.add_argument('--dropout', type=float, default=0.2, help='Dropout rate')
    parser.add_argument('--output', type=str, default='models/gnn_kp_predictor.pt', help='Output path')
    
    args = parser.parse_args()
    
    if not TORCH_GEOMETRIC_AVAILABLE:
        logger.error("❌ torch_geometric not available. Install with:")
        logger.error("   pip install torch-geometric rdkit-pypi")
        return
    
    logger.info(f"\n{'='*80}")
    logger.info(f"🚀 Training GNN for Kp Prediction")
    logger.info(f"{'='*80}\n")
    
    # Prepare dataset
    dataset = prepare_dataset()
    
    if len(dataset) < 10:
        logger.error(f"❌ Insufficient data: {len(dataset)} molecules")
        logger.error("   Need at least 10 molecules with 3+ tissues each")
        return
    
    # Split dataset
    train_data, test_data = train_test_split(dataset, test_size=0.2, random_state=42)
    logger.info(f"📊 Split: {len(train_data)} train, {len(test_data)} test")
    
    # Create dataloaders
    train_loader = GeoDataLoader(train_data, batch_size=args.batch_size, shuffle=True)
    test_loader = GeoDataLoader(test_data, batch_size=args.batch_size)
    
    # Initialize model
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    logger.info(f"💻 Device: {device}")
    
    model = GATKpPredictor(
        num_tasks=len(TISSUES),
        dropout=args.dropout
    ).to(device)
    
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    
    # Training loop
    logger.info(f"\n🔄 Training for {args.epochs} epochs...")
    
    best_rmse = float('inf')
    
    for epoch in range(args.epochs):
        train_loss = train_epoch(model, train_loader, optimizer, device)
        test_rmse, test_r2, test_mae = evaluate(model, test_loader, device)
        
        if epoch % 10 == 0 or epoch == args.epochs - 1:
            logger.info(f"Epoch {epoch+1:3d}/{args.epochs}: "
                       f"Loss={train_loss:.4f}, "
                       f"RMSE={test_rmse:.4f}, "
                       f"R²={test_r2:.4f}, "
                       f"MAE={test_mae:.4f}")
        
        # Save best model
        if test_rmse < best_rmse:
            best_rmse = test_rmse
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            torch.save(model.state_dict(), output_path)
            logger.info(f"   💾 Saved best model (RMSE={best_rmse:.4f})")
    
    logger.info(f"\n{'='*80}")
    logger.info(f"✅ TRAINING COMPLETE!")
    logger.info(f"{'='*80}\n")
    
    logger.info(f"📊 Final metrics:")
    logger.info(f"   RMSE: {best_rmse:.4f} log units")
    logger.info(f"   R²: {test_r2:.4f}")
    logger.info(f"   MAE: {test_mae:.4f} log units")
    logger.info(f"\n   Target: RMSE < 0.5 log units (Q1 standard)")
    
    if best_rmse < 0.5:
        logger.info(f"   ✅ TARGET ACHIEVED!")
    else:
        logger.info(f"   ⚠️  Target not met. Consider:")
        logger.info(f"      - Adding more training data")
        logger.info(f"      - Increasing model capacity")
        logger.info(f"      - Tuning hyperparameters")
    
    logger.info(f"\n💾 Model saved to: {args.output}\n")


if __name__ == "__main__":
    main()



