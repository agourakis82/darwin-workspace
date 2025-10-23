"""
DARWIN Drug Repurposing - GNN Model Architecture
GraphSAGE implementation for drug-disease link prediction

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-19
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import SAGEConv, GATConv, RGCNConv
from typing import Optional, Tuple

class GraphSAGERepurposing(nn.Module):
    """
    GraphSAGE for drug-disease link prediction
    
    Architecture:
    - Multi-layer SAGE convolutions
    - Attention mechanisms
    - Link prediction head
    """
    
    def __init__(
        self,
        num_nodes: int,
        node_feature_dim: int,
        hidden_dim: int = 256,
        num_layers: int = 3,
        dropout: float = 0.3,
        edge_types: Optional[int] = None
    ):
        super().__init__()
        
        self.num_nodes = num_nodes
        self.node_feature_dim = node_feature_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        # Node embedding layer
        self.node_embedding = nn.Embedding(num_nodes, node_feature_dim)
        
        # GraphSAGE layers
        self.convs = nn.ModuleList()
        self.convs.append(SAGEConv(node_feature_dim, hidden_dim))
        
        for _ in range(num_layers - 2):
            self.convs.append(SAGEConv(hidden_dim, hidden_dim))
        
        self.convs.append(SAGEConv(hidden_dim, hidden_dim))
        
        # Batch normalization
        self.bns = nn.ModuleList([
            nn.BatchNorm1d(hidden_dim) for _ in range(num_layers)
        ])
        
        # Dropout
        self.dropout = nn.Dropout(dropout)
        
        # Link prediction head (drug-disease pair)
        self.link_predictor = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, 1),
            nn.Sigmoid()
        )
        
    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        drug_indices: torch.Tensor,
        disease_indices: torch.Tensor
    ) -> torch.Tensor:
        """
        Forward pass
        
        Args:
            x: Node features [num_nodes, node_feature_dim]
            edge_index: Edge connectivity [2, num_edges]
            drug_indices: Drug node indices for batch
            disease_indices: Disease node indices for batch
            
        Returns:
            predictions: Drug-disease association probabilities [batch_size]
        """
        # Apply GraphSAGE layers
        for i, conv in enumerate(self.convs):
            x = conv(x, edge_index)
            x = self.bns[i](x)
            x = F.relu(x)
            x = self.dropout(x)
        
        # Extract drug and disease embeddings
        drug_emb = x[drug_indices]  # [batch_size, hidden_dim]
        disease_emb = x[disease_indices]  # [batch_size, hidden_dim]
        
        # Concatenate pair embeddings
        pair_emb = torch.cat([drug_emb, disease_emb], dim=1)  # [batch_size, hidden_dim * 2]
        
        # Link prediction
        predictions = self.link_predictor(pair_emb).squeeze(-1)  # [batch_size]
        
        return predictions
    
    def encode(self, x: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """
        Encode nodes to embeddings (without link prediction)
        Used for inference and feature extraction
        """
        for i, conv in enumerate(self.convs):
            x = conv(x, edge_index)
            x = self.bns[i](x)
            x = F.relu(x)
            x = self.dropout(x)
        return x


class RGCNRepurposing(nn.Module):
    """
    Relational GCN for heterogeneous drug-disease graphs
    
    Handles multiple edge types:
    - drug-target
    - drug-disease
    - disease-gene
    - protein-protein
    - gene-pathway
    """
    
    def __init__(
        self,
        num_nodes: int,
        node_feature_dim: int,
        hidden_dim: int = 256,
        num_relations: int = 10,
        num_layers: int = 2,
        dropout: float = 0.3
    ):
        super().__init__()
        
        self.num_nodes = num_nodes
        self.node_feature_dim = node_feature_dim
        self.hidden_dim = hidden_dim
        self.num_relations = num_relations
        
        # Node embedding
        self.node_embedding = nn.Embedding(num_nodes, node_feature_dim)
        
        # R-GCN layers
        self.convs = nn.ModuleList()
        self.convs.append(
            RGCNConv(node_feature_dim, hidden_dim, num_relations)
        )
        
        for _ in range(num_layers - 1):
            self.convs.append(
                RGCNConv(hidden_dim, hidden_dim, num_relations)
            )
        
        # Batch norm
        self.bns = nn.ModuleList([
            nn.BatchNorm1d(hidden_dim) for _ in range(num_layers)
        ])
        
        self.dropout = nn.Dropout(dropout)
        
        # Link predictor
        self.link_predictor = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
            nn.Sigmoid()
        )
        
    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        edge_type: torch.Tensor,
        drug_indices: torch.Tensor,
        disease_indices: torch.Tensor
    ) -> torch.Tensor:
        """
        Forward pass with relational edges
        
        Args:
            edge_type: Edge type labels [num_edges]
        """
        for i, conv in enumerate(self.convs):
            x = conv(x, edge_index, edge_type)
            x = self.bns[i](x)
            x = F.relu(x)
            x = self.dropout(x)
        
        # Extract embeddings
        drug_emb = x[drug_indices]
        disease_emb = x[disease_indices]
        
        # Link prediction
        pair_emb = torch.cat([drug_emb, disease_emb], dim=1)
        predictions = self.link_predictor(pair_emb).squeeze(-1)
        
        return predictions


class GATRepurposing(nn.Module):
    """
    Graph Attention Network for drug repurposing
    Uses attention to weigh neighbor importance
    """
    
    def __init__(
        self,
        num_nodes: int,
        node_feature_dim: int,
        hidden_dim: int = 256,
        num_layers: int = 3,
        num_heads: int = 4,
        dropout: float = 0.3
    ):
        super().__init__()
        
        self.num_nodes = num_nodes
        self.node_feature_dim = node_feature_dim
        self.hidden_dim = hidden_dim
        self.num_heads = num_heads
        
        # Node embedding
        self.node_embedding = nn.Embedding(num_nodes, node_feature_dim)
        
        # GAT layers
        self.convs = nn.ModuleList()
        self.convs.append(
            GATConv(node_feature_dim, hidden_dim, heads=num_heads, dropout=dropout)
        )
        
        for _ in range(num_layers - 2):
            self.convs.append(
                GATConv(hidden_dim * num_heads, hidden_dim, heads=num_heads, dropout=dropout)
            )
        
        self.convs.append(
            GATConv(hidden_dim * num_heads, hidden_dim, heads=1, concat=False, dropout=dropout)
        )
        
        self.dropout = nn.Dropout(dropout)
        
        # Link predictor
        self.link_predictor = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1),
            nn.Sigmoid()
        )
        
    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        drug_indices: torch.Tensor,
        disease_indices: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass with attention weights
        
        Returns:
            predictions: [batch_size]
            attention_weights: For explainability
        """
        attention_weights = []
        
        for i, conv in enumerate(self.convs):
            x, (edge_index_att, alpha) = conv(x, edge_index, return_attention_weights=True)
            attention_weights.append(alpha)
            x = F.elu(x)
            x = self.dropout(x)
        
        # Extract embeddings
        drug_emb = x[drug_indices]
        disease_emb = x[disease_indices]
        
        # Link prediction
        pair_emb = torch.cat([drug_emb, disease_emb], dim=1)
        predictions = self.link_predictor(pair_emb).squeeze(-1)
        
        return predictions, attention_weights


def get_model(
    model_type: str,
    num_nodes: int,
    node_feature_dim: int,
    **kwargs
) -> nn.Module:
    """
    Factory function to get model by type
    
    Args:
        model_type: "graphsage" | "rgcn" | "gat"
        num_nodes: Total number of nodes in graph
        node_feature_dim: Dimension of node features
        
    Returns:
        model: PyTorch GNN model
    """
    models = {
        "graphsage": GraphSAGERepurposing,
        "rgcn": RGCNRepurposing,
        "gat": GATRepurposing
    }
    
    if model_type.lower() not in models:
        raise ValueError(f"Unknown model type: {model_type}. Choose from {list(models.keys())}")
    
    model_class = models[model_type.lower()]
    return model_class(num_nodes, node_feature_dim, **kwargs)



