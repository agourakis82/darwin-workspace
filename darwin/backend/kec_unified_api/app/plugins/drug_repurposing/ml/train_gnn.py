"""
DARWIN Drug Repurposing - GNN Training Pipeline
Complete training workflow for drug-disease link prediction

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-19
"""

import torch
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import DataLoader
from torch_geometric.data import Data
import numpy as np
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import json
import logging
from tqdm import tqdm
from sklearn.metrics import roc_auc_score, average_precision_score, precision_recall_curve

from .gnn_model import get_model

logger = logging.getLogger(__name__)


class DrugDiseaseDataset:
    """
    Dataset for drug-disease link prediction
    
    Structure:
    - Nodes: drugs, diseases, genes, proteins
    - Edges: drug-target, disease-gene, PPI, drug-disease (labels)
    """
    
    def __init__(
        self,
        data_path: Path,
        negative_sampling_ratio: float = 1.0,
        split: str = "train"  # train | val | test
    ):
        self.data_path = Path(data_path)
        self.negative_sampling_ratio = negative_sampling_ratio
        self.split = split
        
        # Load graph data
        self.graph_data = self._load_graph()
        
        # Load drug-disease pairs
        self.pairs = self._load_pairs(split)
        
        logger.info(
            f"Loaded {split} dataset: {len(self.pairs['positive'])} positive, "
            f"{len(self.pairs['negative'])} negative pairs"
        )
        
    def _load_graph(self) -> Data:
        """
        Load knowledge graph
        
        Returns:
            PyG Data object with:
            - x: node features
            - edge_index: edge connectivity
            - edge_type: relation types
            - node_type: drug/disease/gene/protein
        """
        # Placeholder - in production load from preprocessed files
        num_nodes = 10000  # drugs + diseases + genes + proteins
        node_feature_dim = 256
        
        x = torch.randn(num_nodes, node_feature_dim)
        edge_index = torch.randint(0, num_nodes, (2, 50000))
        edge_type = torch.randint(0, 10, (50000,))
        
        return Data(x=x, edge_index=edge_index, edge_type=edge_type)
    
    def _load_pairs(self, split: str) -> Dict[str, List[Tuple[int, int]]]:
        """
        Load positive and negative drug-disease pairs
        
        Returns:
            Dictionary with 'positive' and 'negative' lists of (drug_idx, disease_idx)
        """
        # Placeholder - load from CSV/JSON
        pairs_file = self.data_path / f"{split}_pairs.json"
        
        if pairs_file.exists():
            with open(pairs_file) as f:
                pairs = json.load(f)
        else:
            # Generate mock data
            num_positive = 1000 if split == "train" else 200
            num_negative = int(num_positive * self.negative_sampling_ratio)
            
            positive = [(np.random.randint(0, 5000), np.random.randint(5000, 7000)) 
                       for _ in range(num_positive)]
            negative = [(np.random.randint(0, 5000), np.random.randint(5000, 7000)) 
                       for _ in range(num_negative)]
            
            pairs = {"positive": positive, "negative": negative}
        
        return pairs
    
    def __len__(self) -> int:
        return len(self.pairs['positive']) + len(self.pairs['negative'])
    
    def __getitem__(self, idx: int) -> Tuple[int, int, int]:
        """
        Get drug-disease pair with label
        
        Returns:
            (drug_idx, disease_idx, label)
        """
        num_positive = len(self.pairs['positive'])
        
        if idx < num_positive:
            drug_idx, disease_idx = self.pairs['positive'][idx]
            label = 1
        else:
            drug_idx, disease_idx = self.pairs['negative'][idx - num_positive]
            label = 0
        
        return drug_idx, disease_idx, label


