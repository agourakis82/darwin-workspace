#!/usr/bin/env python3
"""
Train Evidential model for uncertainty quantification.

Architecture:
- ChemBERTa encoder (frozen or fine-tuned)
- Shared hidden layers (from Trial 37 best config)
- 3 Evidential Heads (fu, vd, clearance)

Goal:
- R² > 0.25 (already at 0.24!)
- ECE < 0.15 (well-calibrated uncertainties)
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

from src.darwin_pbpk.ml.evidential import EvidentialHead, EvidentialLoss, expected_calibration_error

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ============================================================
# DATA
# ============================================================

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
        
        # Transform targets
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


# ============================================================
# MODEL
# ============================================================

class EvidentialPKModel(nn.Module):
    """
    PK model with evidential uncertainty quantification.
    
    Architecture (based on Trial 37 best config):
    - Input: ChemBERTa embeddings (768-d)
    - Shared encoder: 2 layers x 256 hidden dim
    - 3 Evidential heads (fu, vd, clearance)
    """
    
    def __init__(self, input_dim=768, hidden_dim=256, n_layers=2, dropout=0.128):
        super().__init__()
        
        # Shared encoder (Trial 37 config)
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
        
        self.shared_encoder = nn.Sequential(*layers)
        
        # Evidential heads for each target
        self.head_fu = EvidentialHead(hidden_dim)
        self.head_vd = EvidentialHead(hidden_dim)
        self.head_cl = EvidentialHead(hidden_dim)
    
    def forward(self, x):
        """
        Forward pass.
        
        Args:
            x: ChemBERTa embeddings [batch_size, 768]
            
        Returns:
            Dictionary with predictions for each target:
                - fu: {'gamma', 'nu', 'alpha', 'beta'}
                - vd: {'gamma', 'nu', 'alpha', 'beta'}
                - cl: {'gamma', 'nu', 'alpha', 'beta'}
        """
        features = self.shared_encoder(x)
        
        return {
            'fu': self.head_fu(features),
            'vd': self.head_vd(features),
            'cl': self.head_cl(features)
        }
    
    def predict_with_uncertainty(self, x):
        """
        Predict with uncertainty estimates.
        
        Args:
            x: ChemBERTa embeddings [batch_size, 768]
            
        Returns:
            Dictionary with predictions for each target:
                - fu: {'mean', 'epistemic', 'aleatoric', 'total'}
                - vd: {'mean', 'epistemic', 'aleatoric', 'total'}
                - cl: {'mean', 'epistemic', 'aleatoric', 'total'}
        """
        features = self.shared_encoder(x)
        
        return {
            'fu': self.head_fu.predict_with_uncertainty(features),
            'vd': self.head_vd.predict_with_uncertainty(features),
            'cl': self.head_cl.predict_with_uncertainty(features)
        }


# ============================================================
# TRAINING
# ============================================================

def set_seed(seed):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed)


def train_evidential_model(config):
    """Train evidential model with given config."""
    
    logger.info("="*60)
    logger.info(f"EVIDENTIAL TRAINING - Lambda = {config['lambda']}")
    logger.info("="*60)
    
    set_seed(config['seed'])
    
    # Load data
    logger.info("\nLoading data...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    train_df = data_splits['train']['dataframe']
    val_df = data_splits['val']['dataframe']
    test_df = data_splits['test']['dataframe']
    
    embs = np.load('data/embeddings/chemberta_768d.npz')
    chemberta_train, chemberta_val, chemberta_test = embs['train'], embs['val'], embs['test']
    
    train_dataset = PKDataset(train_df, chemberta_train, fu_transform="logit")
    val_dataset = PKDataset(val_df, chemberta_val, fu_transform="logit")
    test_dataset = PKDataset(test_df, chemberta_test, fu_transform="logit")
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # Model (Trial 37 config)
    logger.info("\nInitializing model...")
    model = EvidentialPKModel(
        input_dim=768,
        hidden_dim=256,
        n_layers=2,
        dropout=0.128
    ).to(device)
    
    # Loss and optimizer
    loss_fn = EvidentialLoss(coeff=config['lambda'])
    optimizer = AdamW(model.parameters(), lr=config['lr'], weight_decay=config['weight_decay'])
    scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
    
    # Training loop
    best_val_r2 = -float('inf')
    best_model_state = None
    epochs_no_improve = 0
    history = []
    
    logger.info(f"\nTraining for {config['n_epochs']} epochs...")
    
    for epoch in range(config['n_epochs']):
        # Train
        model.train()
        train_loss = 0
        
        for batch in train_loader:
            x = batch['x'].to(device)
            y_fu, y_vd, y_cl = batch['y_fu'].to(device), batch['y_vd'].to(device), batch['y_cl'].to(device)
            mask_fu, mask_vd, mask_cl = batch['mask_fu'].to(device), batch['mask_vd'].to(device), batch['mask_cl'].to(device)
            
            optimizer.zero_grad()
            preds = model(x)
            
            # Compute loss for each target
            loss = 0
            
            if mask_fu.sum() > 0:
                loss += loss_fn(
                    preds['fu']['gamma'][mask_fu],
                    preds['fu']['nu'][mask_fu],
                    preds['fu']['alpha'][mask_fu],
                    preds['fu']['beta'][mask_fu],
                    y_fu[mask_fu]
                )
            
            if mask_vd.sum() > 0:
                loss += loss_fn(
                    preds['vd']['gamma'][mask_vd],
                    preds['vd']['nu'][mask_vd],
                    preds['vd']['alpha'][mask_vd],
                    preds['vd']['beta'][mask_vd],
                    y_vd[mask_vd]
                )
            
            if mask_cl.sum() > 0:
                loss += loss_fn(
                    preds['cl']['gamma'][mask_cl],
                    preds['cl']['nu'][mask_cl],
                    preds['cl']['alpha'][mask_cl],
                    preds['cl']['beta'][mask_cl],
                    y_cl[mask_cl]
                )
            
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            
            train_loss += loss.item()
        
        train_loss /= len(train_loader)
        
        # Validate
        val_loss, val_r2, val_ece = evaluate(model, val_loader, loss_fn)
        scheduler.step(val_loss)
        
        history.append({
            'epoch': epoch,
            'train_loss': train_loss,
            'val_loss': val_loss,
            'val_r2': val_r2,
            'val_ece': val_ece
        })
        
        if epoch % 10 == 0:
            logger.info(f"Epoch {epoch:3d} | Train Loss: {train_loss:.4f} | Val Loss: {val_loss:.4f} | Val R²: {val_r2:.4f} | ECE: {val_ece:.4f}")
        
        if val_r2 > best_val_r2:
            best_val_r2 = val_r2
            best_model_state = model.state_dict().copy()
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1
        
        if epochs_no_improve >= config['patience']:
            logger.info(f"\nEarly stopping at epoch {epoch}")
            break
    
    # Load best model
    model.load_state_dict(best_model_state)
    
    # Final evaluation
    logger.info("\n" + "="*60)
    logger.info("FINAL EVALUATION")
    logger.info("="*60)
    
    _, val_r2, val_ece = evaluate(model, val_loader, loss_fn, verbose=True, split_name="Validation")
    _, test_r2, test_ece = evaluate(model, test_loader, loss_fn, verbose=True, split_name="Test")
    
    return {
        'config': config,
        'best_val_r2': best_val_r2,
        'test_r2': test_r2,
        'val_ece': val_ece,
        'test_ece': test_ece,
        'history': history,
        'model_state': best_model_state
    }


def evaluate(model, dataloader, loss_fn, verbose=False, split_name=""):
    """Evaluate model on dataloader."""
    model.eval()
    total_loss = 0
    
    all_preds = {'fu': [], 'vd': [], 'cl': []}
    all_targets = {'fu': [], 'vd': [], 'cl': []}
    all_uncertainties = {'fu': [], 'vd': [], 'cl': []}
    
    with torch.no_grad():
        for batch in dataloader:
            x = batch['x'].to(device)
            y_fu, y_vd, y_cl = batch['y_fu'].to(device), batch['y_vd'].to(device), batch['y_cl'].to(device)
            mask_fu, mask_vd, mask_cl = batch['mask_fu'].to(device), batch['mask_vd'].to(device), batch['mask_cl'].to(device)
            
            preds = model(x)
            unc_preds = model.predict_with_uncertainty(x)
            
            # Compute loss
            loss = 0
            
            if mask_fu.sum() > 0:
                loss += loss_fn(
                    preds['fu']['gamma'][mask_fu],
                    preds['fu']['nu'][mask_fu],
                    preds['fu']['alpha'][mask_fu],
                    preds['fu']['beta'][mask_fu],
                    y_fu[mask_fu]
                )
                all_preds['fu'].extend(unc_preds['fu']['mean'][mask_fu].cpu().numpy())
                all_targets['fu'].extend(y_fu[mask_fu].cpu().numpy())
                all_uncertainties['fu'].extend(unc_preds['fu']['total'][mask_fu].cpu().numpy())
            
            if mask_vd.sum() > 0:
                loss += loss_fn(
                    preds['vd']['gamma'][mask_vd],
                    preds['vd']['nu'][mask_vd],
                    preds['vd']['alpha'][mask_vd],
                    preds['vd']['beta'][mask_vd],
                    y_vd[mask_vd]
                )
                all_preds['vd'].extend(unc_preds['vd']['mean'][mask_vd].cpu().numpy())
                all_targets['vd'].extend(y_vd[mask_vd].cpu().numpy())
                all_uncertainties['vd'].extend(unc_preds['vd']['total'][mask_vd].cpu().numpy())
            
            if mask_cl.sum() > 0:
                loss += loss_fn(
                    preds['cl']['gamma'][mask_cl],
                    preds['cl']['nu'][mask_cl],
                    preds['cl']['alpha'][mask_cl],
                    preds['cl']['beta'][mask_cl],
                    y_cl[mask_cl]
                )
                all_preds['cl'].extend(unc_preds['cl']['mean'][mask_cl].cpu().numpy())
                all_targets['cl'].extend(y_cl[mask_cl].cpu().numpy())
                all_uncertainties['cl'].extend(unc_preds['cl']['total'][mask_cl].cpu().numpy())
            
            total_loss += loss.item()
    
    total_loss /= len(dataloader)
    
    # Compute R² for each target (in transformed space, like Optuna!)
    r2_scores = []
    ece_scores = []
    
    for target in ['fu', 'vd', 'cl']:
        if len(all_targets[target]) > 0:
            preds_arr = np.array(all_preds[target])
            targets_arr = np.array(all_targets[target])
            unc_arr = np.array(all_uncertainties[target])
            
            valid_mask = ~(np.isnan(preds_arr) | np.isnan(targets_arr))
            
            if valid_mask.sum() > 0:
                r2 = r2_score(targets_arr[valid_mask], preds_arr[valid_mask])
                ece = expected_calibration_error(preds_arr[valid_mask], targets_arr[valid_mask], unc_arr[valid_mask])
                
                r2_scores.append(r2)
                ece_scores.append(ece)
                
                if verbose:
                    logger.info(f"{split_name} {target.upper():2s} | R² = {r2:.4f} | ECE = {ece:.4f}")
            else:
                r2_scores.append(0.0)
                ece_scores.append(0.0)
        else:
            r2_scores.append(0.0)
            ece_scores.append(0.0)
    
    avg_r2 = np.mean(r2_scores)
    avg_ece = np.mean(ece_scores)
    
    if verbose:
        logger.info(f"{split_name} AVG | R² = {avg_r2:.4f} | ECE = {avg_ece:.4f}")
    
    return total_loss, avg_r2, avg_ece


# ============================================================
# MAIN
# ============================================================

def main():
    logger.info("="*60)
    logger.info("EVIDENTIAL MODEL TRAINING")
    logger.info("="*60)
    logger.info("\nGoal: R² > 0.25, ECE < 0.15")
    
    # Grid search over lambda (regularization coefficient)
    lambdas = [0.01, 0.05, 0.1, 0.5]
    
    results = []
    
    for lambda_val in lambdas:
        config = {
            'lambda': lambda_val,
            'lr': 5.64e-05,  # Trial 37 best
            'weight_decay': 1.46e-05,
            'n_epochs': 100,
            'patience': 10,
            'seed': 42
        }
        
        result = train_evidential_model(config)
        results.append(result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Lambda = {lambda_val}: Val R² = {result['best_val_r2']:.4f}, ECE = {result['val_ece']:.4f}")
        logger.info(f"{'='*60}\n")
    
    # Save results
    output_dir = Path('results/evidential')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find best config (balance R² and ECE)
    best_idx = max(range(len(results)), key=lambda i: results[i]['best_val_r2'] - 0.5 * results[i]['val_ece'])
    best_result = results[best_idx]
    
    logger.info("\n" + "="*60)
    logger.info("BEST CONFIGURATION")
    logger.info("="*60)
    logger.info(f"Lambda: {best_result['config']['lambda']}")
    logger.info(f"Val R²: {best_result['best_val_r2']:.4f}")
    logger.info(f"Test R²: {best_result['test_r2']:.4f}")
    logger.info(f"Val ECE: {best_result['val_ece']:.4f}")
    logger.info(f"Test ECE: {best_result['test_ece']:.4f}")
    
    # Save best model
    torch.save({
        'config': best_result['config'],
        'model_state_dict': best_result['model_state'],
        'val_r2': best_result['best_val_r2'],
        'test_r2': best_result['test_r2'],
        'val_ece': best_result['val_ece'],
        'test_ece': best_result['test_ece']
    }, output_dir / 'best_evidential_model.pt')
    
    # Save all results
    summary = {
        'grid_search': [
            {
                'lambda': r['config']['lambda'],
                'val_r2': float(r['best_val_r2']),
                'test_r2': float(r['test_r2']),
                'val_ece': float(r['val_ece']),
                'test_ece': float(r['test_ece'])
            }
            for r in results
        ],
        'best': {
            'lambda': best_result['config']['lambda'],
            'val_r2': float(best_result['best_val_r2']),
            'test_r2': float(best_result['test_r2']),
            'val_ece': float(best_result['val_ece']),
            'test_ece': float(best_result['test_ece'])
        }
    }
    
    with open(output_dir / 'evidential_results.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    logger.info(f"\n✅ Results saved to {output_dir}")
    logger.info("\n" + "="*60)
    logger.info("EVIDENTIAL TRAINING COMPLETE!")
    logger.info("="*60)


if __name__ == '__main__':
    main()

