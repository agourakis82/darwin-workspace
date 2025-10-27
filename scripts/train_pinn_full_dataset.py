#!/usr/bin/env python3
"""
Train PINN on FULL Dataset (3,181 molecules) - Week 3

Trains PINN models for fu, Vd, and CL using REAL multimodal embeddings (976 dim).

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
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

from darwin_pbpk.ml.pinn.pinn_core import PBPKPhysicsInformedNN, PINNConfig
from darwin_pbpk.ml.pinn.training_pipeline import PINNTrainer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def normalize_embeddings(embeddings, mean=None, std=None):
    """Z-score normalization for embeddings."""
    if mean is None:
        mean = embeddings.mean(axis=0)
        std = embeddings.std(axis=0)
        std[std == 0] = 1.0  # Prevent division by zero
    
    normalized = (embeddings - mean) / std
    return normalized, mean, std


def load_data(encoded_dir: Path, processed_dir: Path, split: str):
    """Load embeddings and targets for a split."""
    # Load embeddings
    emb_path = encoded_dir / f"{split}_embeddings_REAL.npy"
    embeddings = np.load(emb_path)
    
    # Load targets
    csv_path = processed_dir / f"pk_{split}.csv"
    df = pd.read_csv(csv_path)
    
    # Extract targets (use lowercase column names)
    targets = df[['fu', 'vd', 'clearance']].values.astype(np.float32)
    
    logger.info(f"  {split.upper()}: {len(embeddings)} samples, {embeddings.shape[1]} dims")
    logger.info(f"           Targets shape: {targets.shape}")
    
    return embeddings, targets, df


def train_single_param(
    param_name: str,
    param_idx: int,
    train_emb: np.ndarray,
    train_tgt: np.ndarray,
    val_emb: np.ndarray,
    val_tgt: np.ndarray,
    emb_mean: np.ndarray,
    emb_std: np.ndarray,
    output_dir: Path,
    epochs: int = 100
):
    """Train PINN for a single PK parameter."""
    logger.info("\n" + "="*80)
    logger.info(f"TRAINING PINN: {param_name.upper()}")
    logger.info("="*80)
    
    # Filter samples with valid targets
    train_mask = ~np.isnan(train_tgt[:, param_idx])
    val_mask = ~np.isnan(val_tgt[:, param_idx])
    
    if train_mask.sum() == 0 or val_mask.sum() == 0:
        logger.warning(f"⚠️  No valid data for {param_name}, skipping...")
        return None
    
    X_train = train_emb[train_mask]
    y_train = train_tgt[train_mask, param_idx:param_idx+1]  # Keep 2D
    X_val = val_emb[val_mask]
    y_val = val_tgt[val_mask, param_idx:param_idx+1]
    
    logger.info(f"  Train samples: {len(X_train)} (from {len(train_emb)})")
    logger.info(f"  Val samples:   {len(X_val)} (from {len(val_emb)})")
    
    # Handle NaN in targets (fill with median)
    if np.isnan(y_train).any():
        median = np.nanmedian(y_train)
        y_train = np.nan_to_num(y_train, nan=median)
        logger.info(f"  Filled {np.isnan(y_train).sum()} NaN values with median: {median:.3f}")
    
    # Log transformation for Vd and Clearance
    if param_name in ['vd', 'clearance']:
        y_train = np.log1p(y_train)
        y_val = np.log1p(y_val)
        logger.info(f"  Applied log1p transformation")
    
    # Create PyTorch datasets
    train_dataset = TensorDataset(
        torch.tensor(X_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32)
    )
    val_dataset = TensorDataset(
        torch.tensor(X_val, dtype=torch.float32),
        torch.tensor(y_val, dtype=torch.float32)
    )
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=64, shuffle=False)
    
    # Configure PINN
    config = PINNConfig(
        input_dim=976,
        hidden_dims=[256, 128, 64],
        predict_fu=(param_name == 'fu'),
        predict_vd=(param_name == 'vd'),
        predict_cl=(param_name == 'clearance'),
        dropout=0.2
    )
    
    # Initialize model and trainer
    model = PBPKPhysicsInformedNN(config)
    
    param_dir = output_dir / param_name
    param_dir.mkdir(parents=True, exist_ok=True)
    
    trainer = PINNTrainer(
        model=model,
        config=config,
        save_dir=str(param_dir)
    )
    
    # Train
    logger.info(f"\n🚀 Starting training...")
    try:
        history = trainer.train(
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=epochs,
            early_stopping_patience=20
        )
        
        logger.info(f"✅ Training complete!")
        # Extract total val losses
        val_losses_total = [vl['total'] if isinstance(vl, dict) else vl for vl in history['val_loss']]
        logger.info(f"   Best val loss: {min(val_losses_total):.4f}")
        logger.info(f"   Best epoch: {val_losses_total.index(min(val_losses_total)) + 1}")
        
        # Load best model and evaluate (it's already in the right directory)
        best_model_path = param_dir / "best_model.pt"
        if best_model_path.exists():
            # Just use the relative filename since trainer already knows the save_dir
            trainer.load_checkpoint("best_model.pt")
            
            # Get predictions
            model.eval()
            with torch.no_grad():
                val_inputs = torch.tensor(X_val, dtype=torch.float32).to(trainer.device)
                val_outputs = model(val_inputs)
                
                # Extract correct prediction
                if param_name == 'fu':
                    y_pred = val_outputs['fu'].cpu().numpy()
                elif param_name == 'vd':
                    y_pred = val_outputs['vd'].cpu().numpy()
                else:
                    y_pred = val_outputs['cl'].cpu().numpy()
            
            # Inverse transform if needed
            if param_name in ['vd', 'clearance']:
                y_pred = np.expm1(y_pred)
                y_val_orig = np.expm1(y_val)
            else:
                y_val_orig = y_val
            
            # Compute metrics
            r2 = r2_score(y_val_orig, y_pred)
            mae = mean_absolute_error(y_val_orig, y_pred)
            rmse = np.sqrt(mean_squared_error(y_val_orig, y_pred))
            
            logger.info(f"\n📊 Validation Metrics:")
            logger.info(f"   R²:   {r2:.4f}")
            logger.info(f"   MAE:  {mae:.4f}")
            logger.info(f"   RMSE: {rmse:.4f}")
            
            # Extract total val losses
            val_losses_total = [vl['total'] if isinstance(vl, dict) else vl for vl in history['val_loss']]
            
            results = {
                'param': param_name,
                'train_samples': int(len(X_train)),
                'val_samples': int(len(X_val)),
                'best_val_loss': float(min(val_losses_total)),
                'best_epoch': int(val_losses_total.index(min(val_losses_total)) + 1),
                'r2': float(r2),
                'mae': float(mae),
                'rmse': float(rmse)
            }
            
            # Save results
            results_path = param_dir / "results.json"
            with open(results_path, 'w') as f:
                json.dump(results, f, indent=2)
            
            # Save training history for analysis
            history_path = param_dir / "training_history.json"
            # Convert history to JSON-serializable format
            history_serializable = {
                'train_loss': [],
                'val_loss': [],
                'val_metrics': []
            }
            
            # Convert dict losses to serializable format
            for train_loss in history['train_loss']:
                if isinstance(train_loss, dict):
                    history_serializable['train_loss'].append({k: float(v) for k, v in train_loss.items()})
                else:
                    history_serializable['train_loss'].append(float(train_loss))
            
            for val_loss in history['val_loss']:
                if isinstance(val_loss, dict):
                    history_serializable['val_loss'].append({k: float(v) for k, v in val_loss.items()})
                else:
                    history_serializable['val_loss'].append(float(val_loss))
            
            # Add R² to history for easy access
            param_key = f"{param_name}_r2"
            for val_metrics in history['val_metrics']:
                if val_metrics and param_key in val_metrics:
                    history_serializable['val_metrics'].append({
                        param_key: float(val_metrics[param_key])
                    })
                else:
                    history_serializable['val_metrics'].append({})
            
            with open(history_path, 'w') as f:
                json.dump(history_serializable, f, indent=2)
            
            logger.info(f"  Saved training history to {history_path}")
            
            return results
        else:
            logger.error(f"❌ Best model not found: {best_model_path}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def compute_baseline_metrics(y_true, y_pred, param_name):
    """Compute baseline metrics (mean predictor)."""
    y_mean = np.mean(y_true)
    y_pred_baseline = np.full_like(y_true, y_mean)
    
    r2 = r2_score(y_true, y_pred_baseline)
    mae = mean_absolute_error(y_true, y_pred_baseline)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred_baseline))
    
    return {
        'r2': float(r2),
        'mae': float(mae),
        'rmse': float(rmse)
    }


def main():
    logger.info("="*80)
    logger.info("WEEK 3: TRAIN PINN ON FULL DATASET (3,181 MOLECULES)")
    logger.info("="*80)
    
    # Paths
    encoded_dir = Path("data/encoded_REAL")
    processed_dir = Path("data/processed")
    output_dir = Path("results/pinn_full_dataset")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load data
    logger.info("\n📂 Loading data...")
    train_emb, train_tgt, train_df = load_data(encoded_dir, processed_dir, 'train')
    val_emb, val_tgt, val_df = load_data(encoded_dir, processed_dir, 'val')
    test_emb, test_tgt, test_df = load_data(encoded_dir, processed_dir, 'test')
    
    # Normalize embeddings (using train statistics)
    logger.info("\n🔧 Normalizing embeddings...")
    train_emb_norm, emb_mean, emb_std = normalize_embeddings(train_emb)
    val_emb_norm, _, _ = normalize_embeddings(val_emb, emb_mean, emb_std)
    test_emb_norm, _, _ = normalize_embeddings(test_emb, emb_mean, emb_std)
    
    # Save normalization stats
    np.save(output_dir / "embedding_mean.npy", emb_mean)
    np.save(output_dir / "embedding_std.npy", emb_std)
    logger.info(f"  Saved normalization stats to {output_dir}")
    
    # Train models for each parameter
    params = [
        ('fu', 0),
        ('vd', 1),
        ('clearance', 2)
    ]
    
    all_results = []
    
    for param_name, param_idx in params:
        results = train_single_param(
            param_name=param_name,
            param_idx=param_idx,
            train_emb=train_emb_norm,
            train_tgt=train_tgt,
            val_emb=val_emb_norm,
            val_tgt=val_tgt,
            emb_mean=emb_mean,
            emb_std=emb_std,
            output_dir=output_dir,
            epochs=100
        )
        
        if results:
            all_results.append(results)
    
    # Generate summary report
    logger.info("\n" + "="*80)
    logger.info("📊 TRAINING SUMMARY")
    logger.info("="*80)
    
    summary = {
        'timestamp': datetime.now().isoformat(),
        'dataset': {
            'train_samples': int(len(train_emb)),
            'val_samples': int(len(val_emb)),
            'test_samples': int(len(test_emb)),
            'total_samples': int(len(train_emb) + len(val_emb) + len(test_emb)),
            'embedding_dim': int(train_emb.shape[1])
        },
        'results': all_results
    }
    
    summary_path = output_dir / "training_summary.json"
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    
    logger.info(f"\n✅ Training complete!")
    logger.info(f"   Total models trained: {len(all_results)}/3")
    logger.info(f"   Results saved to: {output_dir}")
    
    # Print summary table
    logger.info("\n📋 Results Summary:")
    logger.info("-" * 80)
    logger.info(f"{'Parameter':<12} {'Train':<8} {'Val':<8} {'R²':<8} {'MAE':<10} {'RMSE':<10}")
    logger.info("-" * 80)
    for r in all_results:
        logger.info(
            f"{r['param']:<12} {r['train_samples']:<8} {r['val_samples']:<8} "
            f"{r['r2']:<8.4f} {r['mae']:<10.4f} {r['rmse']:<10.4f}"
        )
    logger.info("-" * 80)
    
    logger.info("\n🎯 Next steps:")
    logger.info("  1. Review results in results/pinn_full_dataset/")
    logger.info("  2. Evaluate on test set")
    logger.info("  3. Compare with baseline models")
    logger.info("  4. Proceed to Week 4: Validation on 62 drugs")


if __name__ == "__main__":
    main()

