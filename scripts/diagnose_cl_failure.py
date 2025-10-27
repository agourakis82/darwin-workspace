#!/usr/bin/env python3
"""
CL Failure Diagnosis - Systematic Analysis

Investigates why clearance (CL) training failed catastrophically (R² = -0.11, stopped epoch 3).

Hypotheses tested:
1. Outliers dominating MSE loss (70% probability)
2. Learning rate too high causing divergence (20%)
3. Physics loss weight still too high (10%)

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
from scipy import stats
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (18, 12)


def load_cl_data():
    """Load clearance data from all splits."""
    data_dir = Path("data/processed")
    
    data = {}
    for split in ['train', 'val', 'test']:
        csv_path = data_dir / f"pk_{split}.csv"
        df = pd.read_csv(csv_path)
        data[split] = df['clearance'].dropna()
    
    return data


def analyze_raw_statistics(cl_data):
    """Analyze raw clearance statistics."""
    logger.info("\n" + "="*80)
    logger.info("1. RAW STATISTICS ANALYSIS")
    logger.info("="*80)
    
    # Combine all data
    all_cl = pd.concat([cl_data[split] for split in cl_data.keys()])
    
    stats_dict = {
        'n': len(all_cl),
        'mean': all_cl.mean(),
        'std': all_cl.std(),
        'median': all_cl.median(),
        'min': all_cl.min(),
        'max': all_cl.max(),
        'cv': all_cl.std() / all_cl.mean(),
        'range_ratio': all_cl.max() / all_cl.min()
    }
    
    logger.info(f"N samples:           {stats_dict['n']}")
    logger.info(f"Mean:                {stats_dict['mean']:.2f} mL/min")
    logger.info(f"Std:                 {stats_dict['std']:.2f} mL/min")
    logger.info(f"Median:              {stats_dict['median']:.2f} mL/min")
    logger.info(f"Min:                 {stats_dict['min']:.2f} mL/min")
    logger.info(f"Max:                 {stats_dict['max']:.2f} mL/min")
    logger.info(f"Coefficient of Var:  {stats_dict['cv']:.2f}")
    logger.info(f"Range ratio (max/min): {stats_dict['range_ratio']:.1f}x")
    
    if stats_dict['cv'] > 1.0:
        logger.warning("⚠️  CV > 1.0 indicates VERY HIGH variance!")
    
    return stats_dict, all_cl


def analyze_log_transformed(all_cl):
    """Analyze log-transformed clearance."""
    logger.info("\n" + "="*80)
    logger.info("2. LOG-TRANSFORMED STATISTICS")
    logger.info("="*80)
    
    cl_log = np.log1p(all_cl)
    
    log_stats = {
        'mean': cl_log.mean(),
        'std': cl_log.std(),
        'skewness': stats.skew(cl_log),
        'kurtosis': stats.kurtosis(cl_log)
    }
    
    logger.info(f"Mean(log):      {log_stats['mean']:.3f}")
    logger.info(f"Std(log):       {log_stats['std']:.3f}")
    logger.info(f"Skewness(log):  {log_stats['skewness']:.3f}")
    logger.info(f"Kurtosis(log):  {log_stats['kurtosis']:.3f}")
    
    if abs(log_stats['skewness']) < 0.5:
        logger.info("✅ Log transform makes distribution nearly symmetric")
    else:
        logger.warning(f"⚠️  Even after log, skewness = {log_stats['skewness']:.3f}")
    
    return log_stats, cl_log


def detect_outliers(all_cl):
    """Detect outliers using multiple methods."""
    logger.info("\n" + "="*80)
    logger.info("3. OUTLIER DETECTION")
    logger.info("="*80)
    
    # IQR method
    Q1, Q3 = all_cl.quantile([0.25, 0.75])
    IQR = Q3 - Q1
    lower_fence = Q1 - 1.5 * IQR
    upper_fence = Q3 + 1.5 * IQR
    
    iqr_outliers = all_cl[(all_cl < lower_fence) | (all_cl > upper_fence)]
    
    logger.info(f"\nIQR Method:")
    logger.info(f"  Q1 = {Q1:.2f}, Q3 = {Q3:.2f}, IQR = {IQR:.2f}")
    logger.info(f"  Lower fence: {lower_fence:.2f}")
    logger.info(f"  Upper fence: {upper_fence:.2f}")
    logger.info(f"  N outliers: {len(iqr_outliers)} ({100*len(iqr_outliers)/len(all_cl):.1f}%)")
    
    if len(iqr_outliers) > 0:
        logger.info(f"  Outlier values: {sorted(iqr_outliers.values)[:10]}...")  # Show first 10
    
    # Z-score method
    cl_zscore = (all_cl - all_cl.mean()) / all_cl.std()
    extreme_values = all_cl[np.abs(cl_zscore) > 3]
    
    logger.info(f"\nZ-score Method (|Z| > 3):")
    logger.info(f"  N extreme: {len(extreme_values)} ({100*len(extreme_values)/len(all_cl):.1f}%)")
    logger.info(f"  Max |Z|: {np.abs(cl_zscore).max():.2f}")
    
    if len(extreme_values) > 0:
        logger.info(f"  Extreme values: {sorted(extreme_values.values)}")
    
    outlier_info = {
        'iqr_outliers': len(iqr_outliers),
        'iqr_pct': 100 * len(iqr_outliers) / len(all_cl),
        'zscore_extreme': len(extreme_values),
        'zscore_pct': 100 * len(extreme_values) / len(all_cl),
        'max_zscore': np.abs(cl_zscore).max()
    }
    
    return outlier_info, iqr_outliers, extreme_values


def analyze_split_distribution(cl_data):
    """Compare distribution across train/val/test splits."""
    logger.info("\n" + "="*80)
    logger.info("4. SPLIT COMPARISON")
    logger.info("="*80)
    
    split_stats = {}
    for split, data in cl_data.items():
        split_stats[split] = {
            'n': len(data),
            'mean': data.mean(),
            'std': data.std(),
            'median': data.median(),
            'min': data.min(),
            'max': data.max()
        }
        
        logger.info(f"\n{split.upper()}:")
        logger.info(f"  N:      {split_stats[split]['n']}")
        logger.info(f"  Mean:   {split_stats[split]['mean']:.2f}")
        logger.info(f"  Std:    {split_stats[split]['std']:.2f}")
        logger.info(f"  Median: {split_stats[split]['median']:.2f}")
        logger.info(f"  Range:  [{split_stats[split]['min']:.2f}, {split_stats[split]['max']:.2f}]")
    
    # Kruskal-Wallis test
    h_stat, p_value = stats.kruskal(*[cl_data[s] for s in cl_data.keys()])
    logger.info(f"\nKruskal-Wallis Test:")
    logger.info(f"  H-statistic: {h_stat:.4f}")
    logger.info(f"  p-value: {p_value:.4e}")
    
    if p_value > 0.05:
        logger.info("  ✅ Splits are statistically similar (p > 0.05)")
    else:
        logger.warning("  ⚠️  Splits are significantly different (p < 0.05)")
    
    return split_stats


def analyze_training_history():
    """Analyze training history from failed CL training."""
    logger.info("\n" + "="*80)
    logger.info("5. TRAINING HISTORY ANALYSIS")
    logger.info("="*80)
    
    history_path = Path("results/week3_optimized/cl/training_history.json")
    
    if not history_path.exists():
        logger.warning("Training history not found!")
        return None
    
    with open(history_path, 'r') as f:
        history = json.load(f)
    
    train_losses = history['train_loss']
    val_losses = history['val_loss']
    
    logger.info(f"\nTraining stopped at epoch: {len(train_losses)}")
    logger.info(f"Train loss progression:")
    for i, loss in enumerate(train_losses, 1):
        loss_val = loss['total'] if isinstance(loss, dict) else loss
        logger.info(f"  Epoch {i}: {loss_val:.4f}")
    
    logger.info(f"\nVal loss progression:")
    for i, loss in enumerate(val_losses, 1):
        loss_val = loss['total'] if isinstance(loss, dict) else loss
        logger.info(f"  Epoch {i}: {loss_val:.4f}")
    
    # Check if loss is increasing
    if len(val_losses) >= 3:
        val_loss_vals = [v['total'] if isinstance(v, dict) else v for v in val_losses]
        if val_loss_vals[-1] > val_loss_vals[0]:
            logger.warning("⚠️  Validation loss INCREASED from epoch 1 to final!")
            logger.warning("     This suggests learning rate too high or optimizer instability")
    
    return history


def create_visualizations(all_cl, cl_log, cl_data):
    """Create comprehensive visualization plots."""
    logger.info("\n" + "="*80)
    logger.info("6. GENERATING VISUALIZATIONS")
    logger.info("="*80)
    
    fig = plt.figure(figsize=(20, 12))
    gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
    
    # 1. Raw histogram
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.hist(all_cl, bins=40, edgecolor='black', alpha=0.7)
    ax1.set_xlabel('CL (mL/min)')
    ax1.set_ylabel('Frequency')
    ax1.set_title('Raw CL Distribution', fontweight='bold')
    ax1.axvline(all_cl.mean(), color='r', linestyle='--', label=f'Mean={all_cl.mean():.1f}')
    ax1.axvline(all_cl.median(), color='g', linestyle='--', label=f'Median={all_cl.median():.1f}')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Log histogram
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.hist(cl_log, bins=40, edgecolor='black', alpha=0.7, color='orange')
    ax2.set_xlabel('log1p(CL)')
    ax2.set_ylabel('Frequency')
    ax2.set_title('Log-Transformed CL Distribution', fontweight='bold')
    ax2.axvline(cl_log.mean(), color='r', linestyle='--', label=f'Mean={cl_log.mean():.2f}')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. Z-score histogram
    ax3 = fig.add_subplot(gs[0, 2])
    cl_zscore = (all_cl - all_cl.mean()) / all_cl.std()
    ax3.hist(cl_zscore, bins=40, edgecolor='black', alpha=0.7, color='green')
    ax3.set_xlabel('Z-score')
    ax3.set_ylabel('Frequency')
    ax3.set_title('Z-score Distribution', fontweight='bold')
    ax3.axvline(-3, color='r', linestyle='--', label='|Z|=3 threshold')
    ax3.axvline(3, color='r', linestyle='--')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # 4. Q-Q plot
    ax4 = fig.add_subplot(gs[0, 3])
    stats.probplot(cl_log, dist="norm", plot=ax4)
    ax4.set_title('Q-Q Plot (Log CL)', fontweight='bold')
    ax4.grid(True, alpha=0.3)
    
    # 5. Box plot (raw)
    ax5 = fig.add_subplot(gs[1, 0])
    bp = ax5.boxplot([all_cl], vert=True, patch_artist=True)
    bp['boxes'][0].set_facecolor('lightblue')
    ax5.set_ylabel('CL (mL/min)')
    ax5.set_title('Raw CL Boxplot', fontweight='bold')
    ax5.set_xticklabels(['CL'])
    ax5.grid(True, alpha=0.3, axis='y')
    
    # 6. Box plot (log)
    ax6 = fig.add_subplot(gs[1, 1])
    bp2 = ax6.boxplot([cl_log], vert=True, patch_artist=True)
    bp2['boxes'][0].set_facecolor('lightgreen')
    ax6.set_ylabel('log1p(CL)')
    ax6.set_title('Log CL Boxplot', fontweight='bold')
    ax6.set_xticklabels(['log1p(CL)'])
    ax6.grid(True, alpha=0.3, axis='y')
    
    # 7. Split comparison
    ax7 = fig.add_subplot(gs[1, 2])
    split_data = [cl_data[s] for s in ['train', 'val', 'test']]
    bp3 = ax7.boxplot(split_data, labels=['Train', 'Val', 'Test'], patch_artist=True)
    for patch, color in zip(bp3['boxes'], ['lightblue', 'lightgreen', 'lightcoral']):
        patch.set_facecolor(color)
    ax7.set_ylabel('CL (mL/min)')
    ax7.set_title('CL Distribution by Split', fontweight='bold')
    ax7.grid(True, alpha=0.3, axis='y')
    
    # 8. KDE comparison
    ax8 = fig.add_subplot(gs[1, 3])
    for split, color in zip(['train', 'val', 'test'], ['blue', 'green', 'red']):
        cl_data[split].plot.kde(ax=ax8, label=split.capitalize(), color=color, linewidth=2)
    ax8.set_xlabel('CL (mL/min)')
    ax8.set_ylabel('Density')
    ax8.set_title('KDE by Split', fontweight='bold')
    ax8.legend()
    ax8.grid(True, alpha=0.3)
    
    # 9. Cumulative distribution
    ax9 = fig.add_subplot(gs[2, 0])
    ax9.hist(all_cl, bins=40, cumulative=True, density=True, 
             histtype='step', linewidth=2, label='Empirical CDF')
    ax9.set_xlabel('CL (mL/min)')
    ax9.set_ylabel('Cumulative Probability')
    ax9.set_title('Cumulative Distribution', fontweight='bold')
    ax9.legend()
    ax9.grid(True, alpha=0.3)
    
    # 10. Outlier visualization
    ax10 = fig.add_subplot(gs[2, 1])
    Q1, Q3 = all_cl.quantile([0.25, 0.75])
    IQR = Q3 - Q1
    outliers = all_cl[(all_cl < Q1 - 1.5*IQR) | (all_cl > Q3 + 1.5*IQR)]
    normal = all_cl[(all_cl >= Q1 - 1.5*IQR) & (all_cl <= Q3 + 1.5*IQR)]
    
    ax10.scatter(range(len(normal)), sorted(normal.values), alpha=0.5, s=20, label='Normal')
    if len(outliers) > 0:
        ax10.scatter(range(len(normal), len(normal) + len(outliers)), 
                    sorted(outliers.values), alpha=0.7, s=40, 
                    color='red', label=f'Outliers (n={len(outliers)})')
    ax10.axhline(Q3 + 1.5*IQR, color='r', linestyle='--', alpha=0.5, label='Upper fence')
    ax10.set_xlabel('Sample index (sorted)')
    ax10.set_ylabel('CL (mL/min)')
    ax10.set_title('Outlier Visualization', fontweight='bold')
    ax10.legend()
    ax10.grid(True, alpha=0.3)
    
    # 11. MSE impact simulation
    ax11 = fig.add_subplot(gs[2, 2])
    # Simulate MSE contribution of each sample
    mean_cl = all_cl.mean()
    squared_errors = (all_cl - mean_cl) ** 2
    sorted_se = squared_errors.sort_values(ascending=False)
    cumulative_contribution = sorted_se.cumsum() / squared_errors.sum()
    
    ax11.plot(range(len(cumulative_contribution)), cumulative_contribution.values, linewidth=2)
    ax11.axhline(0.8, color='r', linestyle='--', label='80% of MSE')
    ax11.set_xlabel('Number of samples (sorted by error)')
    ax11.set_ylabel('Cumulative MSE contribution')
    ax11.set_title('MSE Concentration Analysis', fontweight='bold')
    ax11.legend()
    ax11.grid(True, alpha=0.3)
    
    # Find how many samples contribute to 80% of MSE
    n_80pct = (cumulative_contribution <= 0.8).sum()
    ax11.text(0.5, 0.5, f'{n_80pct} samples ({100*n_80pct/len(all_cl):.1f}%)\ncontribute 80% of MSE',
             transform=ax11.transAxes, ha='center', va='center',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # 12. Summary statistics table
    ax12 = fig.add_subplot(gs[2, 3])
    ax12.axis('off')
    
    summary_text = "📊 SUMMARY STATISTICS\n\n"
    summary_text += f"N samples: {len(all_cl)}\n"
    summary_text += f"Mean: {all_cl.mean():.2f} mL/min\n"
    summary_text += f"Std: {all_cl.std():.2f} mL/min\n"
    summary_text += f"CV: {all_cl.std()/all_cl.mean():.2f}\n"
    summary_text += f"Range: [{all_cl.min():.1f}, {all_cl.max():.1f}]\n\n"
    summary_text += f"After log1p:\n"
    summary_text += f"  Std: {cl_log.std():.3f}\n"
    summary_text += f"  Skewness: {stats.skew(cl_log):.3f}\n\n"
    summary_text += f"Outliers (IQR): {len(outliers)} ({100*len(outliers)/len(all_cl):.1f}%)\n"
    summary_text += f"Extreme (|Z|>3): {len(all_cl[np.abs(cl_zscore) > 3])}\n"
    
    ax12.text(0.1, 0.9, summary_text, transform=ax12.transAxes,
             fontfamily='monospace', fontsize=11, va='top',
             bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
    
    plt.suptitle('Clearance (CL) Failure Diagnosis - Complete Analysis', 
                fontsize=16, fontweight='bold', y=0.995)
    
    # Save
    output_path = Path("results/cl_distribution_diagnosis.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    logger.info(f"✅ Visualization saved to: {output_path}")
    
    plt.close()


def generate_conclusions(stats_dict, log_stats, outlier_info):
    """Generate diagnostic conclusions."""
    logger.info("\n" + "="*80)
    logger.info("7. DIAGNOSTIC CONCLUSIONS")
    logger.info("="*80)
    
    conclusions = []
    
    # Check CV
    if stats_dict['cv'] > 1.0:
        conclusions.append({
            'issue': 'VERY HIGH VARIANCE',
            'evidence': f"CV = {stats_dict['cv']:.2f} (> 1.0)",
            'impact': 'MSE loss will be dominated by high-variance samples',
            'solution': 'Use Huber loss or robust regression'
        })
    
    # Check outliers
    if outlier_info['iqr_pct'] > 5.0:
        conclusions.append({
            'issue': 'SIGNIFICANT OUTLIERS',
            'evidence': f"{outlier_info['iqr_outliers']} outliers ({outlier_info['iqr_pct']:.1f}%)",
            'impact': 'Few extreme values dominating gradient updates',
            'solution': 'Huber loss + outlier clipping or Z-score normalization'
        })
    
    # Check log transform effectiveness
    if log_stats['std'] > 1.0:
        conclusions.append({
            'issue': 'LOG TRANSFORM INSUFFICIENT',
            'evidence': f"Std(log) = {log_stats['std']:.3f} (still high)",
            'impact': 'Even log-transformed data has high variance',
            'solution': 'Additional Z-score normalization needed'
        })
    
    # Check range ratio
    if stats_dict['range_ratio'] > 30:
        conclusions.append({
            'issue': 'EXTREME RANGE',
            'evidence': f"Range ratio = {stats_dict['range_ratio']:.1f}x",
            'impact': 'Model struggles to learn from such wide range',
            'solution': 'Smaller learning rate + gradient clipping'
        })
    
    logger.info(f"\n🔍 Found {len(conclusions)} major issues:\n")
    
    for i, conc in enumerate(conclusions, 1):
        logger.info(f"{i}. {conc['issue']}")
        logger.info(f"   Evidence: {conc['evidence']}")
        logger.info(f"   Impact: {conc['impact']}")
        logger.info(f"   Solution: {conc['solution']}")
        logger.info("")
    
    # Generate recommendations
    logger.info("="*80)
    logger.info("💡 RECOMMENDED CONFIGURATION FOR CL RETRAINING")
    logger.info("="*80)
    
    logger.info("\n1. Loss Function:")
    logger.info("   ✅ Change from MSE to Huber loss (robust to outliers)")
    logger.info("   ✅ Huber delta = 1.0")
    
    logger.info("\n2. Data Preprocessing:")
    logger.info("   ✅ log1p transform (already doing)")
    logger.info("   ✅ ADD: Z-score normalization after log")
    logger.info("   ✅ Result: Std ≈ 1.0, better for optimization")
    
    logger.info("\n3. Hyperparameters:")
    logger.info("   ✅ Learning rate: 5e-5 (20x smaller)")
    logger.info("   ✅ Batch size: 8 (smaller for stability)")
    logger.info("   ✅ Gradient clipping: max_norm = 0.5")
    logger.info("   ✅ Weight decay: 1e-5 (L2 regularization)")
    
    logger.info("\n4. Physics Loss:")
    logger.info("   ✅ beta: 0.001 (10x smaller, was 0.01)")
    logger.info("   ✅ gamma: 0.001 (10x smaller)")
    
    logger.info("\n5. Training:")
    logger.info("   ✅ Epochs: 150 (more time to converge)")
    logger.info("   ✅ Early stopping patience: 30 (more patience)")
    
    return conclusions


def save_diagnostic_report(stats_dict, log_stats, outlier_info, split_stats, conclusions):
    """Save comprehensive diagnostic report."""
    report = {
        'raw_statistics': stats_dict,
        'log_statistics': log_stats,
        'outlier_analysis': outlier_info,
        'split_statistics': split_stats,
        'conclusions': conclusions,
        'recommendations': {
            'loss_function': 'huber',
            'huber_delta': 1.0,
            'transform': 'log1p_zscore',
            'learning_rate': 5e-5,
            'batch_size': 8,
            'gradient_clip': 0.5,
            'weight_decay': 1e-5,
            'beta': 0.001,
            'gamma': 0.001,
            'epochs': 150,
            'patience': 30
        }
    }
    
    output_path = Path("results/cl_diagnostic_report.json")
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    logger.info(f"\n💾 Diagnostic report saved to: {output_path}")


def main():
    logger.info("="*80)
    logger.info("🔬 CLEARANCE (CL) FAILURE DIAGNOSTIC ANALYSIS")
    logger.info("="*80)
    logger.info("\nInvestigating why CL training failed (R² = -0.11, stopped epoch 3)\n")
    
    # Load data
    cl_data = load_cl_data()
    
    # Analyze
    stats_dict, all_cl = analyze_raw_statistics(cl_data)
    log_stats, cl_log = analyze_log_transformed(all_cl)
    outlier_info, iqr_outliers, extreme_values = detect_outliers(all_cl)
    split_stats = analyze_split_distribution(cl_data)
    analyze_training_history()
    
    # Visualize
    create_visualizations(all_cl, cl_log, cl_data)
    
    # Conclude
    conclusions = generate_conclusions(stats_dict, log_stats, outlier_info)
    
    # Save report
    save_diagnostic_report(stats_dict, log_stats, outlier_info, split_stats, conclusions)
    
    logger.info("\n" + "="*80)
    logger.info("✅ CL DIAGNOSIS COMPLETE")
    logger.info("="*80)
    logger.info("\nNext steps:")
    logger.info("  1. Review visualization: results/cl_distribution_diagnosis.png")
    logger.info("  2. Review report: results/cl_diagnostic_report.json")
    logger.info("  3. Implement recommended configuration")
    logger.info("  4. Retrain CL with robust settings")


if __name__ == '__main__':
    main()


