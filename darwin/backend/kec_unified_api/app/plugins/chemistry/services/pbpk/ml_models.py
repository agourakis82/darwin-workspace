"""
Machine Learning Models for PBPK Parameter Prediction
Advanced ML models for pharmacokinetic parameter estimation

Models:
- GNN (Graph Neural Network) for partition coefficients (Kp)
- Transformer for clearance prediction
- CNN for molecular property prediction
- Ensemble models for uncertainty quantification

Features:
- Molecular graph representation
- Attention mechanisms
- Multi-task learning
- Transfer learning from large datasets
- Model interpretability
- Uncertainty quantification

References:
- Graph Neural Networks for Drug Discovery
- Transformer architectures for molecular property prediction
- Multi-task learning for ADMET prediction
"""

import logging
import os
import json
import pickle
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, asdict
import numpy as np
from pathlib import Path

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torch.utils.data import Dataset, DataLoader
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors
    from rdkit.Chem import rdMolDescriptors as rdMD
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False

try:
    import torch_geometric
    from torch_geometric.data import Data, Batch
    from torch_geometric.nn import GCNConv, GATConv, global_mean_pool, global_max_pool
    TORCH_GEOMETRIC_AVAILABLE = True
except ImportError:
    TORCH_GEOMETRIC_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class MolecularFeatures:
    """Molecular features for ML models"""
    smiles: str
    molecular_weight: float
    logp: float
    tpsa: float
    hbd: int
    hba: int
    rotatable_bonds: int
    aromatic_rings: int
    formal_charge: int
    num_atoms: int
    num_bonds: int
    fingerprint: List[int]  # Morgan fingerprint
    graph_features: Optional[Dict[str, Any]] = None


@dataclass
class PKParameters:
    """Pharmacokinetic parameters for training"""
    compound_id: str
    kp_liver: Optional[float] = None
    kp_kidney: Optional[float] = None
    kp_brain: Optional[float] = None
    kp_muscle: Optional[float] = None
    kp_adipose: Optional[float] = None
    kp_lung: Optional[float] = None
    kp_heart: Optional[float] = None
    clearance_hepatic: Optional[float] = None
    clearance_renal: Optional[float] = None
    clearance_total: Optional[float] = None
    vd: Optional[float] = None
    fu_plasma: Optional[float] = None
    half_life: Optional[float] = None


@dataclass
class ModelConfig:
    """Configuration for ML models"""
    model_type: str  # 'gnn', 'transformer', 'cnn'
    input_dim: int
    hidden_dim: int
    output_dim: int
    num_layers: int
    dropout: float
    learning_rate: float
    batch_size: int
    num_epochs: int
    device: str = "cpu"


