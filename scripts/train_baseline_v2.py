#!/usr/bin/env python3
"""
Baseline V2 Training Script - FIXED VERSION
============================================

Improvements over V1:
1. Logit transform for fu (bounded [0,1] target)
2. Huber loss (robust to outliers)  
3. Lower LR + ReduceLROnPlateau (more stable)
4. Deeper network (more capacity)
5. Smaller batch size (better gradients)

Target: R² > 0.15 (realistic given MNAR + 0.6% complete cases)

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
from torch.optim.lr_scheduler import ReduceLROnPlateau
from tqdm import tqdm
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PKDataset(Dataset):
    """Dataset with improved transforms."""
    
    def __init__(
        self,
        dataframe: pd.DataFrame,
        chemberta_embeddings: np.ndarray,
        fu_transform: str = "logit",
        split_name: str = "train"
    ):
        self.df = dataframe.reset_index(drop=True)
        self.chemberta_embeddings = chemberta_embeddings
        self.fu_transform = fu_transform
        self.split_name = split_name
        
        logger.info(f"Initialized {split_name} dataset: {len(self.df)} samples")
        logger.info(f"  Fu transform: {fu_transform}")
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx: int):
        row = self.df.iloc[idx]
        
        # Features
        x = self.chemberta_embeddings[idx]
        x = torch.tensor(x, dtype=torch.float32)
        
        # Targets with transforms
        # Fu: logit transform if specified
        if pd.notna(row['fu']):
            fu_val = row['fu']
            fu_val = np.clip(fu_val, 1e-7, 1 - 1e-7)  # Avoid log(0)
            if self.fu_transform == "logit":
                fu_val = np.log(fu_val / (1 - fu_val))  # logit
            y_fu = torch.tensor(fu_val, dtype=torch.float32)
        else:
            y_fu = torch.tensor(0.0, dtype=torch.float32)
        
        # Vd & CL: log1p transform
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
        
        # Stack
        y = torch.stack([y_fu, y_vd, y_cl])
        mask = torch.stack([mask_fu, mask_vd, mask_cl])
        
        return x, y, mask


class ImprovedBaselineModel(nn.Module):
    """Deeper baseline with better architecture."""
    
    def __init__(
        self,
        input_dim: int = 768,
        hidden_dims: list = [512, 256],
        output_dim: int = 3,
        dropout: float = 0.2
    ):
        super().__init__()
        
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.LayerNorm(hidden_dim),
                nn.GELU(),  # GELU instead of ReLU
                nn.Dropout(dropout)
            ])
            prev_dim = hidden_dim
        
        layers.append(nn.Linear(prev_dim, output_dim))
        
        self.network = nn.Sequential(*layers)
        
        # Better weight initialization
        self.apply(self._init_weights)
    
    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            nn.init.xavier_normal_(module.weight)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
    
    def forward(self, x):
        return self.network(x)


class ImprovedTrainer:
    """Trainer with Huber loss and better LR schedule."""
    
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
        
        # Huber loss (robust to outliers)
        self.criterion = nn.HuberLoss(
            reduction='none',
            delta=config['loss'].get('delta', 1.0)
        )
        
        # Optimizer
        self.optimizer = AdamW(
            model.parameters(),
            lr=config['training']['learning_rate'],
            weight_decay=config['training']['weight_decay']
        )
        
        # ReduceLROnPlateau scheduler
        self.scheduler = ReduceLROnPlateau(
            self.optimizer,
            mode='min',
            factor=config['training']['scheduler_factor'],
            patience=config['training']['scheduler_patience'],
            min_lr=config['training']['scheduler_min_lr'],
            verbose=True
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
        
        logger.info(f"Initialized ImprovedTrainer")
        logger.info(f"  Model parameters: {sum(p.numel() for p in model.parameters()):,}")
        logger.info(f"  Loss: Huber (delta={config['loss'].get('delta', 1.0)})")
        logger.info(f"  LR: {config['training']['learning_rate']}")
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
            
            # Huber loss (only for observed values)
            loss_per_target = self.criterion(pred, y)
            loss_per_target = loss_per_target * mask.float()
            
            # Average loss
            loss = loss_per_target.sum() / (mask.sum() + 1e-8)
            
            # Backward
            self.optimizer.zero_grad()
            loss.backward()
            
            # Gradient clipping
            nn.utils.clip_grad_norm_(
                self.model.parameters(),
                self.config['training']['grad_clip_norm']
            )
            
            self.optimizer.step()
            
            # Log
            epoch_losses.append(loss.item())
            
            # Store predictions
            for i in range(3):
                mask_i = mask[:, i].cpu().numpy()
                if mask_i.sum() > 0:
                    all_preds[i].extend(pred[:, i][mask[:, i]].detach().cpu().numpy())
                    all_targets[i].extend(y[:, i][mask[:, i]].cpu().numpy())
            
            pbar.set_postfix({'loss': f"{loss.item():.4f}"})
        
        # Calculate R²
        r2_scores = self._calculate_r2(all_preds, all_targets)
        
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
                
                # Loss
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
        
        # Calculate R²
        r2_scores = self._calculate_r2(all_preds, all_targets)
        
        return {
            'loss': np.mean(epoch_losses),
            'r2': r2_scores
        }
    
    def _calculate_r2(self, all_preds, all_targets):
        """Calculate R² with NaN handling."""
        r2_scores = {}
        for i, name in enumerate(['fu', 'vd', 'cl']):
            if len(all_targets[i]) > 0:
                preds = np.array(all_preds[i])
                targets = np.array(all_targets[i])
                valid_mask = ~(np.isnan(preds) | np.isnan(targets) | np.isinf(preds) | np.isinf(targets))
                
                if valid_mask.sum() > 0:
                    r2_scores[name] = r2_score(targets[valid_mask], preds[valid_mask])
                else:
                    r2_scores[name] = 0.0
            else:
                r2_scores[name] = 0.0
        
        return r2_scores
    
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
        
        torch.save(checkpoint, self.checkpoint_dir / "latest.pt")
        
        if is_best:
            torch.save(checkpoint, self.checkpoint_dir / "best_model.pt")
            logger.info(f"  ✓ Saved best model (val_loss={self.best_val_loss:.4f})")
    
    def train(self):
        """Full training loop."""
        logger.info("="*80)
        logger.info("Starting Baseline V2 Training (WITH FIXES)")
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
            
            # Scheduler step
            self.scheduler.step(val_metrics['loss'])
            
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
        
        # Success check
        if avg_r2 > 0.15:
            logger.info(f"\n🎉 SUCCESS! Average R² > 0.15 target!")
        elif best_r2['fu'] > 0.0 and best_r2['vd'] > 0.0 and best_r2['cl'] > 0.0:
            logger.info(f"\n✓ PARTIAL SUCCESS: All R² positive (no negative scores)")
        else:
            logger.info(f"\n⚠️ Still needs improvement: Some negative R² scores")
        
        logger.info("="*80)
        
        return self.history


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Train Baseline V2 (fixed)")
    parser.add_argument('--config', type=str, default='configs/baseline_v2.yaml',
                       help='Path to config file')
    args = parser.parse_args()
    
    # Load config
    with open(args.config, 'r') as f:
        config = yaml.safe_load(f)
    
    logger.info("="*80)
    logger.info("Baseline V2 Training - FIXED VERSION")
    logger.info("="*80)
    logger.info(f"Config: {args.config}")
    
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
    train_dataset = PKDataset(
        dataset['train']['dataframe'],
        embeddings['train'],
        fu_transform=config['data']['fu_transform'],
        split_name="train"
    )
    
    val_dataset = PKDataset(
        dataset['val']['dataframe'],
        embeddings['val'],
        fu_transform=config['data']['fu_transform'],
        split_name="val"
    )
    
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
    model = ImprovedBaselineModel(
        input_dim=config['model']['chemberta_dim'],
        hidden_dims=config['model']['hidden_dims'],
        output_dim=config['model']['output_dim'],
        dropout=config['model']['dropout']
    )
    
    logger.info(f"\nModel architecture:")
    logger.info(model)
    
    # Create trainer
    trainer = ImprovedTrainer(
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

