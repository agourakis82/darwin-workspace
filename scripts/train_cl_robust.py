#!/usr/bin/env python3
"""
Robust CL Training Script

Implements robust configuration based on diagnostic findings:
- Huber loss (robust to outliers)
- log1p + Z-score normalization
- Small learning rate (5e-5)
- Gradient clipping (0.5)
- Very small physics loss weight (0.001)

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import numpy as np
import pandas as pd
from pathlib import Path
import json
import logging
import torch
from sklearn.preprocessing import StandardScaler

from darwin_pbpk.ml.pinn.pinn_core import PBPKPhysicsInformedNN, PINNConfig
from darwin_pbpk.ml.pinn.training_pipeline import PINNTrainer
from darwin_pbpk.ml.pinn.physics_loss import PhysicsLoss

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class CompositeTransform:
    """Composite transform: log1p + Z-score normalization"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.fitted = False
    
    def fit_transform(self, y):
        """Fit and transform training data"""
        # Step 1: log1p
        y_log = np.log1p(y)
        
        # Step 2: Z-score
        y_norm = self.scaler.fit_transform(y_log.reshape(-1, 1))
        self.fitted = True
        
        logger.info(f"  Fitted composite transform:")
        logger.info(f"    log1p(y) mean: {y_log.mean():.4f}, std: {y_log.std():.4f}")
        logger.info(f"    normalized mean: {y_norm.mean():.4f}, std: {y_norm.std():.4f}")
        
        return y_norm.reshape(-1, 1)
    
    def transform(self, y):
        """Transform validation/test data"""
        if not self.fitted:
            raise ValueError("Transform not fitted yet!")
        
        y_log = np.log1p(y)
        y_norm = self.scaler.transform(y_log.reshape(-1, 1))
        return y_norm.reshape(-1, 1)
    
    def inverse_transform(self, y_norm):
        """Inverse transform back to original scale"""
        y_log = self.scaler.inverse_transform(y_norm.reshape(-1, 1))
        y = np.expm1(y_log)  # Inverse of log1p
        return y.reshape(-1, 1)


def load_data():
    """Load training data"""
    logger.info("Loading data...")
    
    # Load embeddings
    X_train = np.load("data/encoded_REAL/train_embeddings_REAL.npy")
    X_val = np.load("data/encoded_REAL/val_embeddings_REAL.npy")
    
    # Load PK data
    y_train = pd.read_csv("data/processed/pk_train.csv")
    y_val = pd.read_csv("data/processed/pk_val.csv")
    
    logger.info(f"  X_train: {X_train.shape}")
    logger.info(f"  y_train: {y_train.shape}")
    
    return X_train, X_val, y_train, y_val


