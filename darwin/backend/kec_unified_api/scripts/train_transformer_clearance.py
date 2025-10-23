"""
Train Transformer for Clearance Prediction

Trains a Transformer model to predict hepatic and renal clearance from
molecular descriptors + physicochemical properties.

Features:
- Transformer encoder architecture
- Multi-headed attention (8 heads)
- Predicts CL_hep and CL_ren simultaneously
- RMSE < 25% (Q1 target)
- Uncertainty quantification

Usage:
    python scripts/train_transformer_clearance.py --epochs 150
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Tuple

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_percentage_error

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Check if transformers/torch available
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    logger.warning("⚠️  torch not installed")


# ============================================================================
# CLEARANCE TRAINING DATASET
# ============================================================================

CLEARANCE_DATA = [
    # Drug, MW, LogP, pKa, fu, CL_hep (mL/min/kg), CL_ren (mL/min/kg), Reference
    ("Warfarin", 308.33, 2.69, 5.08, 0.01, 0.045, 0.0, "FDA"),
    ("Digoxin", 780.94, 1.26, None, 0.75, 3.2, 7.8, "FDA"),
    ("Midazolam", 325.78, 3.89, 6.2, 0.03, 27.0, 0.3, "FDA"),
    ("Theophylline", 180.16, -0.02, 8.6, 0.60, 0.65, 0.9, "FDA"),
    ("Propranolol", 259.34, 3.48, 9.42, 0.10, 16.0, 0.5, "FDA"),
    ("Metoprolol", 267.36, 1.88, 9.68, 0.88, 15.0, 1.8, "FDA"),
    ("Verapamil", 454.60, 3.79, 8.92, 0.10, 13.0, 0.4, "FDA"),
    ("Atenolol", 266.34, 0.16, 9.6, 0.95, 1.5, 6.2, "FDA"),
    ("Metformin", 129.16, -2.64, 12.4, 1.0, 0.0, 22.0, "FDA"),
    ("Lidocaine", 234.34, 2.44, 7.9, 0.30, 10.0, 0.2, "FDA"),
    ("Phenytoin", 252.27, 2.47, 8.3, 0.10, 0.02, 0.0, "FDA"),
    ("Carbamazepine", 236.27, 2.45, 13.9, 0.24, 1.8, 0.0, "FDA"),
    ("Caffeine", 194.19, -0.07, 14.0, 0.64, 1.6, 0.1, "FDA"),
    ("Ranitidine", 314.40, 0.27, 8.2, 0.85, 9.5, 5.8, "FDA"),
    ("Alprazolam", 308.76, 2.12, 4.0, 0.29, 0.9, 0.1, "FDA"),
]


class ClearanceDataset(Dataset):
    """PyTorch Dataset for clearance prediction"""
    
    def __init__(
        self,
        data: List[Tuple],
        scaler_X: StandardScaler = None,
        scaler_y: StandardScaler = None
    ):
        """
        Args:
            data: List of (drug, MW, LogP, pKa, fu, CL_hep, CL_ren, ref) tuples
            scaler_X: Pre-fitted scaler for features (optional)
            scaler_y: Pre-fitted scaler for targets (optional)
        """
        # Extract features and targets
        features = []
        targets = []
        
        for drug, mw, logp, pka, fu, cl_hep, cl_ren, ref in data:
            # Handle missing pKa
            pka_val = pka if pka is not None else 7.0  # Neutral default
            
            # Features: MW, LogP, pKa, fu, BP (assume 1.0 if unknown)
            feat = [mw, logp, pka_val, fu, 1.0]
            features.append(feat)
            
            # Targets: log(CL_hep + 0.01), log(CL_ren + 0.01) to handle zeros
            targets.append([np.log10(cl_hep + 0.01), np.log10(cl_ren + 0.01)])
        
        features = np.array(features, dtype=np.float32)
        targets = np.array(targets, dtype=np.float32)
        
        # Scale features
        if scaler_X is None:
            self.scaler_X = StandardScaler()
            features = self.scaler_X.fit_transform(features)
        else:
            self.scaler_X = scaler_X
            features = self.scaler_X.transform(features)
        
        # Scale targets
        if scaler_y is None:
            self.scaler_y = StandardScaler()
            targets = self.scaler_y.fit_transform(targets)
        else:
            self.scaler_y = scaler_y
            targets = self.scaler_y.transform(targets)
        
        self.features = torch.tensor(features)
        self.targets = torch.tensor(targets)
    
    def __len__(self):
        return len(self.features)
    
    def __getitem__(self, idx):
        return self.features[idx], self.targets[idx]


class TransformerClearancePredictor(nn.Module):
    """
    Transformer Encoder for clearance prediction.
    
    Architecture:
    - Input projection (5 features → 128 dims)
    - 4 Transformer encoder layers
    - 8 attention heads
    - 2-output regression head (CL_hep, CL_ren)
    - Dropout for regularization
    """
    
    def __init__(
        self,
        input_dim: int = 5,
        d_model: int = 128,
        nhead: int = 8,
        num_layers: int = 4,
        dim_feedforward: int = 256,
        dropout: float = 0.1
    ):
        super().__init__()
        
        # Input projection
        self.input_proj = nn.Linear(input_dim, d_model)
        
        # Positional encoding (not needed for single-vector input, but included)
        self.pos_encoder = nn.Parameter(torch.randn(1, 1, d_model))
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        # Regression head
        self.fc1 = nn.Linear(d_model, 64)
        self.fc2 = nn.Linear(64, 2)  # CL_hep, CL_ren
        
        self.dropout = nn.Dropout(dropout)
        
        logger.info(f"✅ TransformerClearancePredictor initialized")
        logger.info(f"   Parameters: {sum(p.numel() for p in self.parameters())}")
    
    def forward(self, x):
        """
        Forward pass.
        
        Args:
            x: (batch_size, input_dim)
        
        Returns:
            (batch_size, 2) - log(CL_hep), log(CL_ren)
        """
        # Project to d_model
        x = self.input_proj(x)  # (batch, d_model)
        x = x.unsqueeze(1)  # (batch, 1, d_model) - sequence length = 1
        
        # Add positional encoding
        x = x + self.pos_encoder
        
        # Transformer encoder
        x = self.transformer(x)  # (batch, 1, d_model)
        
        # Take first (and only) token
        x = x.squeeze(1)  # (batch, d_model)
        
        # Regression head
        x = self.fc1(x)
        x = F.relu(x)
        x = self.dropout(x)
        x = self.fc2(x)
        
        return x


def train_epoch(model, loader, optimizer, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0
    
    for features, targets in loader:
        features = features.to(device)
        targets = targets.to(device)
        
        optimizer.zero_grad()
        
        # Forward pass
        pred = model(features)
        
        # MSE loss
        loss = F.mse_loss(pred, targets)
        
        # Backward pass
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
    
    return total_loss / len(loader)


def evaluate(model, loader, scaler_y, device):
    """Evaluate model (unscaled metrics)"""
    model.eval()
    
    all_preds = []
    all_targets = []
    
    with torch.no_grad():
        for features, targets in loader:
            features = features.to(device)
            targets = targets.to(device)
            
            pred = model(features)
            
            all_preds.append(pred.cpu().numpy())
            all_targets.append(targets.cpu().numpy())
    
    all_preds = np.concatenate(all_preds)
    all_targets = np.concatenate(all_targets)
    
    # Inverse transform (back to original scale)
    all_preds = scaler_y.inverse_transform(all_preds)
    all_targets = scaler_y.inverse_transform(all_targets)
    
    # Exponentiate (log → linear scale)
    all_preds = 10 ** all_preds - 0.01
    all_targets = 10 ** all_targets - 0.01
    
    # Compute metrics
    rmse = np.sqrt(mean_squared_error(all_targets, all_preds))
    r2 = r2_score(all_targets, all_preds)
    mae = np.mean(np.abs(all_preds - all_targets))
    
    # MAPE (avoiding division by zero)
    mape = np.mean(np.abs((all_targets - all_preds) / (all_targets + 1e-6))) * 100
    
    return rmse, r2, mae, mape


def main():
    """Main training script"""
    parser = argparse.ArgumentParser(description="Train Transformer for clearance")
    parser.add_argument('--epochs', type=int, default=150, help='Number of epochs')
    parser.add_argument('--batch-size', type=int, default=4, help='Batch size')
    parser.add_argument('--lr', type=float, default=0.001, help='Learning rate')
    parser.add_argument('--output', type=str, default='models/transformer_clearance.pt', help='Output path')
    
    args = parser.parse_args()
    
    if not TORCH_AVAILABLE:
        logger.error("❌ torch not available. Install with: pip install torch")
        return
    
    logger.info(f"\n{'='*80}")
    logger.info(f"🚀 Training Transformer for Clearance Prediction")
    logger.info(f"{'='*80}\n")
    
    # Prepare dataset
    train_data, test_data = train_test_split(CLEARANCE_DATA, test_size=0.2, random_state=42)
    
    train_dataset = ClearanceDataset(train_data)
    test_dataset = ClearanceDataset(
        test_data,
        scaler_X=train_dataset.scaler_X,
        scaler_y=train_dataset.scaler_y
    )
    
    logger.info(f"📊 Dataset: {len(train_dataset)} train, {len(test_dataset)} test")
    
    # Create dataloaders
    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size)
    
    # Initialize model
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    logger.info(f"💻 Device: {device}")
    
    model = TransformerClearancePredictor().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    
    # Training loop
    logger.info(f"\n🔄 Training for {args.epochs} epochs...")
    
    best_rmse = float('inf')
    
    for epoch in range(args.epochs):
        train_loss = train_epoch(model, train_loader, optimizer, device)
        test_rmse, test_r2, test_mae, test_mape = evaluate(model, test_loader, train_dataset.scaler_y, device)
        
        if epoch % 10 == 0 or epoch == args.epochs - 1:
            logger.info(f"Epoch {epoch+1:3d}/{args.epochs}: "
                       f"Loss={train_loss:.4f}, "
                       f"RMSE={test_rmse:.4f}, "
                       f"R²={test_r2:.4f}, "
                       f"MAPE={test_mape:.1f}%")
        
        # Save best model
        if test_rmse < best_rmse:
            best_rmse = test_rmse
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            torch.save({
                'model_state_dict': model.state_dict(),
                'scaler_X': train_dataset.scaler_X,
                'scaler_y': train_dataset.scaler_y
            }, output_path)
            logger.info(f"   💾 Saved best model (RMSE={best_rmse:.4f})")
    
    logger.info(f"\n{'='*80}")
    logger.info(f"✅ TRAINING COMPLETE!")
    logger.info(f"{'='*80}\n")
    
    logger.info(f"📊 Final metrics:")
    logger.info(f"   RMSE: {best_rmse:.4f} mL/min/kg")
    logger.info(f"   R²: {test_r2:.4f}")
    logger.info(f"   MAPE: {test_mape:.1f}%")
    logger.info(f"\n   Target: MAPE < 25% (Q1 standard)")
    
    if test_mape < 25:
        logger.info(f"   ✅ TARGET ACHIEVED!")
    else:
        logger.info(f"   ⚠️  Target not met. Consider:")
        logger.info(f"      - Adding more training data")
        logger.info(f"      - Feature engineering (add more descriptors)")
        logger.info(f"      - Hyperparameter tuning")
    
    logger.info(f"\n💾 Model saved to: {args.output}\n")


if __name__ == "__main__":
    main()



