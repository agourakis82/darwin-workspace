#!/usr/bin/env python3
"""
Train final model with best Optuna hyperparameters (CORRECTED VERSION)
Trial 49: R² = 0.236 (validation)
Goal: Match Optuna implementation exactly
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
    'batch_size': 128,
    'huber_delta': 1.934984102285496,
    'n_epochs': 100,
    'early_stopping_patience': 15
}


class PKDataset(Dataset):
    """
    Dataset matching EXACTLY the Optuna implementation.
    Returns dict with separate masks for each target.
    """
    def __init__(self, df, embeddings, fu_transform="logit"):
        self.df = df.reset_index(drop=True)
        self.embeddings = embeddings
        self.fu_transform = fu_transform
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        
        # Get ChemBERTa embedding
        x = torch.from_numpy(self.embeddings[idx]).float()
        
        # Process fu (with transform)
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
        
        # Process vd and clearance (log1p transform)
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
    """Baseline model matching Optuna implementation"""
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


def train_epoch(model, dataloader, optimizer, loss_fn, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0.0
    
    for batch in dataloader:
        x = batch['x'].to(device)
        y_fu = batch['y_fu'].to(device)
        y_vd = batch['y_vd'].to(device)
        y_cl = batch['y_cl'].to(device)
        mask_fu = batch['mask_fu'].to(device)
        mask_vd = batch['mask_vd'].to(device)
        mask_cl = batch['mask_cl'].to(device)
        
        optimizer.zero_grad()
        preds = model(x)
        
        # Separate predictions
        pred_fu = preds[:, 0]
        pred_vd = preds[:, 1]
        pred_cl = preds[:, 2]
        
        # Compute losses with masks
        loss_parts = []
        if mask_fu.sum() > 0:
            loss_parts.append(loss_fn(pred_fu[mask_fu], y_fu[mask_fu]))
        if mask_vd.sum() > 0:
            loss_parts.append(loss_fn(pred_vd[mask_vd], y_vd[mask_vd]))
        if mask_cl.sum() > 0:
            loss_parts.append(loss_fn(pred_cl[mask_cl], y_cl[mask_cl]))
        
        if loss_parts:
            loss = torch.stack(loss_parts).mean()
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
    
    return total_loss / len(dataloader)


def evaluate(model, dataloader, loss_fn, device):
    """Evaluate model and return R² scores"""
    model.eval()
    total_loss = 0.0
    
    all_preds = [[], [], []]  # fu, vd, cl
    all_targets = [[], [], []]
    
    with torch.no_grad():
        for batch in dataloader:
            x = batch['x'].to(device)
            y_fu = batch['y_fu'].to(device)
            y_vd = batch['y_vd'].to(device)
            y_cl = batch['y_cl'].to(device)
            mask_fu = batch['mask_fu'].to(device)
            mask_vd = batch['mask_vd'].to(device)
            mask_cl = batch['mask_cl'].to(device)
            
            preds = model(x)
            pred_fu = preds[:, 0]
            pred_vd = preds[:, 1]
            pred_cl = preds[:, 2]
            
            # Compute loss
            loss_parts = []
            if mask_fu.sum() > 0:
                loss_parts.append(loss_fn(pred_fu[mask_fu], y_fu[mask_fu]))
            if mask_vd.sum() > 0:
                loss_parts.append(loss_fn(pred_vd[mask_vd], y_vd[mask_vd]))
            if mask_cl.sum() > 0:
                loss_parts.append(loss_fn(pred_cl[mask_cl], y_cl[mask_cl]))
            
            if loss_parts:
                loss = torch.stack(loss_parts).mean()
                total_loss += loss.item()
            
            # Collect for R² (with inverse transform)
            # Fu: inverse logit
            if mask_fu.sum() > 0:
                pred_fu_inv = torch.sigmoid(pred_fu[mask_fu]).cpu().numpy()
                y_fu_inv = torch.sigmoid(y_fu[mask_fu]).cpu().numpy()
                all_preds[0].extend(pred_fu_inv)
                all_targets[0].extend(y_fu_inv)
            
            # Vd, CL: inverse log1p
            if mask_vd.sum() > 0:
                pred_vd_inv = torch.expm1(pred_vd[mask_vd]).cpu().numpy()
                y_vd_inv = torch.expm1(y_vd[mask_vd]).cpu().numpy()
                all_preds[1].extend(pred_vd_inv)
                all_targets[1].extend(y_vd_inv)
            
            if mask_cl.sum() > 0:
                pred_cl_inv = torch.expm1(pred_cl[mask_cl]).cpu().numpy()
                y_cl_inv = torch.expm1(y_cl[mask_cl]).cpu().numpy()
                all_preds[2].extend(pred_cl_inv)
                all_targets[2].extend(y_cl_inv)
    
    # Compute R² scores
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
    avg_loss = total_loss / len(dataloader) if len(dataloader) > 0 else 0.0
    
    return avg_loss, r2_scores, avg_r2


def main():
    # Load data
    logger.info("Loading data...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Extract DataFrames
    if isinstance(data_splits['train'], dict):
        train_df = data_splits['train']['dataframe']
        val_df = data_splits['val']['dataframe']
        test_df = data_splits['test']['dataframe']
    else:
        train_df = data_splits['train']
        val_df = data_splits['val']
        test_df = data_splits['test']
    
    # Load embeddings
    logger.info("Loading ChemBERTa embeddings...")
    embs = np.load('data/embeddings/chemberta_768d.npz')
    chemberta_train = embs['train']
    chemberta_val = embs['val']
    chemberta_test = embs['test']
    
    # Create datasets
    train_dataset = PKDataset(train_df, chemberta_train, fu_transform="logit")
    val_dataset = PKDataset(val_df, chemberta_val, fu_transform="logit")
    test_dataset = PKDataset(test_df, chemberta_test, fu_transform="logit")
    
    # Create dataloaders
    train_loader = DataLoader(train_dataset, batch_size=BEST_PARAMS['batch_size'], shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BEST_PARAMS['batch_size'], shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=BEST_PARAMS['batch_size'], shuffle=False)
    
    logger.info(f"Train batches: {len(train_loader)}, Val batches: {len(val_loader)}, Test batches: {len(test_loader)}")
    
    # Create model
    model = BaselineModel(
        input_dim=768,
        hidden_dim=BEST_PARAMS['hidden_dim'],
        n_layers=BEST_PARAMS['n_layers'],
        output_dim=3,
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
    checkpoint_dir = Path('checkpoints/final_model_v2')
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    for epoch in range(BEST_PARAMS['n_epochs']):
        # Train
        train_loss = train_epoch(model, train_loader, optimizer, loss_fn, device)
        
        # Validate
        val_loss, val_r2_list, val_r2_avg = evaluate(model, val_loader, loss_fn, device)
        
        # Scheduler step
        scheduler.step(val_loss)
        current_lr = optimizer.param_groups[0]['lr']
        
        # Log
        logger.info(
            f"Epoch {epoch+1}/{BEST_PARAMS['n_epochs']} | "
            f"Train Loss: {train_loss:.4f} | Val Loss: {val_loss:.4f} | "
            f"Val R²: {val_r2_avg:.4f} (fu={val_r2_list[0]:.4f}, "
            f"vd={val_r2_list[1]:.4f}, cl={val_r2_list[2]:.4f}) | "
            f"LR: {current_lr:.2e}"
        )
        
        # Save history
        history['train_loss'].append(train_loss)
        history['val_loss'].append(val_loss)
        history['val_r2'].append(val_r2_avg)
        history['val_r2_fu'].append(val_r2_list[0])
        history['val_r2_vd'].append(val_r2_list[1])
        history['val_r2_cl'].append(val_r2_list[2])
        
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
                'val_r2_scores': {
                    'fu': val_r2_list[0],
                    'vd': val_r2_list[1],
                    'clearance': val_r2_list[2]
                },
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
    
    test_loss, test_r2_list, test_r2_avg = evaluate(model, test_loader, loss_fn, device)
    
    logger.info(f"\n{'='*60}")
    logger.info("FINAL TEST SET RESULTS")
    logger.info(f"{'='*60}")
    logger.info(f"Test R² (avg): {test_r2_avg:.4f}")
    logger.info(f"  - fu:        {test_r2_list[0]:.4f}")
    logger.info(f"  - vd:        {test_r2_list[1]:.4f}")
    logger.info(f"  - clearance: {test_r2_list[2]:.4f}")
    logger.info(f"{'='*60}\n")
    
    # Save test results
    test_results = {
        'test_r2_avg': float(test_r2_avg),
        'test_r2_scores': {
            'fu': float(test_r2_list[0]),
            'vd': float(test_r2_list[1]),
            'clearance': float(test_r2_list[2])
        },
        'test_loss': float(test_loss),
        'best_val_r2': float(best_val_r2),
        'best_val_r2_scores': {
            'fu': float(history['val_r2_fu'][best_epoch-1]),
            'vd': float(history['val_r2_vd'][best_epoch-1]),
            'clearance': float(history['val_r2_cl'][best_epoch-1])
        },
        'best_epoch': int(best_epoch),
        'hyperparameters': BEST_PARAMS
    }
    
    with open(checkpoint_dir / 'test_results.json', 'w') as f:
        json.dump(test_results, f, indent=2)
    
    logger.info(f"✓ Results saved to {checkpoint_dir}")
    logger.info("Done!")


if __name__ == '__main__':
    main()

