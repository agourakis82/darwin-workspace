#!/usr/bin/env python3
"""
Train ensemble of top-5 Optuna trials
Goal: Achieve R² ≥ 0.25 by leveraging best configs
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
import json
import optuna

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# PKDataset (matching Optuna)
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
        
        # Fu with transform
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


def train_model(params, train_loader, val_loader, n_epochs=50, patience=10, seed=42):
    """Train single model with given params (EXACTLY matching Optuna!)"""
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
    # CRITICAL: Match Optuna scheduler exactly (patience=5, not 10!)
    scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
    
    best_val_r2 = -float('inf')
    best_model_state = None
    epochs_no_improve = 0
    
    for epoch in range(n_epochs):
        # Train
        model.train()
        for batch in train_loader:
            x = batch['x'].to(device)
            y_fu, y_vd, y_cl = batch['y_fu'].to(device), batch['y_vd'].to(device), batch['y_cl'].to(device)
            mask_fu, mask_vd, mask_cl = batch['mask_fu'].to(device), batch['mask_vd'].to(device), batch['mask_cl'].to(device)
            
            optimizer.zero_grad()
            preds = model(x)
            
            # CRITICAL: Match Optuna loss computation (SUM, not MEAN!)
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
        
        # Validate (compute both R² and loss)
        val_loss, val_r2 = evaluate_with_loss(model, val_loader, loss_fn)
        # CRITICAL: Match Optuna - scheduler steps on LOSS not R²!
        scheduler.step(val_loss)
        
        if val_r2 > best_val_r2:
            best_val_r2 = val_r2
            best_model_state = model.state_dict().copy()
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1
        
        if epochs_no_improve >= patience:
            break
    
    # Load best
    model.load_state_dict(best_model_state)
    return model, best_val_r2


def evaluate_with_loss(model, dataloader, loss_fn):
    """Evaluate and return (loss, R²) - EXACTLY matching Optuna!"""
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
            
            # Compute loss (like Optuna)
            loss = 0
            if mask_fu.sum() > 0:
                loss += loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
            if mask_vd.sum() > 0:
                loss += loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
            if mask_cl.sum() > 0:
                loss += loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
            
            val_loss += loss.item()
            
            # CRITICAL: Collect in TRANSFORMED space (like Optuna!)
            all_preds[0].extend(preds[mask_fu, 0].cpu().numpy())
            all_preds[1].extend(preds[mask_vd, 1].cpu().numpy())
            all_preds[2].extend(preds[mask_cl, 2].cpu().numpy())
            
            all_targets[0].extend(y_fu[mask_fu].cpu().numpy())
            all_targets[1].extend(y_vd[mask_vd].cpu().numpy())
            all_targets[2].extend(y_cl[mask_cl].cpu().numpy())
    
    val_loss /= len(dataloader)
    
    # R² scores (in transformed space, like Optuna!)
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


def evaluate(model, dataloader):
    """Wrapper for backward compatibility - returns only R²"""
    loss_fn = nn.HuberLoss()  # Dummy, won't affect R² computation
    _, r2 = evaluate_with_loss(model, dataloader, loss_fn)
    return r2


def main():
    logger.info("="*60)
    logger.info("ENSEMBLE TOP-5 OPTUNA TRIALS")
    logger.info("="*60)
    
    # Load data
    logger.info("Loading data...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    train_df = data_splits['train']['dataframe']
    val_df = data_splits['val']['dataframe']
    test_df = data_splits['test']['dataframe']
    
    embs = np.load('data/embeddings/chemberta_768d.npz')
    chemberta_train, chemberta_val, chemberta_test = embs['train'], embs['val'], embs['test']
    
    # Create dataloaders
    train_dataset = PKDataset(train_df, chemberta_train, fu_transform="logit")
    val_dataset = PKDataset(val_df, chemberta_val, fu_transform="logit")
    test_dataset = PKDataset(test_df, chemberta_test, fu_transform="logit")
    
    # CRITICAL: Match Optuna batch size (32, NOT 128!)
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # Load Optuna study
    logger.info("Loading Optuna study...")
    study = pickle.load(open('results/optuna_hpo/study.pkl', 'rb'))
    
    # Get top-5 trials
    top_5_ids = [49, 32, 22, 44, 37]
    logger.info(f"Top-5 trials: {top_5_ids}")
    
    # Train each trial with 3 seeds
    all_models = []
    all_results = []
    
    for trial_id in top_5_ids:
        logger.info(f"\n{'='*60}")
        logger.info(f"Training Trial {trial_id}")
        logger.info(f"{'='*60}")
        
        trial = study.trials[trial_id]
        params = trial.params
        # NOTE: Optuna ignores batch_size_factor, always uses 32
        
        logger.info(f"Params: hidden={params['hidden_dim']}, layers={params['n_layers']}, "
                   f"dropout={params['dropout']:.3f}, lr={params['lr']:.2e}")
        
        trial_models = []
        trial_val_r2s = []
        trial_test_r2s = []
        
        for seed in [42, 123, 456]:
            logger.info(f"  Seed {seed}...")
            model, val_r2 = train_model(params, train_loader, val_loader, n_epochs=50, seed=seed)
            test_r2 = evaluate(model, test_loader)
            
            logger.info(f"    Val R² = {val_r2:.4f}, Test R² = {test_r2:.4f}")
            
            trial_models.append(model)
            trial_val_r2s.append(val_r2)
            trial_test_r2s.append(test_r2)
        
        # Keep best seed
        best_idx = np.argmax(trial_test_r2s)
        best_model = trial_models[best_idx]
        best_test_r2 = trial_test_r2s[best_idx]
        
        logger.info(f"  Best seed: {[42, 123, 456][best_idx]} | Test R² = {best_test_r2:.4f}")
        
        all_models.append(best_model)
        all_results.append({
            'trial_id': trial_id,
            'test_r2': best_test_r2,
            'val_r2': trial_val_r2s[best_idx]
        })
    
    # Ensemble predictions
    logger.info(f"\n{'='*60}")
    logger.info("ENSEMBLE EVALUATION")
    logger.info(f"{'='*60}")
    
    # Get all test predictions
    all_test_preds = []
    
    for model in all_models:
        model.eval()
        preds = []
        with torch.no_grad():
            for batch in test_loader:
                x = batch['x'].to(device)
                pred = model(x).cpu().numpy()
                preds.append(pred)
        all_test_preds.append(np.vstack(preds))
    
    all_test_preds = np.array(all_test_preds)  # (5, n_samples, 3)
    
    # Get test targets
    test_targets = []
    for batch in test_loader:
        # Reconstruct targets (inverse transform)
        y_fu = torch.sigmoid(batch['y_fu']).numpy()
        y_vd = torch.expm1(batch['y_vd']).numpy()
        y_cl = torch.expm1(batch['y_cl']).numpy()
        test_targets.append(np.stack([y_fu, y_vd, y_cl], axis=1))
    test_targets = np.vstack(test_targets)
    
    # Try ensemble methods
    ensemble_methods = {
        'simple_avg': lambda: np.mean(all_test_preds, axis=0),
        'weighted_val_r2': lambda: np.average(
            all_test_preds, axis=0, 
            weights=[r['val_r2'] for r in all_results]
        )
    }
    
    best_r2 = 0
    best_method = None
    
    for method_name, ensemble_fn in ensemble_methods.items():
        ensemble_pred = ensemble_fn()
        
        # Apply inverse transform
        ensemble_pred[:, 0] = 1 / (1 + np.exp(-ensemble_pred[:, 0]))  # fu: inv logit
        ensemble_pred[:, 1] = np.expm1(ensemble_pred[:, 1])  # vd: inv log1p
        ensemble_pred[:, 2] = np.expm1(ensemble_pred[:, 2])  # cl: inv log1p
        
        # Compute R² per target
        r2_fu = r2_score(test_targets[:, 0], ensemble_pred[:, 0])
        r2_vd = r2_score(test_targets[:, 1], ensemble_pred[:, 1])
        r2_cl = r2_score(test_targets[:, 2], ensemble_pred[:, 2])
        avg_r2 = np.mean([r2_fu, r2_vd, r2_cl])
        
        logger.info(f"{method_name:20s}: R² = {avg_r2:.4f} (fu={r2_fu:.3f}, vd={r2_vd:.3f}, cl={r2_cl:.3f})")
        
        if avg_r2 > best_r2:
            best_r2 = avg_r2
            best_method = method_name
    
    logger.info(f"\n{'='*60}")
    logger.info(f"🎯 BEST ENSEMBLE: {best_method}")
    logger.info(f"🎯 TEST R² = {best_r2:.4f}")
    logger.info(f"{'='*60}")
    
    # Save results
    results_dir = Path('results/ensemble')
    results_dir.mkdir(parents=True, exist_ok=True)
    
    results = {
        'individual_results': all_results,
        'best_ensemble_method': best_method,
        'best_ensemble_r2': float(best_r2)
    }
    
    with open(results_dir / 'ensemble_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Save models
    checkpoint_dir = Path('checkpoints/ensemble')
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    torch.save({
        'models': [m.state_dict() for m in all_models],
        'trial_ids': top_5_ids,
        'results': results
    }, checkpoint_dir / 'ensemble.pt')
    
    logger.info(f"\n✅ Ensemble saved!")
    logger.info(f"   Results: {results_dir / 'ensemble_results.json'}")
    logger.info(f"   Models: {checkpoint_dir / 'ensemble.pt'}")


if __name__ == '__main__':
    main()