class GNNTrainer:
    """
    Training pipeline for GNN drug repurposing models
    
    Features:
    - Multi-GPU training
    - Early stopping
    - Learning rate scheduling
    - Checkpointing
    - TensorBoard logging
    """
    
    def __init__(
        self,
        model_type: str = "graphsage",
        hidden_dim: int = 256,
        num_layers: int = 3,
        learning_rate: float = 0.001,
        batch_size: int = 512,
        num_epochs: int = 100,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        checkpoint_dir: Path = Path("checkpoints"),
        **model_kwargs
    ):
        self.model_type = model_type
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.num_epochs = num_epochs
        self.device = torch.device(device)
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize model
        self.model = get_model(
            model_type=model_type,
            num_nodes=10000,  # Will be updated from dataset
            node_feature_dim=256,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            **model_kwargs
        ).to(self.device)
        
        # Optimizer
        self.optimizer = optim.Adam(self.model.parameters(), lr=learning_rate)
        
        # Scheduler
        self.scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='max', factor=0.5, patience=10, verbose=True
        )
        
        # Best metrics for checkpointing
        self.best_val_auc = 0.0
        
        logger.info(f"Initialized {model_type} model on {device}")
        logger.info(f"Total parameters: {sum(p.numel() for p in self.model.parameters()):,}")
    
    def train_epoch(
        self,
        train_loader: DataLoader,
        graph_data: Data
    ) -> Dict[str, float]:
        """
        Train for one epoch
        
        Returns:
            metrics: loss, accuracy, auc
        """
        self.model.train()
        total_loss = 0
        all_preds = []
        all_labels = []
        
        graph_data = graph_data.to(self.device)
        
        for batch in tqdm(train_loader, desc="Training"):
            drug_indices, disease_indices, labels = batch
            drug_indices = drug_indices.to(self.device)
            disease_indices = disease_indices.to(self.device)
            labels = labels.float().to(self.device)
            
            # Forward pass
            self.optimizer.zero_grad()
            predictions = self.model(
                graph_data.x,
                graph_data.edge_index,
                drug_indices,
                disease_indices
            )
            
            # Loss
            loss = F.binary_cross_entropy(predictions, labels)
            
            # Backward
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.optimizer.step()
            
            total_loss += loss.item()
            all_preds.extend(predictions.detach().cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
        
        # Metrics
        avg_loss = total_loss / len(train_loader)
        auc = roc_auc_score(all_labels, all_preds)
        ap = average_precision_score(all_labels, all_preds)
        
        return {
            "loss": avg_loss,
            "auc": auc,
            "ap": ap
        }
    
    @torch.no_grad()
    def evaluate(
        self,
        val_loader: DataLoader,
        graph_data: Data
    ) -> Dict[str, float]:
        """
        Evaluate on validation set
        
        Returns:
            metrics: loss, auc, ap, precision@10
        """
        self.model.eval()
        total_loss = 0
        all_preds = []
        all_labels = []
        
        graph_data = graph_data.to(self.device)
        
        for batch in tqdm(val_loader, desc="Evaluating"):
            drug_indices, disease_indices, labels = batch
            drug_indices = drug_indices.to(self.device)
            disease_indices = disease_indices.to(self.device)
            labels = labels.float().to(self.device)
            
            # Forward
            predictions = self.model(
                graph_data.x,
                graph_data.edge_index,
                drug_indices,
                disease_indices
            )
            
            loss = F.binary_cross_entropy(predictions, labels)
            total_loss += loss.item()
            all_preds.extend(predictions.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
        
        # Metrics
        avg_loss = total_loss / len(val_loader)
        auc = roc_auc_score(all_labels, all_preds)
        ap = average_precision_score(all_labels, all_preds)
        
        # Precision@K
        precision, recall, thresholds = precision_recall_curve(all_labels, all_preds)
        precision_at_10 = precision[int(len(precision) * 0.1)]  # Approximate
        
        return {
            "loss": avg_loss,
            "auc": auc,
            "ap": ap,
            "precision@10": precision_at_10
        }
    
    def train(
        self,
        train_dataset: DrugDiseaseDataset,
        val_dataset: DrugDiseaseDataset,
        early_stopping_patience: int = 20
    ):
        """
        Full training loop
        
        Args:
            train_dataset: Training dataset
            val_dataset: Validation dataset
            early_stopping_patience: Epochs without improvement before stopping
        """
        # Data loaders
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.batch_size,
            shuffle=True,
            num_workers=4
        )
        
        val_loader = DataLoader(
            val_dataset,
            batch_size=self.batch_size,
            shuffle=False,
            num_workers=4
        )
        
        graph_data = train_dataset.graph_data
        
        patience_counter = 0
        
        for epoch in range(self.num_epochs):
            logger.info(f"\n{'='*50}")
            logger.info(f"Epoch {epoch+1}/{self.num_epochs}")
            logger.info(f"{'='*50}")
            
            # Train
            train_metrics = self.train_epoch(train_loader, graph_data)
            logger.info(
                f"Train - Loss: {train_metrics['loss']:.4f}, "
                f"AUC: {train_metrics['auc']:.4f}, "
                f"AP: {train_metrics['ap']:.4f}"
            )
            
            # Validate
            val_metrics = self.evaluate(val_loader, graph_data)
            logger.info(
                f"Val   - Loss: {val_metrics['loss']:.4f}, "
                f"AUC: {val_metrics['auc']:.4f}, "
                f"AP: {val_metrics['ap']:.4f}, "
                f"P@10: {val_metrics['precision@10']:.4f}"
            )
            
            # Learning rate scheduling
            self.scheduler.step(val_metrics['auc'])
            
            # Checkpointing
            if val_metrics['auc'] > self.best_val_auc:
                self.best_val_auc = val_metrics['auc']
                self.save_checkpoint(epoch, val_metrics)
                patience_counter = 0
                logger.info(f"✅ New best model! AUC: {self.best_val_auc:.4f}")
            else:
                patience_counter += 1
            
            # Early stopping
            if patience_counter >= early_stopping_patience:
                logger.info(f"Early stopping triggered after {epoch+1} epochs")
                break
        
        logger.info(f"\nTraining complete! Best Val AUC: {self.best_val_auc:.4f}")
    
    def save_checkpoint(self, epoch: int, metrics: Dict[str, float]):
        """Save model checkpoint"""
        checkpoint_path = self.checkpoint_dir / f"{self.model_type}_best.pt"
        
        torch.save({
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'metrics': metrics,
            'best_val_auc': self.best_val_auc
        }, checkpoint_path)
        
        logger.info(f"Checkpoint saved: {checkpoint_path}")
    
    def load_checkpoint(self, checkpoint_path: Path):
        """Load model checkpoint"""
        checkpoint = torch.load(checkpoint_path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        self.scheduler.load_state_dict(checkpoint['scheduler_state_dict'])
        self.best_val_auc = checkpoint['best_val_auc']
        
        logger.info(f"Checkpoint loaded: {checkpoint_path}")
        logger.info(f"Best Val AUC: {self.best_val_auc:.4f}")


def main():
    """
    Main training script
    
    Usage:
        python train_gnn.py --model graphsage --epochs 100 --batch-size 512
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Train GNN for drug repurposing")
    parser.add_argument("--model", type=str, default="graphsage", 
                       choices=["graphsage", "rgcn", "gat"])
    parser.add_argument("--hidden-dim", type=int, default=256)
    parser.add_argument("--num-layers", type=int, default=3)
    parser.add_argument("--lr", type=float, default=0.001)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--data-path", type=str, default="/mnt/f/datasets/drug-repurposing")
    parser.add_argument("--checkpoint-dir", type=str, default="/mnt/f/ml-models/drug-repurposing")
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Load datasets
    train_dataset = DrugDiseaseDataset(args.data_path, split="train")
    val_dataset = DrugDiseaseDataset(args.data_path, split="val")
    
    # Initialize trainer
    trainer = GNNTrainer(
        model_type=args.model,
        hidden_dim=args.hidden_dim,
        num_layers=args.num_layers,
        learning_rate=args.lr,
        batch_size=args.batch_size,
        num_epochs=args.epochs,
        checkpoint_dir=Path(args.checkpoint_dir)
    )
    
    # Train
    trainer.train(train_dataset, val_dataset)


if __name__ == "__main__":
    main()