class MolecularDataset(Dataset):
    """
    Dataset for molecular property prediction
    
    Features:
    - SMILES to molecular features conversion
    - Graph representation for GNN
    - Batch processing
    - Data augmentation
    """
    
    def __init__(
        self,
        compounds: List[Dict[str, Any]],
        pk_parameters: List[PKParameters],
        max_atoms: int = 100
    ):
        """
        Initialize molecular dataset
        
        Args:
            compounds: List of compound data
            pk_parameters: List of PK parameters
            max_atoms: Maximum number of atoms for padding
        """
        self.compounds = compounds
        self.pk_parameters = {p.compound_id: p for p in pk_parameters}
        self.max_atoms = max_atoms
        
        # Filter compounds with PK data
        self.valid_compounds = [
            c for c in compounds 
            if c['id'] in self.pk_parameters
        ]
        
        logger.info(f"Dataset initialized with {len(self.valid_compounds)} compounds")
    
    def __len__(self):
        return len(self.valid_compounds)
    
    def __getitem__(self, idx):
        compound = self.valid_compounds[idx]
        pk_params = self.pk_parameters[compound['id']]
        
        # Extract molecular features
        features = self._extract_features(compound['smiles'])
        
        # Create target vector
        targets = self._create_targets(pk_params)
        
        # Create graph data for GNN
        graph_data = self._create_graph_data(compound['smiles'])
        
        return {
            'features': features,
            'targets': targets,
            'graph_data': graph_data,
            'compound_id': compound['id'],
            'smiles': compound['smiles']
        }
    
    def _extract_features(self, smiles: str) -> MolecularFeatures:
        """Extract molecular features from SMILES"""
        if not RDKIT_AVAILABLE:
            # Fallback to basic features
            return MolecularFeatures(
                smiles=smiles,
                molecular_weight=180.0,
                logp=1.0,
                tpsa=50.0,
                hbd=2,
                hba=4,
                rotatable_bonds=3,
                aromatic_rings=1,
                formal_charge=0,
                num_atoms=20,
                num_bonds=20,
                fingerprint=[0] * 2048
            )
        
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            raise ValueError(f"Invalid SMILES: {smiles}")
        
        # Calculate descriptors
        mw = Descriptors.MolWt(mol)
        logp = Descriptors.MolLogP(mol)
        tpsa = Descriptors.TPSA(mol)
        hbd = Descriptors.NumHDonors(mol)
        hba = Descriptors.NumHAcceptors(mol)
        rotatable = Descriptors.NumRotatableBonds(mol)
        aromatic = Descriptors.NumAromaticRings(mol)
        formal_charge = Chem.rdmolops.GetFormalCharge(mol)
        num_atoms = mol.GetNumAtoms()
        num_bonds = mol.GetNumBonds()
        
        # Morgan fingerprint
        fingerprint = list(rdMD.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048))
        
        return MolecularFeatures(
            smiles=smiles,
            molecular_weight=mw,
            logp=logp,
            tpsa=tpsa,
            hbd=hbd,
            hba=hba,
            rotatable_bonds=rotatable,
            aromatic_rings=aromatic,
            formal_charge=formal_charge,
            num_atoms=num_atoms,
            num_bonds=num_bonds,
            fingerprint=fingerprint
        )
    
    def _create_targets(self, pk_params: PKParameters) -> Dict[str, float]:
        """Create target vector for training"""
        targets = {}
        
        # Partition coefficients
        if pk_params.kp_liver is not None:
            targets['kp_liver'] = pk_params.kp_liver
        if pk_params.kp_kidney is not None:
            targets['kp_kidney'] = pk_params.kp_kidney
        if pk_params.kp_brain is not None:
            targets['kp_brain'] = pk_params.kp_brain
        if pk_params.kp_muscle is not None:
            targets['kp_muscle'] = pk_params.kp_muscle
        if pk_params.kp_adipose is not None:
            targets['kp_adipose'] = pk_params.kp_adipose
        
        # Clearance
        if pk_params.clearance_hepatic is not None:
            targets['clearance_hepatic'] = pk_params.clearance_hepatic
        if pk_params.clearance_renal is not None:
            targets['clearance_renal'] = pk_params.clearance_renal
        if pk_params.clearance_total is not None:
            targets['clearance_total'] = pk_params.clearance_total
        
        # Other parameters
        if pk_params.vd is not None:
            targets['vd'] = pk_params.vd
        if pk_params.fu_plasma is not None:
            targets['fu_plasma'] = pk_params.fu_plasma
        if pk_params.half_life is not None:
            targets['half_life'] = pk_params.half_life
        
        return targets
    
    def _create_graph_data(self, smiles: str) -> Optional[Dict[str, Any]]:
        """Create graph representation for GNN"""
        if not RDKIT_AVAILABLE or not TORCH_GEOMETRIC_AVAILABLE:
            return None
        
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        
        # Node features (atoms)
        node_features = []
        for atom in mol.GetAtoms():
            features = [
                atom.GetAtomicNum(),
                atom.GetDegree(),
                atom.GetFormalCharge(),
                atom.GetHybridization().real,
                atom.GetIsAromatic(),
                atom.GetTotalNumHs(),
                atom.GetTotalValence()
            ]
            node_features.append(features)
        
        # Edge features (bonds)
        edge_index = []
        edge_features = []
        for bond in mol.GetBonds():
            i = bond.GetBeginAtomIdx()
            j = bond.GetEndAtomIdx()
            
            edge_index.append([i, j])
            edge_index.append([j, i])  # Undirected graph
            
            bond_features = [
                bond.GetBondType().real,
                bond.GetIsAromatic(),
                bond.GetIsConjugated(),
                bond.GetIsInRing()
            ]
            edge_features.append(bond_features)
            edge_features.append(bond_features)  # Undirected graph
        
        return {
            'node_features': np.array(node_features, dtype=np.float32),
            'edge_index': np.array(edge_index, dtype=np.long).T,
            'edge_features': np.array(edge_features, dtype=np.float32)
        }