def train_cl_robust():
    """Train CL with robust configuration"""
    logger.info("="*80)
    logger.info("🔬 ROBUST CL TRAINING")
    logger.info("="*80)
    logger.info("\nConfiguration based on diagnostic findings:")
    logger.info("  - Huber loss (robust to high variance)")
    logger.info("  - log1p + Z-score normalization")
    logger.info("  - Learning rate: 5e-5 (20x smaller)")
    logger.info("  - Batch size: 8 (smaller for stability)")
    logger.info("  - Gradient clipping: 0.5")
    logger.info("  - Weight decay: 1e-5 (L2 regularization)")
    logger.info("  - Physics loss weight: 0.001 (10x smaller)")
    logger.info("  - Epochs: 150, Patience: 30\n")
    
    # Load data
    X_train, X_val, y_train, y_val = load_data()
    
    # Prepare CL target with composite transform
    logger.info("Applying composite transform to CL...")
    
    # Remove NaN values
    cl_train_mask = ~y_train['clearance'].isnull()
    cl_val_mask = ~y_val['clearance'].isnull()
    
    X_train_cl = X_train[cl_train_mask]
    X_val_cl = X_val[cl_val_mask]
    cl_train_raw = y_train.loc[cl_train_mask, 'clearance'].values
    cl_val_raw = y_val.loc[cl_val_mask, 'clearance'].values
    
    logger.info(f"  Train samples with CL: {len(cl_train_raw)} / {len(X_train)}")
    logger.info(f"  Val samples with CL: {len(cl_val_raw)} / {len(X_val)}")
    
    transform = CompositeTransform()
    cl_train_transformed = transform.fit_transform(cl_train_raw)
    cl_val_transformed = transform.transform(cl_val_raw)
    
    # Prepare targets dict
    y_train_targets = {'cl': cl_train_transformed}
    y_val_targets = {'cl': cl_val_transformed}
    
    # Configure model
    logger.info("\nConfiguring PINN model...")
    pinn_config = PINNConfig(
        input_dim=976,  # Update if needed
        hidden_dims=[256, 128, 64],
        dropout=0.2,
        predict_fu=False,
        predict_vd=False,
        predict_cl=True,
        loss_fn='huber',  # Use Huber loss
        huber_delta=1.0
    )
    
    # Create model
    model = PBPKPhysicsInformedNN(pinn_config)
    
    # Create save directory
    save_dir = Path("results/week3_robust/cl")
    save_dir.mkdir(parents=True, exist_ok=True)
    
    # Create trainer
    device = 'cuda:0' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Using device: {device}")
    
    trainer = PINNTrainer(
        model=model,
        config=pinn_config,
        save_dir=str(save_dir),
        device=device
    )
    
    # Override trainer settings for robust training
    logger.info("\nOverriding trainer settings...")
    
    # Set loss function with Huber
    trainer.loss_fn = PhysicsLoss(
        alpha=1.0,
        beta=0.001,  # 10x smaller than before
        gamma=0.001,
        loss_fn='huber',
        huber_delta=1.0
    )
    logger.info(f"  Loss weights: alpha=1.0, beta=0.001, gamma=0.001")
    logger.info(f"  Loss function: Huber (delta=1.0)")
    
    # Set optimizer with small LR and weight decay
    trainer.optimizer = torch.optim.Adam(
        model.parameters(),
        lr=5e-5,  # 20x smaller
        weight_decay=1e-5  # L2 regularization
    )
    logger.info(f"  Learning rate: 5e-5")
    logger.info(f"  Weight decay: 1e-5")
    
    # Set batch size
    batch_size = 8
    logger.info(f"  Batch size: {batch_size}")
    
    # Set gradient clipping
    gradient_clip_norm = 0.5
    logger.info(f"  Gradient clipping: {gradient_clip_norm}")
    
    # Create dataloaders
    logger.info("\nCreating data loaders...")
    from torch.utils.data import TensorDataset, DataLoader
    
    train_dataset = TensorDataset(
        torch.tensor(X_train_cl, dtype=torch.float32),
        torch.tensor(cl_train_transformed, dtype=torch.float32)
    )
    val_dataset = TensorDataset(
        torch.tensor(X_val_cl, dtype=torch.float32),
        torch.tensor(cl_val_transformed, dtype=torch.float32)
    )
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size * 2,
        shuffle=False
    )
    
    # Train
    logger.info("\n" + "="*80)
    logger.info("STARTING TRAINING")
    logger.info("="*80 + "\n")
    
    history = trainer.train(
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=150,
        early_stopping_patience=30
    )
    
    # Get best epoch metrics
    # Find best epoch (lowest val loss)
    val_losses_total = [v['total'] if isinstance(v, dict) else v for v in history['val_loss']]
    best_epoch = int(np.argmin(val_losses_total))
    val_metrics = history['val_metrics'][best_epoch]
    
    # Metrics are in transformed space - need to compute in original space
    logger.info("\n" + "="*80)
    logger.info("EVALUATING ON VALIDATION SET (ORIGINAL SCALE)")
    logger.info("="*80 + "\n")
    
    # Load best model
    best_model_path = save_dir / "best_model.pt"
    model.load_state_dict(torch.load(best_model_path, weights_only=False)['model_state_dict'])
    model.eval()
    
    # Predict on validation set
    with torch.no_grad():
        X_val_tensor = torch.FloatTensor(X_val_cl).to(device)
        predictions = model(X_val_tensor)
        cl_pred_transformed = predictions['cl'].cpu().numpy()
    
    # Inverse transform to original scale
    cl_pred_original = transform.inverse_transform(cl_pred_transformed)
    cl_true_original = cl_val_raw.reshape(-1, 1)
    
    # Compute metrics in original scale
    from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
    
    r2 = r2_score(cl_true_original, cl_pred_original)
    mae = mean_absolute_error(cl_true_original, cl_pred_original)
    rmse = np.sqrt(mean_squared_error(cl_true_original, cl_pred_original))
    
    logger.info("Validation Metrics (Original Scale):")
    logger.info(f"  R²:   {r2:.4f}")
    logger.info(f"  MAE:  {mae:.4f}")
    logger.info(f"  RMSE: {rmse:.4f}")
    
    # Check if passed threshold
    threshold = 0.30
    if r2 >= threshold:
        logger.info(f"\n✅ SUCCESS! R² = {r2:.4f} >= {threshold:.2f}")
    else:
        logger.warning(f"\n⚠️  Below threshold: R² = {r2:.4f} < {threshold:.2f}")
        logger.warning(f"   Improvement from -0.114: +{r2 + 0.114:.3f}")
    
    # Save results
    results = {
        'config': {
            'loss_fn': 'huber',
            'huber_delta': 1.0,
            'transform': 'log1p_zscore',
            'learning_rate': 5e-5,
            'batch_size': 8,
            'gradient_clip': 0.5,
            'weight_decay': 1e-5,
            'alpha': 1.0,
            'beta': 0.001,
            'gamma': 0.001,
            'epochs': 150,
            'patience': 30
        },
        'best_epoch': int(best_epoch),
        'metrics': {
            'r2': float(r2),
            'mae': float(mae),
            'rmse': float(rmse)
        },
        'history': {
            'train_loss': [float(l['total']) if isinstance(l, dict) else float(l) 
                          for l in history['train_loss']],
            'val_loss': [float(l['total']) if isinstance(l, dict) else float(l) 
                        for l in history['val_loss']]
        }
    }
    
    results_path = save_dir / "training_results.json"
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2, default=float)
    
    logger.info(f"\n💾 Results saved to: {results_path}")
    
    # Save transform for later use
    import pickle
    transform_path = save_dir / "composite_transform.pkl"
    with open(transform_path, 'wb') as f:
        pickle.dump(transform, f)
    logger.info(f"💾 Transform saved to: {transform_path}")
    
    logger.info("\n" + "="*80)
    logger.info("✅ ROBUST CL TRAINING COMPLETE")
    logger.info("="*80)
    
    return results


if __name__ == '__main__':
    train_cl_robust()

