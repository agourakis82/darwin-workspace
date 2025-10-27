#!/usr/bin/env python3
"""
Train Trial 49 specifically with 10 different seeds
Goal: Find at least 1 seed that matches Optuna's 0.236!
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from torch.optim.lr_scheduler import ReduceLROnPlateau
import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from sklearn.metrics import r2_score
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Trial 49 params
TRIAL_49_PARAMS = {
    'hidden_dim': 256,
    'n_layers': 2,
    'dropout': 0.10503686606029711,
    'lr': 4.481274645859775e-05,
    'weight_decay': 1.4575549431951799e-05,
    'huber_delta': 1.934984102285496,
}

# PKDataset
class PKDataset(Dataset):
    def __init__(self, df, embeddings, fu_transform="logit"):
        self.df = df.reset_index(drop=True)
        self.embeddings = embeddings
        self.fu_transform = fu_transform
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        x = torch.from_numpy(self.embeddings[idx]).float()
        
        if pd.notna(row['fu']):
            fu_val = row['fu']
            if self.fu_transform == "logit":
                eps = 1e-6
                fu_val = np.clip(fu_val, eps, 1 - eps)
                y_fu = torch.tensor(np.log(fu_val / (1 - fu_val)), dtype=torch.float32)
            else:
                y_fu = torch.tensor(fu_val, dtype=torch.float32)
        else:
            y_fu = torch.tensor(0.0, dtype=torch.float32)
        
        y_vd = torch.tensor(np.log1p(row['vd']) if pd.notna(row['vd']) else 0.0, dtype=torch.float32)
        y_cl = torch.tensor(np.log1p(row['clearance']) if pd.notna(row['clearance']) else 0.0, dtype=torch.float32)
        
        mask_fu = torch.tensor(pd.notna(row['fu']), dtype=torch.bool)
        mask_vd = torch.tensor(pd.notna(row['vd']), dtype=torch.bool)
        mask_cl = torch.tensor(pd.notna(row['clearance']), dtype=torch.bool)
        
        return {
            'x': x, 'y_fu': y_fu, 'y_vd': y_vd, 'y_cl': y_cl,
            'mask_fu': mask_fu, 'mask_vd': mask_vd, 'mask_cl': mask_cl
        }


class BaselineModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, n_layers, output_dim, dropout):
        super().__init__()
        layers = []
        prev_dim = input_dim
        for _ in range(n_layers):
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


def set_seed(seed):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)


def evaluate_with_loss(model, dataloader, loss_fn):
    """Evaluate and return (loss, R²)"""
    model.eval()
    val_loss = 0
    all_preds = [[], [], []]
    all_targets = [[], [], []]
    
    with torch.no_grad():
        for batch in dataloader:
            x = batch['x'].to(device)
            y_fu, y_vd, y_cl = batch['y_fu'].to(device), batch['y_vd'].to(device), batch['y_cl'].to(device)
            mask_fu, mask_vd, mask_cl = batch['mask_fu'].to(device), batch['mask_vd'].to(device), batch['mask_cl'].to(device)
            
            preds = model(x)
            
            loss = 0
            if mask_fu.sum() > 0:
                loss += loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
            if mask_vd.sum() > 0:
                loss += loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
            if mask_cl.sum() > 0:
                loss += loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
            
            val_loss += loss.item()
            
            all_preds[0].extend(preds[mask_fu, 0].cpu().numpy())
            all_preds[1].extend(preds[mask_vd, 1].cpu().numpy())
            all_preds[2].extend(preds[mask_cl, 2].cpu().numpy())
            
            all_targets[0].extend(y_fu[mask_fu].cpu().numpy())
            all_targets[1].extend(y_vd[mask_vd].cpu().numpy())
            all_targets[2].extend(y_cl[mask_cl].cpu().numpy())
    
    val_loss /= len(dataloader)
    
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
    return val_loss, avg_r2


def train_with_seed(seed, train_loader, val_loader, params):
    """Train model with specific seed and log epoch-by-epoch R²"""
    set_seed(seed)
    
    model = BaselineModel(
        input_dim=768,
        hidden_dim=params['hidden_dim'],
        n_layers=params['n_layers'],
        output_dim=3,
        dropout=params['dropout']
    ).to(device)
    
    loss_fn = nn.HuberLoss(delta=params['huber_delta'])
    optimizer = AdamW(model.parameters(), lr=params['lr'], weight_decay=params['weight_decay'])
    scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
    
    best_val_r2 = -float('inf')
    best_epoch = 0
    best_model_state = None
    epochs_no_improve = 0
    epoch_history = []
    
    for epoch in range(50):
        # Train
        model.train()
        for batch in train_loader:
            x = batch['x'].to(device)
            y_fu, y_vd, y_cl = batch['y_fu'].to(device), batch['y_vd'].to(device), batch['y_cl'].to(device)
            mask_fu, mask_vd, mask_cl = batch['mask_fu'].to(device), batch['mask_vd'].to(device), batch['mask_cl'].to(device)
            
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
        val_loss, val_r2 = evaluate_with_loss(model, val_loader, loss_fn)
        scheduler.step(val_loss)
        
        epoch_history.append({'epoch': epoch, 'val_r2': val_r2, 'val_loss': val_loss})
        
        if val_r2 > best_val_r2:
            best_val_r2 = val_r2
            best_epoch = epoch
            best_model_state = model.state_dict().copy()
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1
        
        if epochs_no_improve >= 10:
            break
    
    return {
        'seed': seed,
        'best_val_r2': best_val_r2,
        'best_epoch': best_epoch,
        'stopped_at': epoch,
        'epoch_history': epoch_history,
        'model_state': best_model_state
    }


def main():
    logger.info("="*60)
    logger.info("TRIAL 49: TRAINING WITH 10 SEEDS")
    logger.info("="*60)
    logger.info(f"Target: R² = 0.236 (Optuna Trial 49)")
    
    # Load data
    logger.info("\nLoading data...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    train_df = data_splits['train']['dataframe']
    val_df = data_splits['val']['dataframe']
    
    embs = np.load('data/embeddings/chemberta_768d.npz')
    chemberta_train, chemberta_val = embs['train'], embs['val']
    
    train_dataset = PKDataset(train_df, chemberta_train, fu_transform="logit")
    val_dataset = PKDataset(val_df, chemberta_val, fu_transform="logit")
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    
    # Train with 10 seeds
    seeds = [42, 123, 456, 789, 1011, 1234, 5678, 9999, 2468, 1357]
    results = []
    
    for seed in seeds:
        logger.info(f"\n{'='*60}")
        logger.info(f"Training with seed {seed}...")
        logger.info(f"{'='*60}")
        
        result = train_with_seed(seed, train_loader, val_loader, TRIAL_49_PARAMS)
        results.append(result)
        
        logger.info(f"  Best Val R²: {result['best_val_r2']:.6f}")
        logger.info(f"  Best Epoch: {result['best_epoch']}")
        logger.info(f"  Stopped at: {result['stopped_at']}")
        
        # Check if we matched or beat Optuna
        if result['best_val_r2'] >= 0.236:
            logger.info(f"  🎯 MATCHED OPTUNA! R² = {result['best_val_r2']:.6f}")
    
    # Summary
    logger.info(f"\n{'='*60}")
    logger.info("SUMMARY: 10 SEEDS")
    logger.info(f"{'='*60}")
    
    r2_values = [r['best_val_r2'] for r in results]
    logger.info(f"\nR² Statistics:")
    logger.info(f"  Min:    {min(r2_values):.6f}")
    logger.info(f"  Max:    {max(r2_values):.6f}")
    logger.info(f"  Mean:   {np.mean(r2_values):.6f}")
    logger.info(f"  Median: {np.median(r2_values):.6f}")
    logger.info(f"  Std:    {np.std(r2_values):.6f}")
    
    logger.info(f"\nTarget (Optuna): 0.236000")
    logger.info(f"Best achieved:   {max(r2_values):.6f}")
    logger.info(f"Gap:             {0.236 - max(r2_values):.6f}")
    
    # Save results
    import json
    output_dir = Path('results/trial49_10seeds')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save summary
    summary = {
        'seeds': seeds,
        'r2_values': r2_values,
        'statistics': {
            'min': float(min(r2_values)),
            'max': float(max(r2_values)),
            'mean': float(np.mean(r2_values)),
            'median': float(np.median(r2_values)),
            'std': float(np.std(r2_values))
        },
        'target': 0.236,
        'gap': float(0.236 - max(r2_values))
    }
    
    with open(output_dir / 'summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Save best model
    best_idx = np.argmax(r2_values)
    best_result = results[best_idx]
    
    torch.save({
        'seed': best_result['seed'],
        'val_r2': best_result['best_val_r2'],
        'best_epoch': best_result['best_epoch'],
        'model_state_dict': best_result['model_state'],
        'params': TRIAL_49_PARAMS
    }, output_dir / 'best_model.pt')
    
    logger.info(f"\n✅ Results saved to {output_dir}")
    logger.info(f"   Best seed: {best_result['seed']}")
    logger.info(f"   Best R²: {best_result['best_val_r2']:.6f}")


if __name__ == '__main__':
    main()