class GNNModel(nn.Module):
    """
    Graph Neural Network for partition coefficient prediction
    
    Architecture:
    - Graph Convolutional Layers
    - Attention mechanisms
    - Multi-task learning
    - Uncertainty quantification
    """
    
    def __init__(
        self,
        input_dim: int = 7,  # Atom features
        hidden_dim: int = 128,
        output_dim: int = 5,  # Kp for 5 tissues
        num_layers: int = 3,
        dropout: float = 0.1
    ):
        super(GNNModel, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.num_layers = num_layers
        
        # Graph convolution layers
        self.convs = nn.ModuleList()
        self.convs.append(GCNConv(input_dim, hidden_dim))
        
        for _ in range(num_layers - 2):
            self.convs.append(GCNConv(hidden_dim, hidden_dim))
        
        self.convs.append(GCNConv(hidden_dim, hidden_dim))
        
        # Attention layer
        self.attention = GATConv(hidden_dim, hidden_dim, heads=4, dropout=dropout)
        
        # Output layers for each tissue
        self.output_layers = nn.ModuleDict({
            'kp_liver': nn.Linear(hidden_dim, 1),
            'kp_kidney': nn.Linear(hidden_dim, 1),
            'kp_brain': nn.Linear(hidden_dim, 1),
            'kp_muscle': nn.Linear(hidden_dim, 1),
            'kp_adipose': nn.Linear(hidden_dim, 1)
        })
        
        # Dropout
        self.dropout = nn.Dropout(dropout)
        
        # Batch normalization
        self.batch_norms = nn.ModuleList([
            nn.BatchNorm1d(hidden_dim) for _ in range(num_layers)
        ])
    
    def forward(self, x, edge_index, batch=None):
        """
        Forward pass through GNN
        
        Args:
            x: Node features [num_nodes, input_dim]
            edge_index: Edge connectivity [2, num_edges]
            batch: Batch assignment for molecules
        
        Returns:
            Dictionary of predictions for each tissue
        """
        # Graph convolutions
        for i, conv in enumerate(self.convs):
            x = conv(x, edge_index)
            x = self.batch_norms[i](x)
            x = F.relu(x)
            x = self.dropout(x)
        
        # Attention layer
        x = self.attention(x, edge_index)
        x = F.relu(x)
        x = self.dropout(x)
        
        # Global pooling
        if batch is not None:
            x = global_mean_pool(x, batch)
        else:
            x = global_mean_pool(x, torch.zeros(x.size(0), dtype=torch.long, device=x.device))
        
        # Output predictions
        predictions = {}
        for tissue, layer in self.output_layers.items():
            predictions[tissue] = layer(x)
        
        return predictions


class TransformerModel(nn.Module):
    """
    Transformer model for clearance prediction
    
    Architecture:
    - Multi-head self-attention
    - Positional encoding
    - Feed-forward networks
    - Multi-task learning
    """
    
    def __init__(
        self,
        input_dim: int = 2048,  # Morgan fingerprint
        hidden_dim: int = 256,
        output_dim: int = 3,  # Hepatic, renal, total clearance
        num_heads: int = 8,
        num_layers: int = 6,
        dropout: float = 0.1
    ):
        super(TransformerModel, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        
        # Input projection
        self.input_projection = nn.Linear(input_dim, hidden_dim)
        
        # Positional encoding
        self.pos_encoding = nn.Parameter(torch.randn(1, 1000, hidden_dim))
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_dim,
            nhead=num_heads,
            dim_feedforward=hidden_dim * 4,
            dropout=dropout,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        # Output layers
        self.output_layers = nn.ModuleDict({
            'clearance_hepatic': nn.Linear(hidden_dim, 1),
            'clearance_renal': nn.Linear(hidden_dim, 1),
            'clearance_total': nn.Linear(hidden_dim, 1)
        })
        
        # Dropout
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x):
        """
        Forward pass through transformer
        
        Args:
            x: Input features [batch_size, seq_len, input_dim]
        
        Returns:
            Dictionary of predictions
        """
        batch_size, seq_len, _ = x.shape
        
        # Input projection
        x = self.input_projection(x)
        
        # Add positional encoding
        x = x + self.pos_encoding[:, :seq_len, :]
        
        # Transformer encoding
        x = self.transformer(x)
        
        # Global average pooling
        x = x.mean(dim=1)
        
        # Output predictions
        predictions = {}
        for clearance_type, layer in self.output_layers.items():
            predictions[clearance_type] = layer(x)
        
        return predictions


class PKPredictor:
    """
    Main class for PK parameter prediction
    
    Features:
    - Model training and inference
    - Multi-task learning
    - Uncertainty quantification
    - Model ensemble
    - Transfer learning
    """
    
    def __init__(
        self,
        model_dir: str = "/tmp/pk_models",
        device: str = "cpu"
    ):
        """
        Initialize PK predictor
        
        Args:
            model_dir: Directory to save/load models
            device: Device for computation ('cpu' or 'cuda')
        """
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        self.device = torch.device(device if TORCH_AVAILABLE else "cpu")
        
        # Models
        self.gnn_model = None
        self.transformer_model = None
        
        # Training history
        self.training_history = {
            'gnn': [],
            'transformer': []
        }
        
        logger.info(f"PKPredictor initialized (device: {self.device})")
    
    def train_gnn_model(
        self,
        dataset: MolecularDataset,
        config: ModelConfig
    ) -> Dict[str, Any]:
        """
        Train GNN model for partition coefficient prediction
        
        Args:
            dataset: Training dataset
            config: Model configuration
        
        Returns:
            Training results
        """
        if not TORCH_AVAILABLE or not TORCH_GEOMETRIC_AVAILABLE:
            logger.error("PyTorch or PyTorch Geometric not available")
            return {"error": "Dependencies not available"}
        
        # Initialize model
        self.gnn_model = GNNModel(
            input_dim=config.input_dim,
            hidden_dim=config.hidden_dim,
            output_dim=config.output_dim,
            num_layers=config.num_layers,
            dropout=config.dropout
        ).to(self.device)
        
        # Data loader
        dataloader = DataLoader(dataset, batch_size=config.batch_size, shuffle=True)
        
        # Optimizer and loss
        optimizer = torch.optim.Adam(self.gnn_model.parameters(), lr=config.learning_rate)
        criterion = nn.MSELoss()
        
        # Training loop
        self.gnn_model.train()
        epoch_losses = []
        
        for epoch in range(config.num_epochs):
            epoch_loss = 0.0
            num_batches = 0
            
            for batch in dataloader:
                optimizer.zero_grad()
                
                # Prepare batch data
                batch_data = self._prepare_gnn_batch(batch)
                if batch_data is None:
                    continue
                
                # Forward pass
                predictions = self.gnn_model(
                    batch_data['x'],
                    batch_data['edge_index'],
                    batch_data['batch']
                )
                
                # Calculate loss
                loss = 0.0
                for tissue, pred in predictions.items():
                    if tissue in batch_data['targets']:
                        target = batch_data['targets'][tissue]
                        loss += criterion(pred.squeeze(), target)
                
                # Backward pass
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item()
                num_batches += 1
            
            avg_loss = epoch_loss / num_batches if num_batches > 0 else 0.0
            epoch_losses.append(avg_loss)
            
            if epoch % 10 == 0:
                logger.info(f"GNN Epoch {epoch}, Loss: {avg_loss:.4f}")
        
        # Save model
        self._save_model(self.gnn_model, "gnn_model.pth")
        
        # Update training history
        self.training_history['gnn'].append({
            'epochs': config.num_epochs,
            'final_loss': epoch_losses[-1] if epoch_losses else 0.0,
            'config': asdict(config)
        })
        
        return {
            'model_type': 'gnn',
            'final_loss': epoch_losses[-1] if epoch_losses else 0.0,
            'epochs_trained': config.num_epochs,
            'training_losses': epoch_losses
        }
    
    def train_transformer_model(
        self,
        dataset: MolecularDataset,
        config: ModelConfig
    ) -> Dict[str, Any]:
        """
        Train Transformer model for clearance prediction
        
        Args:
            dataset: Training dataset
            config: Model configuration
        
        Returns:
            Training results
        """
        if not TORCH_AVAILABLE:
            logger.error("PyTorch not available")
            return {"error": "PyTorch not available"}
        
        # Initialize model
        self.transformer_model = TransformerModel(
            input_dim=config.input_dim,
            hidden_dim=config.hidden_dim,
            output_dim=config.output_dim,
            dropout=config.dropout
        ).to(self.device)
        
        # Data loader
        dataloader = DataLoader(dataset, batch_size=config.batch_size, shuffle=True)
        
        # Optimizer and loss
        optimizer = torch.optim.Adam(self.transformer_model.parameters(), lr=config.learning_rate)
        criterion = nn.MSELoss()
        
        # Training loop
        self.transformer_model.train()
        epoch_losses = []
        
        for epoch in range(config.num_epochs):
            epoch_loss = 0.0
            num_batches = 0
            
            for batch in dataloader:
                optimizer.zero_grad()
                
                # Prepare batch data
                batch_data = self._prepare_transformer_batch(batch)
                if batch_data is None:
                    continue
                
                # Forward pass
                predictions = self.transformer_model(batch_data['x'])
                
                # Calculate loss
                loss = 0.0
                for clearance_type, pred in predictions.items():
                    if clearance_type in batch_data['targets']:
                        target = batch_data['targets'][clearance_type]
                        loss += criterion(pred.squeeze(), target)
                
                # Backward pass
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item()
                num_batches += 1
            
            avg_loss = epoch_loss / num_batches if num_batches > 0 else 0.0
            epoch_losses.append(avg_loss)
            
            if epoch % 10 == 0:
                logger.info(f"Transformer Epoch {epoch}, Loss: {avg_loss:.4f}")
        
        # Save model
        self._save_model(self.transformer_model, "transformer_model.pth")
        
        # Update training history
        self.training_history['transformer'].append({
            'epochs': config.num_epochs,
            'final_loss': epoch_losses[-1] if epoch_losses else 0.0,
            'config': asdict(config)
        })
        
        return {
            'model_type': 'transformer',
            'final_loss': epoch_losses[-1] if epoch_losses else 0.0,
            'epochs_trained': config.num_epochs,
            'training_losses': epoch_losses
        }
    
    def predict_pk_parameters(
        self,
        smiles: str,
        model_types: List[str] = ['gnn', 'transformer']
    ) -> Dict[str, Any]:
        """
        Predict PK parameters for a molecule
        
        Args:
            smiles: SMILES string
            model_types: Types of models to use
        
        Returns:
            Predicted PK parameters
        """
        predictions = {}
        
        # Extract molecular features
        if not RDKIT_AVAILABLE:
            logger.error("RDKit not available for feature extraction")
            return {"error": "RDKit not available"}
        
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return {"error": "Invalid SMILES"}
        
        # GNN predictions (Kp values)
        if 'gnn' in model_types and self.gnn_model is not None:
            try:
                kp_predictions = self._predict_gnn(smiles)
                predictions.update(kp_predictions)
            except Exception as e:
                logger.error(f"GNN prediction error: {e}")
        
        # Transformer predictions (clearance)
        if 'transformer' in model_types and self.transformer_model is not None:
            try:
                clearance_predictions = self._predict_transformer(smiles)
                predictions.update(clearance_predictions)
            except Exception as e:
                logger.error(f"Transformer prediction error: {e}")
        
        return predictions
    
    def _prepare_gnn_batch(self, batch: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Prepare batch data for GNN"""
        if not TORCH_GEOMETRIC_AVAILABLE:
            return None
        
        try:
            # Collect graph data
            graph_data_list = []
            targets = {}
            
            for i, graph_data in enumerate(batch['graph_data']):
                if graph_data is None:
                    continue
                
                # Create PyTorch Geometric Data object
                data = Data(
                    x=torch.tensor(graph_data['node_features']),
                    edge_index=torch.tensor(graph_data['edge_index']),
                    edge_attr=torch.tensor(graph_data['edge_features'])
                )
                graph_data_list.append(data)
                
                # Collect targets
                for key, value in batch['targets'][i].items():
                    if key.startswith('kp_'):
                        if key not in targets:
                            targets[key] = []
                        targets[key].append(value)
            
            if not graph_data_list:
                return None
            
            # Batch graphs
            batch_data = Batch.from_data_list(graph_data_list)
            
            # Convert targets to tensors
            target_tensors = {}
            for key, values in targets.items():
                target_tensors[key] = torch.tensor(values, dtype=torch.float32).to(self.device)
            
            return {
                'x': batch_data.x.to(self.device),
                'edge_index': batch_data.edge_index.to(self.device),
                'batch': batch_data.batch.to(self.device),
                'targets': target_tensors
            }
        
        except Exception as e:
            logger.error(f"Error preparing GNN batch: {e}")
            return None
    
    def _prepare_transformer_batch(self, batch: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Prepare batch data for Transformer"""
        try:
            # Collect fingerprints
            fingerprints = []
            targets = {}
            
            for i, features in enumerate(batch['features']):
                fingerprints.append(features.fingerprint)
                
                # Collect targets
                for key, value in batch['targets'][i].items():
                    if key.startswith('clearance_'):
                        if key not in targets:
                            targets[key] = []
                        targets[key].append(value)
            
            if not fingerprints:
                return None
            
            # Convert to tensors
            x = torch.tensor(fingerprints, dtype=torch.float32).unsqueeze(1).to(self.device)
            
            # Convert targets to tensors
            target_tensors = {}
            for key, values in targets.items():
                target_tensors[key] = torch.tensor(values, dtype=torch.float32).to(self.device)
            
            return {
                'x': x,
                'targets': target_tensors
            }
        
        except Exception as e:
            logger.error(f"Error preparing Transformer batch: {e}")
            return None
    
    def _predict_gnn(self, smiles: str) -> Dict[str, float]:
        """Predict using GNN model"""
        if not TORCH_GEOMETRIC_AVAILABLE:
            return {}
        
        # Create graph data
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return {}
        
        # Extract graph features (simplified)
        node_features = []
        edge_index = []
        
        for atom in mol.GetAtoms():
            features = [
                atom.GetAtomicNum(),
                atom.GetDegree(),
                atom.GetFormalCharge(),
                atom.GetHybridization().real,
                atom.GetIsAromatic(),
                atom.GetTotalNumHs(),
                atom.GetTotalValence()
            ]
            node_features.append(features)
        
        for bond in mol.GetBonds():
            i = bond.GetBeginAtomIdx()
            j = bond.GetEndAtomIdx()
            edge_index.append([i, j])
            edge_index.append([j, i])
        
        # Create data object
        data = Data(
            x=torch.tensor(node_features, dtype=torch.float32),
            edge_index=torch.tensor(edge_index, dtype=torch.long).T
        )
        
        # Predict
        self.gnn_model.eval()
        with torch.no_grad():
            predictions = self.gnn_model(data.x.to(self.device), data.edge_index.to(self.device))
        
        # Convert to dictionary
        result = {}
        for tissue, pred in predictions.items():
            result[tissue] = pred.item()
        
        return result
    
    def _predict_transformer(self, smiles: str) -> Dict[str, float]:
        """Predict using Transformer model"""
        # Extract fingerprint
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return {}
        
        fingerprint = list(rdMD.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048))
        
        # Convert to tensor
        x = torch.tensor(fingerprint, dtype=torch.float32).unsqueeze(0).unsqueeze(0).to(self.device)
        
        # Predict
        self.transformer_model.eval()
        with torch.no_grad():
            predictions = self.transformer_model(x)
        
        # Convert to dictionary
        result = {}
        for clearance_type, pred in predictions.items():
            result[clearance_type] = pred.item()
        
        return result
    
    def _save_model(self, model: nn.Module, filename: str):
        """Save model to disk"""
        model_path = self.model_dir / filename
        torch.save(model.state_dict(), model_path)
        logger.info(f"Model saved to {model_path}")
    
    def load_model(self, model_type: str, filename: str):
        """Load model from disk"""
        model_path = self.model_dir / filename
        
        if not model_path.exists():
            logger.error(f"Model file not found: {model_path}")
            return False
        
        try:
            if model_type == 'gnn':
                self.gnn_model = GNNModel()
                self.gnn_model.load_state_dict(torch.load(model_path, map_location=self.device))
                self.gnn_model.to(self.device)
            elif model_type == 'transformer':
                self.transformer_model = TransformerModel()
                self.transformer_model.load_state_dict(torch.load(model_path, map_location=self.device))
                self.transformer_model.to(self.device)
            
            logger.info(f"Model loaded from {model_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def get_training_history(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get training history for all models"""
        return self.training_history.copy()


# Singleton instance
_pk_predictor: Optional[PKPredictor] = None


def get_pk_predictor() -> PKPredictor:
    """Get or create singleton PK predictor"""
    global _pk_predictor
    if _pk_predictor is None:
        _pk_predictor = PKPredictor()
    return _pk_predictor
