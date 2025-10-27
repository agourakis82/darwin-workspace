#!/usr/bin/env python3
"""
KEC-PINN Training Phase 1: Warm-up
===================================

Phase 1 training objectives:
- Learn basic molecular representations
- Data loss only (β=0, physics OFF)
- High learning rate for fast convergence
- 50 epochs with early stopping

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
from pathlib import Path
from typing import Dict, Tuple
import yaml

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR
from tqdm import tqdm

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from darwin_pbpk.ml.kec_pinn import KECPINN, total_loss
from darwin_pbpk.embeddings import GINEncoder, compute_kec_features
from rdkit import Chem

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KEC_PINN_Dataset(Dataset):
    """Dataset for KEC-PINN training."""
    
    def __init__(
        self,
        dataframe: pd.DataFrame,
        chemberta_embeddings: np.ndarray,
        graphs: list,
        split_name: str = "train"
    ):
        """
        Initialize dataset.
        
        Args:
            dataframe: DataFrame with canonical_smiles and PK data
            chemberta_embeddings: ChemBERTa embeddings [N, 768]
            graphs: List of PyG graph objects
            split_name: Name of split (for logging)
        """
        self.df = dataframe.reset_index(drop=True)
        self.chemberta_embeddings = chemberta_embeddings
        self.graphs = graphs
        self.split_name = split_name
        
        # Initialize GIN encoder
        self.gin_encoder = GINEncoder(
            node_features=9,
            edge_features=3,
            hidden_dim=128,
            output_dim=256,
            num_layers=3
        ).eval()  # Use in eval mode (no training)
        
        assert len(self.df) == len(self.chemberta_embeddings) == len(self.graphs), \
            f"Length mismatch: df={len(self.df)}, emb={len(self.chemberta_embeddings)}, graphs={len(self.graphs)}"
        
        logger.info(f"Initialized {split_name} dataset with {len(self.df)} samples")
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx: int) -> Dict:
        """
        Get single sample.
        
        Returns:
            Dictionary with:
                - x_chemberta: [768]
                - x_gin: [256]
                - x_kec: [10]
                - x_props: [4] (MW, logP, TPSA, nHA)
                - y_fu: scalar
                - y_vd: scalar (log-scale)
                - y_cl: scalar (log-scale)
                - mask_fu, mask_vd, mask_cl: boolean
        """
        row = self.df.iloc[idx]
        
        # ChemBERTa embedding
        x_chemberta = torch.tensor(self.chemberta_embeddings[idx], dtype=torch.float32)
        
        # GIN embedding (forward pass through graph)
        graph = self.graphs[idx]
        with torch.no_grad():
            x_gin = self.gin_encoder(graph)
        
        # KEC features
        smiles = row['canonical_smiles']
        mol = Chem.MolFromSmiles(smiles)
        kec_features = compute_kec_features(mol)
        x_kec = torch.tensor(kec_features, dtype=torch.float32)
        
        # Additional molecular properties (4d)
        from rdkit.Chem import Descriptors
        x_props = torch.tensor([
            Descriptors.MolWt(mol),
            Descriptors.MolLogP(mol),
            Descriptors.TPSA(mol),
            Descriptors.NumHAcceptors(mol)
        ], dtype=torch.float32)
        
        # PK targets and masks
        y_fu = torch.tensor(row['fu'] if pd.notna(row['fu']) else float('nan'), dtype=torch.float32)
        y_vd = torch.tensor(
            np.log1p(row['vd']) if pd.notna(row['vd']) else float('nan'),
            dtype=torch.float32
        )
        y_cl = torch.tensor(
            np.log1p(row['clearance']) if pd.notna(row['clearance']) else float('nan'),
            dtype=torch.float32
        )
        
        mask_fu = torch.tensor(pd.notna(row['fu']), dtype=torch.bool)
        mask_vd = torch.tensor(pd.notna(row['vd']), dtype=torch.bool)
        mask_cl = torch.tensor(pd.notna(row['clearance']), dtype=torch.bool)
        
        return {
            'x_chemberta': x_chemberta,
            'x_gin': x_gin.squeeze(0),  # Remove batch dim from GIN
            'x_kec': x_kec,
            'x_props': x_props,
            'y_fu': y_fu,
            'y_vd': y_vd,
            'y_cl': y_cl,
            'mask_fu': mask_fu,
            'mask_vd': mask_vd,
            'mask_cl': mask_cl
        }


def collate_fn(batch: list) -> Dict:
    """Custom collate function for batching."""
    return {
        'x_chemberta': torch.stack([item['x_chemberta'] for item in batch]),
        'x_gin': torch.stack([item['x_gin'] for item in batch]),
        'x_kec': torch.stack([item['x_kec'] for item in batch]),
        'x_props': torch.stack([item['x_props'] for item in batch]),
        'y_fu': torch.stack([item['y_fu'] for item in batch]),
        'y_vd': torch.stack([item['y_vd'] for item in batch]),
        'y_cl': torch.stack([item['y_cl'] for item in batch]),
        'mask_fu': torch.stack([item['mask_fu'] for item in batch]),
        'mask_vd': torch.stack([item['mask_vd'] for item in batch]),
        'mask_cl': torch.stack([item['mask_cl'] for item in batch])
    }


class Phase1Trainer:
    """Trainer for Phase 1 (warm-up)."""
    
    def __init__(
        self,
        model: KECPINN,
        train_loader: DataLoader,
        val_loader: DataLoader,
        device: str = "cuda",
        checkpoint_dir: str = "checkpoints/phase1"
    ):
        """
        Initialize trainer.
        
        Args:
            model: KEC-PINN model
            train_loader: Training DataLoader
            val_loader: Validation DataLoader
            device: Device to use
            checkpoint_dir: Directory for saving checkpoints
        """
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.device = device
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        # Optimizer with different learning rates
        # ChemBERTa parameters (if we had them separate, but our model doesn't expose them)
        # For now, use single learning rate
        self.optimizer = AdamW(
            model.parameters(),
            lr=5e-4,
            weight_decay=0.01
        )
        
        # Scheduler
        self.scheduler = CosineAnnealingLR(
            self.optimizer,
            T_max=50,
            eta_min=1e-6
        )
        
        # Training state
        self.current_epoch = 0
        self.best_val_loss = float('inf')
        self.patience_counter = 0
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'train_loss_components': [],
            'val_loss_components': []
        }
        
        logger.info(f"Initialized Phase1Trainer")
        logger.info(f"  Device: {device}")
        logger.info(f"  Checkpoint dir: {checkpoint_dir}")
        logger.info(f"  Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    def train_epoch(self) -> Dict:
        """Train for one epoch."""
        self.model.train()
        
        epoch_losses = []
        epoch_components = []
        
        pbar = tqdm(self.train_loader, desc=f"Epoch {self.current_epoch+1} [Train]")
        for batch in pbar:
            # Move to device
            batch = {k: v.to(self.device) if torch.is_tensor(v) else v 
                    for k, v in batch.items()}
            
            # Forward pass
            predictions = self.model(
                batch['x_chemberta'],
                batch['x_gin'],
                batch['x_kec'],
                batch['x_props']
            )
            
            # Prepare targets and masks
            y_true = {
                'fu': batch['y_fu'],
                'vd': batch['y_vd'],
                'cl': batch['y_cl']
            }
            
            masks = {
                'fu': batch['mask_fu'],
                'vd': batch['mask_vd'],
                'cl': batch['mask_cl']
            }
            
            # Compute loss (β=0 for Phase 1)
            loss, loss_components = total_loss(
                predictions,
                y_true,
                masks,
                alpha=1.0,
                beta=0.0,  # Physics OFF
                lambda_reg=0.01
            )
            
            # Backward pass
            self.optimizer.zero_grad()
            loss.backward()
            
            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            
            self.optimizer.step()
            
            # Log
            epoch_losses.append(loss.item())
            epoch_components.append({
                k: v.item() if torch.is_tensor(v) else v
                for k, v in loss_components.items()
            })
            
            # Update progress bar
            pbar.set_postfix({
                'loss': f"{loss.item():.4f}",
                'data': f"{loss_components['data'].item():.4f}"
            })
        
        return {
            'loss': np.mean(epoch_losses),
            'components': epoch_components
        }
    
    def validate(self) -> Dict:
        """Validate on validation set."""
        self.model.eval()
        
        epoch_losses = []
        epoch_components = []
        
        with torch.no_grad():
            pbar = tqdm(self.val_loader, desc=f"Epoch {self.current_epoch+1} [Val]")
            for batch in pbar:
                # Move to device
                batch = {k: v.to(self.device) if torch.is_tensor(v) else v 
                        for k, v in batch.items()}
                
                # Forward pass
                predictions = self.model(
                    batch['x_chemberta'],
                    batch['x_gin'],
                    batch['x_kec'],
                    batch['x_props']
                )
                
                # Prepare targets and masks
                y_true = {
                    'fu': batch['y_fu'],
                    'vd': batch['y_vd'],
                    'cl': batch['y_cl']
                }
                
                masks = {
                    'fu': batch['mask_fu'],
                    'vd': batch['mask_vd'],
                    'cl': batch['mask_cl']
                }
                
                # Compute loss
                loss, loss_components = total_loss(
                    predictions,
                    y_true,
                    masks,
                    alpha=1.0,
                    beta=0.0,
                    lambda_reg=0.01
                )
                
                # Log
                epoch_losses.append(loss.item())
                epoch_components.append({
                    k: v.item() if torch.is_tensor(v) else v
                    for k, v in loss_components.items()
                })
                
                # Update progress bar
                pbar.set_postfix({
                    'loss': f"{loss.item():.4f}"
                })
        
        return {
            'loss': np.mean(epoch_losses),
            'components': epoch_components
        }
    
    def save_checkpoint(self, is_best: bool = False):
        """Save checkpoint."""
        checkpoint = {
            'epoch': self.current_epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'best_val_loss': self.best_val_loss,
            'history': self.history
        }
        
        # Save latest
        path = self.checkpoint_dir / "latest.pt"
        torch.save(checkpoint, path)
        
        # Save best
        if is_best:
            path_best = self.checkpoint_dir / "best_model.pt"
            torch.save(checkpoint, path_best)
            logger.info(f"  Saved best model (val_loss={self.best_val_loss:.4f})")
    
    def train(self, num_epochs: int = 50, patience: int = 15):
        """
        Train for multiple epochs with early stopping.
        
        Args:
            num_epochs: Maximum number of epochs
            patience: Early stopping patience
        """
        logger.info("="*80)
        logger.info("Starting Phase 1 Training (Warm-up)")
        logger.info("="*80)
        
        for epoch in range(num_epochs):
            self.current_epoch = epoch
            
            # Train
            train_metrics = self.train_epoch()
            self.history['train_loss'].append(train_metrics['loss'])
            self.history['train_loss_components'].append(train_metrics['components'])
            
            # Validate
            val_metrics = self.validate()
            self.history['val_loss'].append(val_metrics['loss'])
            self.history['val_loss_components'].append(val_metrics['components'])
            
            # Scheduler step
            self.scheduler.step()
            
            # Log
            logger.info(f"\nEpoch {epoch+1}/{num_epochs}")
            logger.info(f"  Train Loss: {train_metrics['loss']:.4f}")
            logger.info(f"  Val Loss: {val_metrics['loss']:.4f}")
            logger.info(f"  LR: {self.optimizer.param_groups[0]['lr']:.6f}")
            
            # Check for improvement
            if val_metrics['loss'] < self.best_val_loss:
                self.best_val_loss = val_metrics['loss']
                self.patience_counter = 0
                self.save_checkpoint(is_best=True)
            else:
                self.patience_counter += 1
                self.save_checkpoint(is_best=False)
            
            # Early stopping
            if self.patience_counter >= patience:
                logger.info(f"\nEarly stopping triggered after {epoch+1} epochs")
                break
        
        logger.info("="*80)
        logger.info(f"Training complete!")
        logger.info(f"  Best val loss: {self.best_val_loss:.4f}")
        logger.info("="*80)
        
        return self.history


def main():
    """Main entry point."""
    logger.info("="*80)
    logger.info("KEC-PINN Phase 1 Training")
    logger.info("="*80)
    
    # Set device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    
    # Load processed dataset
    logger.info("\nLoading processed dataset...")
    with open("data/processed/kec_dataset_split.pkl", 'rb') as f:
        dataset = pickle.load(f)
    
    # Load ChemBERTa embeddings
    logger.info("Loading ChemBERTa embeddings...")
    embeddings = np.load("data/embeddings/chemberta_768d.npz")
    
    # Create datasets
    logger.info("\nCreating datasets...")
    train_dataset = KEC_PINN_Dataset(
        dataset['train']['dataframe'],
        embeddings['train'],
        dataset['train']['graphs'],
        split_name="train"
    )
    
    val_dataset = KEC_PINN_Dataset(
        dataset['val']['dataframe'],
        embeddings['val'],
        dataset['val']['graphs'],
        split_name="val"
    )
    
    # Create dataloaders
    logger.info("Creating dataloaders...")
    train_loader = DataLoader(
        train_dataset,
        batch_size=64,
        shuffle=True,
        num_workers=4,
        collate_fn=collate_fn,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=64,
        shuffle=False,
        num_workers=4,
        collate_fn=collate_fn,
        pin_memory=True
    )
    
    logger.info(f"  Train batches: {len(train_loader)}")
    logger.info(f"  Val batches: {len(val_loader)}")
    
    # Create model
    logger.info("\nInitializing KEC-PINN model...")
    model = KECPINN(
        chemberta_dim=768,
        gin_dim=256,
        kec_dim=10,
        props_dim=4,
        attention_nhead=6,
        attention_dim_ff=2048,
        shared_hidden_dims=[256, 128],
        evidential_hidden_dim=64,
        dropout=0.1
    )
    logger.info(model)
    
    # Create trainer
    logger.info("\nInitializing trainer...")
    trainer = Phase1Trainer(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        device=device,
        checkpoint_dir="checkpoints/phase1"
    )
    
    # Train
    history = trainer.train(num_epochs=50, patience=15)
    
    # Save history
    import json
    history_path = Path("checkpoints/phase1/training_history.json")
    with open(history_path, 'w') as f:
        # Convert to serializable format
        history_serializable = {
            'train_loss': [float(x) for x in history['train_loss']],
            'val_loss': [float(x) for x in history['val_loss']]
        }
        json.dump(history_serializable, f, indent=2)
    
    logger.info(f"\nSaved training history to: {history_path}")


if __name__ == "__main__":
    main()

