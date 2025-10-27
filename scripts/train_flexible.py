#!/usr/bin/env python3
"""
Flexible Training Script for Models A, B, C
===========================================

Supports:
- Model A: ChemBERTa only (baseline V2)
- Model B: KEC features only
- Model C: ChemBERTa + KEC

Reads configuration from YAML to determine which features to use.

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
from sklearn.metrics import r2_score

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from darwin_pbpk.embeddings.kec_features import compute_kec_features
from rdkit import Chem

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FlexibleDataset(Dataset):
    """Dataset that supports ChemBERTa, KEC, or both."""
    
    def __init__(
        self,
        dataframe: pd.DataFrame,
        chemberta_embeddings: np.ndarray = None,
        use_chemberta: bool = True,
        use_kec: bool = False,
        fu_transform: str = "logit",
        split_name: str = "train"
    ):
        self.df = dataframe.reset_index(drop=True)
        self.chemberta_embeddings = chemberta_embeddings
        self.use_chemberta = use_chemberta
        self.use_kec = use_kec
        self.fu_transform = fu_transform
        self.split_name = split_name
        
        # Compute input dimension
        self.input_dim = 0
        if use_chemberta:
            self.input_dim += 768
        if use_kec:
            self.input_dim += 10
        
        logger.info(f"Initialized {split_name} dataset: {len(self.df)} samples")
        logger.info(f"  ChemBERTa: {use_chemberta}, KEC: {use_kec}")
        logger.info(f"  Input dimension: {self.input_dim}")
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx: int):
        row = self.df.iloc[idx]
        
        features = []
        
        # ChemBERTa embedding
        if self.use_chemberta:
            features.append(self.chemberta_embeddings[idx])
        
        # KEC features
        if self.use_kec:
            smiles = row['canonical_smiles']
            mol = Chem.MolFromSmiles(smiles)
            if mol is not None:
                kec_feats = compute_kec_features(mol)  # Already numpy/list
                if isinstance(kec_feats, torch.Tensor):
                    kec_feats = kec_feats.numpy()
                elif not isinstance(kec_feats, np.ndarray):
                    kec_feats = np.array(kec_feats, dtype=np.float32)
                features.append(kec_feats)
            else:
                # Fallback: zeros
                features.append(np.zeros(10, dtype=np.float32))
        
        # Concatenate
        x = np.concatenate(features) if len(features) > 1 else features[0]
        x = torch.tensor(x, dtype=torch.float32)
        
        # Targets with transforms
        if pd.notna(row['fu']):
            fu_val = row['fu']
            fu_val = np.clip(fu_val, 1e-7, 1 - 1e-7)
            if self.fu_transform == "logit":
                fu_val = np.log(fu_val / (1 - fu_val))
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
        
        y = torch.stack([y_fu, y_vd, y_cl])
        mask = torch.stack([mask_fu, mask_vd, mask_cl])
        
        return x, y, mask


class FlexibleModel(nn.Module):
    """Flexible model that adapts to input dimension."""
    
    def __init__(
        self,
        input_dim: int,
        hidden_dims: list,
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
                nn.GELU(),
                nn.Dropout(dropout)
            ])
            prev_dim = hidden_dim
        
        layers.append(nn.Linear(prev_dim, output_dim))
        
        self.network = nn.Sequential(*layers)
        self.apply(self._init_weights)
    
    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            nn.init.xavier_normal_(module.weight)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
    
    def forward(self, x):
        return self.network(x)


class Trainer:
    """Unified trainer (same as V2 but simplified)."""
    
    def __init__(self, model, train_loader, val_loader, config, device="cuda"):
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.config = config
        self.device = device
        
        self.criterion = nn.HuberLoss(
            reduction='none',
            delta=config['loss'].get('delta', 1.0)
        )
        
        self.optimizer = AdamW(
            model.parameters(),
            lr=config['training']['learning_rate'],
            weight_decay=config['training']['weight_decay']
        )
        
        self.scheduler = ReduceLROnPlateau(
            self.optimizer,
            mode='min',
            factor=config['training']['scheduler_factor'],
            patience=config['training']['scheduler_patience'],
            min_lr=config['training']['scheduler_min_lr']
        )
        
        self.current_epoch = 0
        self.best_val_loss = float('inf')
        self.patience_counter = 0
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'train_r2': [],
            'val_r2': []
        }
        
        self.checkpoint_dir = Path(config['logging']['save_dir'])
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    def train_epoch(self):
        self.model.train()
        epoch_losses = []
        all_preds = {0: [], 1: [], 2: []}
        all_targets = {0: [], 1: [], 2: []}
        
        for x, y, mask in tqdm(self.train_loader, desc=f"Epoch {self.current_epoch+1} [Train]", leave=False):
            x, y, mask = x.to(self.device), y.to(self.device), mask.to(self.device)
            
            pred = self.model(x)
            loss_per_target = self.criterion(pred, y) * mask.float()
            loss = loss_per_target.sum() / (mask.sum() + 1e-8)
            
            self.optimizer.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(self.model.parameters(), self.config['training']['grad_clip_norm'])
            self.optimizer.step()
            
            epoch_losses.append(loss.item())
            
            for i in range(3):
                mask_i = mask[:, i].cpu().numpy()
                if mask_i.sum() > 0:
                    all_preds[i].extend(pred[:, i][mask[:, i]].detach().cpu().numpy())
                    all_targets[i].extend(y[:, i][mask[:, i]].cpu().numpy())
        
        r2_scores = self._calculate_r2(all_preds, all_targets)
        return {'loss': np.mean(epoch_losses), 'r2': r2_scores}
    
    def validate(self):
        self.model.eval()
        epoch_losses = []
        all_preds = {0: [], 1: [], 2: []}
        all_targets = {0: [], 1: [], 2: []}
        
        with torch.no_grad():
            for x, y, mask in tqdm(self.val_loader, desc=f"Epoch {self.current_epoch+1} [Val]", leave=False):
                x, y, mask = x.to(self.device), y.to(self.device), mask.to(self.device)
                
                pred = self.model(x)
                loss_per_target = self.criterion(pred, y) * mask.float()
                loss = loss_per_target.sum() / (mask.sum() + 1e-8)
                
                epoch_losses.append(loss.item())
                
                for i in range(3):
                    mask_i = mask[:, i].cpu().numpy()
                    if mask_i.sum() > 0:
                        all_preds[i].extend(pred[:, i][mask[:, i]].cpu().numpy())
                        all_targets[i].extend(y[:, i][mask[:, i]].cpu().numpy())
        
        r2_scores = self._calculate_r2(all_preds, all_targets)
        return {'loss': np.mean(epoch_losses), 'r2': r2_scores}
    
    def _calculate_r2(self, all_preds, all_targets):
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
        checkpoint = {
            'epoch': self.current_epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'best_val_loss': self.best_val_loss,
            'history': self.history,
            'config': self.config
        }
        
        torch.save(checkpoint, self.checkpoint_dir / "latest.pt")
        if is_best:
            torch.save(checkpoint, self.checkpoint_dir / "best_model.pt")
            logger.info(f"  ✓ Saved best model (val_loss={self.best_val_loss:.4f})")
    
    def train(self):
        logger.info("="*80)
        logger.info(f"Starting Training: {self.config['model']['name']}")
        logger.info("="*80)
        
        epochs = self.config['training']['epochs']
        patience = self.config['training']['early_stopping_patience']
        
        for epoch in range(epochs):
            self.current_epoch = epoch
            
            train_metrics = self.train_epoch()
            val_metrics = self.validate()
            
            self.history['train_loss'].append(train_metrics['loss'])
            self.history['val_loss'].append(val_metrics['loss'])
            self.history['train_r2'].append(train_metrics['r2'])
            self.history['val_r2'].append(val_metrics['r2'])
            
            self.scheduler.step(val_metrics['loss'])
            
            if epoch % 5 == 0:
                logger.info(f"\nEpoch {epoch+1}/{epochs}")
                logger.info(f"  Train Loss: {train_metrics['loss']:.4f}, Val Loss: {val_metrics['loss']:.4f}")
                logger.info(f"  Val R²: fu={val_metrics['r2']['fu']:.3f}, "
                           f"vd={val_metrics['r2']['vd']:.3f}, cl={val_metrics['r2']['cl']:.3f}")
            
            if val_metrics['loss'] < self.best_val_loss:
                self.best_val_loss = val_metrics['loss']
                self.patience_counter = 0
                self.save_checkpoint(is_best=True)
            else:
                self.patience_counter += 1
            
            if self.patience_counter >= patience:
                logger.info(f"\n✓ Early stopping at epoch {epoch+1}")
                break
        
        # Final report
        best_r2 = self.history['val_r2'][np.argmin(self.history['val_loss'])]
        avg_r2 = np.mean([best_r2['fu'], best_r2['vd'], best_r2['cl']])
        
        logger.info("="*80)
        logger.info(f"Training Complete!")
        logger.info(f"  Best Val R²: fu={best_r2['fu']:.4f}, vd={best_r2['vd']:.4f}, cl={best_r2['cl']:.4f}")
        logger.info(f"  Average R²: {avg_r2:.4f}")
        logger.info("="*80)
        
        return self.history


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=str, required=True)
    args = parser.parse_args()
    
    with open(args.config, 'r') as f:
        config = yaml.safe_load(f)
    
    torch.manual_seed(config['random_seed'])
    np.random.seed(config['random_seed'])
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Device: {device}")
    logger.info(f"Model: {config['model']['name']}")
    
    # Load data
    with open(config['data']['data_path'], 'rb') as f:
        dataset = pickle.load(f)
    
    use_chemberta = config['model'].get('use_chemberta', True)
    use_kec = config['model'].get('use_kec', False)
    
    if use_chemberta:
        embeddings = np.load(config['data']['embeddings_path'])
    else:
        embeddings = {'train': None, 'val': None}
    
    # Datasets
    train_dataset = FlexibleDataset(
        dataset['train']['dataframe'],
        embeddings['train'],
        use_chemberta=use_chemberta,
        use_kec=use_kec,
        fu_transform=config['data']['fu_transform'],
        split_name="train"
    )
    
    val_dataset = FlexibleDataset(
        dataset['val']['dataframe'],
        embeddings['val'],
        use_chemberta=use_chemberta,
        use_kec=use_kec,
        fu_transform=config['data']['fu_transform'],
        split_name="val"
    )
    
    # Dataloaders
    train_loader = DataLoader(train_dataset, batch_size=config['data']['batch_size'], shuffle=True, num_workers=4, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=config['data']['batch_size'], shuffle=False, num_workers=4, pin_memory=True)
    
    # Model
    input_dim = train_dataset.input_dim
    model = FlexibleModel(
        input_dim=input_dim,
        hidden_dims=config['model']['hidden_dims'],
        output_dim=config['model']['output_dim'],
        dropout=config['model']['dropout']
    )
    
    logger.info(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Train
    trainer = Trainer(model, train_loader, val_loader, config, device)
    history = trainer.train()
    
    # Save history
    import json
    with open(trainer.checkpoint_dir / "training_history.json", 'w') as f:
        history_serializable = {
            'train_loss': [float(x) for x in history['train_loss']],
            'val_loss': [float(x) for x in history['val_loss']],
            'train_r2': [{k: float(v) for k, v in r2.items()} for r2 in history['train_r2']],
            'val_r2': [{k: float(v) for k, v in r2.items()} for r2 in history['val_r2']]
        }
        json.dump(history_serializable, f, indent=2)
    
    logger.info("\n✓ Done!")


if __name__ == "__main__":
    main()

