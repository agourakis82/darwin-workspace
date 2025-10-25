#!/usr/bin/env python3
"""
Test KEC Hypotheses - Statistical Analysis

Tests the 3 main hypotheses of KEC 2.0:
- H1: H_spectral correlates with infiltration
- H2: d_perc correlates with BV/TV (vascularization)
- H3: sigma correlates with uniformity/vessel density

Author: Demetrios Chiuratto Agourakis  
Date: October 2025
"""

import sys
import json
import logging
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    from scipy import stats
    import matplotlib.pyplot as plt
    import seaborn as sns
    sns.set_style('whitegrid')
except ImportError as e:
    logger.error(f"Missing dependency: {e}")
    sys.exit(1)


class HypothesisTester:
    """Test KEC hypotheses with statistical rigor"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
    
    def load_data(self, data_file: Path) -> pd.DataFrame:
        """Load dataset"""
        with open(data_file) as f:
            data = json.load(f)
        
        rows = []
        for s in data['samples']:
            if s['status'] != 'success':
                continue
            
            kec = s['kec']
            bio = s.get('biology', {})
            
            rows.append({
                'H_spectral': kec.get('H_spectral'),
                'd_perc_um': kec.get('d_perc_um'),
                'sigma': kec.get('small_world', {}).get('sigma'),
                'infiltration_mm': bio.get('infiltration_mm'),
                'BV_TV_pct': bio.get('BV_TV_pct'),
                'vessel_density': bio.get('vessel_density_per_mm2'),
            })
        
        df = pd.DataFrame(rows).dropna()
        logger.info(f"Loaded {len(df)} samples for hypothesis testing")
        return df
    
    def test_correlation(self, x: np.ndarray, y: np.ndarray, 
                        x_name: str, y_name: str) -> dict:
        """Test correlation with Pearson and Spearman"""
        # Pearson (linear)
        r_pearson, p_pearson = stats.pearsonr(x, y)
        
        # Spearman (monotonic)
        r_spearman, p_spearman = stats.spearmanr(x, y)
        
        logger.info(f"\n{x_name} vs {y_name}:")
        logger.info(f"  Pearson r = {r_pearson:.3f}, p = {p_pearson:.4f} {'***' if p_pearson < 0.001 else '**' if p_pearson < 0.01 else '*' if p_pearson < 0.05 else 'ns'}")
        logger.info(f"  Spearman ρ = {r_spearman:.3f}, p = {p_spearman:.4f}")
        
        # Convert to native Python types for JSON serialization
        return {
            'x_name': x_name,
            'y_name': y_name,
            'n': int(len(x)),
            'pearson_r': float(r_pearson) if not np.isnan(r_pearson) else None,
            'pearson_p': float(p_pearson) if not np.isnan(p_pearson) else None,
            'spearman_rho': float(r_spearman) if not np.isnan(r_spearman) else None,
            'spearman_p': float(p_spearman) if not np.isnan(p_spearman) else None,
            'significant': bool(p_pearson < 0.05) if not np.isnan(p_pearson) else False
        }
    
    def test_all_hypotheses(self, df: pd.DataFrame) -> dict:
        """Test all 3 main hypotheses"""
        logger.info("=" * 80)
        logger.info("TESTING KEC 2.0 HYPOTHESES")
        logger.info("=" * 80)
        
        results = {}
        
        # H1: Entropy → Infiltration
        logger.info("\nH1: Entropy predicts infiltration depth")
        results['H1'] = self.test_correlation(
            df['H_spectral'].values,
            df['infiltration_mm'].values,
            'H_spectral',
            'Infiltration (mm)'
        )
        
        # H2: Percolation → Vascularization
        logger.info("\nH2: Percolation diameter predicts vascularization")
        results['H2'] = self.test_correlation(
            df['d_perc_um'].values,
            df['BV_TV_pct'].values,
            'd_perc (μm)',
            'BV/TV (%)'
        )
        
        # H3: Small-world → Uniformity/vessels
        logger.info("\nH3: Small-worldness predicts vessel density")
        results['H3'] = self.test_correlation(
            df['sigma'].values,
            df['vessel_density'].values,
            'sigma (small-world)',
            'Vessel density (/mm²)'
        )
        
        # Summary
        self._print_summary(results)
        
        # Save results
        output_file = self.output_dir / 'hypothesis_tests.json'
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"\nResults saved: {output_file}")
        
        # Plot
        self._plot_hypotheses(df, results)
        
        return results
    
    def _print_summary(self, results: dict):
        """Print summary table"""
        logger.info("\n" + "=" * 80)
        logger.info("HYPOTHESIS SUMMARY")
        logger.info("=" * 80)
        
        for h_name, result in results.items():
            status = "✓ SUPPORTED" if result['significant'] else "✗ NOT SUPPORTED"
            
            if result['pearson_p'] is not None:
                sig = "***" if result['pearson_p'] < 0.001 else "**" if result['pearson_p'] < 0.01 else "*" if result['pearson_p'] < 0.05 else "ns"
                logger.info(f"\n{h_name}: {result['x_name']} → {result['y_name']}")
                logger.info(f"  Status: {status}")
                logger.info(f"  r = {result['pearson_r']:.3f}, p = {result['pearson_p']:.4f} {sig}")
            else:
                logger.info(f"\n{h_name}: {result['x_name']} → {result['y_name']}")
                logger.info(f"  Status: ✗ NOT TESTABLE (constant input)")
                logger.info(f"  r = N/A, p = N/A")
        
        logger.info("\n" + "=" * 80)
        logger.info("Significance: *** p<0.001, ** p<0.01, * p<0.05, ns = not significant")
    
    def _plot_hypotheses(self, df: pd.DataFrame, results: dict):
        """Plot all hypotheses"""
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        hypotheses = [
            ('H_spectral', 'infiltration_mm', 'H1'),
            ('d_perc_um', 'BV_TV_pct', 'H2'),
            ('sigma', 'vessel_density', 'H3')
        ]
        
        for ax, (x_col, y_col, h_name) in zip(axes, hypotheses):
            result = results[h_name]
            
            # Scatter
            ax.scatter(df[x_col], df[y_col], alpha=0.5, s=50)
            
            # Regression line (if correlation is valid)
            if result['pearson_r'] is not None and not np.isnan(result['pearson_r']):
                try:
                    z = np.polyfit(df[x_col], df[y_col], 1)
                    p = np.poly1d(z)
                    x_line = np.linspace(df[x_col].min(), df[x_col].max(), 100)
                    ax.plot(x_line, p(x_line), "r--", alpha=0.8, lw=2)
                except:
                    pass  # Skip if polyfit fails
            
            # Labels
            ax.set_xlabel(result['x_name'], fontsize=12)
            ax.set_ylabel(result['y_name'], fontsize=12)
            
            if result['pearson_r'] is not None:
                ax.set_title(f"{h_name}: r={result['pearson_r']:.3f}, p={result['pearson_p']:.4f}", 
                            fontsize=12, fontweight='bold')
            else:
                ax.set_title(f"{h_name}: N/A (constant input)", 
                            fontsize=12, fontweight='bold')
            ax.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'hypotheses.png', dpi=150, bbox_inches='tight')
        logger.info(f"Plot saved: {self.output_dir / 'hypotheses.png'}")
        plt.close()


def main():
    parser = argparse.ArgumentParser(description="Test KEC hypotheses")
    parser.add_argument('--data', type=Path, required=True, help='Dataset JSON')
    parser.add_argument('--output', type=Path, default=Path('./hypothesis_results'), 
                       help='Output directory')
    
    args = parser.parse_args()
    
    tester = HypothesisTester(args.output)
    df = tester.load_data(args.data)
    results = tester.test_all_hypotheses(df)
    
    logger.info("\n✅ Hypothesis testing complete!")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

