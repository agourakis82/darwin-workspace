#!/usr/bin/env python3
"""
Baseline Clean Training Script
================================

Ultra-simple baseline for KEC-PINN debugging:
- ChemBERTa-2 embeddings only
- FC layers (768 → 256 → 3)
- Pure MSE loss (no evidential, no physics)
- AdamW + OneCycleLR
- Early stopping

This establishes the performance floor. If this fails (R² < 0.25),
we have data quality issues.

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
import argparse
from pathlib import Path
import yaml

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from torch.optim.lr_scheduler import OneCycleLR
from tqdm import tqdm
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from darwin_pbpk.embeddings import GINEncoder, compute_kec_features
from rdkit import Chem

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BaselineDataset(Dataset):
    """Simple dataset for baseline training."""
    
    def __init__(
        self,
        dataframe: pd.DataFrame,
        chemberta_embeddings: np.ndarray,
        graphs: list = None,
        use_kec: bool = False,
        use_gin: bool = False,
        split_name: str = "train"
    ):
        self.df = dataframe.reset_index(drop=True)
        self.chemberta_embeddings = chemberta_embeddings
        self.graphs = graphs
        self.use_kec = use_kec
        self.use_gin = use_gin
        self.split_name = split_name
        
        # Initialize GIN if needed
        if use_gin and graphs is not None:
            self.gin_encoder = GINEncoder(
                node_features=9,
                edge_features=3,
                hidden_dim=128,
                output_dim=256,
                num_layers=3
            ).eval()
        else:
            self.gin_encoder = None
        
        logger.info(f"Initialized {split_name} dataset: {len(self.df)} samples")
        logger.info(f"  Use KEC: {use_kec}, Use GIN: {use_gin}")
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx: int):
        row = self.df.iloc[idx]
        
        # ChemBERTa embedding (always used)
        features = [self.chemberta_embeddings[idx]]
        
        # Optional: GIN encoding
        if self.use_gin and self.graphs is not None:
            graph = self.graphs[idx]
            with torch.no_grad():
                gin_emb = self.gin_encoder(graph).squeeze(0).numpy()
            features.append(gin_emb)
        
        # Optional: KEC features
        if self.use_kec:
            smiles = row['canonical_smiles']
            mol = Chem.MolFromSmiles(smiles)
            kec_feats = compute_kec_features(mol).numpy()
            features.append(kec_feats)
        
        # Concatenate all features
        x = np.concatenate(features)
        x = torch.tensor(x, dtype=torch.float32)
        
        # Targets (with appropriate transforms)
        # Use 0.0 for missing values (will be masked out)
        
        # Fu: Apply transform based on config (default: none, v2: logit)
        if pd.notna(row['fu']):
            fu_val = row['fu']
            # Clip to avoid log(0) or log(1) in logit transform
            fu_val = np.clip(fu_val, 1e-7, 1 - 1e-7)
            # TODO: Read transform type from config
            # For now, keep as-is (will be handled by config loading)
            y_fu = torch.tensor(fu_val, dtype=torch.float32)
        else:
            y_fu = torch.tensor(0.0, dtype=torch.float32)
        
        y_vd = torch.tensor(
            np.log1p(row['vd']) if pd.notna(row['vd']) else 0.0,
            dtype=torch.float32
        )
        y_cl = torch.tensor(
            np.log1p(row['clearance']) if pd.notna(row['clearance']) else 0.0,
            dtype=torch.float32
        )
        
        # Masks
        mask_fu = torch.tensor(pd.notna(row['fu']), dtype=torch.bool)
        mask_vd = torch.tensor(pd.notna(row['vd']), dtype=torch.bool)
        mask_cl = torch.tensor(pd.notna(row['clearance']), dtype=torch.bool)
        
        # Stack targets and masks
        y = torch.stack([y_fu, y_vd, y_cl])
        mask = torch.stack([mask_fu, mask_vd, mask_cl])
        
        return x, y, mask


class BaselineModel(nn.Module):
    """Simple baseline model: embeddings → FC layers → predictions."""
    
    def __init__(
        self,
        input_dim: int,
        hidden_dims: list,
        output_dim: int = 3,
        dropout: float = 0.3
    ):
        super().__init__()
        
        self.input_dim = input_dim
        
        # Build FC layers
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.LayerNorm(hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
            prev_dim = hidden_dim
        
        # Output layer
        layers.append(nn.Linear(prev_dim, output_dim))
        
        self.network = nn.Sequential(*layers)
        
        # Initialize weights
        self.apply(self._init_weights)
    
    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            nn.init.xavier_uniform_(module.weight)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
    
    def forward(self, x):
        return self.network(x)


class BaselineTrainer:
    """Trainer for baseline model."""
    
    def __init__(
        self,
        model: nn.Module,
        train_loader: DataLoader,
        val_loader: DataLoader,
        config: dict,
        device: str = "cuda"
    ):
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.config = config
        self.device = device
        
        # Loss function
        self.criterion = nn.MSELoss(reduction='none')
        
        # Optimizer
        self.optimizer = AdamW(
            model.parameters(),
            lr=config['training']['learning_rate'],
            weight_decay=config['training']['weight_decay']
        )
        
        # Scheduler (OneCycleLR)
        self.scheduler = OneCycleLR(
            self.optimizer,
            max_lr=config['training']['max_lr'],
            epochs=config['training']['epochs'],
            steps_per_epoch=len(train_loader)
        )
        
        # Training state
        self.current_epoch = 0
        self.best_val_loss = float('inf')
        self.patience_counter = 0
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'train_r2': [],
            'val_r2': []
        }
        
        # Checkpoints
        self.checkpoint_dir = Path(config['logging']['save_dir'])
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized BaselineTrainer")
        logger.info(f"  Model parameters: {sum(p.numel() for p in model.parameters()):,}")
        logger.info(f"  Device: {device}")
    
    def train_epoch(self):
        """Train for one epoch."""
        self.model.train()
        
        epoch_losses = []
        all_preds = {0: [], 1: [], 2: []}
        all_targets = {0: [], 1: [], 2: []}
        
        pbar = tqdm(self.train_loader, desc=f"Epoch {self.current_epoch+1} [Train]")
        for x, y, mask in pbar:
            x, y, mask = x.to(self.device), y.to(self.device), mask.to(self.device)
            
            # Forward
            pred = self.model(x)
            
            # Compute loss (only for observed values)
            loss_per_target = self.criterion(pred, y)
            loss_per_target = loss_per_target * mask.float()
            
            # Average loss (only over observed)
            loss = loss_per_target.sum() / (mask.sum() + 1e-8)
            
            # Backward
            self.optimizer.zero_grad()
            loss.backward()
            
            # Gradient clipping
            if self.config['training'].get('grad_clip_norm'):
                nn.utils.clip_grad_norm_(
                    self.model.parameters(),
                    self.config['training']['grad_clip_norm']
                )
            
            self.optimizer.step()
            self.scheduler.step()
            
            # Log
            epoch_losses.append(loss.item())
            
            # Store predictions for R² calculation
            for i in range(3):
                mask_i = mask[:, i].cpu().numpy()
                if mask_i.sum() > 0:
                    all_preds[i].extend(pred[:, i][mask[:, i]].detach().cpu().numpy())
                    all_targets[i].extend(y[:, i][mask[:, i]].cpu().numpy())
            
            pbar.set_postfix({'loss': f"{loss.item():.4f}"})
        
        # Calculate R² scores
        r2_scores = {}
        for i, name in enumerate(['fu', 'vd', 'cl']):
            if len(all_targets[i]) > 0:
                # Remove any NaN values before R² calculation
                preds = np.array(all_preds[i])
                targets = np.array(all_targets[i])
                valid_mask = ~(np.isnan(preds) | np.isnan(targets))
                
                if valid_mask.sum() > 0:
                    r2_scores[name] = r2_score(targets[valid_mask], preds[valid_mask])
                else:
                    r2_scores[name] = 0.0
            else:
                r2_scores[name] = 0.0
        
        return {
            'loss': np.mean(epoch_losses),
            'r2': r2_scores
        }
    
    def validate(self):
        """Validate on validation set."""
        self.model.eval()
        
        epoch_losses = []
        all_preds = {0: [], 1: [], 2: []}
        all_targets = {0: [], 1: [], 2: []}
        
        with torch.no_grad():
            pbar = tqdm(self.val_loader, desc=f"Epoch {self.current_epoch+1} [Val]")
            for x, y, mask in pbar:
                x, y, mask = x.to(self.device), y.to(self.device), mask.to(self.device)
                
                # Forward
                pred = self.model(x)
                
                # Compute loss
                loss_per_target = self.criterion(pred, y)
                loss_per_target = loss_per_target * mask.float()
                loss = loss_per_target.sum() / (mask.sum() + 1e-8)
                
                epoch_losses.append(loss.item())
                
                # Store predictions
                for i in range(3):
                    mask_i = mask[:, i].cpu().numpy()
                    if mask_i.sum() > 0:
                        all_preds[i].extend(pred[:, i][mask[:, i]].cpu().numpy())
                        all_targets[i].extend(y[:, i][mask[:, i]].cpu().numpy())
                
                pbar.set_postfix({'loss': f"{loss.item():.4f}"})
        
        # Calculate R² scores
        r2_scores = {}
        for i, name in enumerate(['fu', 'vd', 'cl']):
            if len(all_targets[i]) > 0:
                # Remove any NaN values before R² calculation
                preds = np.array(all_preds[i])
                targets = np.array(all_targets[i])
                valid_mask = ~(np.isnan(preds) | np.isnan(targets))
                
                if valid_mask.sum() > 0:
                    r2_scores[name] = r2_score(targets[valid_mask], preds[valid_mask])
                else:
                    r2_scores[name] = 0.0
            else:
                r2_scores[name] = 0.0
        
        return {
            'loss': np.mean(epoch_losses),
            'r2': r2_scores
        }
    
    def save_checkpoint(self, is_best=False):
        """Save checkpoint."""
        checkpoint = {
            'epoch': self.current_epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'best_val_loss': self.best_val_loss,
            'history': self.history,
            'config': self.config
        }
        
        # Save latest
        torch.save(checkpoint, self.checkpoint_dir / "latest.pt")
        
        # Save best
        if is_best:
            torch.save(checkpoint, self.checkpoint_dir / "best_model.pt")
            logger.info(f"  ✓ Saved best model (val_loss={self.best_val_loss:.4f})")
    
    def train(self):
        """Full training loop."""
        logger.info("="*80)
        logger.info("Starting Baseline Training")
        logger.info("="*80)
        
        epochs = self.config['training']['epochs']
        patience = self.config['training']['early_stopping_patience']
        
        for epoch in range(epochs):
            self.current_epoch = epoch
            
            # Train
            train_metrics = self.train_epoch()
            self.history['train_loss'].append(train_metrics['loss'])
            self.history['train_r2'].append(train_metrics['r2'])
            
            # Validate
            val_metrics = self.validate()
            self.history['val_loss'].append(val_metrics['loss'])
            self.history['val_r2'].append(val_metrics['r2'])
            
            # Log
            logger.info(f"\nEpoch {epoch+1}/{epochs}")
            logger.info(f"  Train Loss: {train_metrics['loss']:.4f}")
            logger.info(f"  Val Loss: {val_metrics['loss']:.4f}")
            logger.info(f"  Train R²: fu={train_metrics['r2']['fu']:.3f}, "
                       f"vd={train_metrics['r2']['vd']:.3f}, cl={train_metrics['r2']['cl']:.3f}")
            logger.info(f"  Val R²: fu={val_metrics['r2']['fu']:.3f}, "
                       f"vd={val_metrics['r2']['vd']:.3f}, cl={val_metrics['r2']['cl']:.3f}")
            logger.info(f"  LR: {self.optimizer.param_groups[0]['lr']:.6f}")
            
            # Check improvement
            if val_metrics['loss'] < self.best_val_loss:
                self.best_val_loss = val_metrics['loss']
                self.patience_counter = 0
                self.save_checkpoint(is_best=True)
            else:
                self.patience_counter += 1
                self.save_checkpoint(is_best=False)
            
            # Early stopping
            if self.patience_counter >= patience:
                logger.info(f"\n✓ Early stopping triggered after {epoch+1} epochs")
                break
        
        logger.info("="*80)
        logger.info("Training complete!")
        logger.info(f"  Best val loss: {self.best_val_loss:.4f}")
        
        # Final R² report
        best_r2 = self.history['val_r2'][np.argmin(self.history['val_loss'])]
        avg_r2 = np.mean([best_r2['fu'], best_r2['vd'], best_r2['cl']])
        
        logger.info(f"\nBest Val R² (at best loss epoch):")
        logger.info(f"  fu: {best_r2['fu']:.4f}")
        logger.info(f"  vd: {best_r2['vd']:.4f}")
        logger.info(f"  cl: {best_r2['cl']:.4f}")
        logger.info(f"  Average: {avg_r2:.4f}")
        logger.info("="*80)
        
        return self.history


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Train baseline clean model")
    parser.add_argument('--config', type=str, default='configs/baseline.yaml',
                       help='Path to config file')
    parser.add_argument('--use_kec', action='store_true',
                       help='Use KEC features')
    parser.add_argument('--use_gin', action='store_true',
                       help='Use GIN encoder')
    args = parser.parse_args()
    
    # Load config
    with open(args.config, 'r') as f:
        config = yaml.safe_load(f)
    
    # Override flags
    if args.use_kec:
        config['model']['use_kec'] = True
    if args.use_gin:
        config['model']['use_gin'] = True
    
    logger.info("="*80)
    logger.info("Baseline Clean Training")
    logger.info("="*80)
    logger.info(f"Config: {args.config}")
    logger.info(f"Use KEC: {config['model']['use_kec']}")
    logger.info(f"Use GIN: {config['model']['use_gin']}")
    
    # Set seed
    torch.manual_seed(config['random_seed'])
    np.random.seed(config['random_seed'])
    
    # Device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Device: {device}")
    
    # Load data
    logger.info("\nLoading data...")
    with open(config['data']['data_path'], 'rb') as f:
        dataset = pickle.load(f)
    
    embeddings = np.load(config['data']['embeddings_path'])
    
    # Create datasets
    train_dataset = BaselineDataset(
        dataset['train']['dataframe'],
        embeddings['train'],
        dataset['train']['graphs'] if config['model']['use_gin'] else None,
        use_kec=config['model']['use_kec'],
        use_gin=config['model']['use_gin'],
        split_name="train"
    )
    
    val_dataset = BaselineDataset(
        dataset['val']['dataframe'],
        embeddings['val'],
        dataset['val']['graphs'] if config['model']['use_gin'] else None,
        use_kec=config['model']['use_kec'],
        use_gin=config['model']['use_gin'],
        split_name="val"
    )
    
    # Calculate input dimension
    input_dim = config['model']['chemberta_dim']
    if config['model']['use_gin']:
        input_dim += 256  # GIN output
    if config['model']['use_kec']:
        input_dim += 10   # KEC features
    
    logger.info(f"Input dimension: {input_dim}")
    
    # Dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=config['data']['batch_size'],
        shuffle=True,
        num_workers=config['data']['num_workers'],
        pin_memory=config['data']['pin_memory']
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=config['data']['batch_size'],
        shuffle=False,
        num_workers=config['data']['num_workers'],
        pin_memory=config['data']['pin_memory']
    )
    
    logger.info(f"  Train batches: {len(train_loader)}")
    logger.info(f"  Val batches: {len(val_loader)}")
    
    # Create model
    model = BaselineModel(
        input_dim=input_dim,
        hidden_dims=config['model']['hidden_dims'],
        output_dim=config['model']['output_dim'],
        dropout=config['model']['dropout']
    )
    
    logger.info(f"\nModel architecture:")
    logger.info(model)
    
    # Create trainer
    trainer = BaselineTrainer(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        config=config,
        device=device
    )
    
    # Train
    history = trainer.train()
    
    # Save history
    import json
    history_path = trainer.checkpoint_dir / "training_history.json"
    with open(history_path, 'w') as f:
        # Convert to serializable format
        history_serializable = {
            'train_loss': [float(x) for x in history['train_loss']],
            'val_loss': [float(x) for x in history['val_loss']],
            'train_r2': [{k: float(v) for k, v in r2.items()} for r2 in history['train_r2']],
            'val_r2': [{k: float(v) for k, v in r2.items()} for r2 in history['val_r2']]
        }
        json.dump(history_serializable, f, indent=2)
    
    logger.info(f"\nSaved training history to: {history_path}")
    logger.info("\n✓ Training completed successfully!")


if __name__ == "__main__":
    main()

