#!/usr/bin/env python3
"""
Generate RF figures from saved results for the qualification report.
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def load_rf_results(results_dir: Path):
    """Load all RF results from JSON file"""
    results_file = results_dir / "rf_baseline_results.json"
    
    if not results_file.exists():
        logger.error(f"✗ Results file not found: {results_file}")
        return {}, []
    
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    # Extract feature names
    feature_names = data.get('features', [])
    
    # Extract results for each target
    results = {}
    if 'results' in data and isinstance(data['results'], dict):
        for target_name, target_data in data['results'].items():
            # Normalize target names
            normalized_name = target_name.replace('_mm', '').replace('_pct', '').replace('_TV', 'tv').replace('BV', 'bv')
            
            if 'infiltration' in normalized_name:
                results['infiltration'] = target_data
            elif 'bv' in normalized_name.lower():
                results['bvtv'] = target_data
            elif 'vessel' in normalized_name:
                results['vessel_density'] = target_data
        
        logger.info(f"✓ Loaded results for {len(results)} targets: {list(results.keys())}")
        logger.info(f"✓ Found {len(feature_names)} features")
    else:
        logger.error("✗ No 'results' dict in JSON file")
    
    return results, feature_names


def plot_feature_importance(results: dict, output_dir: Path, feature_names: list = None):
    """Create feature importance plots for all targets"""
    
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    targets = ['infiltration', 'bvtv', 'vessel_density']
    titles = ['Infiltration Depth', 'BV/TV', 'Vessel Density']
    
    for idx, (target, title) in enumerate(zip(targets, titles)):
        ax = axes[idx]
        
        if target not in results:
            ax.text(0.5, 0.5, 'No data', ha='center', va='center')
            ax.set_title(title)
            continue
        
        # Get feature importance
        importance = results[target].get('feature_importance', [])
        if not importance or not feature_names:
            ax.text(0.5, 0.5, 'No importance data', ha='center', va='center')
            ax.set_title(title)
            continue
        
        # Handle list format (parallel to feature_names)
        if isinstance(importance, list):
            values = importance
            features = feature_names[:len(values)]  # Match length
        else:
            # Legacy dict format
            features = list(importance.keys())
            values = list(importance.values())
        
        # Sort by importance
        sorted_idx = np.argsort(values)[::-1]
        
        features_sorted = [features[i] for i in sorted_idx]
        values_sorted = [values[i] for i in sorted_idx]
        
        # Plot horizontal bars
        y_pos = np.arange(len(features_sorted))
        ax.barh(y_pos, values_sorted, color='steelblue')
        ax.set_yticks(y_pos)
        ax.set_yticklabels(features_sorted, fontsize=9)
        ax.set_xlabel('Importance', fontsize=10)
        
        # Safely get cv_r2_mean with fallback
        cv_r2 = results[target].get('cv_r2_mean', 0.0)
        ax.set_title(f'{title}\n(CV R²={cv_r2:.3f})', 
                    fontsize=11, fontweight='bold')
        ax.invert_yaxis()
    
    plt.tight_layout()
    output_file = output_dir / 'rf_feature_importance.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    logger.info(f"✓ Saved: {output_file}")
    plt.close()


def plot_predictions(results: dict, output_dir: Path):
    """Create predicted vs actual plots"""
    
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    targets = ['infiltration', 'bvtv', 'vessel_density']
    titles = ['Infiltration Depth (mm)', 'BV/TV (%)', 'Vessel Density (/mm²)']
    
    for idx, (target, title) in enumerate(zip(targets, titles)):
        ax = axes[idx]
        
        if target not in results:
            ax.text(0.5, 0.5, 'No data', ha='center', va='center')
            ax.set_title(title.split('(')[0])
            continue
        
        # Get predictions
        y_true = results[target].get('test_y_true', [])
        y_pred = results[target].get('test_y_pred', [])
        
        if not y_true or not y_pred:
            ax.text(0.5, 0.5, 'No prediction data', ha='center', va='center')
            ax.set_title(title.split('(')[0])
            continue
        
        # Scatter plot
        ax.scatter(y_true, y_pred, alpha=0.6, s=30, color='steelblue')
        
        # Perfect prediction line
        min_val = min(min(y_true), min(y_pred))
        max_val = max(max(y_true), max(y_pred))
        ax.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='Perfect')
        
        # Stats
        r2 = results[target].get('test_r2', 0)
        mae = results[target].get('test_mae', 0)
        
        ax.set_xlabel(f'Actual {title}', fontsize=10)
        ax.set_ylabel(f'Predicted {title}', fontsize=10)
        ax.set_title(f'{title.split("(")[0]}\nR²={r2:.3f}, MAE={mae:.3f}', 
                    fontsize=11, fontweight='bold')
        ax.legend(loc='upper left', fontsize=9)
        ax.grid(alpha=0.3)
    
    plt.tight_layout()
    output_file = output_dir / 'rf_predictions.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    logger.info(f"✓ Saved: {output_file}")
    plt.close()


def plot_cv_scores(results: dict, output_dir: Path):
    """Create cross-validation score comparison"""
    
    fig, ax = plt.subplots(1, 1, figsize=(8, 5))
    
    targets = ['infiltration', 'bvtv', 'vessel_density']
    labels = ['Infiltration', 'BV/TV', 'Vessel Density']
    
    cv_means = []
    cv_stds = []
    colors = ['steelblue', 'coral', 'mediumseagreen']
    
    for target in targets:
        if target in results:
            cv_means.append(results[target].get('cv_r2_mean', 0))
            cv_stds.append(results[target].get('cv_r2_std', 0))
        else:
            cv_means.append(0)
            cv_stds.append(0)
    
    x_pos = np.arange(len(labels))
    bars = ax.bar(x_pos, cv_means, yerr=cv_stds, capsize=5, 
                   color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
    
    # Add value labels on bars
    for i, (mean, std) in enumerate(zip(cv_means, cv_stds)):
        ax.text(i, mean + std + 0.05, f'{mean:.3f}±{std:.3f}', 
               ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylabel('Cross-Validation R²', fontsize=12, fontweight='bold')
    ax.set_title('Random Forest Performance (5-Fold CV)', fontsize=13, fontweight='bold')
    ax.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.5)
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(-0.6, 0.8)
    
    plt.tight_layout()
    output_file = output_dir / 'rf_cv_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    logger.info(f"✓ Saved: {output_file}")
    plt.close()


def main():
    workspace = Path(__file__).parent.parent
    results_dir = workspace / "rf_results"
    output_dir = workspace / "figures_report"
    output_dir.mkdir(exist_ok=True)
    
    logger.info("="*60)
    logger.info("Generating RF Figures for Qualification Report")
    logger.info("="*60)
    
    # Load results
    logger.info("\n📂 Loading RF results...")
    results, feature_names = load_rf_results(results_dir)
    
    if not results:
        logger.error("✗ No RF results found! Run train_rf_baseline.py first.")
        return
    
    # Generate figures
    logger.info("\n📊 Generating figures...")
    
    plot_feature_importance(results, output_dir, feature_names)
    plot_predictions(results, output_dir)
    plot_cv_scores(results, output_dir)
    
    logger.info("\n" + "="*60)
    logger.info("✓ All figures generated successfully!")
    logger.info(f"📁 Output directory: {output_dir}")
    logger.info("="*60)
    
    # List all generated files
    logger.info("\nGenerated files:")
    for png_file in sorted(output_dir.glob("*.png")):
        logger.info(f"  - {png_file.name}")


if __name__ == "__main__":
    main()

