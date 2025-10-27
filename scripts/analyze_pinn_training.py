#!/usr/bin/env python3
"""
Análise das Curvas de Treinamento PINN - Week 3 Debug

Investiga por que Vd e Clearance falharam enquanto fu teve sucesso parcial.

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
import json
from pathlib import Path
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (15, 10)
plt.rcParams['font.size'] = 10


def load_training_history(param_dir: Path):
    """Load training history for a parameter."""
    history_file = param_dir / "training_history.json"
    if not history_file.exists():
        logger.warning(f"No training history found at {history_file}")
        return None
    
    with open(history_file, 'r') as f:
        history = json.load(f)
    
    return history


def load_results(param_dir: Path):
    """Load final results for a parameter."""
    results_file = param_dir / "results.json"
    if not results_file.exists():
        return None
    
    with open(results_file, 'r') as f:
        results = json.load(f)
    
    return results


def analyze_single_parameter(param_name: str, results_dir: Path, ax_loss, ax_r2, ax_components):
    """Analyze training for a single parameter."""
    param_dir = results_dir / param_name
    
    # Load data
    history = load_training_history(param_dir)
    results = load_results(param_dir)
    
    if history is None:
        logger.warning(f"Skipping {param_name} - no data")
        return None
    
    logger.info(f"\n{'='*60}")
    logger.info(f"📊 ANÁLISE: {param_name.upper()}")
    logger.info(f"{'='*60}")
    
    # Extract epochs
    epochs = list(range(1, len(history['train_loss']) + 1))
    
    # Extract losses
    train_losses = history['train_loss']
    val_losses = history['val_loss']
    
    # Handle dict vs scalar losses
    if isinstance(train_losses[0], dict):
        train_total = [l['total'] for l in train_losses]
        train_data = [l.get('data', 0) for l in train_losses]
        train_physics = [l.get('physics', 0) for l in train_losses]
        train_boundary = [l.get('boundary', 0) for l in train_losses]
    else:
        train_total = train_losses
        train_data = [0] * len(train_losses)
        train_physics = [0] * len(train_losses)
        train_boundary = [0] * len(train_losses)
    
    if isinstance(val_losses[0], dict):
        val_total = [l['total'] for l in val_losses]
    else:
        val_total = val_losses
    
    # Extract R² scores (if available)
    r2_key = f"{param_name}_r2"
    if r2_key in history:
        train_r2 = history[r2_key]
    else:
        train_r2 = [0] * len(epochs)
    
    # Diagnostic info
    logger.info(f"  Epochs trained: {len(epochs)}")
    logger.info(f"  Best epoch: {results['best_epoch'] if results else 'N/A'}")
    logger.info(f"  Final R²: {results['r2']:.4f}" if results else "  Final R²: N/A")
    logger.info(f"  Train loss: {train_total[0]:.4f} → {train_total[-1]:.4f}")
    logger.info(f"  Val loss: {val_total[0]:.4f} → {val_total[-1]:.4f}")
    
    # Check for problems
    logger.info(f"\n  🔍 Diagnóstico:")
    
    # Problem 1: Early stopping too soon
    if len(epochs) < 10:
        logger.warning(f"  ⚠️  PROBLEMA: Parou muito cedo (epoch {len(epochs)})")
    
    # Problem 2: Val loss not decreasing
    if val_total[-1] >= val_total[0]:
        logger.warning(f"  ⚠️  PROBLEMA: Val loss não diminuiu")
    
    # Problem 3: Loss exploding
    if max(train_total) > 10 * train_total[0]:
        logger.warning(f"  ⚠️  PROBLEMA: Loss explodindo")
    
    # Problem 4: Val loss = 0 (suspicious)
    if val_total[-1] == 0:
        logger.warning(f"  ⚠️  PROBLEMA: Val loss = 0 (suspeito!)")
    
    # Problem 5: R² not improving
    if results and results['r2'] < 0:
        logger.warning(f"  ⚠️  PROBLEMA: R² negativo ({results['r2']:.4f})")
    
    # Problem 6: Physics loss dominating
    if max(train_physics) > max(train_data):
        logger.warning(f"  ⚠️  PROBLEMA: Physics loss dominando data loss")
        logger.info(f"      Max physics: {max(train_physics):.2f}")
        logger.info(f"      Max data: {max(train_data):.2f}")
    
    # Plot 1: Total loss curves
    color = {'fu': 'blue', 'vd': 'green', 'clearance': 'red'}[param_name]
    ax_loss.plot(epochs, train_total, '-', color=color, alpha=0.7, label=f'{param_name} train', linewidth=2)
    ax_loss.plot(epochs, val_total, '--', color=color, alpha=0.7, label=f'{param_name} val', linewidth=2)
    
    # Plot 2: R² evolution
    ax_r2.plot(epochs, train_r2, '-', color=color, alpha=0.7, label=f'{param_name}', linewidth=2)
    
    # Plot 3: Loss components (only if available)
    if max(train_data) > 0:
        ax_components.plot(epochs, train_data, '-', color=color, alpha=0.7, label=f'{param_name} data', linewidth=2)
        ax_components.plot(epochs, train_physics, '--', color=color, alpha=0.5, label=f'{param_name} physics', linewidth=1.5)
        ax_components.plot(epochs, train_boundary, ':', color=color, alpha=0.5, label=f'{param_name} boundary', linewidth=1.5)
    
    return {
        'param': param_name,
        'epochs': len(epochs),
        'final_train_loss': train_total[-1],
        'final_val_loss': val_total[-1],
        'final_r2': results['r2'] if results else None,
        'max_physics_loss': max(train_physics),
        'max_data_loss': max(train_data)
    }


def create_comparison_plots(results_dir: Path, output_dir: Path):
    """Create comprehensive comparison plots."""
    logger.info("\n" + "="*80)
    logger.info("📈 CRIANDO VISUALIZAÇÕES")
    logger.info("="*80)
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    ax_loss = axes[0, 0]
    ax_r2 = axes[0, 1]
    ax_components = axes[1, 0]
    ax_summary = axes[1, 1]
    
    # Analyze each parameter
    params = ['fu', 'vd', 'clearance']
    summaries = []
    
    for param in params:
        summary = analyze_single_parameter(param, results_dir, ax_loss, ax_r2, ax_components)
        if summary:
            summaries.append(summary)
    
    # Configure loss plot
    ax_loss.set_xlabel('Epoch')
    ax_loss.set_ylabel('Loss')
    ax_loss.set_title('Training & Validation Loss', fontsize=14, fontweight='bold')
    ax_loss.legend()
    ax_loss.grid(True, alpha=0.3)
    ax_loss.set_yscale('log')  # Log scale to see all curves
    
    # Configure R² plot
    ax_r2.set_xlabel('Epoch')
    ax_r2.set_ylabel('R² Score')
    ax_r2.set_title('R² Evolution During Training', fontsize=14, fontweight='bold')
    ax_r2.legend()
    ax_r2.grid(True, alpha=0.3)
    ax_r2.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    ax_r2.axhline(y=0.5, color='green', linestyle='--', alpha=0.3, label='Target (0.5)')
    
    # Configure components plot
    ax_components.set_xlabel('Epoch')
    ax_components.set_ylabel('Loss Component')
    ax_components.set_title('Loss Components Breakdown', fontsize=14, fontweight='bold')
    ax_components.legend()
    ax_components.grid(True, alpha=0.3)
    ax_components.set_yscale('log')
    
    # Create summary table
    ax_summary.axis('off')
    
    if summaries:
        # Create summary text
        summary_text = "📊 RESUMO DO TREINAMENTO\n\n"
        summary_text += f"{'Param':<12} {'Epochs':<8} {'Train Loss':<12} {'Val Loss':<12} {'R²':<8}\n"
        summary_text += "-" * 60 + "\n"
        
        for s in summaries:
            summary_text += f"{s['param']:<12} {s['epochs']:<8} "
            summary_text += f"{s['final_train_loss']:<12.4f} {s['final_val_loss']:<12.4f} "
            r2_str = f"{s['final_r2']:.4f}" if s['final_r2'] is not None else "N/A"
            summary_text += f"{r2_str:<8}\n"
        
        summary_text += "\n\n🔍 PROBLEMAS IDENTIFICADOS:\n\n"
        
        for s in summaries:
            if s['final_r2'] is not None and s['final_r2'] < 0:
                summary_text += f"❌ {s['param']}: R² negativo ({s['final_r2']:.4f})\n"
            
            if s['epochs'] < 10:
                summary_text += f"⚠️  {s['param']}: Parou muito cedo (epoch {s['epochs']})\n"
            
            if s['final_val_loss'] == 0:
                summary_text += f"⚠️  {s['param']}: Val loss = 0 (suspeito)\n"
            
            if s['max_physics_loss'] > s['max_data_loss'] and s['max_data_loss'] > 0:
                ratio = s['max_physics_loss'] / s['max_data_loss']
                summary_text += f"⚠️  {s['param']}: Physics loss dominando (ratio: {ratio:.1f}x)\n"
        
        ax_summary.text(0.05, 0.95, summary_text, 
                       transform=ax_summary.transAxes,
                       fontfamily='monospace',
                       fontsize=10,
                       verticalalignment='top')
    
    plt.tight_layout()
    
    # Save plot
    plot_path = output_dir / "training_analysis.png"
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    logger.info(f"\n✅ Plot salvo: {plot_path}")
    
    plt.close()
    
    return summaries


def analyze_data_statistics(results_dir: Path):
    """Analyze target data statistics to understand the problem."""
    logger.info("\n" + "="*80)
    logger.info("📊 ANÁLISE DE DADOS")
    logger.info("="*80)
    
    # Load processed data
    data_dir = Path("data/processed")
    
    for split in ['train', 'val']:
        csv_path = data_dir / f"pk_{split}.csv"
        if not csv_path.exists():
            continue
        
        df = pd.read_csv(csv_path)
        
        logger.info(f"\n{split.upper()} SET:")
        logger.info(f"  Total molecules: {len(df)}")
        
        for param in ['fu', 'vd', 'clearance']:
            if param in df.columns:
                values = df[param].dropna()
                logger.info(f"\n  {param.upper()}:")
                logger.info(f"    Count: {len(values)}")
                logger.info(f"    Mean: {values.mean():.4f}")
                logger.info(f"    Std: {values.std():.4f}")
                logger.info(f"    Min: {values.min():.4f}")
                logger.info(f"    Max: {values.max():.4f}")
                logger.info(f"    Median: {values.median():.4f}")
                
                # Check for outliers
                q1 = values.quantile(0.25)
                q3 = values.quantile(0.75)
                iqr = q3 - q1
                outliers = values[(values < q1 - 1.5*iqr) | (values > q3 + 1.5*iqr)]
                logger.info(f"    Outliers: {len(outliers)} ({100*len(outliers)/len(values):.1f}%)")


def generate_recommendations(summaries: list):
    """Generate actionable recommendations based on analysis."""
    logger.info("\n" + "="*80)
    logger.info("💡 RECOMENDAÇÕES")
    logger.info("="*80)
    
    recommendations = []
    
    for s in summaries:
        param = s['param']
        
        if s['final_val_loss'] == 0:
            recommendations.append(
                f"🔧 {param}: Val loss = 0 indica problema no cálculo. "
                f"Verificar se há NaN ou inf no validation loop."
            )
        
        if s['epochs'] < 10:
            recommendations.append(
                f"🔧 {param}: Early stopping muito agressivo. "
                f"Aumentar patience ou remover early stopping temporariamente."
            )
        
        if s['final_r2'] is not None and s['final_r2'] < 0:
            recommendations.append(
                f"🔧 {param}: R² negativo significa modelo pior que média. "
                f"Considerar simplificar arquitetura ou remover physics loss."
            )
        
        if s['max_physics_loss'] > s['max_data_loss'] * 2:
            recommendations.append(
                f"🔧 {param}: Physics loss dominando. "
                f"Reduzir peso beta (atualmente 0.1) para 0.01 ou 0.001."
            )
    
    if recommendations:
        for i, rec in enumerate(recommendations, 1):
            logger.info(f"\n{i}. {rec}")
    else:
        logger.info("\n✅ Nenhum problema crítico detectado!")
    
    return recommendations


def main():
    logger.info("="*80)
    logger.info("🔍 ANÁLISE DE CURVAS DE TREINAMENTO PINN")
    logger.info("="*80)
    
    # Paths
    results_dir = Path("results/pinn_full_dataset")
    output_dir = Path("analysis_results/pinn_training")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if not results_dir.exists():
        logger.error(f"❌ Results directory not found: {results_dir}")
        return
    
    # 1. Create comparison plots
    summaries = create_comparison_plots(results_dir, output_dir)
    
    # 2. Analyze data statistics
    analyze_data_statistics(results_dir)
    
    # 3. Generate recommendations
    recommendations = generate_recommendations(summaries)
    
    # 4. Save detailed report
    report = {
        'summaries': summaries,
        'recommendations': recommendations
    }
    
    report_path = output_dir / "analysis_report.json"
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    logger.info(f"\n✅ Relatório completo salvo: {report_path}")
    logger.info(f"\n📊 Análise completa em: {output_dir}")
    logger.info("\n" + "="*80)


if __name__ == "__main__":
    main()

