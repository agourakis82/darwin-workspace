#!/usr/bin/env python3
"""
Debug Script - Train PINN for Vd with detailed analysis

Trains Vd model with smaller batch, more logging, and saves detailed history.

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from pathlib import Path
import logging
import json
from datetime import datetime

from darwin_pbpk.ml.pinn.pinn_core import PBPKPhysicsInformedNN, PINNConfig
from darwin_pbpk.ml.pinn.training_pipeline import PINNTrainer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    logger.info("="*80)
    logger.info("🔍 DEBUG: Vd PINN Training Analysis")
    logger.info("="*80)
    
    # Paths
    encoded_dir = Path("data/encoded_REAL")
    processed_dir = Path("data/processed")
    output_dir = Path("results/pinn_debug_vd")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load data
    logger.info("\n📂 Loading data...")
    train_emb = np.load(encoded_dir / "train_embeddings_REAL.npy")
    val_emb = np.load(encoded_dir / "val_embeddings_REAL.npy")
    
    train_df = pd.read_csv(processed_dir / "pk_train.csv")
    val_df = pd.read_csv(processed_dir / "pk_val.csv")
    
    # Extract Vd targets
    train_vd = train_df['vd'].values
    val_vd = val_df['vd'].values
    
    # Filter valid samples
    train_mask = ~np.isnan(train_vd)
    val_mask = ~np.isnan(val_vd)
    
    X_train = train_emb[train_mask]
    y_train = train_vd[train_mask].reshape(-1, 1).astype(np.float32)
    X_val = val_emb[val_mask]
    y_val = val_vd[val_mask].reshape(-1, 1).astype(np.float32)
    
    logger.info(f"  Train: {len(X_train)} samples")
    logger.info(f"  Val: {len(X_val)} samples")
    
    # Normalize embeddings
    logger.info("\n🔧 Normalizing data...")
    emb_mean = X_train.mean(axis=0)
    emb_std = X_train.std(axis=0)
    emb_std[emb_std == 0] = 1.0
    
    X_train_norm = (X_train - emb_mean) / emb_std
    X_val_norm = (X_val - emb_mean) / emb_std
    
    # Analyze target distribution
    logger.info("\n📊 Target Distribution (Vd):")
    logger.info(f"  Train mean: {y_train.mean():.4f}")
    logger.info(f"  Train std: {y_train.std():.4f}")
    logger.info(f"  Train median: {np.median(y_train):.4f}")
    logger.info(f"  Train range: [{y_train.min():.4f}, {y_train.max():.4f}]")
    
    # Try log transformation
    logger.info("\n🔬 Applying log1p transformation...")
    y_train_log = np.log1p(y_train)
    y_val_log = np.log1p(y_val)
    
    logger.info(f"  After log1p:")
    logger.info(f"    Train mean: {y_train_log.mean():.4f}")
    logger.info(f"    Train std: {y_train_log.std():.4f}")
    logger.info(f"    Train range: [{y_train_log.min():.4f}, {y_train_log.max():.4f}]")
    
    # Create datasets
    train_dataset = TensorDataset(
        torch.tensor(X_train_norm, dtype=torch.float32),
        torch.tensor(y_train_log, dtype=torch.float32)
    )
    val_dataset = TensorDataset(
        torch.tensor(X_val_norm, dtype=torch.float32),
        torch.tensor(y_val_log, dtype=torch.float32)
    )
    
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)  # Smaller batch
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    
    # Test 1: Without physics loss
    logger.info("\n" + "="*80)
    logger.info("🧪 TEST 1: Training WITHOUT physics loss")
    logger.info("="*80)
    
    config1 = PINNConfig(
        input_dim=976,
        hidden_dims=[256, 128, 64],
        predict_fu=False,
        predict_vd=True,
        predict_cl=False,
        dropout=0.2
    )
    
    model1 = PBPKPhysicsInformedNN(config1)
    trainer1 = PINNTrainer(model1, config1, save_dir=str(output_dir / "test1_no_physics"))
    
    # Disable physics loss temporarily
    trainer1.loss_fn.beta = 0.0   # No physics loss
    trainer1.loss_fn.gamma = 0.0  # No boundary loss
    
    logger.info("Training with ONLY data loss (beta=0, gamma=0)...")
    history1 = trainer1.train(
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=50,
        early_stopping_patience=10
    )
    
    # Save history
    history1_path = output_dir / "test1_no_physics" / "training_history.json"
    with open(history1_path, 'w') as f:
        json.dump({
            'train_loss': [float(l['total']) if isinstance(l, dict) else float(l) for l in history1['train_loss']],
            'val_loss': [float(l['total']) if isinstance(l, dict) else float(l) for l in history1['val_loss']]
        }, f, indent=2)
    
    logger.info(f"\n📊 Test 1 Results:")
    logger.info(f"  Epochs trained: {len(history1['train_loss'])}")
    logger.info(f"  Final train loss: {history1['train_loss'][-1]['total']:.4f}")
    logger.info(f"  Final val loss: {history1['val_loss'][-1]['total']:.4f}")
    
    # Test 2: With small physics loss
    logger.info("\n" + "="*80)
    logger.info("🧪 TEST 2: Training WITH small physics loss")
    logger.info("="*80)
    
    config2 = PINNConfig(
        input_dim=976,
        hidden_dims=[256, 128, 64],
        predict_fu=False,
        predict_vd=True,
        predict_cl=False,
        dropout=0.2
    )
    
    model2 = PBPKPhysicsInformedNN(config2)
    trainer2 = PINNTrainer(model2, config2, save_dir=str(output_dir / "test2_small_physics"))
    
    # Small physics loss
    trainer2.loss_fn.beta = 0.01   # Very small physics loss
    trainer2.loss_fn.gamma = 0.01  # Very small boundary loss
    
    logger.info("Training with small physics loss (beta=0.01, gamma=0.01)...")
    history2 = trainer2.train(
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=50,
        early_stopping_patience=10
    )
    
    # Save history
    history2_path = output_dir / "test2_small_physics" / "training_history.json"
    with open(history2_path, 'w') as f:
        json.dump({
            'train_loss': [float(l['total']) if isinstance(l, dict) else float(l) for l in history2['train_loss']],
            'val_loss': [float(l['total']) if isinstance(l, dict) else float(l) for l in history2['val_loss']]
        }, f, indent=2)
    
    logger.info(f"\n📊 Test 2 Results:")
    logger.info(f"  Epochs trained: {len(history2['train_loss'])}")
    logger.info(f"  Final train loss: {history2['train_loss'][-1]['total']:.4f}")
    logger.info(f"  Final val loss: {history2['val_loss'][-1]['total']:.4f}")
    
    # Test 3: Normalize targets
    logger.info("\n" + "="*80)
    logger.info("🧪 TEST 3: Training with NORMALIZED targets (Z-score)")
    logger.info("="*80)
    
    # Z-score normalize targets
    y_mean = y_train_log.mean()
    y_std = y_train_log.std()
    
    y_train_norm = (y_train_log - y_mean) / y_std
    y_val_norm = (y_val_log - y_mean) / y_std
    
    logger.info(f"  Normalized targets:")
    logger.info(f"    Mean: {y_train_norm.mean():.4f}")
    logger.info(f"    Std: {y_train_norm.std():.4f}")
    logger.info(f"    Range: [{y_train_norm.min():.4f}, {y_train_norm.max():.4f}]")
    
    # Create new datasets with normalized targets
    train_dataset_norm = TensorDataset(
        torch.tensor(X_train_norm, dtype=torch.float32),
        torch.tensor(y_train_norm, dtype=torch.float32)
    )
    val_dataset_norm = TensorDataset(
        torch.tensor(X_val_norm, dtype=torch.float32),
        torch.tensor(y_val_norm, dtype=torch.float32)
    )
    
    train_loader_norm = DataLoader(train_dataset_norm, batch_size=16, shuffle=True)
    val_loader_norm = DataLoader(val_dataset_norm, batch_size=32, shuffle=False)
    
    config3 = PINNConfig(
        input_dim=976,
        hidden_dims=[256, 128, 64],
        predict_fu=False,
        predict_vd=True,
        predict_cl=False,
        dropout=0.2
    )
    
    model3 = PBPKPhysicsInformedNN(config3)
    trainer3 = PINNTrainer(model3, config3, save_dir=str(output_dir / "test3_normalized"))
    
    # No physics loss for this test
    trainer3.loss_fn.beta = 0.0
    trainer3.loss_fn.gamma = 0.0
    
    logger.info("Training with normalized targets (no physics loss)...")
    history3 = trainer3.train(
        train_loader=train_loader_norm,
        val_loader=val_loader_norm,
        epochs=50,
        early_stopping_patience=10
    )
    
    # Save history
    history3_path = output_dir / "test3_normalized" / "training_history.json"
    with open(history3_path, 'w') as f:
        json.dump({
            'train_loss': [float(l['total']) if isinstance(l, dict) else float(l) for l in history3['train_loss']],
            'val_loss': [float(l['total']) if isinstance(l, dict) else float(l) for l in history3['val_loss']]
        }, f, indent=2)
    
    logger.info(f"\n📊 Test 3 Results:")
    logger.info(f"  Epochs trained: {len(history3['train_loss'])}")
    logger.info(f"  Final train loss: {history3['train_loss'][-1]['total']:.4f}")
    logger.info(f"  Final val loss: {history3['val_loss'][-1]['total']:.4f}")
    
    # Summary
    logger.info("\n" + "="*80)
    logger.info("📊 COMPARATIVE SUMMARY")
    logger.info("="*80)
    
    logger.info(f"\nTest 1 (No physics):       epochs={len(history1['train_loss'])}, val_loss={history1['val_loss'][-1]['total']:.6f}")
    logger.info(f"Test 2 (Small physics):    epochs={len(history2['train_loss'])}, val_loss={history2['val_loss'][-1]['total']:.6f}")
    logger.info(f"Test 3 (Normalized):       epochs={len(history3['train_loss'])}, val_loss={history3['val_loss'][-1]['total']:.6f}")
    
    # Determine best approach
    best_test = min(
        [(1, history1['val_loss'][-1]['total']), 
         (2, history2['val_loss'][-1]['total']),
         (3, history3['val_loss'][-1]['total'])],
        key=lambda x: x[1]
    )
    
    logger.info(f"\n✅ Best approach: Test {best_test[0]} (val_loss={best_test[1]:.6f})")
    
    if best_test[0] == 1:
        logger.info("   → Recommendation: Remove physics loss for Vd")
    elif best_test[0] == 2:
        logger.info("   → Recommendation: Use very small physics loss (beta=0.01)")
    else:
        logger.info("   → Recommendation: Normalize targets before training")
    
    logger.info(f"\n💾 All results saved to: {output_dir}")


if __name__ == "__main__":
    main()

