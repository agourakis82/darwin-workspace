#!/usr/bin/env python3
"""
Optuna Hyperparameter Optimization for Baseline Model
======================================================

Optimizes Baseline V2 (ChemBERTa + FC) to maximize validation R².

Target: R² = 0.25-0.30 (current baseline: 0.19)

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
from pathlib import Path
import argparse

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from torch.optim.lr_scheduler import ReduceLROnPlateau
from sklearn.metrics import r2_score
import optuna
from optuna.pruners import MedianPruner
from optuna.samplers import TPESampler

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PKDataset(Dataset):
    """PK dataset with ChemBERTa embeddings."""
    
    def __init__(self, df, chemberta_embs, fu_transform="logit"):
        self.df = df.reset_index(drop=True)
        self.chemberta_embs = chemberta_embs
        self.fu_transform = fu_transform
        
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        
        # ChemBERTa embedding
        x = torch.tensor(self.chemberta_embs[idx], dtype=torch.float32)
        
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
            'x': x,
            'y_fu': y_fu,
            'y_vd': y_vd,
            'y_cl': y_cl,
            'mask_fu': mask_fu,
            'mask_vd': mask_vd,
            'mask_cl': mask_cl
        }


class BaselineModel(nn.Module):
    """Baseline model: ChemBERTa + FC layers."""
    
    def __init__(self, input_dim, hidden_dims, output_dim, dropout):
        super().__init__()
        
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
        
        layers.append(nn.Linear(prev_dim, output_dim))
        self.network = nn.Sequential(*layers)
    
    def forward(self, x):
        return self.network(x)


def train_and_evaluate(trial, train_loader, val_loader, device, n_epochs=50):
    """Train model with trial hyperparameters and return validation R²."""
    
    # Sample hyperparameters
    hidden_dim = trial.suggest_categorical('hidden_dim', [128, 256, 512])
    n_layers = trial.suggest_int('n_layers', 2, 4)
    dropout = trial.suggest_float('dropout', 0.1, 0.5)
    lr = trial.suggest_float('lr', 1e-6, 1e-4, log=True)
    weight_decay = trial.suggest_float('weight_decay', 1e-6, 1e-3, log=True)
    batch_size_factor = trial.suggest_categorical('batch_size_factor', [1, 2, 4])  # 32, 64, 128
    huber_delta = trial.suggest_float('huber_delta', 0.5, 2.0)
    
    # Adjust batch size (reload loaders if needed)
    # For simplicity, we'll use original batch_size and just log the suggestion
    
    # Build model
    hidden_dims = [hidden_dim] * n_layers
    model = BaselineModel(
        input_dim=768,
        hidden_dims=hidden_dims,
        output_dim=3,
        dropout=dropout
    ).to(device)
    
    # Loss & optimizer
    loss_fn = nn.HuberLoss(delta=huber_delta)
    optimizer = AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
    
    # Training loop
    best_val_r2 = -float('inf')
    epochs_no_improve = 0
    early_stopping_patience = 10
    
    for epoch in range(n_epochs):
        # Train
        model.train()
        for batch in train_loader:
            x = batch['x'].to(device)
            y_fu = batch['y_fu'].to(device)
            y_vd = batch['y_vd'].to(device)
            y_cl = batch['y_cl'].to(device)
            mask_fu = batch['mask_fu'].to(device)
            mask_vd = batch['mask_vd'].to(device)
            mask_cl = batch['mask_cl'].to(device)
            
            optimizer.zero_grad()
            preds = model(x)
            
            loss = 0
            if mask_fu.sum() > 0:
                loss += loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
            if mask_vd.sum() > 0:
                loss += loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
            if mask_cl.sum() > 0:
                loss += loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
            
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
        
        # Validate
        model.eval()
        val_loss = 0
        all_preds = [[], [], []]
        all_targets = [[], [], []]
        
        with torch.no_grad():
            for batch in val_loader:
                x = batch['x'].to(device)
                y_fu = batch['y_fu'].to(device)
                y_vd = batch['y_vd'].to(device)
                y_cl = batch['y_cl'].to(device)
                mask_fu = batch['mask_fu'].to(device)
                mask_vd = batch['mask_vd'].to(device)
                mask_cl = batch['mask_cl'].to(device)
                
                preds = model(x)
                
                loss = 0
                if mask_fu.sum() > 0:
                    loss += loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
                if mask_vd.sum() > 0:
                    loss += loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
                if mask_cl.sum() > 0:
                    loss += loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
                
                val_loss += loss.item()
                
                # Collect for R²
                all_preds[0].extend(preds[mask_fu, 0].cpu().numpy())
                all_preds[1].extend(preds[mask_vd, 1].cpu().numpy())
                all_preds[2].extend(preds[mask_cl, 2].cpu().numpy())
                
                all_targets[0].extend(y_fu[mask_fu].cpu().numpy())
                all_targets[1].extend(y_vd[mask_vd].cpu().numpy())
                all_targets[2].extend(y_cl[mask_cl].cpu().numpy())
        
        val_loss /= len(val_loader)
        scheduler.step(val_loss)
        
        # Compute R²
        r2_scores = []
        for i in range(3):
            if len(all_targets[i]) > 0:
                preds_arr = np.array(all_preds[i])
                targets_arr = np.array(all_targets[i])
                valid_mask = ~(np.isnan(preds_arr) | np.isnan(targets_arr))
                
                if valid_mask.sum() > 0:
                    r2 = r2_score(targets_arr[valid_mask], preds_arr[valid_mask])
                    r2_scores.append(r2)
                else:
                    r2_scores.append(0.0)
            else:
                r2_scores.append(0.0)
        
        avg_r2 = np.mean(r2_scores)
        
        # Report to Optuna (for pruning)
        trial.report(avg_r2, epoch)
        
        # Prune if unpromising
        if trial.should_prune():
            raise optuna.TrialPruned()
        
        # Track best
        if avg_r2 > best_val_r2:
            best_val_r2 = avg_r2
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1
        
        # Early stopping
        if epochs_no_improve >= early_stopping_patience:
            break
    
    return best_val_r2


def objective(trial, train_loader, val_loader, device):
    """Optuna objective function."""
    try:
        val_r2 = train_and_evaluate(trial, train_loader, val_loader, device, n_epochs=50)
        return val_r2
    except Exception as e:
        logger.error(f"Trial {trial.number} failed: {e}")
        return -1.0  # Return worst score on failure


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n_trials', type=int, default=100, help='Number of Optuna trials')
    parser.add_argument('--timeout', type=int, default=None, help='Timeout in seconds')
    args = parser.parse_args()
    
    # Device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    logger.info(f"Using device: {device}")
    
    # Load data
    logger.info("Loading data...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Extract DataFrames from splits
    if isinstance(data_splits['train'], dict):
        train_df = data_splits['train']['dataframe']
        val_df = data_splits['val']['dataframe']
    else:
        train_df = data_splits['train']
        val_df = data_splits['val']
    
    # Load ChemBERTa embeddings
    logger.info("Loading ChemBERTa embeddings...")
    embs = np.load('data/embeddings/chemberta_768d.npz')
    chemberta_train = embs['train']
    chemberta_val = embs['val']
    
    # Create datasets
    train_dataset = PKDataset(train_df, chemberta_train, fu_transform="logit")
    val_dataset = PKDataset(val_df, chemberta_val, fu_transform="logit")
    
    # Create dataloaders
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True, num_workers=4, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False, num_workers=4, pin_memory=True)
    
    logger.info(f"Train batches: {len(train_loader)}, Val batches: {len(val_loader)}")
    
    # Create Optuna study
    logger.info(f"Creating Optuna study (n_trials={args.n_trials})...")
    study = optuna.create_study(
        direction='maximize',
        sampler=TPESampler(seed=42),
        pruner=MedianPruner(n_startup_trials=5, n_warmup_steps=10, interval_steps=1)
    )
    
    # Optimize
    logger.info("Starting hyperparameter optimization...")
    study.optimize(
        lambda trial: objective(trial, train_loader, val_loader, device),
        n_trials=args.n_trials,
        timeout=args.timeout,
        show_progress_bar=True
    )
    
    # Results
    logger.info("\n" + "="*80)
    logger.info("OPTIMIZATION COMPLETE!")
    logger.info("="*80)
    logger.info(f"\nBest trial:")
    logger.info(f"  Value (Avg R²): {study.best_trial.value:.4f}")
    logger.info(f"  Params:")
    for key, value in study.best_trial.params.items():
        logger.info(f"    {key}: {value}")
    
    # Save results
    results_dir = Path('results/optuna_hpo')
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # Save study
    study_path = results_dir / 'study.pkl'
    with open(study_path, 'wb') as f:
        pickle.dump(study, f)
    logger.info(f"\nStudy saved to: {study_path}")
    
    # Save best params
    best_params_path = results_dir / 'best_params.txt'
    with open(best_params_path, 'w') as f:
        f.write(f"Best R²: {study.best_trial.value:.4f}\n\n")
        f.write("Best Hyperparameters:\n")
        for key, value in study.best_trial.params.items():
            f.write(f"  {key}: {value}\n")
    logger.info(f"Best params saved to: {best_params_path}")
    
    # Plot optimization history
    try:
        import matplotlib.pyplot as plt
        
        fig = optuna.visualization.matplotlib.plot_optimization_history(study)
        fig.savefig(results_dir / 'optimization_history.png', dpi=150, bbox_inches='tight')
        
        fig = optuna.visualization.matplotlib.plot_param_importances(study)
        fig.savefig(results_dir / 'param_importances.png', dpi=150, bbox_inches='tight')
        
        logger.info(f"Plots saved to: {results_dir}")
    except Exception as e:
        logger.warning(f"Failed to generate plots: {e}")
    
    logger.info("\n✓ Done!")


if __name__ == '__main__':
    main()

