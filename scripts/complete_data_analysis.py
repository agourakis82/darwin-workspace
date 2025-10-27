#!/usr/bin/env python3
"""
Análise Completa dos Dados de Treinamento PINN

Investiga distribuições, correlações, outliers e qualidade dos dados.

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
import logging
from scipy import stats

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (20, 15)


def load_all_data():
    """Load all splits."""
    data_dir = Path("data/processed")
    
    dfs = {}
    for split in ['train', 'val', 'test']:
        csv_path = data_dir / f"pk_{split}.csv"
        if csv_path.exists():
            dfs[split] = pd.read_csv(csv_path)
    
    return dfs


def analyze_distributions(dfs, output_dir):
    """Analyze parameter distributions."""
    logger.info("\n" + "="*80)
    logger.info("📊 ANÁLISE DE DISTRIBUIÇÕES")
    logger.info("="*80)
    
    fig, axes = plt.subplots(3, 4, figsize=(20, 15))
    params = ['fu', 'vd', 'clearance']
    
    for i, param in enumerate(params):
        # Original distribution
        ax_orig = axes[i, 0]
        ax_log = axes[i, 1]
        ax_hist = axes[i, 2]
        ax_qq = axes[i, 3]
        
        # Collect all data
        all_data = []
        for split, df in dfs.items():
            if param in df.columns:
                all_data.extend(df[param].dropna().values)
        
        all_data = np.array(all_data)
        
        logger.info(f"\n{param.upper()}:")
        logger.info(f"  N = {len(all_data)}")
        logger.info(f"  Mean = {all_data.mean():.4f}")
        logger.info(f"  Std = {all_data.std():.4f}")
        logger.info(f"  Median = {np.median(all_data):.4f}")
        logger.info(f"  Range = [{all_data.min():.4f}, {all_data.max():.4f}]")
        
        # Skewness and kurtosis
        skew = stats.skew(all_data)
        kurt = stats.kurtosis(all_data)
        logger.info(f"  Skewness = {skew:.4f}")
        logger.info(f"  Kurtosis = {kurt:.4f}")
        
        # 1. Box plot (original)
        bp = ax_orig.boxplot(all_data, vert=True, patch_artist=True)
        bp['boxes'][0].set_facecolor('lightblue')
        ax_orig.set_ylabel(param.upper())
        ax_orig.set_title(f'{param.upper()} - Original Scale')
        ax_orig.grid(True, alpha=0.3)
        
        # Add outlier info
        q1 = np.percentile(all_data, 25)
        q3 = np.percentile(all_data, 75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = all_data[(all_data < lower) | (all_data > upper)]
        ax_orig.text(0.5, 0.95, f'Outliers: {len(outliers)} ({100*len(outliers)/len(all_data):.1f}%)',
                    transform=ax_orig.transAxes, ha='center', va='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 2. Box plot (log scale)
        if all_data.min() > 0:
            log_data = np.log1p(all_data)
            bp2 = ax_log.boxplot(log_data, vert=True, patch_artist=True)
            bp2['boxes'][0].set_facecolor('lightgreen')
            ax_log.set_ylabel(f'log1p({param.upper()})')
            ax_log.set_title(f'{param.upper()} - Log Scale')
            ax_log.grid(True, alpha=0.3)
            
            logger.info(f"  After log1p:")
            logger.info(f"    Mean = {log_data.mean():.4f}")
            logger.info(f"    Std = {log_data.std():.4f}")
            logger.info(f"    Skewness = {stats.skew(log_data):.4f}")
        
        # 3. Histogram with KDE
        ax_hist.hist(all_data, bins=50, density=True, alpha=0.6, color='skyblue', edgecolor='black')
        
        # Fit normal distribution
        mu, sigma = stats.norm.fit(all_data)
        x = np.linspace(all_data.min(), all_data.max(), 100)
        ax_hist.plot(x, stats.norm.pdf(x, mu, sigma), 'r-', lw=2, label='Normal fit')
        ax_hist.set_xlabel(param.upper())
        ax_hist.set_ylabel('Density')
        ax_hist.set_title(f'{param.upper()} - Histogram + Normal Fit')
        ax_hist.legend()
        ax_hist.grid(True, alpha=0.3)
        
        # 4. Q-Q plot
        stats.probplot(all_data, dist="norm", plot=ax_qq)
        ax_qq.set_title(f'{param.upper()} - Q-Q Plot')
        ax_qq.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / "distributions_analysis.png", dpi=150, bbox_inches='tight')
    logger.info(f"\n✅ Gráfico salvo: {output_dir / 'distributions_analysis.png'}")
    plt.close()


def analyze_correlations(dfs, output_dir):
    """Analyze correlations between parameters."""
    logger.info("\n" + "="*80)
    logger.info("🔗 ANÁLISE DE CORRELAÇÕES")
    logger.info("="*80)
    
    # Combine all data
    all_data = pd.concat([df for df in dfs.values()], ignore_index=True)
    
    # Select only PK parameters
    pk_params = ['fu', 'vd', 'clearance']
    pk_data = all_data[pk_params].dropna()
    
    logger.info(f"\nAmostras com todos os 3 parâmetros: {len(pk_data)}")
    
    if len(pk_data) > 10:
        # Correlation matrix
        corr_matrix = pk_data.corr()
        
        logger.info("\nMatriz de Correlação (Pearson):")
        logger.info(corr_matrix.to_string())
        
        # Plot correlation heatmap
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Original scale
        sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='coolwarm', 
                   center=0, vmin=-1, vmax=1, ax=axes[0],
                   square=True, cbar_kws={'label': 'Correlation'})
        axes[0].set_title('Correlação entre Parâmetros PK (Original)', fontsize=14, fontweight='bold')
        
        # Log scale
        pk_data_log = np.log1p(pk_data)
        corr_matrix_log = pk_data_log.corr()
        
        sns.heatmap(corr_matrix_log, annot=True, fmt='.3f', cmap='coolwarm',
                   center=0, vmin=-1, vmax=1, ax=axes[1],
                   square=True, cbar_kws={'label': 'Correlation'})
        axes[1].set_title('Correlação entre Parâmetros PK (Log Scale)', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(output_dir / "correlations_heatmap.png", dpi=150, bbox_inches='tight')
        logger.info(f"\n✅ Gráfico salvo: {output_dir / 'correlations_heatmap.png'}")
        plt.close()
        
        # Scatter plots
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        pairs = [('fu', 'vd'), ('fu', 'clearance'), ('vd', 'clearance')]
        
        for idx, (param1, param2) in enumerate(pairs):
            # Original scale
            ax_orig = axes[0, idx]
            ax_orig.scatter(pk_data[param1], pk_data[param2], alpha=0.5, s=20)
            ax_orig.set_xlabel(param1.upper())
            ax_orig.set_ylabel(param2.upper())
            ax_orig.set_title(f'{param1.upper()} vs {param2.upper()}')
            ax_orig.grid(True, alpha=0.3)
            
            # Add correlation coefficient
            r, p = stats.pearsonr(pk_data[param1], pk_data[param2])
            ax_orig.text(0.05, 0.95, f'r = {r:.3f}\np = {p:.3e}',
                        transform=ax_orig.transAxes, va='top',
                        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            # Log scale
            ax_log = axes[1, idx]
            ax_log.scatter(pk_data_log[param1], pk_data_log[param2], alpha=0.5, s=20, color='green')
            ax_log.set_xlabel(f'log1p({param1.upper()})')
            ax_log.set_ylabel(f'log1p({param2.upper()})')
            ax_log.set_title(f'{param1.upper()} vs {param2.upper()} (Log)')
            ax_log.grid(True, alpha=0.3)
            
            r_log, p_log = stats.pearsonr(pk_data_log[param1], pk_data_log[param2])
            ax_log.text(0.05, 0.95, f'r = {r_log:.3f}\np = {p_log:.3e}',
                       transform=ax_log.transAxes, va='top',
                       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        plt.savefig(output_dir / "scatter_plots.png", dpi=150, bbox_inches='tight')
        logger.info(f"✅ Gráfico salvo: {output_dir / 'scatter_plots.png'}")
        plt.close()
    else:
        logger.warning("Poucas amostras com todos os parâmetros para análise de correlação")


def analyze_missing_data(dfs, output_dir):
    """Analyze missing data patterns."""
    logger.info("\n" + "="*80)
    logger.info("🔍 ANÁLISE DE DADOS FALTANTES")
    logger.info("="*80)
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    params = ['fu', 'vd', 'clearance']
    
    for idx, (split, df) in enumerate(dfs.items()):
        ax = axes[idx]
        
        # Count missing/present
        missing_counts = {}
        for param in params:
            if param in df.columns:
                missing_counts[param] = {
                    'present': df[param].notna().sum(),
                    'missing': df[param].isna().sum()
                }
        
        # Create stacked bar chart
        labels = list(missing_counts.keys())
        present = [missing_counts[p]['present'] for p in labels]
        missing = [missing_counts[p]['missing'] for p in labels]
        
        x = np.arange(len(labels))
        width = 0.6
        
        ax.bar(x, present, width, label='Presente', color='lightgreen')
        ax.bar(x, missing, width, bottom=present, label='Faltante', color='lightcoral')
        
        ax.set_ylabel('Número de Amostras')
        ax.set_title(f'{split.upper()} Set - Completude dos Dados', fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels([p.upper() for p in labels])
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add percentage annotations
        total = len(df)
        for i, (p, m) in enumerate(zip(present, missing)):
            # Present percentage
            if p > 0:
                ax.text(i, p/2, f'{100*p/total:.1f}%', ha='center', va='center',
                       fontweight='bold', color='darkgreen')
            # Missing percentage
            if m > 0:
                ax.text(i, p + m/2, f'{100*m/total:.1f}%', ha='center', va='center',
                       fontweight='bold', color='darkred')
        
        logger.info(f"\n{split.upper()} SET:")
        logger.info(f"  Total samples: {total}")
        for param in params:
            if param in df.columns:
                pct = 100 * df[param].notna().sum() / total
                logger.info(f"  {param}: {df[param].notna().sum()}/{total} ({pct:.1f}%)")
    
    plt.tight_layout()
    plt.savefig(output_dir / "missing_data_analysis.png", dpi=150, bbox_inches='tight')
    logger.info(f"\n✅ Gráfico salvo: {output_dir / 'missing_data_analysis.png'}")
    plt.close()


def analyze_splits_comparison(dfs, output_dir):
    """Compare distributions across splits."""
    logger.info("\n" + "="*80)
    logger.info("📊 COMPARAÇÃO ENTRE SPLITS")
    logger.info("="*80)
    
    fig, axes = plt.subplots(3, 3, figsize=(18, 15))
    params = ['fu', 'vd', 'clearance']
    
    for i, param in enumerate(params):
        # Violin plot
        ax_violin = axes[i, 0]
        data_list = []
        labels_list = []
        
        for split, df in dfs.items():
            if param in df.columns:
                values = df[param].dropna().values
                if len(values) > 0:
                    data_list.append(values)
                    labels_list.append(split)
        
        if data_list:
            parts = ax_violin.violinplot(data_list, positions=range(len(data_list)),
                                         showmeans=True, showmedians=True)
            ax_violin.set_xticks(range(len(labels_list)))
            ax_violin.set_xticklabels(labels_list)
            ax_violin.set_ylabel(param.upper())
            ax_violin.set_title(f'{param.upper()} - Violin Plot')
            ax_violin.grid(True, alpha=0.3, axis='y')
        
        # KDE comparison
        ax_kde = axes[i, 1]
        colors = ['blue', 'green', 'red']
        
        for split, df, color in zip(dfs.keys(), dfs.values(), colors):
            if param in df.columns:
                values = df[param].dropna().values
                if len(values) > 10:
                    from scipy.stats import gaussian_kde
                    kde = gaussian_kde(values)
                    x = np.linspace(values.min(), values.max(), 200)
                    ax_kde.plot(x, kde(x), label=split, color=color, linewidth=2)
        
        ax_kde.set_xlabel(param.upper())
        ax_kde.set_ylabel('Density')
        ax_kde.set_title(f'{param.upper()} - KDE Comparison')
        ax_kde.legend()
        ax_kde.grid(True, alpha=0.3)
        
        # Statistical tests
        ax_stats = axes[i, 2]
        ax_stats.axis('off')
        
        # Perform Kruskal-Wallis test (non-parametric ANOVA)
        splits_data = [df[param].dropna().values for df in dfs.values() if param in df.columns]
        
        if len(splits_data) >= 2 and all(len(d) > 0 for d in splits_data):
            h_stat, p_value = stats.kruskal(*splits_data)
            
            stats_text = f"📊 TESTES ESTATÍSTICOS\n\n"
            stats_text += f"Kruskal-Wallis H-test:\n"
            stats_text += f"  H = {h_stat:.4f}\n"
            stats_text += f"  p-value = {p_value:.4e}\n\n"
            
            if p_value < 0.05:
                stats_text += "✅ Splits são significativamente\n"
                stats_text += "   diferentes (p < 0.05)"
            else:
                stats_text += "✅ Splits são estatisticamente\n"
                stats_text += "   similares (p ≥ 0.05)"
            
            ax_stats.text(0.1, 0.9, stats_text, transform=ax_stats.transAxes,
                         fontfamily='monospace', fontsize=10, va='top',
                         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            logger.info(f"\n{param.upper()} - Kruskal-Wallis Test:")
            logger.info(f"  H-statistic = {h_stat:.4f}")
            logger.info(f"  p-value = {p_value:.4e}")
    
    plt.tight_layout()
    plt.savefig(output_dir / "splits_comparison.png", dpi=150, bbox_inches='tight')
    logger.info(f"\n✅ Gráfico salvo: {output_dir / 'splits_comparison.png'}")
    plt.close()


def main():
    logger.info("="*80)
    logger.info("📊 ANÁLISE COMPLETA DOS DADOS DE TREINAMENTO")
    logger.info("="*80)
    
    output_dir = Path("analysis_results/complete_data_analysis")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load data
    logger.info("\n📂 Carregando dados...")
    dfs = load_all_data()
    
    for split, df in dfs.items():
        logger.info(f"  {split}: {len(df)} amostras")
    
    # Run analyses
    analyze_distributions(dfs, output_dir)
    analyze_correlations(dfs, output_dir)
    analyze_missing_data(dfs, output_dir)
    analyze_splits_comparison(dfs, output_dir)
    
    logger.info("\n" + "="*80)
    logger.info("✅ ANÁLISE COMPLETA FINALIZADA")
    logger.info("="*80)
    logger.info(f"\nTodos os resultados em: {output_dir}")
    logger.info("\nGráficos gerados:")
    logger.info("  1. distributions_analysis.png")
    logger.info("  2. correlations_heatmap.png")
    logger.info("  3. scatter_plots.png")
    logger.info("  4. missing_data_analysis.png")
    logger.info("  5. splits_comparison.png")


if __name__ == "__main__":
    main()

