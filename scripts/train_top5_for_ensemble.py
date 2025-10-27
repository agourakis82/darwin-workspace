#!/usr/bin/env python3
"""
Quick training of top-5 Optuna trials for ensemble uncertainty.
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


def train_model(trial_params, train_loader, val_loader, trial_number):
    """Train single model."""
    set_seed(42)
    
    model = BaselineModel(
        input_dim=768,
        hidden_dim=trial_params['hidden_dim'],
        n_layers=trial_params['n_layers'],
        output_dim=3,
        dropout=trial_params['dropout']
    ).to(device)
    
    loss_fn = nn.HuberLoss(delta=trial_params.get('huber_delta', 1.0))
    optimizer = AdamW(model.parameters(), lr=trial_params['lr'], weight_decay=trial_params['weight_decay'])
    scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
    
    best_val_r2 = -float('inf')
    best_model_state = None
    epochs_no_improve = 0
    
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
        model.eval()
        val_loss = 0
        all_preds = [[], [], []]
        all_targets = [[], [], []]
        
        with torch.no_grad():
            for batch in val_loader:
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
        
        val_loss /= len(val_loader)
        
        # R²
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
        
        val_r2 = np.mean(r2_scores)
        
        scheduler.step(val_loss)
        
        if val_r2 > best_val_r2:
            best_val_r2 = val_r2
            best_model_state = model.state_dict().copy()
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1
        
        if epochs_no_improve >= 10:
            break
    
    # Load best
    model.load_state_dict(best_model_state)
    
    # Save
    checkpoint_dir = Path('checkpoints/ensemble')
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    torch.save(model.state_dict(), checkpoint_dir / f'trial_{trial_number}_seed_42.pt')
    
    return model, best_val_r2


def main():
    logger.info("="*60)
    logger.info("TRAIN TOP-5 MODELS FOR ENSEMBLE")
    logger.info("="*60)
    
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
    
    # Load Optuna study
    logger.info("Loading Optuna study...")
    study = pickle.load(open('results/optuna_hpo/study.pkl', 'rb'))
    
    # Get top-5
    top_trials = sorted(study.trials, key=lambda t: t.value if t.value is not None else -1e9, reverse=True)[:5]
    
    logger.info(f"\nTop-5 trials to train:")
    for i, trial in enumerate(top_trials):
        logger.info(f"  {i+1}. Trial {trial.number}: R² = {trial.value:.4f}")
    
    # Train each
    logger.info("\nTraining models...")
    for i, trial in enumerate(top_trials):
        logger.info(f"\n{'='*60}")
        logger.info(f"Training Trial {trial.number} ({i+1}/5)...")
        logger.info(f"{'='*60}")
        
        model, val_r2 = train_model(trial.params, train_loader, val_loader, trial.number)
        
        logger.info(f"✅ Trial {trial.number}: Val R² = {val_r2:.4f}")
    
    logger.info("\n" + "="*60)
    logger.info("✅ ALL MODELS TRAINED AND SAVED!")
    logger.info("="*60)
    logger.info("\nCheckpoints saved in: checkpoints/ensemble/")
    logger.info("Run 'python scripts/ensemble_uncertainty.py' to evaluate ensemble!")


if __name__ == '__main__':
    main()

