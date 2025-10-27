#!/usr/bin/env python3
"""
Training Script with GIN Encoder Support (Models D, E)
=======================================================

Supports:
- Model D: GIN only
- Model E: ChemBERTa + GIN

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
from torch_geometric.data import Data, Batch
from torch_geometric.nn import GINConv, global_mean_pool
from torch.optim import AdamW
from torch.optim.lr_scheduler import ReduceLROnPlateau
from tqdm import tqdm
from sklearn.metrics import r2_score

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GINEncoder(nn.Module):
    """Graph Isomorphism Network encoder for molecular graphs."""
    
    def __init__(self, node_features: int, hidden_dim: int, output_dim: int):
        super().__init__()
        self.conv1 = GINConv(
            nn.Sequential(
                nn.Linear(node_features, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, hidden_dim)
            )
        )
        self.conv2 = GINConv(
            nn.Sequential(
                nn.Linear(hidden_dim, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, hidden_dim)
            )
        )
        self.conv3 = GINConv(
            nn.Sequential(
                nn.Linear(hidden_dim, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, output_dim)
            )
        )
        
    def forward(self, data):
        x, edge_index, batch = data.x, data.edge_index, data.batch
        x = self.conv1(x, edge_index).relu()
        x = self.conv2(x, edge_index).relu()
        x = self.conv3(x, edge_index)
        return global_mean_pool(x, batch)  # [batch_size, output_dim]


class GINDataset(Dataset):
    """Dataset that loads molecular graphs and optionally ChemBERTa embeddings."""
    
    def __init__(self, df, graphs, chemberta_embs=None, fu_transform="none"):
        self.df = df.reset_index(drop=True)
        self.graphs = graphs
        self.chemberta_embs = chemberta_embs
        self.fu_transform = fu_transform
        
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        
        # Get graph
        graph = self.graphs[idx]
        
        # Get ChemBERTa embedding if needed
        chemberta_emb = None
        if self.chemberta_embs is not None:
            chemberta_emb = torch.tensor(self.chemberta_embs[idx], dtype=torch.float32)
        
        # Targets
        fu_val = row['fu']
        if pd.notna(fu_val):
            if self.fu_transform == "logit":
                fu_val = np.clip(fu_val, 1e-7, 1 - 1e-7)
                y_fu = torch.tensor(np.log(fu_val / (1 - fu_val)), dtype=torch.float32)
            else:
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
        
        return {
            'graph': graph,
            'chemberta': chemberta_emb,
            'y_fu': y_fu,
            'y_vd': y_vd,
            'y_cl': y_cl,
            'mask_fu': mask_fu,
            'mask_vd': mask_vd,
            'mask_cl': mask_cl
        }


def collate_gin_batch(batch):
    """Custom collate function to batch PyG graphs and other tensors."""
    # Batch graphs
    graphs = [item['graph'] for item in batch]
    batched_graph = Batch.from_data_list(graphs)
    
    # Stack other tensors
    chemberta = [item['chemberta'] for item in batch if item['chemberta'] is not None]
    if chemberta:
        chemberta = torch.stack(chemberta)
    else:
        chemberta = None
    
    y_fu = torch.stack([item['y_fu'] for item in batch])
    y_vd = torch.stack([item['y_vd'] for item in batch])
    y_cl = torch.stack([item['y_cl'] for item in batch])
    
    mask_fu = torch.stack([item['mask_fu'] for item in batch])
    mask_vd = torch.stack([item['mask_vd'] for item in batch])
    mask_cl = torch.stack([item['mask_cl'] for item in batch])
    
    return {
        'graph': batched_graph,
        'chemberta': chemberta,
        'y_fu': y_fu,
        'y_vd': y_vd,
        'y_cl': y_cl,
        'mask_fu': mask_fu,
        'mask_vd': mask_vd,
        'mask_cl': mask_cl
    }


class GINModel(nn.Module):
    """Flexible model supporting GIN, ChemBERTa + GIN."""
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.use_gin = config.model.use_gin
        self.use_chemberta = config.model.use_chemberta
        
        # GIN encoder
        if self.use_gin:
            self.gin_encoder = GINEncoder(
                node_features=config.model.gin_node_features,
                hidden_dim=config.model.gin_hidden_dim,
                output_dim=config.model.gin_output_dim
            )
        
        # Regression head
        self.regressor = self._build_regressor(config)
        
    def _build_regressor(self, config):
        layers = []
        input_dim = config.model.input_dim
        
        for hidden_dim in config.model.hidden_dims:
            layers.extend([
                nn.Linear(input_dim, hidden_dim),
                nn.LayerNorm(hidden_dim),
                nn.ReLU(),
                nn.Dropout(config.model.dropout)
            ])
            input_dim = hidden_dim
        
        layers.append(nn.Linear(input_dim, config.model.output_dim))
        return nn.Sequential(*layers)
    
    def forward(self, graph, chemberta=None):
        features = []
        
        # GIN features
        if self.use_gin:
            gin_emb = self.gin_encoder(graph)
            features.append(gin_emb)
        
        # ChemBERTa features
        if self.use_chemberta and chemberta is not None:
            features.append(chemberta)
        
        # Concatenate
        if len(features) > 1:
            x = torch.cat(features, dim=1)
        else:
            x = features[0]
        
        # Predict
        return self.regressor(x)


class GINTrainer:
    """Trainer for GIN-based models."""
    
    def __init__(self, config, model, train_loader, val_loader, device):
        self.config = config
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.device = device
        
        # Loss
        if config.loss.type == "huber":
            self.loss_fn = nn.HuberLoss(delta=config.loss.huber_delta)
        else:
            self.loss_fn = nn.MSELoss()
        
        # Optimizer
        self.optimizer = AdamW(
            model.parameters(),
            lr=config.training.learning_rate,
            weight_decay=config.training.weight_decay
        )
        
        # Scheduler
        self.scheduler = ReduceLROnPlateau(
            self.optimizer,
            mode='min',
            factor=config.training.lr_scheduler_factor,
            patience=config.training.lr_scheduler_patience,
            verbose=True
        )
        
        # Early stopping
        self.best_val_loss = float('inf')
        self.epochs_no_improve = 0
        self.early_stopping_patience = config.training.early_stopping_patience
        
        # Checkpointing
        self.checkpoint_dir = Path(config.logging.checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    def train_epoch(self):
        self.model.train()
        total_loss = 0
        all_preds = [[], [], []]
        all_targets = [[], [], []]
        
        for batch in tqdm(self.train_loader, desc="Train", leave=False):
            graph = batch['graph'].to(self.device)
            chemberta = batch['chemberta'].to(self.device) if batch['chemberta'] is not None else None
            
            y_fu = batch['y_fu'].to(self.device)
            y_vd = batch['y_vd'].to(self.device)
            y_cl = batch['y_cl'].to(self.device)
            
            mask_fu = batch['mask_fu'].to(self.device)
            mask_vd = batch['mask_vd'].to(self.device)
            mask_cl = batch['mask_cl'].to(self.device)
            
            # Forward
            self.optimizer.zero_grad()
            preds = self.model(graph, chemberta)
            
            # Compute loss (only on observed values)
            loss = 0
            if mask_fu.sum() > 0:
                loss += self.loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
            if mask_vd.sum() > 0:
                loss += self.loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
            if mask_cl.sum() > 0:
                loss += self.loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
            
            # Backward
            loss.backward()
            nn.utils.clip_grad_norm_(self.model.parameters(), self.config.training.grad_clip_norm)
            self.optimizer.step()
            
            total_loss += loss.item()
            
            # Collect for R²
            all_preds[0].extend(preds[mask_fu, 0].detach().cpu().numpy())
            all_preds[1].extend(preds[mask_vd, 1].detach().cpu().numpy())
            all_preds[2].extend(preds[mask_cl, 2].detach().cpu().numpy())
            
            all_targets[0].extend(y_fu[mask_fu].cpu().numpy())
            all_targets[1].extend(y_vd[mask_vd].cpu().numpy())
            all_targets[2].extend(y_cl[mask_cl].cpu().numpy())
        
        # R² scores
        r2_scores = {}
        for i, name in enumerate(['fu', 'vd', 'cl']):
            if len(all_targets[i]) > 0:
                preds = np.array(all_preds[i])
                targets = np.array(all_targets[i])
                valid_mask = ~(np.isnan(preds) | np.isnan(targets))
                
                if valid_mask.sum() > 0:
                    r2_scores[name] = r2_score(targets[valid_mask], preds[valid_mask])
                else:
                    r2_scores[name] = 0.0
            else:
                r2_scores[name] = 0.0
        
        return total_loss / len(self.train_loader), r2_scores
    
    @torch.no_grad()
    def validate(self):
        self.model.eval()
        total_loss = 0
        all_preds = [[], [], []]
        all_targets = [[], [], []]
        
        for batch in tqdm(self.val_loader, desc="Val", leave=False):
            graph = batch['graph'].to(self.device)
            chemberta = batch['chemberta'].to(self.device) if batch['chemberta'] is not None else None
            
            y_fu = batch['y_fu'].to(self.device)
            y_vd = batch['y_vd'].to(self.device)
            y_cl = batch['y_cl'].to(self.device)
            
            mask_fu = batch['mask_fu'].to(self.device)
            mask_vd = batch['mask_vd'].to(self.device)
            mask_cl = batch['mask_cl'].to(self.device)
            
            # Forward
            preds = self.model(graph, chemberta)
            
            # Compute loss
            loss = 0
            if mask_fu.sum() > 0:
                loss += self.loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
            if mask_vd.sum() > 0:
                loss += self.loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
            if mask_cl.sum() > 0:
                loss += self.loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
            
            total_loss += loss.item()
            
            # Collect for R²
            all_preds[0].extend(preds[mask_fu, 0].cpu().numpy())
            all_preds[1].extend(preds[mask_vd, 1].cpu().numpy())
            all_preds[2].extend(preds[mask_cl, 2].cpu().numpy())
            
            all_targets[0].extend(y_fu[mask_fu].cpu().numpy())
            all_targets[1].extend(y_vd[mask_vd].cpu().numpy())
            all_targets[2].extend(y_cl[mask_cl].cpu().numpy())
        
        # R² scores
        r2_scores = {}
        for i, name in enumerate(['fu', 'vd', 'cl']):
            if len(all_targets[i]) > 0:
                preds = np.array(all_preds[i])
                targets = np.array(all_targets[i])
                valid_mask = ~(np.isnan(preds) | np.isnan(targets))
                
                if valid_mask.sum() > 0:
                    r2_scores[name] = r2_score(targets[valid_mask], preds[valid_mask])
                else:
                    r2_scores[name] = 0.0
            else:
                r2_scores[name] = 0.0
        
        return total_loss / len(self.val_loader), r2_scores
    
    def train(self):
        logger.info("Starting training...")
        
        for epoch in range(1, self.config.training.epochs + 1):
            train_loss, train_r2 = self.train_epoch()
            val_loss, val_r2 = self.validate()
            
            # Log
            if epoch % self.config.logging.log_interval == 1:
                logger.info(f"\nEpoch {epoch}/{self.config.training.epochs}")
                logger.info(f"  Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
                logger.info(f"  Val R²: fu={val_r2['fu']:.3f}, vd={val_r2['vd']:.3f}, cl={val_r2['cl']:.3f}")
            
            # Scheduler
            self.scheduler.step(val_loss)
            
            # Checkpointing
            if val_loss < self.best_val_loss:
                self.best_val_loss = val_loss
                self.epochs_no_improve = 0
                self.save_checkpoint(epoch, val_loss, val_r2)
                logger.info(f"  ✓ Saved best model (val_loss={val_loss:.4f})")
            else:
                self.epochs_no_improve += 1
            
            # Early stopping
            if self.epochs_no_improve >= self.early_stopping_patience:
                logger.info(f"✓ Early stopping at epoch {epoch}")
                logger.info(f"  Best Val R²: fu={val_r2['fu']:.4f}, vd={val_r2['vd']:.4f}, cl={val_r2['cl']:.4f}")
                break
    
    def save_checkpoint(self, epoch, val_loss, val_r2):
        torch.save({
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'val_loss': val_loss,
            'val_r2': val_r2
        }, self.checkpoint_dir / 'best_model.pt')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=str, required=True, help='Path to config YAML')
    args = parser.parse_args()
    
    # Load config
    with open(args.config, 'r') as f:
        config_dict = yaml.safe_load(f)
    
    # Convert to SimpleNamespace for dot notation
    from types import SimpleNamespace
    def dict_to_sns(d):
        return SimpleNamespace(**{k: dict_to_sns(v) if isinstance(v, dict) else v for k, v in d.items()})
    
    config = dict_to_sns(config_dict)
    
    # Device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    logger.info(f"Using device: {device}")
    
    # Load data
    logger.info("Loading data...")
    with open(config.data.processed_data_path, 'rb') as f:
        data_splits = pickle.load(f)
    
    train_df = data_splits['train_df']
    val_df = data_splits['val_df']
    train_graphs = data_splits['train_graphs']
    val_graphs = data_splits['val_graphs']
    
    # Load ChemBERTa embeddings if needed
    chemberta_train = None
    chemberta_val = None
    if config.model.use_chemberta:
        logger.info("Loading ChemBERTa embeddings...")
        embs = np.load(config.data.chemberta_embeddings_path)
        chemberta_train = embs['train']
        chemberta_val = embs['val']
    
    # Create datasets
    train_dataset = GINDataset(train_df, train_graphs, chemberta_train, config.data.fu_transform)
    val_dataset = GINDataset(val_df, val_graphs, chemberta_val, config.data.fu_transform)
    
    # Create dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=config.data.batch_size,
        shuffle=True,
        num_workers=config.data.num_workers,
        pin_memory=config.data.pin_memory,
        collate_fn=collate_gin_batch
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=config.data.batch_size,
        shuffle=False,
        num_workers=config.data.num_workers,
        pin_memory=config.data.pin_memory,
        collate_fn=collate_gin_batch
    )
    
    logger.info(f"Train batches: {len(train_loader)}, Val batches: {len(val_loader)}")
    
    # Create model
    logger.info("Creating model...")
    model = GINModel(config)
    logger.info(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Train
    trainer = GINTrainer(config, model, train_loader, val_loader, device)
    trainer.train()
    
    logger.info("Training complete!")


if __name__ == '__main__':
    main()

