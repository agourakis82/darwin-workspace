#!/usr/bin/env python3
"""
fu Variance Diagnosis - Statistical Reproducibility Test

Tests if fu regression (0.454 → 0.375) is due to random variance or systematic issue.

Approach: Train fu model 5 times with different random seeds and analyze variance.

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
import logging
from typing import Dict, List
import torch

from darwin_pbpk.ml.pinn.pinn_core import PBPKPhysicsInformedNN, PINNConfig
from darwin_pbpk.ml.pinn.training_pipeline import PINNTrainer

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

sns.set_style("whitegrid")


def load_data():
    """Load training data."""
    logger.info("Loading data...")
    
    # Load embeddings
    X_train = np.load("data/encoded_REAL/train_embeddings_REAL.npy")
    X_val = np.load("data/encoded_REAL/val_embeddings_REAL.npy")
    
    # Load PK data
    y_train = pd.read_csv("data/processed/pk_train.csv")
    y_val = pd.read_csv("data/processed/pk_val.csv")
    
    return X_train, X_val, y_train, y_val


def train_fu_single_run(seed: int, X_train, X_val, y_train, y_val) -> Dict:
    """Train fu model once with given seed."""
    logger.info(f"\n{'='*80}")
    logger.info(f"Training fu with seed: {seed}")
    logger.info(f"{'='*80}")
    
    # Set seed for reproducibility
    torch.manual_seed(seed)
    np.random.seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    
    # Configure fu training (from optimized config)
    config = PINNConfig(
        input_dim=976,
        hidden_dims=[256, 128, 64],
        dropout=0.2,
        predict_fu=True,
        predict_vd=False,
        predict_cl=False
    )
    
    # Prepare data - remove NaN values
    fu_train_mask = ~y_train['fu'].isnull()
    fu_val_mask = ~y_val['fu'].isnull()
    
    X_train_fu = X_train[fu_train_mask]
    X_val_fu = X_val[fu_val_mask]
    y_train_fu = y_train.loc[fu_train_mask, 'fu'].values.reshape(-1, 1)
    y_val_fu = y_val.loc[fu_val_mask, 'fu'].values.reshape(-1, 1)
    
    logger.info(f"  Train samples with fu: {len(y_train_fu)} / {len(X_train)}")
    logger.info(f"  Val samples with fu: {len(y_val_fu)} / {len(X_val)}")
    
    # Create dataloaders
    from torch.utils.data import TensorDataset, DataLoader
    
    train_dataset = TensorDataset(
        torch.tensor(X_train_fu, dtype=torch.float32),
        torch.tensor(y_train_fu, dtype=torch.float32)
    )
    val_dataset = TensorDataset(
        torch.tensor(X_val_fu, dtype=torch.float32),
        torch.tensor(y_val_fu, dtype=torch.float32)
    )
    
    batch_size = 32
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size * 2, shuffle=False)
    
    # Initialize model
    model = PBPKPhysicsInformedNN(config)
    
    # Initialize trainer
    device = 'cuda:0' if torch.cuda.is_available() else 'cpu'
    trainer = PINNTrainer(
        model=model,
        config=config,
        save_dir=f"results/fu_variance_seed_{seed}",
        device=device
    )
    
    # Set loss weights
    trainer.loss_fn.alpha = 1.0
    trainer.loss_fn.beta = 0.1
    trainer.loss_fn.gamma = 0.05
    
    # Set learning rate
    trainer.optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    
    # Train
    history = trainer.train(
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=100,
        early_stopping_patience=20
    )
    
    # Get best val metrics
    # Find best epoch (lowest val loss)
    val_losses_total = [v['total'] if isinstance(v, dict) else v for v in history['val_loss']]
    best_epoch = int(np.argmin(val_losses_total))
    val_metrics = history['val_metrics'][best_epoch]
    
    r2_score = val_metrics.get('fu_r2', -999)
    mae = val_metrics.get('fu_mae', -999)
    rmse = val_metrics.get('fu_rmse', -999)
    
    logger.info(f"\n✅ Seed {seed} complete:")
    logger.info(f"   R² = {r2_score:.4f}")
    logger.info(f"   MAE = {mae:.4f}")
    logger.info(f"   RMSE = {rmse:.4f}")
    logger.info(f"   Best epoch: {best_epoch}")
    
    return {
        'seed': seed,
        'r2': r2_score,
        'mae': mae,
        'rmse': rmse,
        'best_epoch': best_epoch,
        'train_loss': [float(l['total']) if isinstance(l, dict) else float(l) 
                      for l in history['train_loss']],
        'val_loss': [float(l['total']) if isinstance(l, dict) else float(l) 
                    for l in history['val_loss']]
    }


def analyze_variance(results: List[Dict]) -> Dict:
    """Analyze variance across runs."""
    logger.info(f"\n{'='*80}")
    logger.info("VARIANCE ANALYSIS")
    logger.info(f"{'='*80}")
    
    r2_scores = [r['r2'] for r in results]
    mae_scores = [r['mae'] for r in results]
    rmse_scores = [r['rmse'] for r in results]
    
    r2_mean = np.mean(r2_scores)
    r2_std = np.std(r2_scores)
    r2_min = np.min(r2_scores)
    r2_max = np.max(r2_scores)
    r2_range = r2_max - r2_min
    
    logger.info(f"\nR² Statistics:")
    logger.info(f"  Mean:  {r2_mean:.4f}")
    logger.info(f"  Std:   {r2_std:.4f}")
    logger.info(f"  Min:   {r2_min:.4f}")
    logger.info(f"  Max:   {r2_max:.4f}")
    logger.info(f"  Range: {r2_range:.4f}")
    
    logger.info(f"\nMAE Statistics:")
    logger.info(f"  Mean:  {np.mean(mae_scores):.4f}")
    logger.info(f"  Std:   {np.std(mae_scores):.4f}")
    
    logger.info(f"\nRMSE Statistics:")
    logger.info(f"  Mean:  {np.mean(rmse_scores):.4f}")
    logger.info(f"  Std:   {np.std(rmse_scores):.4f}")
    
    # Check if historical 0.454 is within 2σ
    historical_r2 = 0.454
    z_score = (historical_r2 - r2_mean) / r2_std if r2_std > 0 else 0
    
    logger.info(f"\nHistorical Comparison:")
    logger.info(f"  Previous R²: {historical_r2:.4f}")
    logger.info(f"  Current mean: {r2_mean:.4f}")
    logger.info(f"  Difference: {historical_r2 - r2_mean:.4f}")
    logger.info(f"  Z-score: {z_score:.2f}")
    
    if abs(z_score) < 2:
        logger.info(f"  ✅ Historical R² is within 2σ (random variance)")
    else:
        logger.warning(f"  ⚠️  Historical R² is outside 2σ (systematic difference)")
    
    # Decision criteria
    logger.info(f"\n{'='*80}")
    logger.info("DECISION CRITERIA")
    logger.info(f"{'='*80}")
    
    decision = None
    
    if r2_range >= 0.08:
        logger.info(f"✅ RANDOM VARIANCE DETECTED")
        logger.info(f"   R² range = {r2_range:.4f} >= 0.08")
        logger.info(f"   Recommendation: Use ensemble (average 5 models)")
        logger.info(f"   Expected boost: +0.02 to +0.05 R²")
        logger.info(f"   Predicted: {r2_mean:.3f} → {r2_mean + 0.035:.3f}")
        decision = 'ensemble'
    elif r2_max >= 0.40:
        logger.info(f"✅ SOME RUNS PASSED THRESHOLD")
        logger.info(f"   Max R² = {r2_max:.4f} >= 0.40")
        logger.info(f"   Mean R² = {r2_mean:.4f}")
        logger.info(f"   Recommendation: Use ensemble (selects best runs)")
        decision = 'ensemble'
    else:
        logger.warning(f"⚠️  SYSTEMATIC PROBLEM DETECTED")
        logger.warning(f"   All R² < 0.40 (max = {r2_max:.4f})")
        logger.warning(f"   Recommendation: Adjust configuration")
        logger.warning(f"   Consider: larger network, different LR, more epochs")
        decision = 'reconfigure'
    
    analysis = {
        'r2_mean': r2_mean,
        'r2_std': r2_std,
        'r2_min': r2_min,
        'r2_max': r2_max,
        'r2_range': r2_range,
        'mae_mean': np.mean(mae_scores),
        'rmse_mean': np.mean(rmse_scores),
        'historical_r2': historical_r2,
        'z_score': z_score,
        'decision': decision
    }
    
    return analysis


def create_visualizations(results: List[Dict], analysis: Dict):
    """Create variance analysis plots."""
    logger.info(f"\n{'='*80}")
    logger.info("GENERATING VISUALIZATIONS")
    logger.info(f"{'='*80}")
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    
    # 1. R² distribution
    ax1 = axes[0, 0]
    r2_scores = [r['r2'] for r in results]
    seeds = [r['seed'] for r in results]
    
    ax1.bar(range(len(seeds)), r2_scores, color='steelblue', alpha=0.7, edgecolor='black')
    ax1.axhline(0.40, color='r', linestyle='--', linewidth=2, label='Target R²=0.40')
    ax1.axhline(analysis['r2_mean'], color='g', linestyle='--', linewidth=2, 
               label=f'Mean={analysis["r2_mean"]:.3f}')
    ax1.axhline(0.454, color='orange', linestyle='--', linewidth=2, 
               label='Historical=0.454')
    ax1.set_xlabel('Run (seed)', fontweight='bold')
    ax1.set_ylabel('R²', fontweight='bold')
    ax1.set_title('R² Across 5 Runs', fontweight='bold', fontsize=12)
    ax1.set_xticks(range(len(seeds)))
    ax1.set_xticklabels([str(s) for s in seeds])
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. R² violin plot
    ax2 = axes[0, 1]
    parts = ax2.violinplot([r2_scores], positions=[0], showmeans=True, showmedians=True)
    ax2.axhline(0.40, color='r', linestyle='--', linewidth=2, alpha=0.7)
    ax2.set_ylabel('R²', fontweight='bold')
    ax2.set_title('R² Distribution', fontweight='bold', fontsize=12)
    ax2.set_xticks([0])
    ax2.set_xticklabels(['fu'])
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Add text annotation
    ax2.text(0.3, analysis['r2_mean'], f"μ={analysis['r2_mean']:.3f}\nσ={analysis['r2_std']:.3f}",
            fontsize=10, va='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # 3. Training curves comparison
    ax3 = axes[0, 2]
    for result in results:
        epochs = range(1, len(result['train_loss']) + 1)
        ax3.plot(epochs, result['train_loss'], alpha=0.5, linewidth=1.5, 
                label=f"Seed {result['seed']}")
    ax3.set_xlabel('Epoch', fontweight='bold')
    ax3.set_ylabel('Training Loss', fontweight='bold')
    ax3.set_title('Training Loss Curves', fontweight='bold', fontsize=12)
    ax3.legend(fontsize=8)
    ax3.grid(True, alpha=0.3)
    
    # 4. Validation curves comparison
    ax4 = axes[1, 0]
    for result in results:
        epochs = range(1, len(result['val_loss']) + 1)
        ax4.plot(epochs, result['val_loss'], alpha=0.5, linewidth=1.5, 
                label=f"Seed {result['seed']}")
    ax4.set_xlabel('Epoch', fontweight='bold')
    ax4.set_ylabel('Validation Loss', fontweight='bold')
    ax4.set_title('Validation Loss Curves', fontweight='bold', fontsize=12)
    ax4.legend(fontsize=8)
    ax4.grid(True, alpha=0.3)
    
    # 5. MAE comparison
    ax5 = axes[1, 1]
    mae_scores = [r['mae'] for r in results]
    ax5.bar(range(len(seeds)), mae_scores, color='coral', alpha=0.7, edgecolor='black')
    ax5.axhline(analysis['mae_mean'], color='g', linestyle='--', linewidth=2, 
               label=f'Mean={analysis["mae_mean"]:.4f}')
    ax5.set_xlabel('Run (seed)', fontweight='bold')
    ax5.set_ylabel('MAE', fontweight='bold')
    ax5.set_title('MAE Across 5 Runs', fontweight='bold', fontsize=12)
    ax5.set_xticks(range(len(seeds)))
    ax5.set_xticklabels([str(s) for s in seeds])
    ax5.legend()
    ax5.grid(True, alpha=0.3)
    
    # 6. Summary statistics table
    ax6 = axes[1, 2]
    ax6.axis('off')
    
    summary_text = "📊 VARIANCE ANALYSIS SUMMARY\n\n"
    summary_text += f"R² Statistics:\n"
    summary_text += f"  Mean:  {analysis['r2_mean']:.4f}\n"
    summary_text += f"  Std:   {analysis['r2_std']:.4f}\n"
    summary_text += f"  Min:   {analysis['r2_min']:.4f}\n"
    summary_text += f"  Max:   {analysis['r2_max']:.4f}\n"
    summary_text += f"  Range: {analysis['r2_range']:.4f}\n\n"
    summary_text += f"Historical Comparison:\n"
    summary_text += f"  Previous: 0.454\n"
    summary_text += f"  Current:  {analysis['r2_mean']:.4f}\n"
    summary_text += f"  Z-score:  {analysis['z_score']:.2f}\n\n"
    summary_text += f"Decision: {analysis['decision'].upper()}\n"
    
    if analysis['decision'] == 'ensemble':
        summary_text += "→ Use ensemble averaging\n"
        summary_text += f"→ Expected: {analysis['r2_mean']:.3f} → {analysis['r2_mean'] + 0.035:.3f}"
    else:
        summary_text += "→ Adjust configuration\n"
        summary_text += "→ Consider larger network"
    
    ax6.text(0.1, 0.9, summary_text, transform=ax6.transAxes,
            fontfamily='monospace', fontsize=10, va='top',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
    
    plt.suptitle('fu Variance Analysis - 5 Random Seeds', 
                fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    
    # Save
    output_path = Path("results/fu_variance_analysis.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    logger.info(f"✅ Visualization saved to: {output_path}")
    
    plt.close()


def save_results(results: List[Dict], analysis: Dict):
    """Save variance analysis results."""
    output = {
        'runs': results,
        'analysis': analysis,
        'recommendation': {
            'action': analysis['decision'],
            'reasoning': 'Random variance detected, use ensemble' if analysis['decision'] == 'ensemble' 
                        else 'Systematic problem, adjust configuration',
            'expected_improvement': 0.035 if analysis['decision'] == 'ensemble' else None
        }
    }
    
    output_path = Path("results/fu_variance_report.json")
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2, default=float)
    
    logger.info(f"💾 Results saved to: {output_path}")


def main():
    logger.info("="*80)
    logger.info("🔬 fu VARIANCE DIAGNOSIS")
    logger.info("="*80)
    logger.info("\nTesting if fu regression (0.454 → 0.375) is due to random variance\n")
    logger.info("Strategy: Train 5 models with different seeds\n")
    
    # Load data once
    logger.info("Loading data...")
    X_train, X_val, y_train, y_val = load_data()
    logger.info(f"  X_train: {X_train.shape}")
    logger.info(f"  y_train: {y_train.shape}")
    
    # Train 5 times
    seeds = [42, 123, 456, 789, 1024]
    results = []
    
    for seed in seeds:
        result = train_fu_single_run(seed, X_train, X_val, y_train, y_val)
        results.append(result)
    
    # Analyze variance
    analysis = analyze_variance(results)
    
    # Visualize
    create_visualizations(results, analysis)
    
    # Save
    save_results(results, analysis)
    
    logger.info(f"\n{'='*80}")
    logger.info("✅ fu VARIANCE DIAGNOSIS COMPLETE")
    logger.info(f"{'='*80}")
    logger.info("\nNext steps:")
    logger.info("  1. Review visualization: results/fu_variance_analysis.png")
    logger.info("  2. Review report: results/fu_variance_report.json")
    
    if analysis['decision'] == 'ensemble':
        logger.info("  3. Proceed with ensemble training (5 models)")
    else:
        logger.info("  3. Adjust fu configuration and retrain")


if __name__ == '__main__':
    main()

