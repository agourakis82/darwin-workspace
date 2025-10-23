#!/usr/bin/env python3
"""
GNN-based Kp (tissue:plasma partition coefficient) predictor for PBPK
Multi-task learning for 14 tissues simultaneously

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21

Architecture:
- Graph Attention Networks (GAT) for molecular representation
- Multi-task output head (14 tissues)
- MC Dropout for uncertainty quantification
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GATv2Conv, global_mean_pool
from torch_geometric.data import Data, Batch
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors
import numpy as np
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import json

class GNNKpPredictor(nn.Module):
    """
    Graph Attention Network for predicting tissue:plasma partition coefficients (Kp)
    
    Multi-task learning for 14 PBPK compartments:
    - Adipose, Brain, Gut, Heart, Kidney, Liver, Lung, Muscle,
      Pancreas, Skin, Spleen, Bone, Thymus, Arterial/Venous Blood
    """
    
    # 14 tissues for PBPK model
    TISSUES = [
        "adipose", "brain", "gut", "heart", "kidney", "liver", "lung",
        "muscle", "pancreas", "skin", "spleen", "bone", "thymus", "blood"
    ]
    
    def __init__(
        self,
        node_features: int = 9,  # Atom features
        hidden_dim: int = 128,
        num_gat_layers: int = 3,
        num_attention_heads: int = 4,
        dropout: float = 0.2,
        num_tissues: int = 14
    ):
        super().__init__()
        
        self.node_features = node_features
        self.hidden_dim = hidden_dim
        self.num_tissues = num_tissues
        self.dropout = dropout
        
        # GAT layers
        self.gat_layers = nn.ModuleList()
        
        # First GAT layer
        self.gat_layers.append(
            GATv2Conv(
                node_features,
                hidden_dim // num_attention_heads,
                heads=num_attention_heads,
                dropout=dropout,
                concat=True
            )
        )
        
        # Intermediate GAT layers
        for _ in range(num_gat_layers - 2):
            self.gat_layers.append(
                GATv2Conv(
                    hidden_dim,
                    hidden_dim // num_attention_heads,
                    heads=num_attention_heads,
                    dropout=dropout,
                    concat=True
                )
            )
        
        # Final GAT layer (reduce to single head)
        self.gat_layers.append(
            GATv2Conv(
                hidden_dim,
                hidden_dim,
                heads=1,
                dropout=dropout,
                concat=False
            )
        )
        
        # Molecular descriptor head (global features)
        self.descriptor_mlp = nn.Sequential(
            nn.Linear(6, 64),  # logP, MW, HBA, HBD, TPSA, RotBonds
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 128),
            nn.ReLU()
        )
        
        # Multi-task prediction heads (one per tissue)
        self.tissue_heads = nn.ModuleList([
            nn.Sequential(
                nn.Linear(hidden_dim + 128, 64),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(64, 32),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(32, 1)  # log10(Kp)
            )
            for _ in range(num_tissues)
        ])
    
    def forward(
        self,
        x: torch.Tensor,  # Node features
        edge_index: torch.Tensor,  # Edge connectivity
        batch: torch.Tensor,  # Batch assignment
        descriptors: torch.Tensor,  # Global molecular descriptors
        mc_dropout: bool = False
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass with optional MC Dropout for uncertainty
        
        Returns:
            predictions: [batch_size, num_tissues] log10(Kp) values
            uncertainty: [batch_size, num_tissues] std dev (if mc_dropout)
        """
        # Graph convolutions
        for i, gat in enumerate(self.gat_layers):
            x = gat(x, edge_index)
            if i < len(self.gat_layers) - 1:
                x = F.relu(x)
                if mc_dropout or self.training:
                    x = F.dropout(x, p=self.dropout, training=True)
        
        # Global pooling
        graph_embedding = global_mean_pool(x, batch)
        
        # Descriptor embedding
        descriptor_embedding = self.descriptor_mlp(descriptors)
        
        # Concatenate
        combined = torch.cat([graph_embedding, descriptor_embedding], dim=1)
        
        # Multi-task predictions
        predictions = []
        for head in self.tissue_heads:
            if mc_dropout:
                pred = head(combined)
            else:
                pred = head(combined)
            predictions.append(pred)
        
        predictions = torch.cat(predictions, dim=1)  # [batch_size, num_tissues]
        
        return predictions
    
    def predict_with_uncertainty(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        batch: torch.Tensor,
        descriptors: torch.Tensor,
        num_samples: int = 50
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        MC Dropout for uncertainty quantification
        
        Returns:
            mean_predictions: [batch_size, num_tissues]
            std_predictions: [batch_size, num_tissues]
        """
        self.train()  # Enable dropout
        
        predictions = []
        for _ in range(num_samples):
            with torch.no_grad():
                pred = self.forward(x, edge_index, batch, descriptors, mc_dropout=True)
                predictions.append(pred.cpu().numpy())
        
        predictions = np.stack(predictions, axis=0)  # [num_samples, batch_size, num_tissues]
        
        mean_pred = predictions.mean(axis=0)
        std_pred = predictions.std(axis=0)
        
        return mean_pred, std_pred

def mol_to_graph(smiles: str) -> Optional[Data]:
    """
    Convert SMILES to PyTorch Geometric Data object
    
    Node features (9):
    - Atomic number (one-hot: C, N, O, S, F, Cl, Br, I, Other)
    
    Edge features: Bond type (not used for now, but can be added)
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    # Add hydrogens
    mol = Chem.AddHs(mol)
    
    # Atom features
    atom_features = []
    for atom in mol.GetAtoms():
        # Atomic number (one-hot for common elements)
        atomic_num = atom.GetAtomicNum()
        one_hot = [0] * 9
        if atomic_num == 6:  # C
            one_hot[0] = 1
        elif atomic_num == 7:  # N
            one_hot[1] = 1
        elif atomic_num == 8:  # O
            one_hot[2] = 1
        elif atomic_num == 16:  # S
            one_hot[3] = 1
        elif atomic_num == 9:  # F
            one_hot[4] = 1
        elif atomic_num == 17:  # Cl
            one_hot[5] = 1
        elif atomic_num == 35:  # Br
            one_hot[6] = 1
        elif atomic_num == 53:  # I
            one_hot[7] = 1
        else:
            one_hot[8] = 1  # Other
        
        atom_features.append(one_hot)
    
    x = torch.tensor(atom_features, dtype=torch.float)
    
    # Edge index (bonds)
    edge_index = []
    for bond in mol.GetBonds():
        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()
        edge_index.append([i, j])
        edge_index.append([j, i])  # Undirected graph
    
    edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
    
    return Data(x=x, edge_index=edge_index)

def calculate_descriptors(smiles: str) -> Optional[np.ndarray]:
    """
    Calculate molecular descriptors for MLP branch
    
    Returns 6 descriptors:
    - logP (lipophilicity)
    - Molecular weight
    - H-bond acceptors
    - H-bond donors
    - TPSA (topological polar surface area)
    - Rotatable bonds
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    descriptors = [
        Descriptors.MolLogP(mol),
        Descriptors.MolWt(mol),
        Descriptors.NumHAcceptors(mol),
        Descriptors.NumHDonors(mol),
        Descriptors.TPSA(mol),
        Descriptors.NumRotatableBonds(mol)
    ]
    
    return np.array(descriptors, dtype=np.float32)

class KpPredictorWrapper:
    """
    High-level wrapper for GNN Kp predictor
    """
    
    def __init__(self, model_path: Optional[Path] = None, device: str = "cuda" if torch.cuda.is_available() else "cpu"):
        self.device = device
        self.model = GNNKpPredictor().to(device)
        
        if model_path and model_path.exists():
            self.model.load_state_dict(torch.load(model_path, map_location=device))
            print(f"✅ Loaded GNN Kp model from {model_path}")
        else:
            print("⚠️  No pretrained model found, using random initialization")
    
    def predict(
        self,
        smiles: str,
        uncertainty: bool = False,
        num_samples: int = 50
    ) -> Dict[str, Dict[str, float]]:
        """
        Predict Kp values for all 14 tissues
        
        Args:
            smiles: SMILES string
            uncertainty: Whether to compute uncertainty (MC Dropout)
            num_samples: Number of MC samples for uncertainty
        
        Returns:
            {
                "adipose": {"kp": 1.23, "log10_kp": 0.09, "uncertainty": 0.05},
                ...
            }
        """
        # Convert to graph
        graph = mol_to_graph(smiles)
        if graph is None:
            raise ValueError(f"Invalid SMILES: {smiles}")
        
        # Calculate descriptors
        descriptors = calculate_descriptors(smiles)
        if descriptors is None:
            raise ValueError(f"Failed to calculate descriptors for {smiles}")
        
        # Prepare batch
        graph = graph.to(self.device)
        batch = torch.zeros(graph.x.size(0), dtype=torch.long, device=self.device)
        descriptors = torch.tensor(descriptors, dtype=torch.float, device=self.device).unsqueeze(0)
        
        # Predict
        self.model.eval()
        
        if uncertainty:
            log10_kp_mean, log10_kp_std = self.model.predict_with_uncertainty(
                graph.x, graph.edge_index, batch, descriptors, num_samples=num_samples
            )
            log10_kp_mean = log10_kp_mean[0]  # [num_tissues]
            log10_kp_std = log10_kp_std[0]
        else:
            with torch.no_grad():
                log10_kp_mean = self.model(graph.x, graph.edge_index, batch, descriptors).cpu().numpy()[0]
                log10_kp_std = np.zeros_like(log10_kp_mean)
        
        # Convert to dict
        results = {}
        for i, tissue in enumerate(GNNKpPredictor.TISSUES):
            log10_kp = float(log10_kp_mean[i])
            kp = 10 ** log10_kp
            uncertainty_val = float(log10_kp_std[i])
            
            results[tissue] = {
                "kp": kp,
                "log10_kp": log10_kp,
                "uncertainty": uncertainty_val
            }
        
        return results

# Demo
if __name__ == "__main__":
    print("="*80)
    print("GNN Kp PREDICTOR - DEMO")
    print("="*80)
    
    # Initialize model
    wrapper = KpPredictorWrapper()
    
    # Test molecules
    test_molecules = {
        "Caffeine": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
        "Aspirin": "CC(=O)Oc1ccccc1C(=O)O",
        "Warfarin": "CC(=O)CC(C1=CC=CC=C1)C1=C(O)C2=CC=CC=C2OC1=O"
    }
    
    for drug_name, smiles in test_molecules.items():
        print(f"\n{'='*80}")
        print(f"Drug: {drug_name}")
        print(f"SMILES: {smiles}")
        print(f"{'='*80}")
        
        try:
            results = wrapper.predict(smiles, uncertainty=True, num_samples=20)
            
            print(f"\n{'Tissue':<15} {'Kp':<10} {'log10(Kp)':<12} {'Uncertainty'}")
            print("-" * 60)
            
            for tissue, values in results.items():
                print(f"{tissue:<15} {values['kp']:<10.3f} {values['log10_kp']:<12.3f} ±{values['uncertainty']:.3f}")
        
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n✅ GNN Kp Predictor demo complete!")








