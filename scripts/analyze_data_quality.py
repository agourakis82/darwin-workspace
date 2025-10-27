#!/usr/bin/env python3
"""
Data Quality Analysis Script
=============================

Comprehensive analysis of PK data quality:
1. Missing data mechanism (Little's MCAR test)
2. Outlier detection (IQR + Z-score)
3. Distribution analysis (normality, skewness, kurtosis)
4. Train/val/test leakage check
5. Stratification validation
6. Correlation analysis

Outputs a detailed report to help diagnose data issues.

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
import argparse
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import normaltest, skew, kurtosis
from sklearn.covariance import EmpiricalCovariance

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10


class DataQualityAnalyzer:
    """Comprehensive data quality analyzer."""
    
    def __init__(self, data_path: str, output_dir: str = "results/data_quality"):
        self.data_path = data_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load data
        logger.info(f"Loading data from: {data_path}")
        with open(data_path, 'rb') as f:
            self.dataset = pickle.load(f)
        
        # Combine all splits for full analysis
        self.train_df = self.dataset['train']['dataframe']
        self.val_df = self.dataset['val']['dataframe']
        self.test_df = self.dataset['test']['dataframe']
        
        self.full_df = pd.concat([
            self.train_df.assign(split='train'),
            self.val_df.assign(split='val'),
            self.test_df.assign(split='test')
        ], ignore_index=True)
        
        logger.info(f"Total samples: {len(self.full_df)}")
        logger.info(f"  Train: {len(self.train_df)}")
        logger.info(f"  Val: {len(self.val_df)}")
        logger.info(f"  Test: {len(self.test_df)}")
        
        # Target columns
        self.targets = ['fu', 'vd', 'clearance']
        
        # Results storage
        self.report = []
    
    def add_section(self, title: str, content: str = ""):
        """Add section to report."""
        self.report.append(f"\n{'='*80}")
        self.report.append(f"{title}")
        self.report.append(f"{'='*80}\n")
        if content:
            self.report.append(content)
    
    def analyze_missing_data(self):
        """Analyze missing data patterns."""
        self.add_section("1. MISSING DATA ANALYSIS")
        
        # Missing counts
        missing_counts = self.full_df[self.targets].isna().sum()
        missing_pct = (missing_counts / len(self.full_df) * 100)
        
        logger.info("\nMissing data:")
        result = []
        for target in self.targets:
            count = missing_counts[target]
            pct = missing_pct[target]
            logger.info(f"  {target}: {count} ({pct:.1f}%)")
            result.append(f"  {target}: {count} ({pct:.1f}%)")
        
        self.report.append("\n".join(result))
        
        # Missing patterns
        self.report.append("\n\nMissing patterns:")
        pattern_counts = self.full_df[self.targets].isna().astype(int).value_counts()
        for pattern, count in pattern_counts.head(10).items():
            pct = count / len(self.full_df) * 100
            pattern_str = " ".join([
                f"{target}={'Missing' if p else 'Present'}"
                for target, p in zip(self.targets, pattern)
            ])
            self.report.append(f"  {pattern_str}: {count} ({pct:.1f}%)")
        
        # Little's MCAR test (simplified version)
        self.report.append("\n\n** Little's MCAR Test **")
        self.report.append("Testing if data is Missing Completely At Random (MCAR)")
        
        try:
            mcar_result = self._littles_mcar_test()
            self.report.append(f"  Chi-square statistic: {mcar_result['chi2']:.4f}")
            self.report.append(f"  p-value: {mcar_result['p_value']:.4f}")
            
            if mcar_result['p_value'] > 0.05:
                self.report.append("  → Conclusion: Cannot reject MCAR (p > 0.05)")
                self.report.append("    Data likely MCAR - missingness appears random")
            else:
                self.report.append("  → Conclusion: Reject MCAR (p < 0.05)")
                self.report.append("    Data likely MAR or MNAR - missingness is systematic")
        except Exception as e:
            self.report.append(f"  ! Error running MCAR test: {e}")
        
        # Visualize missing patterns
        self._plot_missing_patterns()
    
    def _littles_mcar_test(self) -> Dict:
        """
        Simplified Little's MCAR test.
        
        Tests if the mean of observed values differs significantly
        across different missing data patterns.
        """
        # Get complete and incomplete cases
        complete_mask = self.full_df[self.targets].notna().all(axis=1)
        complete_data = self.full_df[complete_mask][self.targets].values
        
        if len(complete_data) < 10:
            return {'chi2': 0.0, 'p_value': 1.0}
        
        # Compute mean and covariance from complete cases
        mean_complete = complete_data.mean(axis=0)
        cov_complete = np.cov(complete_data.T)
        
        # For each missing pattern, compare means
        chi2_stat = 0.0
        df = 0
        
        for pattern_idx, pattern in enumerate(self.full_df[self.targets].isna().drop_duplicates().values):
            if pattern.any() and not pattern.all():  # Partially missing
                pattern_mask = (self.full_df[self.targets].isna() == pattern).all(axis=1)
                pattern_data = self.full_df[pattern_mask][self.targets]
                
                # Get observed columns for this pattern
                obs_cols = ~pattern
                
                if obs_cols.sum() > 0 and len(pattern_data) > 0:
                    obs_mean = pattern_data.iloc[:, obs_cols].mean().values
                    expected_mean = mean_complete[obs_cols]
                    
                    diff = obs_mean - expected_mean
                    cov_obs = cov_complete[np.ix_(obs_cols, obs_cols)]
                    
                    # Mahalanobis distance
                    try:
                        cov_inv = np.linalg.inv(cov_obs + 1e-6 * np.eye(len(cov_obs)))
                        chi2_stat += len(pattern_data) * diff @ cov_inv @ diff
                        df += obs_cols.sum()
                    except:
                        pass
        
        # Compute p-value
        if df > 0:
            p_value = 1 - stats.chi2.cdf(chi2_stat, df)
        else:
            p_value = 1.0
        
        return {'chi2': chi2_stat, 'p_value': p_value}
    
    def _plot_missing_patterns(self):
        """Plot missing data patterns."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Missing bar chart
        missing_pct = self.full_df[self.targets].isna().sum() / len(self.full_df) * 100
        axes[0].bar(self.targets, missing_pct, color='coral')
        axes[0].set_ylabel('Missing (%)')
        axes[0].set_title('Missing Data by Target')
        axes[0].set_ylim([0, 100])
        for i, (target, pct) in enumerate(zip(self.targets, missing_pct)):
            axes[0].text(i, pct + 2, f'{pct:.1f}%', ha='center')
        
        # Missing pattern heatmap
        missing_matrix = self.full_df[self.targets].isna().astype(int)
        pattern_counts = missing_matrix.value_counts().head(10)
        
        # Create matrix for heatmap
        patterns_matrix = np.array([list(idx) for idx in pattern_counts.index])
        
        im = axes[1].imshow(patterns_matrix.T, cmap='RdYlGn_r', aspect='auto')
        axes[1].set_yticks(range(len(self.targets)))
        axes[1].set_yticklabels(self.targets)
        axes[1].set_xlabel('Pattern Index')
        axes[1].set_title('Top 10 Missing Patterns\n(Red=Missing, Green=Present)')
        
        # Add counts
        for i in range(len(self.targets)):
            for j in range(len(pattern_counts)):
                text = axes[1].text(j, i, 'M' if patterns_matrix[j, i] else 'P',
                                   ha="center", va="center", color="black", fontsize=8)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "missing_patterns.png", dpi=300, bbox_inches='tight')
        logger.info(f"  Saved: {self.output_dir / 'missing_patterns.png'}")
        plt.close()
    
    def analyze_outliers(self):
        """Detect outliers using IQR and Z-score methods."""
        self.add_section("2. OUTLIER DETECTION")
        
        for target in self.targets:
            self.report.append(f"\n** {target.upper()} **")
            
            data = self.full_df[target].dropna()
            
            if len(data) == 0:
                self.report.append("  No data available")
                continue
            
            # IQR method
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            iqr_outliers = ((data < lower_bound) | (data > upper_bound)).sum()
            iqr_pct = iqr_outliers / len(data) * 100
            
            # Z-score method (|Z| > 3)
            z_scores = np.abs(stats.zscore(data))
            z_outliers = (z_scores > 3).sum()
            z_pct = z_outliers / len(data) * 100
            
            self.report.append(f"  Samples: {len(data)}")
            self.report.append(f"  Range: [{data.min():.4f}, {data.max():.4f}]")
            self.report.append(f"  IQR outliers: {iqr_outliers} ({iqr_pct:.1f}%)")
            self.report.append(f"    Bounds: [{lower_bound:.4f}, {upper_bound:.4f}]")
            self.report.append(f"  Z-score outliers (|Z|>3): {z_outliers} ({z_pct:.1f}%)")
            
            if iqr_pct > 10:
                self.report.append(f"  ⚠️ WARNING: High outlier rate ({iqr_pct:.1f}%)")
        
        # Plot outliers
        self._plot_outliers()
    
    def _plot_outliers(self):
        """Plot outlier visualizations."""
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        axes = axes.flatten()
        
        for idx, target in enumerate(self.targets):
            data = self.full_df[target].dropna()
            
            if len(data) == 0:
                continue
            
            # Box plot
            axes[idx].boxplot(data, vert=True)
            axes[idx].set_title(f'{target.upper()} - Box Plot')
            axes[idx].set_ylabel('Value')
            axes[idx].grid(True, alpha=0.3)
            
            # Histogram with outliers highlighted
            axes[idx + 3].hist(data, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
            
            # Mark outliers
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = data[(data < lower_bound) | (data > upper_bound)]
            axes[idx + 3].hist(outliers, bins=20, alpha=0.9, color='red', edgecolor='black', label='Outliers')
            
            axes[idx + 3].axvline(lower_bound, color='red', linestyle='--', alpha=0.7, label='IQR bounds')
            axes[idx + 3].axvline(upper_bound, color='red', linestyle='--', alpha=0.7)
            axes[idx + 3].set_title(f'{target.upper()} - Distribution')
            axes[idx + 3].set_xlabel('Value')
            axes[idx + 3].set_ylabel('Frequency')
            axes[idx + 3].legend()
            axes[idx + 3].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "outliers.png", dpi=300, bbox_inches='tight')
        logger.info(f"  Saved: {self.output_dir / 'outliers.png'}")
        plt.close()
    
    def analyze_distributions(self):
        """Analyze distribution properties."""
        self.add_section("3. DISTRIBUTION ANALYSIS")
        
        for target in self.targets:
            self.report.append(f"\n** {target.upper()} **")
            
            data = self.full_df[target].dropna()
            
            if len(data) < 10:
                self.report.append("  Insufficient data")
                continue
            
            # Basic stats
            self.report.append(f"  Mean: {data.mean():.4f}")
            self.report.append(f"  Median: {data.median():.4f}")
            self.report.append(f"  Std: {data.std():.4f}")
            self.report.append(f"  Min: {data.min():.4f}")
            self.report.append(f"  Max: {data.max():.4f}")
            
            # Normality test
            try:
                stat, p_value = normaltest(data)
                self.report.append(f"\n  Normality test (D'Agostino-Pearson):")
                self.report.append(f"    Statistic: {stat:.4f}")
                self.report.append(f"    p-value: {p_value:.4f}")
                if p_value > 0.05:
                    self.report.append("    → Distribution appears normal")
                else:
                    self.report.append("    → Distribution is non-normal")
            except:
                self.report.append("  ! Error in normality test")
            
            # Skewness and kurtosis
            skewness = skew(data)
            kurt = kurtosis(data)
            
            self.report.append(f"\n  Skewness: {skewness:.4f}")
            if abs(skewness) < 0.5:
                self.report.append("    → Approximately symmetric")
            elif skewness > 0:
                self.report.append("    → Right-skewed (long tail on right)")
            else:
                self.report.append("    → Left-skewed (long tail on left)")
            
            self.report.append(f"  Kurtosis: {kurt:.4f}")
            if abs(kurt) < 0.5:
                self.report.append("    → Approximately mesokurtic (normal-like)")
            elif kurt > 0:
                self.report.append("    → Leptokurtic (heavy tails)")
            else:
                self.report.append("    → Platykurtic (light tails)")
            
            # Log-transform analysis (for Vd and CL)
            if target in ['vd', 'clearance']:
                log_data = np.log1p(data)
                log_skew = skew(log_data)
                self.report.append(f"\n  After log1p transform:")
                self.report.append(f"    Skewness: {log_skew:.4f}")
                if abs(log_skew) < abs(skewness):
                    self.report.append("    ✓ Log transform improves symmetry")
                else:
                    self.report.append("    ⚠️ Log transform doesn't help")
        
        # Plot distributions
        self._plot_distributions()
    
    def _plot_distributions(self):
        """Plot distribution analysis."""
        fig, axes = plt.subplots(3, 3, figsize=(15, 12))
        
        for idx, target in enumerate(self.targets):
            data = self.full_df[target].dropna()
            
            if len(data) == 0:
                continue
            
            # Histogram
            axes[idx, 0].hist(data, bins=50, alpha=0.7, color='skyblue', edgecolor='black', density=True)
            axes[idx, 0].set_title(f'{target.upper()} - Histogram')
            axes[idx, 0].set_xlabel('Value')
            axes[idx, 0].set_ylabel('Density')
            axes[idx, 0].grid(True, alpha=0.3)
            
            # Add normal curve
            mu, sigma = data.mean(), data.std()
            x = np.linspace(data.min(), data.max(), 100)
            axes[idx, 0].plot(x, stats.norm.pdf(x, mu, sigma), 'r-', lw=2, label='Normal fit')
            axes[idx, 0].legend()
            
            # Q-Q plot
            stats.probplot(data, dist="norm", plot=axes[idx, 1])
            axes[idx, 1].set_title(f'{target.upper()} - Q-Q Plot')
            axes[idx, 1].grid(True, alpha=0.3)
            
            # Box plot by split
            split_data = [
                self.train_df[target].dropna(),
                self.val_df[target].dropna(),
                self.test_df[target].dropna()
            ]
            axes[idx, 2].boxplot(split_data, labels=['Train', 'Val', 'Test'])
            axes[idx, 2].set_title(f'{target.upper()} - By Split')
            axes[idx, 2].set_ylabel('Value')
            axes[idx, 2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "distributions.png", dpi=300, bbox_inches='tight')
        logger.info(f"  Saved: {self.output_dir / 'distributions.png'}")
        plt.close()
    
    def check_leakage(self):
        """Check for data leakage between splits."""
        self.add_section("4. DATA LEAKAGE CHECK")
        
        # Check for duplicate SMILES across splits
        train_smiles = set(self.train_df['canonical_smiles'])
        val_smiles = set(self.val_df['canonical_smiles'])
        test_smiles = set(self.test_df['canonical_smiles'])
        
        train_val_overlap = train_smiles & val_smiles
        train_test_overlap = train_smiles & test_smiles
        val_test_overlap = val_smiles & test_smiles
        
        self.report.append(f"Train-Val overlap: {len(train_val_overlap)} molecules")
        self.report.append(f"Train-Test overlap: {len(train_test_overlap)} molecules")
        self.report.append(f"Val-Test overlap: {len(val_test_overlap)} molecules")
        
        if len(train_val_overlap) > 0 or len(train_test_overlap) > 0 or len(val_test_overlap) > 0:
            self.report.append("\n⚠️ WARNING: Data leakage detected!")
            self.report.append("  Overlapping SMILES found between splits.")
        else:
            self.report.append("\n✓ No data leakage detected")
        
        # Statistical comparison of splits
        self.report.append("\n** Statistical Comparison of Splits **")
        
        for target in self.targets:
            self.report.append(f"\n{target.upper()}:")
            
            train_data = self.train_df[target].dropna()
            val_data = self.val_df[target].dropna()
            test_data = self.test_df[target].dropna()
            
            if len(train_data) > 0 and len(val_data) > 0 and len(test_data) > 0:
                self.report.append(f"  Train: mean={train_data.mean():.4f}, std={train_data.std():.4f}")
                self.report.append(f"  Val:   mean={val_data.mean():.4f}, std={val_data.std():.4f}")
                self.report.append(f"  Test:  mean={test_data.mean():.4f}, std={test_data.std():.4f}")
                
                # KS test (train vs val, train vs test)
                ks_train_val = stats.ks_2samp(train_data, val_data)
                ks_train_test = stats.ks_2samp(train_data, test_data)
                
                self.report.append(f"\n  KS test (Train vs Val): p={ks_train_val.pvalue:.4f}")
                self.report.append(f"  KS test (Train vs Test): p={ks_train_test.pvalue:.4f}")
                
                if ks_train_val.pvalue < 0.05 or ks_train_test.pvalue < 0.05:
                    self.report.append("  ⚠️ Distributions differ significantly (p<0.05)")
                else:
                    self.report.append("  ✓ Distributions are similar (p>0.05)")
    
    def validate_stratification(self):
        """Validate stratification by missingness pattern."""
        self.add_section("5. STRATIFICATION VALIDATION")
        
        # Compute missingness patterns
        for split_name, df in [('Train', self.train_df), ('Val', self.val_df), ('Test', self.test_df)]:
            self.report.append(f"\n** {split_name} **")
            
            missing_matrix = df[self.targets].isna().astype(int)
            pattern_counts = missing_matrix.value_counts()
            
            self.report.append(f"  Total samples: {len(df)}")
            self.report.append(f"  Unique patterns: {len(pattern_counts)}")
            
            # Top 5 patterns
            self.report.append(f"\n  Top 5 patterns:")
            for i, (pattern, count) in enumerate(pattern_counts.head(5).items()):
                pct = count / len(df) * 100
                pattern_str = " ".join([
                    f"{t}={'M' if p else 'P'}"
                    for t, p in zip(self.targets, pattern)
                ])
                self.report.append(f"    {i+1}. {pattern_str}: {count} ({pct:.1f}%)")
        
        # Check if stratification is balanced
        self.report.append("\n** Balance Check **")
        
        # Chi-square test for pattern distribution
        train_patterns = self.train_df[self.targets].isna().astype(int).apply(tuple, axis=1).value_counts()
        val_patterns = self.val_df[self.targets].isna().astype(int).apply(tuple, axis=1).value_counts()
        test_patterns = self.test_df[self.targets].isna().astype(int).apply(tuple, axis=1).value_counts()
        
        all_patterns = sorted(set(train_patterns.index) | set(val_patterns.index) | set(test_patterns.index))
        
        observed = np.array([
            [train_patterns.get(p, 0) for p in all_patterns],
            [val_patterns.get(p, 0) for p in all_patterns],
            [test_patterns.get(p, 0) for p in all_patterns]
        ])
        
        try:
            chi2, p_value, dof, expected = stats.chi2_contingency(observed)
            self.report.append(f"Chi-square test for pattern distribution:")
            self.report.append(f"  Chi2 = {chi2:.4f}, p = {p_value:.4f}")
            
            if p_value > 0.05:
                self.report.append("  ✓ Pattern distribution is balanced (p>0.05)")
            else:
                self.report.append("  ⚠️ Pattern distribution differs across splits (p<0.05)")
        except:
            self.report.append("  ! Unable to run chi-square test")
    
    def correlation_analysis(self):
        """Analyze correlations between targets."""
        self.add_section("6. CORRELATION ANALYSIS")
        
        # Compute correlation matrix (pairwise complete)
        corr_matrix = self.full_df[self.targets].corr(method='pearson')
        
        self.report.append("Pearson correlation matrix:")
        self.report.append(str(corr_matrix))
        
        # Plot correlation
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='coolwarm',
                   center=0, vmin=-1, vmax=1, square=True, ax=ax,
                   cbar_kws={'label': 'Pearson r'})
        ax.set_title('Target Correlation Matrix')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "correlation_matrix.png", dpi=300, bbox_inches='tight')
        logger.info(f"  Saved: {self.output_dir / 'correlation_matrix.png'}")
        plt.close()
        
        # Check for high correlations
        self.report.append("\n** High correlations (|r| > 0.5) **")
        for i, target1 in enumerate(self.targets):
            for j, target2 in enumerate(self.targets):
                if i < j:
                    r = corr_matrix.loc[target1, target2]
                    if abs(r) > 0.5:
                        self.report.append(f"  {target1} - {target2}: r = {r:.3f}")
    
    def generate_summary(self):
        """Generate executive summary."""
        summary = []
        summary.append("\n" + "="*80)
        summary.append("EXECUTIVE SUMMARY")
        summary.append("="*80 + "\n")
        
        # Data size
        summary.append(f"Total samples: {len(self.full_df)}")
        summary.append(f"  Train: {len(self.train_df)} ({len(self.train_df)/len(self.full_df)*100:.1f}%)")
        summary.append(f"  Val: {len(self.val_df)} ({len(self.val_df)/len(self.full_df)*100:.1f}%)")
        summary.append(f"  Test: {len(self.test_df)} ({len(self.test_df)/len(self.full_df)*100:.1f}%)")
        
        # Missing data summary
        missing_pct = self.full_df[self.targets].isna().sum() / len(self.full_df) * 100
        summary.append(f"\nMissing data rates:")
        for target in self.targets:
            summary.append(f"  {target}: {missing_pct[target]:.1f}%")
        
        # Key findings
        summary.append("\n** KEY FINDINGS **")
        
        # Check if baseline R² > 0.25 is achievable
        complete_cases = self.full_df[self.targets].notna().all(axis=1).sum()
        complete_pct = complete_cases / len(self.full_df) * 100
        summary.append(f"\nComplete cases: {complete_cases} ({complete_pct:.1f}%)")
        
        if complete_pct < 10:
            summary.append("⚠️ CRITICAL: Very few complete cases (<10%)")
            summary.append("   This will make modeling challenging.")
        
        # Outliers
        outlier_rates = {}
        for target in self.targets:
            data = self.full_df[target].dropna()
            if len(data) > 0:
                Q1 = data.quantile(0.25)
                Q3 = data.quantile(0.75)
                IQR = Q3 - Q1
                outliers = ((data < Q1 - 1.5*IQR) | (data > Q3 + 1.5*IQR)).sum()
                outlier_rates[target] = outliers / len(data) * 100
        
        summary.append(f"\nOutlier rates (IQR method):")
        for target, rate in outlier_rates.items():
            summary.append(f"  {target}: {rate:.1f}%")
            if rate > 15:
                summary.append(f"    ⚠️ High outlier rate")
        
        # Recommendations
        summary.append("\n** RECOMMENDATIONS **")
        
        if missing_pct.mean() > 50:
            summary.append("• Consider advanced imputation methods (MICE, KNN)")
        
        if any(rate > 15 for rate in outlier_rates.values()):
            summary.append("• Consider robust loss functions (Huber, quantile)")
        
        for target in self.targets:
            data = self.full_df[target].dropna()
            if len(data) > 0 and abs(skew(data)) > 1.0:
                summary.append(f"• {target} is highly skewed - log transform recommended")
        
        summary.append("\n" + "="*80)
        
        # Insert at beginning
        self.report = summary + self.report
    
    def save_report(self):
        """Save report to file."""
        report_path = self.output_dir / "data_quality_report.txt"
        with open(report_path, 'w') as f:
            f.write("\n".join(self.report))
        
        logger.info(f"\n✓ Saved report: {report_path}")
        
        # Also print summary
        print("\n".join(self.report[:50]))  # Print first 50 lines
    
    def run_full_analysis(self):
        """Run complete analysis pipeline."""
        logger.info("="*80)
        logger.info("Starting Data Quality Analysis")
        logger.info("="*80)
        
        self.analyze_missing_data()
        self.analyze_outliers()
        self.analyze_distributions()
        self.check_leakage()
        self.validate_stratification()
        self.correlation_analysis()
        self.generate_summary()
        self.save_report()
        
        logger.info("="*80)
        logger.info("Analysis complete!")
        logger.info(f"Results saved to: {self.output_dir}")
        logger.info("="*80)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Analyze data quality")
    parser.add_argument('--data', type=str,
                       default='data/processed/kec_dataset_split.pkl',
                       help='Path to processed data')
    parser.add_argument('--output', type=str,
                       default='results/data_quality',
                       help='Output directory')
    args = parser.parse_args()
    
    analyzer = DataQualityAnalyzer(args.data, args.output)
    analyzer.run_full_analysis()


if __name__ == "__main__":
    main()

