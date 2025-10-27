#!/usr/bin/env python3
"""
Optuna HPO with Physics Constraints (ROUND 2)

Diferenças vs original:
1. Physics constraints SEMPRE ON (beta=0.0001 fixo)
2. Expanded hyperparameter search space
3. More trials (100 vs 50)
4. Additional hyperparameters: activation, batch_norm, layer_norm
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
import torch.nn as nn
import torch.nn.functional as F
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

# Import physics constraints
from src.darwin_pbpk.ml.physics.pbpk_constraints import PBPKConstraints

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PKDataset(Dataset):
    """Dataset para PK data"""
    
    def __init__(self, embeddings, labels):
        self.embeddings = torch.FloatTensor(embeddings)
        self.labels = torch.FloatTensor(labels)
    
    def __len__(self):
        return len(self.embeddings)
    
    def __getitem__(self, idx):
        return self.embeddings[idx], self.labels[idx]


class FlexiblePKModel(nn.Module):
    """
    Flexible PK model com mais opções de configuração
    """
    
    def __init__(
        self,
        input_dim=768,
        hidden_dim=256,
        n_layers=2,
        dropout=0.1,
        activation='gelu',
        use_batch_norm=False,
        use_layer_norm=True
    ):
        super().__init__()
        
        self.activation = self._get_activation(activation)
        
        # Build layers
        layers = []
        in_dim = input_dim
        
        for i in range(n_layers):
            layers.append(nn.Linear(in_dim, hidden_dim))
            
            if use_batch_norm:
                layers.append(nn.BatchNorm1d(hidden_dim))
            
            layers.append(self.activation)
            layers.append(nn.Dropout(dropout))
            
            if use_layer_norm:
                layers.append(nn.LayerNorm(hidden_dim))
            
            in_dim = hidden_dim
        
        self.hidden = nn.Sequential(*layers)
        self.output = nn.Linear(hidden_dim, 3)
    
    def _get_activation(self, name):
        """Get activation function by name"""
        activations = {
            'relu': nn.ReLU(),
            'gelu': nn.GELU(),
            'silu': nn.SiLU(),
            'elu': nn.ELU(),
            'leaky_relu': nn.LeakyReLU(),
        }
        return activations.get(name, nn.GELU())
    
    def forward(self, x):
        h = self.hidden(x)
        return self.output(h)


def objective(trial):
    """
    Optuna objective function with physics constraints
    """
    
    # Hyperparameters - EXPANDED SEARCH SPACE
    hidden_dim = trial.suggest_int('hidden_dim', 64, 512, step=32)
    n_layers = trial.suggest_int('n_layers', 2, 6)
    dropout = trial.suggest_float('dropout', 0.05, 0.4)
    lr = trial.suggest_float('lr', 5e-5, 5e-3, log=True)
    weight_decay = trial.suggest_float('weight_decay', 1e-6, 1e-3, log=True)
    
    # NEW: Additional hyperparameters
    activation = trial.suggest_categorical('activation', ['relu', 'gelu', 'silu', 'elu'])
    use_batch_norm = trial.suggest_categorical('use_batch_norm', [True, False])
    use_layer_norm = trial.suggest_categorical('use_layer_norm', [True, False])
    
    # Batch size (sempre 32 como descobrimos no debug)
    batch_size = 32
    
    # Physics beta (FIXO!)
    physics_beta = 0.0001
    
    # Device
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    
    # Load data
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Load embeddings
    embeddings_data = np.load('data/embeddings/chemberta_768d.npz')
    embeddings = embeddings_data['embeddings']
    smiles_list = embeddings_data['smiles']
    smiles_to_idx = {s: i for i, s in enumerate(smiles_list)}
    
    # Prepare data
    def prepare_data(split_name):
        df = data_splits[split_name]['dataframe']
        indices = [smiles_to_idx[s] for s in df['smiles'].values]
        X = embeddings[indices]
        y = df[['fu_transformed', 'vd_transformed', 'cl_transformed']].values
        return X, y
    
    X_train, y_train = prepare_data('train')
    X_val, y_val = prepare_data('val')
    
    # Create loaders
    train_dataset = PKDataset(X_train, y_train)
    val_dataset = PKDataset(X_val, y_val)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
    # Model
    model = FlexiblePKModel(
        input_dim=768,
        hidden_dim=hidden_dim,
        n_layers=n_layers,
        dropout=dropout,
        activation=activation,
        use_batch_norm=use_batch_norm,
        use_layer_norm=use_layer_norm
    ).to(device)
    
    # Optimizer
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=lr,
        weight_decay=weight_decay
    )
    
    # Scheduler
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer,
        mode='min',
        factor=0.5,
        patience=5
    )
    
    # Loss
    criterion = nn.HuberLoss(delta=1.93)
    
    # Physics constraints
    constraints = PBPKConstraints()
    
    # Training loop
    best_val_r2 = -float('inf')
    patience_counter = 0
    early_stopping_patience = 15
    
    for epoch in range(100):
        # Train
        model.train()
        train_loss = 0.0
        
        for batch_x, batch_y in train_loader:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)
            
            # Forward
            pred = model(batch_x)
            
            # Data fitting loss
            loss = 0
            for i in range(3):  # fu, vd, cl
                loss += criterion(pred[:, i], batch_y[:, i])
            
            # Physics loss
            # Inverse transform
            fu_pred = torch.sigmoid(pred[:, 0])
            vd_pred = torch.expm1(pred[:, 1])
            cl_pred = torch.expm1(pred[:, 2])
            pred_original = torch.stack([fu_pred, vd_pred, cl_pred], dim=1)
            
            violations = constraints.compute_violations(pred_original)
            physics_loss = physics_beta * violations['total']
            
            # Total loss
            total_loss = loss + physics_loss
            
            # Backward
            optimizer.zero_grad()
            total_loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            
            train_loss += total_loss.item()
        
        # Validation
        model.eval()
        val_loss = 0.0
        all_preds = []
        all_targets = []
        
        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                batch_x = batch_x.to(device)
                batch_y = batch_y.to(device)
                
                pred = model(batch_x)
                
                # Loss
                loss = 0
                for i in range(3):
                    loss += criterion(pred[:, i], batch_y[:, i])
                
                val_loss += loss.item()
                
                all_preds.append(pred.cpu().numpy())
                all_targets.append(batch_y.cpu().numpy())
        
        # Compute R² (transformed space)
        all_preds = np.vstack(all_preds)
        all_targets = np.vstack(all_targets)
        val_r2 = r2_score(all_targets, all_preds)
        
        train_loss /= len(train_loader)
        val_loss /= len(val_loader)
        
        scheduler.step(val_loss)
        
        # Report to Optuna
        trial.report(val_r2, epoch)
        
        # Pruning
        if trial.should_prune():
            raise optuna.TrialPruned()
        
        # Track best
        if val_r2 > best_val_r2:
            best_val_r2 = val_r2
            patience_counter = 0
        else:
            patience_counter += 1
        
        # Early stopping
        if patience_counter >= early_stopping_patience:
            break
    
    return best_val_r2


def main():
    """Run Optuna HPO with physics"""
    logger.info("=" * 60)
    logger.info("OPTUNA HPO - ROUND 2 WITH PHYSICS")
    logger.info("=" * 60)
    logger.info("\nConfiguration:")
    logger.info("  - Physics constraints: ALWAYS ON (beta=0.0001)")
    logger.info("  - N trials: 100")
    logger.info("  - Expanded hyperparams: activation, batch_norm, layer_norm")
    logger.info("  - Search space: hidden_dim [64-512], n_layers [2-6], etc.")
    
    # Create study
    study = optuna.create_study(
        direction='maximize',
        sampler=TPESampler(seed=42),
        pruner=MedianPruner(n_startup_trials=10, n_warmup_steps=20)
    )
    
    # Optimize
    logger.info("\n🚀 Starting optimization...")
    study.optimize(objective, n_trials=100, show_progress_bar=True)
    
    # Results
    logger.info("\n" + "=" * 60)
    logger.info("OPTIMIZATION COMPLETE!")
    logger.info("=" * 60)
    
    logger.info(f"\n🏆 Best trial:")
    logger.info(f"  Val R² = {study.best_value:.4f}")
    logger.info(f"  Params:")
    for key, value in study.best_params.items():
        logger.info(f"    {key}: {value}")
    
    # Top 10 trials
    logger.info(f"\n📊 Top 10 trials:")
    df = study.trials_dataframe()
    top_10 = df.nlargest(10, 'value')[['number', 'value', 'params_hidden_dim', 'params_n_layers', 'params_dropout', 'params_activation']]
    logger.info(f"\n{top_10.to_string()}")
    
    # Save study
    output_dir = Path('results/optuna_hpo_with_physics')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    joblib.dump(study, output_dir / 'study.pkl')
    df.to_csv(output_dir / 'trials.csv', index=False)
    
    logger.info(f"\n✅ Study saved to: {output_dir}/")
    
    # Comparison with baseline
    baseline_r2 = 0.2466  # Trial 37 + Physics beta=0.0001
    improvement = ((study.best_value - baseline_r2) / baseline_r2) * 100
    
    logger.info(f"\n📈 Comparison:")
    logger.info(f"  Baseline (Trial 37 + Physics): R² = {baseline_r2:.4f}")
    logger.info(f"  HPO Round 2:                   R² = {study.best_value:.4f}")
    logger.info(f"  Improvement:                   {improvement:+.1f}%")
    
    if improvement > 0:
        logger.info("\n✅ HPO WITH PHYSICS IMPROVED! 🎉")
    elif abs(improvement) < 2:
        logger.info("\n⚠️  HPO similar to baseline (no significant change)")
    else:
        logger.info("\n❌ HPO did not improve (possible reasons: overfitting, bad luck, need more trials)")


if __name__ == '__main__':
    main()

