#!/usr/bin/env python3
"""
Train PINN with REAL Multimodal Embeddings - V2
================================================

Versão melhorada com normalização e tratamento de NaN.

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import logging
from pathlib import Path
import json
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.preprocessing import StandardScaler

from darwin_pbpk.ml.pinn import PBPKPhysicsInformedNN, PINNConfig

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_and_prepare_data(data_dir: Path, embeddings_dir: Path):
    """Carrega e prepara dados com normalização."""
    logger.info("\n📦 Carregando e preparando dados...")
    
    # Load embeddings
    train_emb = np.load(embeddings_dir / "train_embeddings_REAL.npy")
    val_emb = np.load(embeddings_dir / "val_embeddings_REAL.npy")
    test_emb = np.load(embeddings_dir / "test_embeddings_REAL.npy")
    
    logger.info(f"✅ Embeddings loaded: {train_emb.shape[1]} dim")
    
    # Load targets
    train_df = pd.read_csv(data_dir / "train.csv")
    val_df = pd.read_csv(data_dir / "val.csv")
    test_df = pd.read_csv(data_dir / "test.csv")
    
    target_cols = ['fu', 'vd', 'clearance']
    
    train_targets = train_df[target_cols].values.astype(np.float32)
    val_targets = val_df[target_cols].values.astype(np.float32)
    test_targets = test_df[target_cols].values.astype(np.float32)
    
    # Check for NaN
    logger.info(f"\n🔍 Verificando NaN:")
    logger.info(f"   Train embeddings NaN: {np.isnan(train_emb).sum()}")
    logger.info(f"   Train targets NaN: {np.isnan(train_targets).sum()}")
    logger.info(f"   Val embeddings NaN: {np.isnan(val_emb).sum()}")
    logger.info(f"   Val targets NaN: {np.isnan(val_targets).sum()}")
    
    # Replace NaN in targets with median
    for i, col in enumerate(target_cols):
        train_col = train_targets[:, i]
        val_col = val_targets[:, i]
        test_col = test_targets[:, i]
        
        # Compute median from train (non-NaN)
        median_val = np.nanmedian(train_col)
        
        # Fill NaN
        train_targets[:, i] = np.nan_to_num(train_col, nan=median_val)
        val_targets[:, i] = np.nan_to_num(val_col, nan=median_val)
        test_targets[:, i] = np.nan_to_num(test_col, nan=median_val)
        
        logger.info(f"   {col}: median={median_val:.4f}, filled NaN")
    
    # Normalize embeddings (z-score)
    logger.info(f"\n🔄 Normalizando embeddings...")
    scaler_emb = StandardScaler()
    train_emb_norm = scaler_emb.fit_transform(train_emb)
    val_emb_norm = scaler_emb.transform(val_emb)
    test_emb_norm = scaler_emb.transform(test_emb)
    
    logger.info(f"   Train norm: mean={train_emb_norm.mean():.2f}, std={train_emb_norm.std():.2f}")
    
    # Normalize targets (log1p for vd and clearance, keep fu as-is)
    logger.info(f"\n🔄 Normalizando targets...")
    
    # fu: [0, 1] - keep as-is
    # vd: positive - log transform
    # clearance: positive - log transform
    
    train_targets_norm = train_targets.copy()
    val_targets_norm = val_targets.copy()
    test_targets_norm = test_targets.copy()
    
    # Log transform vd and clearance (columns 1 and 2)
    for i in [1, 2]:  # vd, clearance
        train_targets_norm[:, i] = np.log1p(train_targets[:, i])
        val_targets_norm[:, i] = np.log1p(val_targets[:, i])
        test_targets_norm[:, i] = np.log1p(test_targets[:, i])
    
    logger.info(f"   Targets normalized (fu: raw, vd/CL: log1p)")
    logger.info(f"   fu range: [{train_targets_norm[:,0].min():.2f}, {train_targets_norm[:,0].max():.2f}]")
    logger.info(f"   vd (log) range: [{train_targets_norm[:,1].min():.2f}, {train_targets_norm[:,1].max():.2f}]")
    logger.info(f"   CL (log) range: [{train_targets_norm[:,2].min():.2f}, {train_targets_norm[:,2].max():.2f}]")
    
    return {
        'train': {'embeddings': train_emb_norm, 'targets': train_targets_norm},
        'val': {'embeddings': val_emb_norm, 'targets': val_targets_norm},
        'test': {'embeddings': test_emb_norm, 'targets': test_targets_norm},
        'scalers': {'embeddings': scaler_emb},
        'raw_targets': {
            'train': train_targets,
            'val': val_targets,
            'test': test_targets
        }
    }


def train_pinn(data, epochs=50, batch_size=16, lr=1e-3):
    """Treina PINN."""
    logger.info("\n" + "="*80)
    logger.info("TREINAMENTO PINN")
    logger.info("="*80)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Device: {device}")
    
    input_dim = data['train']['embeddings'].shape[1]
    
    # DataLoaders
    train_dataset = TensorDataset(
        torch.FloatTensor(data['train']['embeddings']),
        torch.FloatTensor(data['train']['targets'])
    )
    val_dataset = TensorDataset(
        torch.FloatTensor(data['val']['embeddings']),
        torch.FloatTensor(data['val']['targets'])
    )
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
    # Model
    config = PINNConfig(
        input_dim=input_dim,
        hidden_dims=[256, 128, 64],
        predict_fu=True,
        predict_vd=True,
        predict_cl=True
    )
    
    model = PBPKPhysicsInformedNN(config).to(device)
    
    logger.info(f"\n🧠 Modelo: {sum(p.numel() for p in model.parameters()):,} parâmetros")
    
    # Optimizer with gradient clipping
    optimizer = optim.Adam(model.parameters(), lr=lr, weight_decay=1e-5)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=0.5, patience=5
    )
    
    # MSE loss (simple for now)
    criterion = nn.MSELoss()
    
    # Training
    best_val_loss = float('inf')
    history = {'train_loss': [], 'val_loss': []}
    
    for epoch in range(epochs):
        # Train
        model.train()
        train_losses = []
        
        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)
            
            optimizer.zero_grad()
            
            # Forward
            predictions = model(X_batch)
            
            # Stack predictions
            pred_tensor = torch.cat([
                predictions['fu'],
                predictions['vd'],
                predictions['cl']
            ], dim=1)
            
            # Loss
            loss = criterion(pred_tensor, y_batch)
            
            # Check for NaN
            if torch.isnan(loss):
                logger.warning(f"⚠️  NaN loss at epoch {epoch+1}")
                break
            
            # Backward with gradient clipping
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            
            train_losses.append(loss.item())
        
        # Validate
        model.eval()
        val_losses = []
        
        with torch.no_grad():
            for X_batch, y_batch in val_loader:
                X_batch = X_batch.to(device)
                y_batch = y_batch.to(device)
                
                predictions = model(X_batch)
                
                pred_tensor = torch.cat([
                    predictions['fu'],
                    predictions['vd'],
                    predictions['cl']
                ], dim=1)
                
                loss = criterion(pred_tensor, y_batch)
                val_losses.append(loss.item())
        
        # Metrics
        train_loss = np.mean(train_losses) if train_losses else float('inf')
        val_loss = np.mean(val_losses) if val_losses else float('inf')
        
        history['train_loss'].append(train_loss)
        history['val_loss'].append(val_loss)
        
        scheduler.step(val_loss)
        
        # Log
        if (epoch + 1) % 10 == 0 or epoch == 0:
            logger.info(
                f"Epoch {epoch+1:3d}/{epochs} | "
                f"Train: {train_loss:.4f} | "
                f"Val: {val_loss:.4f}"
            )
        
        # Save best
        if val_loss < best_val_loss and not np.isnan(val_loss):
            best_val_loss = val_loss
            Path("results/pinn_REAL").mkdir(parents=True, exist_ok=True)
            torch.save(model.state_dict(), "results/pinn_REAL/best_pinn_REAL_v2.pt")
    
    logger.info(f"\n✅ Best val loss: {best_val_loss:.4f}")
    
    return model, history, best_val_loss


def evaluate_pinn(model, data, device='cuda'):
    """Avalia PINN no test set."""
    logger.info("\n" + "="*80)
    logger.info("AVALIAÇÃO TEST SET")
    logger.info("="*80)
    
    model.eval()
    
    X_test = torch.FloatTensor(data['test']['embeddings']).to(device)
    
    with torch.no_grad():
        predictions = model(X_test)
        
        pred_array = torch.cat([
            predictions['fu'],
            predictions['vd'],
            predictions['cl']
        ], dim=1).cpu().numpy()
    
    # De-normalize predictions (inverse log1p for vd and clearance)
    pred_denorm = pred_array.copy()
    pred_denorm[:, 1] = np.expm1(pred_array[:, 1])  # vd
    pred_denorm[:, 2] = np.expm1(pred_array[:, 2])  # clearance
    
    # Get raw targets
    true_array = data['raw_targets']['test']
    
    # Metrics
    param_names = ['fu', 'vd', 'clearance']
    metrics = {}
    
    for i, name in enumerate(param_names):
        y_true = true_array[:, i]
        y_pred = pred_denorm[:, i]
        
        # Filter NaN and inf
        mask = np.isfinite(y_true) & np.isfinite(y_pred)
        y_true_clean = y_true[mask]
        y_pred_clean = y_pred[mask]
        
        if len(y_true_clean) > 1:
            r2 = r2_score(y_true_clean, y_pred_clean)
            mse = mean_squared_error(y_true_clean, y_pred_clean)
            mae = mean_absolute_error(y_true_clean, y_pred_clean)
            
            metrics[name] = {
                'r2': float(r2),
                'mse': float(mse),
                'mae': float(mae),
                'n': int(len(y_true_clean))
            }
            
            logger.info(f"\n📊 {name.upper()}:")
            logger.info(f"   R²:  {r2:.4f}")
            logger.info(f"   MSE: {mse:.4f}")
            logger.info(f"   MAE: {mae:.4f}")
            logger.info(f"   N:   {len(y_true_clean)}")
    
    return metrics


def main():
    logger.info("╔" + "="*78 + "╗")
    logger.info("║" + " "*15 + "TRAINING PINN WITH REAL DATA - V2" + " "*30 + "║")
    logger.info("╚" + "="*78 + "╝")
    
    # Load and prepare data
    data = load_and_prepare_data(
        data_dir=Path("data/multitask"),
        embeddings_dir=Path("data/encoded_REAL")
    )
    
    # Train
    model, history, best_val_loss = train_pinn(data, epochs=100, batch_size=16, lr=1e-3)
    
    # Load best model
    if Path("results/pinn_REAL/best_pinn_REAL_v2.pt").exists():
        model.load_state_dict(torch.load("results/pinn_REAL/best_pinn_REAL_v2.pt"))
        logger.info("✅ Best model loaded")
    
    # Evaluate
    metrics = evaluate_pinn(model, data)
    
    # Save results
    results = {
        'best_val_loss': float(best_val_loss),
        'metrics': metrics,
        'history': history
    }
    
    Path("results/pinn_REAL").mkdir(parents=True, exist_ok=True)
    with open("results/pinn_REAL/results_v2.json", 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info("\n" + "="*80)
    logger.info("✅ TREINAMENTO COMPLETO!")
    logger.info("="*80)
    logger.info(f"\n📊 Test metrics:")
    for param, m in metrics.items():
        logger.info(f"   {param.upper()}: R²={m['r2']:.4f}, MAE={m['mae']:.4f}")
    
    logger.info("\n🚀 PINN treinado com 976-dim REAL embeddings!")
    logger.info("   Incluindo KEC descriptors NOVEL!")


if __name__ == "__main__":
    main()

