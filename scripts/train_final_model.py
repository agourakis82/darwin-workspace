#!/usr/bin/env python3
"""
Train final model with best Optuna hyperparameters
Trial 49: R² = 0.236 (validation)
Goal: Train with 100 epochs for better convergence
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
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import logging
from tqdm import tqdm
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
logger.info(f"Using device: {device}")

# Best hyperparameters from Optuna Trial 49
BEST_PARAMS = {
    'hidden_dim': 256,
    'n_layers': 2,
    'dropout': 0.10503686606029711,
    'lr': 4.481274645859775e-05,
    'weight_decay': 1.4575549431951799e-05,
    'batch_size': 128,  # 32 * batch_size_factor(4)
    'huber_delta': 1.934984102285496,
    'n_epochs': 100,  # Increased from 50 for better convergence
    'early_stopping_patience': 15
}

class SimpleModel(nn.Module):
    """Simple FC model with configurable architecture"""
    def __init__(self, input_dim, hidden_dim, output_dim, n_layers, dropout):
        super().__init__()
        
        layers = []
        in_dim = input_dim
        
        for i in range(n_layers):
            layers.append(nn.Linear(in_dim, hidden_dim))
            layers.append(nn.LayerNorm(hidden_dim))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout))
            in_dim = hidden_dim
        
        layers.append(nn.Linear(hidden_dim, output_dim))
        self.network = nn.Sequential(*layers)
    
    def forward(self, x):
        return self.network(x)


class PKDataset(Dataset):
    """Dataset for PK parameters with missing data handling"""
    def __init__(self, df, chemberta_embeddings, fu_transform='logit'):
        self.df = df.reset_index(drop=True)
        self.chemberta_embeddings = chemberta_embeddings  # numpy array
        self.fu_transform = fu_transform
        
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        
        # Get ChemBERTa embedding (from numpy array)
        chemberta_emb = torch.from_numpy(self.chemberta_embeddings[idx]).float()
        
        # Get targets with missing handling
        fu = row.get('fu', float('nan'))
        vd = row.get('vd', float('nan'))
        cl = row.get('clearance', float('nan'))
        
        # Apply transforms
        if not np.isnan(fu):
            if self.fu_transform == 'logit':
                # Logit transform with epsilon for numerical stability
                eps = 1e-6
                fu = np.clip(fu, eps, 1 - eps)
                fu = np.log(fu / (1 - fu))
            elif self.fu_transform == 'log1p':
                fu = np.log1p(fu)
        
        if not np.isnan(vd):
            vd = np.log1p(vd)
        if not np.isnan(cl):
            cl = np.log1p(cl)
        
        # Create targets tensor with NaN for missing values
        targets = torch.tensor([fu, vd, cl], dtype=torch.float32)
        
        return chemberta_emb, targets


def train_epoch(model, dataloader, optimizer, loss_fn, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0.0
    
    for batch_emb, batch_targets in dataloader:
        batch_emb = batch_emb.to(device)
        batch_targets = batch_targets.to(device)
        
        optimizer.zero_grad()
        predictions = model(batch_emb)
        
        # Mask for non-NaN values
        mask = ~torch.isnan(batch_targets)
        
        if mask.sum() > 0:
            loss = loss_fn(predictions[mask], batch_targets[mask])
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
    
    return total_loss / len(dataloader)


def evaluate(model, dataloader, loss_fn, device, fu_transform='logit'):
    """Evaluate model"""
    model.eval()
    total_loss = 0.0
    
    all_preds = {target: [] for target in ['fu', 'vd', 'clearance']}
    all_targets = {target: [] for target in ['fu', 'vd', 'clearance']}
    
    with torch.no_grad():
        for batch_emb, batch_targets in dataloader:
            batch_emb = batch_emb.to(device)
            batch_targets = batch_targets.to(device)
            
            predictions = model(batch_emb)
            
            # Compute loss
            mask = ~torch.isnan(batch_targets)
            if mask.sum() > 0:
                loss = loss_fn(predictions[mask], batch_targets[mask])
                total_loss += loss.item()
            
            # Collect predictions and targets for each output
            for i, target_name in enumerate(['fu', 'vd', 'clearance']):
                pred_vals = predictions[:, i].cpu().numpy()
                target_vals = batch_targets[:, i].cpu().numpy()
                
                # Inverse transform
                if target_name == 'fu' and fu_transform == 'logit':
                    # Inverse logit
                    pred_vals = 1 / (1 + np.exp(-pred_vals))
                    target_vals = 1 / (1 + np.exp(-target_vals))
                elif target_name == 'fu' and fu_transform == 'log1p':
                    pred_vals = np.expm1(pred_vals)
                    target_vals = np.expm1(target_vals)
                else:
                    pred_vals = np.expm1(pred_vals)
                    target_vals = np.expm1(target_vals)
                
                # Filter out NaNs
                valid_mask = ~np.isnan(target_vals)
                if valid_mask.sum() > 0:
                    all_preds[target_name].extend(pred_vals[valid_mask])
                    all_targets[target_name].extend(target_vals[valid_mask])
    
    # Compute R² for each target
    r2_scores = {}
    for target_name in ['fu', 'vd', 'clearance']:
        if len(all_targets[target_name]) > 0:
            r2 = r2_score(all_targets[target_name], all_preds[target_name])
            r2_scores[target_name] = r2
        else:
            r2_scores[target_name] = float('nan')
    
    avg_r2 = np.nanmean(list(r2_scores.values()))
    avg_loss = total_loss / len(dataloader) if len(dataloader) > 0 else 0.0
    
    return avg_loss, r2_scores, avg_r2


def main():
    # Load data
    logger.info("Loading data...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Extract DataFrames from splits
    if isinstance(data_splits['train'], dict):
        train_df = data_splits['train']['dataframe']
        val_df = data_splits['val']['dataframe']
        test_df = data_splits['test']['dataframe']
    else:
        train_df = data_splits['train']
        val_df = data_splits['val']
        test_df = data_splits['test']
    
    # Load ChemBERTa embeddings
    logger.info("Loading ChemBERTa embeddings...")
    embs = np.load('data/embeddings/chemberta_768d.npz')
    chemberta_train = embs['train']
    chemberta_val = embs['val']
    chemberta_test = embs['test']
    
    # Create datasets
    train_dataset = PKDataset(train_df, chemberta_train, fu_transform='logit')
    val_dataset = PKDataset(val_df, chemberta_val, fu_transform='logit')
    test_dataset = PKDataset(test_df, chemberta_test, fu_transform='logit')
    
    # Create dataloaders
    train_loader = DataLoader(train_dataset, batch_size=BEST_PARAMS['batch_size'], shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BEST_PARAMS['batch_size'], shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=BEST_PARAMS['batch_size'], shuffle=False)
    
    logger.info(f"Train batches: {len(train_loader)}, Val batches: {len(val_loader)}, Test batches: {len(test_loader)}")
    
    # Create model
    model = SimpleModel(
        input_dim=768,
        hidden_dim=BEST_PARAMS['hidden_dim'],
        output_dim=3,
        n_layers=BEST_PARAMS['n_layers'],
        dropout=BEST_PARAMS['dropout']
    ).to(device)
    
    logger.info(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Loss, optimizer, scheduler
    loss_fn = nn.HuberLoss(delta=BEST_PARAMS['huber_delta'])
    optimizer = AdamW(
        model.parameters(),
        lr=BEST_PARAMS['lr'],
        weight_decay=BEST_PARAMS['weight_decay']
    )
    scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=10, factor=0.5)
    
    # Training loop
    logger.info(f"Starting training for {BEST_PARAMS['n_epochs']} epochs...")
    
    best_val_r2 = -float('inf')
    best_epoch = 0
    epochs_no_improve = 0
    history = {
        'train_loss': [],
        'val_loss': [],
        'val_r2': [],
        'val_r2_fu': [],
        'val_r2_vd': [],
        'val_r2_cl': []
    }
    
    # Create checkpoint directory
    checkpoint_dir = Path('checkpoints/final_model')
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    for epoch in range(BEST_PARAMS['n_epochs']):
        # Train
        train_loss = train_epoch(model, train_loader, optimizer, loss_fn, device)
        
        # Validate
        val_loss, val_r2_scores, val_r2_avg = evaluate(model, val_loader, loss_fn, device, fu_transform='logit')
        
        # Scheduler step
        scheduler.step(val_loss)
        current_lr = optimizer.param_groups[0]['lr']
        
        # Log
        logger.info(
            f"Epoch {epoch+1}/{BEST_PARAMS['n_epochs']} | "
            f"Train Loss: {train_loss:.4f} | Val Loss: {val_loss:.4f} | "
            f"Val R²: {val_r2_avg:.4f} (fu={val_r2_scores['fu']:.4f}, "
            f"vd={val_r2_scores['vd']:.4f}, cl={val_r2_scores['clearance']:.4f}) | "
            f"LR: {current_lr:.2e}"
        )
        
        # Save history
        history['train_loss'].append(train_loss)
        history['val_loss'].append(val_loss)
        history['val_r2'].append(val_r2_avg)
        history['val_r2_fu'].append(val_r2_scores['fu'])
        history['val_r2_vd'].append(val_r2_scores['vd'])
        history['val_r2_cl'].append(val_r2_scores['clearance'])
        
        # Save best model
        if val_r2_avg > best_val_r2:
            best_val_r2 = val_r2_avg
            best_epoch = epoch + 1
            epochs_no_improve = 0
            
            torch.save({
                'epoch': epoch + 1,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'val_r2': val_r2_avg,
                'val_r2_scores': val_r2_scores,
                'hyperparameters': BEST_PARAMS
            }, checkpoint_dir / 'best_model.pt')
            
            logger.info(f"✓ New best model saved! R² = {val_r2_avg:.4f}")
        else:
            epochs_no_improve += 1
        
        # Early stopping
        if epochs_no_improve >= BEST_PARAMS['early_stopping_patience']:
            logger.info(f"Early stopping at epoch {epoch+1}. Best R² = {best_val_r2:.4f} at epoch {best_epoch}")
            break
    
    # Save history
    with open(checkpoint_dir / 'training_history.json', 'w') as f:
        json.dump(history, f, indent=2)
    
    logger.info(f"\nTraining complete! Best validation R² = {best_val_r2:.4f} at epoch {best_epoch}")
    
    # Evaluate on test set
    logger.info("\nEvaluating on test set...")
    checkpoint = torch.load(checkpoint_dir / 'best_model.pt', weights_only=False)
    model.load_state_dict(checkpoint['model_state_dict'])
    
    test_loss, test_r2_scores, test_r2_avg = evaluate(model, test_loader, loss_fn, device, fu_transform='logit')
    
    logger.info(f"\n{'='*60}")
    logger.info("FINAL TEST SET RESULTS")
    logger.info(f"{'='*60}")
    logger.info(f"Test R² (avg): {test_r2_avg:.4f}")
    logger.info(f"  - fu:        {test_r2_scores['fu']:.4f}")
    logger.info(f"  - vd:        {test_r2_scores['vd']:.4f}")
    logger.info(f"  - clearance: {test_r2_scores['clearance']:.4f}")
    logger.info(f"{'='*60}\n")
    
    # Save test results
    test_results = {
        'test_r2_avg': float(test_r2_avg),
        'test_r2_scores': {k: float(v) for k, v in test_r2_scores.items()},
        'test_loss': float(test_loss),
        'best_val_r2': float(best_val_r2),
        'best_epoch': int(best_epoch),
        'hyperparameters': BEST_PARAMS
    }
    
    with open(checkpoint_dir / 'test_results.json', 'w') as f:
        json.dump(test_results, f, indent=2)
    
    logger.info(f"✓ Results saved to {checkpoint_dir}")
    logger.info("Done!")


if __name__ == '__main__':
    main()

