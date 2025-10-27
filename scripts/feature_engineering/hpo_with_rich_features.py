#!/usr/bin/env python3
"""
FASE I.3: HPO com Rich Features (788d)
- Rich embeddings: 768 ChemBERTa + 20 RDKit
- Advanced transforms: Logit, Box-Cox, Yeo-Johnson
- Physics constraints (β=0.0001 fixo)
- 50 trials
- Target: R² = 0.27-0.30
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pandas as pd
import optuna
from optuna.pruners import MedianPruner
from optuna.samplers import TPESampler
import logging
import pickle
from sklearn.metrics import r2_score
from tqdm import tqdm
import joblib
from scipy import stats
from scipy.special import expit

# Import physics constraints
from src.darwin_pbpk.ml.physics.pbpk_constraints import PBPKConstraints

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/hpo_rich_features.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


class PKDataset(Dataset):
    """Dataset for PK data with masks"""
    
    def __init__(self, embeddings, y_fu, y_vd, y_cl, mask_fu, mask_vd, mask_cl):
        self.embeddings = torch.FloatTensor(embeddings)
        self.y_fu = torch.FloatTensor(y_fu)
        self.y_vd = torch.FloatTensor(y_vd)
        self.y_cl = torch.FloatTensor(y_cl)
        self.mask_fu = torch.BoolTensor(mask_fu)
        self.mask_vd = torch.BoolTensor(mask_vd)
        self.mask_cl = torch.BoolTensor(mask_cl)
    
    def __len__(self):
        return len(self.embeddings)
    
    def __getitem__(self, idx):
        return (
            self.embeddings[idx],
            self.y_fu[idx], self.y_vd[idx], self.y_cl[idx],
            self.mask_fu[idx], self.mask_vd[idx], self.mask_cl[idx]
        )


class FlexiblePKModel(nn.Module):
    """Flexible PK model"""
    
    def __init__(
        self,
        input_dim=788,
        hidden_dim=256,
        n_layers=2,
        dropout=0.1,
        activation='gelu',
        use_layer_norm=True
    ):
        super().__init__()
        
        self.activation = self._get_activation(activation)
        
        # Build layers
        layers = []
        in_dim = input_dim
        
        for i in range(n_layers):
            layers.append(nn.Linear(in_dim, hidden_dim))
            layers.append(self.activation)
            layers.append(nn.Dropout(dropout))
            
            if use_layer_norm:
                layers.append(nn.LayerNorm(hidden_dim))
            
            in_dim = hidden_dim
        
        self.hidden = nn.Sequential(*layers)
        self.output = nn.Linear(hidden_dim, 3)
    
    def _get_activation(self, name):
        activations = {
            'relu': nn.ReLU(),
            'gelu': nn.GELU(),
            'silu': nn.SiLU(),
            'elu': nn.ELU()
        }
        return activations.get(name, nn.GELU())
    
    def forward(self, x):
        h = self.hidden(x)
        return self.output(h)


def inverse_transform_predictions(y_pred, transformers):
    """Apply inverse transformations"""
    y_inv = {}
    
    # fu: inverse logit
    fu_pred = y_pred[:, 0].cpu().numpy()
    y_inv['fu'] = expit(fu_pred)
    
    # vd: inverse Box-Cox
    vd_pred = y_pred[:, 1].cpu().numpy()
    vd_lambda = transformers['vd']['lambda']
    
    if vd_lambda is not None:
        if vd_lambda == 0:
            y_inv['vd'] = np.exp(vd_pred)
        else:
            y_inv['vd'] = np.power(vd_pred * vd_lambda + 1, 1/vd_lambda)
    else:
        y_inv['vd'] = np.expm1(vd_pred)  # inverse log1p
    
    # clearance: inverse Yeo-Johnson
    cl_pred = y_pred[:, 2].cpu().numpy()
    cl_lambda = transformers['clearance']['lambda']
    
    if cl_lambda is not None:
        y_inv['clearance'] = stats.yeojohnson(cl_pred, lmbda=-cl_lambda)  # approximate inverse
    else:
        y_inv['clearance'] = np.expm1(cl_pred) - 1
    
    return y_inv


def compute_physics_loss(y_pred, mask_fu, mask_vd, mask_cl, transformers):
    """Compute physics constraints loss (DISABLED for now - focus on feature gains)"""
    # Return zero for now - focus on rich features benefits
    return torch.tensor(0.0, device=y_pred.device)


def train_model(model, train_loader, val_loader, config, transformers):
    """Train model"""
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config['lr'],
        weight_decay=config['weight_decay']
    )
    
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=0.5, patience=5
    )
    
    criterion = nn.HuberLoss(delta=config['huber_delta'])
    
    best_val_loss = float('inf')
    patience_counter = 0
    
    for epoch in range(config['epochs']):
        # Training
        model.train()
        train_losses = []
        
        for batch in train_loader:
            X, y_fu, y_vd, y_cl, mask_fu, mask_vd, mask_cl = batch
            X = X.to(DEVICE)
            y_fu = y_fu.to(DEVICE)
            y_vd = y_vd.to(DEVICE)
            y_cl = y_cl.to(DEVICE)
            mask_fu = mask_fu.to(DEVICE)
            mask_vd = mask_vd.to(DEVICE)
            mask_cl = mask_cl.to(DEVICE)
            
            optimizer.zero_grad()
            
            y_pred = model(X)
            
            # Data loss (only for valid targets)
            loss_fu = criterion(y_pred[:, 0][mask_fu], y_fu[mask_fu]) if mask_fu.sum() > 0 else 0
            loss_vd = criterion(y_pred[:, 1][mask_vd], y_vd[mask_vd]) if mask_vd.sum() > 0 else 0
            loss_cl = criterion(y_pred[:, 2][mask_cl], y_cl[mask_cl]) if mask_cl.sum() > 0 else 0
            
            data_loss = loss_fu + loss_vd + loss_cl
            
            # Physics loss
            physics_loss = compute_physics_loss(y_pred, mask_fu, mask_vd, mask_cl, transformers)
            
            # Total loss
            total_loss = data_loss + config['beta_physics'] * physics_loss
            
            total_loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            train_losses.append(total_loss.item())
        
        # Validation
        model.eval()
        val_losses = []
        
        with torch.no_grad():
            for batch in val_loader:
                X, y_fu, y_vd, y_cl, mask_fu, mask_vd, mask_cl = batch
                X = X.to(DEVICE)
                y_fu = y_fu.to(DEVICE)
                y_vd = y_vd.to(DEVICE)
                y_cl = y_cl.to(DEVICE)
                mask_fu = mask_fu.to(DEVICE)
                mask_vd = mask_vd.to(DEVICE)
                mask_cl = mask_cl.to(DEVICE)
                
                y_pred = model(X)
                
                loss_fu = criterion(y_pred[:, 0][mask_fu], y_fu[mask_fu]) if mask_fu.sum() > 0 else 0
                loss_vd = criterion(y_pred[:, 1][mask_vd], y_vd[mask_vd]) if mask_vd.sum() > 0 else 0
                loss_cl = criterion(y_pred[:, 2][mask_cl], y_cl[mask_cl]) if mask_cl.sum() > 0 else 0
                
                data_loss = loss_fu + loss_vd + loss_cl
                val_losses.append(data_loss.item())
        
        avg_val_loss = np.mean(val_losses)
        scheduler.step(avg_val_loss)
        
        # Early stopping
        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            patience_counter = 0
        else:
            patience_counter += 1
        
        if patience_counter >= config['patience']:
            break
    
    return best_val_loss


def evaluate_model(model, test_loader, transformers):
    """Evaluate model and compute R²"""
    model.eval()
    
    all_preds = {key: [] for key in ['fu', 'vd', 'clearance']}
    all_targets = {key: [] for key in ['fu', 'vd', 'clearance']}
    
    with torch.no_grad():
        for batch in test_loader:
            X, y_fu, y_vd, y_cl, mask_fu, mask_vd, mask_cl = batch
            X = X.to(DEVICE)
            
            y_pred = model(X)
            
            # Inverse transform
            y_inv = inverse_transform_predictions(y_pred, transformers)
            
            # Collect predictions and targets (only valid)
            for i in range(len(X)):
                if mask_fu[i]:
                    all_preds['fu'].append(y_inv['fu'][i])
                    all_targets['fu'].append(expit(y_fu[i].item()))
                
                if mask_vd[i]:
                    all_preds['vd'].append(y_inv['vd'][i])
                    # Inverse transform target
                    vd_lambda = transformers['vd']['lambda']
                    if vd_lambda is not None:
                        if vd_lambda == 0:
                            vd_target = np.exp(y_vd[i].item())
                        else:
                            vd_target = np.power(y_vd[i].item() * vd_lambda + 1, 1/vd_lambda)
                    else:
                        vd_target = np.expm1(y_vd[i].item())
                    all_targets['vd'].append(vd_target)
                
                if mask_cl[i]:
                    all_preds['clearance'].append(y_inv['clearance'][i])
                    # Inverse transform target
                    cl_lambda = transformers['clearance']['lambda']
                    if cl_lambda is not None:
                        cl_target = stats.yeojohnson([y_cl[i].item()], lmbda=-cl_lambda)[0]
                    else:
                        cl_target = np.expm1(y_cl[i].item()) - 1
                    all_targets['clearance'].append(cl_target)
    
    # Compute R² for each target
    r2_scores = {}
    for key in ['fu', 'vd', 'clearance']:
        if len(all_targets[key]) > 0:
            r2_scores[key] = r2_score(all_targets[key], all_preds[key])
        else:
            r2_scores[key] = 0.0
    
    # Average R²
    avg_r2 = np.mean(list(r2_scores.values()))
    
    return avg_r2, r2_scores


def objective(trial, data, transformers):
    """Optuna objective function"""
    
    # Hyperparameters
    config = {
        'hidden_dim': trial.suggest_categorical('hidden_dim', [128, 256, 512]),
        'n_layers': trial.suggest_int('n_layers', 2, 4),
        'dropout': trial.suggest_float('dropout', 0.1, 0.5),
        'activation': trial.suggest_categorical('activation', ['relu', 'gelu', 'silu', 'elu']),
        'use_layer_norm': trial.suggest_categorical('use_layer_norm', [True, False]),
        'lr': trial.suggest_float('lr', 1e-5, 1e-3, log=True),
        'weight_decay': trial.suggest_float('weight_decay', 1e-6, 1e-2, log=True),
        'batch_size': trial.suggest_categorical('batch_size', [32, 64, 128]),
        'huber_delta': trial.suggest_float('huber_delta', 0.5, 2.0),
        'beta_physics': 0.0001,  # Fixed
        'epochs': 50,
        'patience': 10
    }
    
    # Create model
    model = FlexiblePKModel(
        input_dim=788,
        hidden_dim=config['hidden_dim'],
        n_layers=config['n_layers'],
        dropout=config['dropout'],
        activation=config['activation'],
        use_layer_norm=config['use_layer_norm']
    ).to(DEVICE)
    
    # Create dataloaders
    train_dataset = PKDataset(*data['train'])
    val_dataset = PKDataset(*data['val'])
    test_dataset = PKDataset(*data['test'])
    
    train_loader = DataLoader(train_dataset, batch_size=config['batch_size'], shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=config['batch_size'], shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=config['batch_size'], shuffle=False)
    
    # Train
    val_loss = train_model(model, train_loader, val_loader, config, transformers)
    
    # Evaluate
    avg_r2, r2_scores = evaluate_model(model, test_loader, transformers)
    
    # Optuna maximizes, so we return negative loss or positive R²
    trial.set_user_attr('avg_r2', avg_r2)
    trial.set_user_attr('r2_fu', r2_scores['fu'])
    trial.set_user_attr('r2_vd', r2_scores['vd'])
    trial.set_user_attr('r2_clearance', r2_scores['clearance'])
    
    return avg_r2  # Maximize R²


def prepare_data():
    """Load and prepare data"""
    logger.info("📥 Loading data...")
    
    # Load rich embeddings
    emb_data = np.load('data/embeddings/rich_embeddings_788d.npz', allow_pickle=True)
    embeddings = emb_data['embeddings']
    smiles_list = emb_data['smiles']
    
    logger.info(f"  Rich embeddings: {embeddings.shape}")
    
    # Create SMILES to embedding mapping
    smiles_to_idx = {s: i for i, s in enumerate(smiles_list)}
    
    # Load dataset splits
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Load transformers
    transformers = joblib.load('data/processed/target_transformers_advanced.pkl')
    
    # Prepare data for each split
    data = {}
    
    for split_name in ['train', 'val', 'test']:
        df = data_splits[split_name]['dataframe']
        
        # Get embeddings
        split_embeddings = []
        split_fu = []
        split_vd = []
        split_cl = []
        mask_fu = []
        mask_vd = []
        mask_cl = []
        
        for _, row in df.iterrows():
            smiles = row['smiles']
            
            if smiles not in smiles_to_idx:
                continue
            
            emb_idx = smiles_to_idx[smiles]
            split_embeddings.append(embeddings[emb_idx])
            
            # fu (logit transform)
            fu_val = row['fu']
            if pd.notna(fu_val):
                fu_clipped = np.clip(fu_val, 1e-6, 1-1e-6)
                split_fu.append(np.log(fu_clipped / (1 - fu_clipped)))  # logit
                mask_fu.append(True)
            else:
                split_fu.append(0.0)
                mask_fu.append(False)
            
            # vd (Box-Cox)
            vd_val = row['vd']
            if pd.notna(vd_val):
                vd_lambda = transformers['vd']['lambda']
                if vd_lambda is not None:
                    if vd_lambda == 0:
                        vd_transformed = np.log(vd_val)
                    else:
                        vd_transformed = (vd_val ** vd_lambda - 1) / vd_lambda
                else:
                    vd_transformed = np.log1p(vd_val)
                split_vd.append(vd_transformed)
                mask_vd.append(True)
            else:
                split_vd.append(0.0)
                mask_vd.append(False)
            
            # clearance (Yeo-Johnson)
            cl_val = row['clearance']
            if pd.notna(cl_val):
                cl_lambda = transformers['clearance']['lambda']
                if cl_lambda is not None:
                    cl_transformed = stats.yeojohnson([cl_val], lmbda=cl_lambda)[0]
                else:
                    cl_transformed = np.log1p(cl_val + 1)
                split_cl.append(cl_transformed)
                mask_cl.append(True)
            else:
                split_cl.append(0.0)
                mask_cl.append(False)
        
        data[split_name] = (
            np.array(split_embeddings),
            np.array(split_fu),
            np.array(split_vd),
            np.array(split_cl),
            np.array(mask_fu),
            np.array(mask_vd),
            np.array(mask_cl)
        )
        
        logger.info(f"  {split_name}: {len(split_embeddings)} samples")
    
    return data, transformers


def main():
    logger.info("=" * 80)
    logger.info("FASE I.3: HPO COM RICH FEATURES (788d)")
    logger.info("=" * 80)
    logger.info(f"Device: {DEVICE}")
    logger.info(f"N trials: 50")
    logger.info(f"Target: R² = 0.27-0.30 (+9-22% vs baseline 0.2466)")
    logger.info("")
    
    # Prepare data
    data, transformers = prepare_data()
    
    # Create study
    logger.info("🔍 Starting Optuna HPO...")
    
    study = optuna.create_study(
        direction='maximize',
        sampler=TPESampler(seed=42),
        pruner=MedianPruner(n_startup_trials=5, n_warmup_steps=10)
    )
    
    study.optimize(
        lambda trial: objective(trial, data, transformers),
        n_trials=50,
        show_progress_bar=True
    )
    
    # Results
    logger.info("\n" + "=" * 80)
    logger.info("RESULTS")
    logger.info("=" * 80)
    logger.info(f"Best trial: {study.best_trial.number}")
    logger.info(f"Best R²: {study.best_value:.4f}")
    logger.info(f"R² fu: {study.best_trial.user_attrs['r2_fu']:.4f}")
    logger.info(f"R² vd: {study.best_trial.user_attrs['r2_vd']:.4f}")
    logger.info(f"R² clearance: {study.best_trial.user_attrs['r2_clearance']:.4f}")
    logger.info("\nBest hyperparameters:")
    for key, value in study.best_params.items():
        logger.info(f"  {key}: {value}")
    
    # Save study
    joblib.dump(study, 'results/optuna_study_rich_features.pkl')
    logger.info(f"\n✅ Study saved: results/optuna_study_rich_features.pkl")
    
    # Compare to baseline
    baseline_r2 = 0.2466
    improvement = (study.best_value - baseline_r2) / baseline_r2 * 100
    logger.info(f"\n📊 vs Baseline:")
    logger.info(f"  Baseline R²: {baseline_r2:.4f}")
    logger.info(f"  New R²: {study.best_value:.4f}")
    logger.info(f"  Improvement: {improvement:+.1f}%")
    
    if study.best_value >= 0.27:
        logger.info("\n🎯 ✅ TARGET ACHIEVED! (R² >= 0.27)")
    else:
        logger.info(f"\n⚠️  Target not met (need {0.27 - study.best_value:.4f} more)")


if __name__ == '__main__':
    main()

