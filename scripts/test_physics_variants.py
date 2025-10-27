#!/usr/bin/env python3
"""
Test 5 Physics Constraint Variants.

Goal: R² > 0.25 with physics-informed predictions

Variants:
1. Soft (β=0.01, 0.001, 0.0001)
2. Curriculum (warmup=20, β=0.01)
3. Selective (only complete samples)
4. Bayesian (β ~ N(0.01, 0.002))
5. Validation-only (no backprop)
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

from src.darwin_pbpk.ml.physics import PhysicsLoss, compute_physics_metrics

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Import from previous scripts
import sys
sys.path.append('scripts')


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


def train_with_physics(variant, params, train_loader, val_loader):
    """Train model with physics constraints."""
    set_seed(42)
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Training: {variant.upper()}")
    logger.info(f"{'='*60}")
    
    # Model (Trial 37 config)
    model = BaselineModel(
        input_dim=768,
        hidden_dim=256,
        n_layers=2,
        output_dim=3,
        dropout=0.128
    ).to(device)
    
    # Physics loss
    physics_loss = PhysicsLoss(variant=variant, **params)
    
    optimizer = AdamW(model.parameters(), lr=5.64e-05, weight_decay=1.46e-05)
    scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
    
    best_val_r2 = -float('inf')
    best_model_state = None
    epochs_no_improve = 0
    
    for epoch in range(50):
        # Train
        model.train()
        for batch in train_loader:
            x = batch['x'].to(device)
            preds = model(x)
            
            # Organize predictions
            pred_dict = {
                'fu': preds[:, 0],
                'vd': preds[:, 1],
                'cl': preds[:, 2]
            }
            
            target_dict = {
                'fu': batch['y_fu'].to(device),
                'vd': batch['y_vd'].to(device),
                'cl': batch['y_cl'].to(device)
            }
            
            mask_dict = {
                'fu': batch['mask_fu'].to(device),
                'vd': batch['mask_vd'].to(device),
                'cl': batch['mask_cl'].to(device)
            }
            
            optimizer.zero_grad()
            total_loss, data_loss, phys_loss = physics_loss(pred_dict, target_dict, mask_dict, epoch=epoch)
            total_loss.backward()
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
                preds = model(x)
                
                pred_dict = {
                    'fu': preds[:, 0],
                    'vd': preds[:, 1],
                    'cl': preds[:, 2]
                }
                
                target_dict = {
                    'fu': batch['y_fu'].to(device),
                    'vd': batch['y_vd'].to(device),
                    'cl': batch['y_cl'].to(device)
                }
                
                mask_dict = {
                    'fu': batch['mask_fu'].to(device),
                    'vd': batch['mask_vd'].to(device),
                    'cl': batch['mask_cl'].to(device)
                }
                
                total_loss, _, _ = physics_loss(pred_dict, target_dict, mask_dict, epoch=epoch)
                val_loss += total_loss.item()
                
                # Collect for R²
                for i, target in enumerate(['fu', 'vd', 'cl']):
                    mask = mask_dict[target]
                    all_preds[i].extend(pred_dict[target][mask].cpu().numpy())
                    all_targets[i].extend(target_dict[target][mask].cpu().numpy())
        
        val_loss /= len(val_loader)
        
        # R²
        r2_scores = []
        for i in range(3):
            if len(all_targets[i]) > 0:
                preds_arr = np.array(all_preds[i])
                targets_arr = np.array(all_targets[i])
                valid = ~(np.isnan(preds_arr) | np.isnan(targets_arr))
                
                if valid.sum() > 0:
                    r2 = r2_score(targets_arr[valid], preds_arr[valid])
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
    
    logger.info(f"✅ {variant}: Val R² = {best_val_r2:.4f}")
    
    return best_val_r2


def main():
    logger.info("="*60)
    logger.info("PHYSICS CONSTRAINTS: 5 VARIANTS")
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
    
    # Test variants
    results = {}
    
    # 0. Baseline (no physics)
    logger.info("\n" + "="*60)
    logger.info("BASELINE (NO PHYSICS)")
    logger.info("="*60)
    baseline_r2 = 0.240  # Trial 37
    results['baseline'] = baseline_r2
    logger.info(f"Baseline (Trial 37): R² = {baseline_r2:.4f}")
    
    # 1. Soft (test multiple β)
    for beta in [0.0001, 0.001, 0.01]:
        results[f'soft_beta_{beta}'] = train_with_physics(
            'soft',
            {'beta': beta},
            train_loader,
            val_loader
        )
    
    # 2. Curriculum
    results['curriculum'] = train_with_physics(
        'curriculum',
        {'beta': 0.01, 'warmup_epochs': 20},
        train_loader,
        val_loader
    )
    
    # 3. Selective
    results['selective'] = train_with_physics(
        'selective',
        {'beta': 0.01},
        train_loader,
        val_loader
    )
    
    # 4. Bayesian
    results['bayesian'] = train_with_physics(
        'bayesian',
        {'beta': 0.01},
        train_loader,
        val_loader
    )
    
    # 5. Validation-only
    results['validation_only'] = train_with_physics(
        'validation_only',
        {'beta': 0.0},  # Not used
        train_loader,
        val_loader
    )
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("SUMMARY")
    logger.info("="*60)
    
    for variant, r2 in sorted(results.items(), key=lambda x: x[1], reverse=True):
        delta = r2 - baseline_r2
        status = "✅" if r2 > baseline_r2 else "⚠️" if r2 > 0.20 else "❌"
        logger.info(f"{variant:20s}: R² = {r2:.4f} ({delta:+.4f}) {status}")
    
    # Save
    output_dir = Path('results/physics_constraints')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with open(output_dir / 'physics_variants_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"\n✅ Results saved to {output_dir}")
    
    # Best
    best_variant = max(results.items(), key=lambda x: x[1])
    logger.info("\n" + "="*60)
    logger.info("BEST VARIANT")
    logger.info("="*60)
    logger.info(f"{best_variant[0]}: R² = {best_variant[1]:.4f}")
    
    if best_variant[1] > 0.25:
        logger.info("\n🎉 TARGET EXCEEDED! R² > 0.25! 🎉")
    elif best_variant[1] > baseline_r2:
        logger.info("\n✅ IMPROVEMENT over baseline!")
    else:
        logger.info("\n⚠️ No improvement. Baseline (no physics) is best.")


if __name__ == '__main__':
    main()

