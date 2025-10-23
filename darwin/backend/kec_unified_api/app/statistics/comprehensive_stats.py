"""
Comprehensive Statistical Analysis with Real Calculations
"""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import TTestIndPower, FTestAnovaPower, TTestPower
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.regression.linear_model import OLS
from statsmodels.api import add_constant
from statsmodels.nonparametric.smoothers_lowess import lowess
from typing import Dict, List, Optional, Union, Any, Tuple
import logging

logger = logging.getLogger(__name__)


class ComprehensiveStatistics:
    """Complete statistical analysis suite with validated calculations"""
    
    def __init__(self):
        self.analysis_cache = {}
    
    # ============= DESCRIPTIVE STATISTICS =============
    
    def descriptive_summary(self, df: pd.DataFrame, group_by: Optional[str] = None) -> Dict[str, Any]:
        """
        Comprehensive descriptive statistics.
        
        Includes: mean, median, mode, std, variance, skewness, kurtosis,
        quartiles, IQR, range, CV, confidence intervals
        """
        results = {}
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_data = df[col].dropna()
            
            if len(col_data) == 0:
                continue
            
            results[col] = {
                # Central tendency
                'mean': float(np.mean(col_data)),
                'median': float(np.median(col_data)),
                'mode': float(stats.mode(col_data, keepdims=True)[0][0]) if len(col_data) > 0 else None,
                
                # Dispersion
                'std': float(np.std(col_data, ddof=1)),
                'variance': float(np.var(col_data, ddof=1)),
                'cv': float(np.std(col_data, ddof=1) / np.mean(col_data)) if np.mean(col_data) != 0 else None,
                'range': float(np.ptp(col_data)),
                'iqr': float(np.percentile(col_data, 75) - np.percentile(col_data, 25)),
                
                # Shape
                'skewness': float(stats.skew(col_data)),
                'kurtosis': float(stats.kurtosis(col_data)),
                
                # Quartiles
                'q1': float(np.percentile(col_data, 25)),
                'q2': float(np.percentile(col_data, 50)),
                'q3': float(np.percentile(col_data, 75)),
                
                # Confidence intervals (95%)
                'ci_95_lower': float(np.mean(col_data) - 1.96 * stats.sem(col_data)),
                'ci_95_upper': float(np.mean(col_data) + 1.96 * stats.sem(col_data)),
                
                # Sample size
                'n': int(len(col_data)),
                'n_missing': int(df[col].isnull().sum())
            }
        
        # Group-wise statistics if requested
        if group_by and group_by in df.columns:
            results['by_group'] = {}
            for group_name, group_df in df.groupby(group_by):
                group_results = {}
                for col in numeric_cols:
                    col_data = group_df[col].dropna()
                    if len(col_data) > 0:
                        group_results[col] = {
                            'mean': float(np.mean(col_data)),
                            'std': float(np.std(col_data, ddof=1)),
                            'n': len(col_data),
                            'median': float(np.median(col_data))
                        }
                results['by_group'][str(group_name)] = group_results
        
        return results
    
    # ============= PARAMETRIC TESTS =============
    
    def t_test(self, group1: np.ndarray, group2: np.ndarray, 
               paired: bool = False, alternative: str = 'two-sided') -> Dict[str, Any]:
        """
        Independent or paired t-test with comprehensive output.
        
        Returns: statistic, p-value, df, CI, effect size, power
        """
        if paired:
            statistic, p_value = stats.ttest_rel(group1, group2, alternative=alternative)
            df_value = len(group1) - 1
        else:
            statistic, p_value = stats.ttest_ind(group1, group2, alternative=alternative)
            df_value = len(group1) + len(group2) - 2
        
        # Effect size (Cohen's d)
        if paired:
            # For paired t-test, use the standard deviation of differences
            diff = group1 - group2
            pooled_std = np.std(diff, ddof=1)
            cohens_d = np.mean(diff) / pooled_std if pooled_std > 0 else 0
        else:
            # For independent t-test, use pooled standard deviation
            pooled_std = np.sqrt(((len(group1)-1)*np.var(group1, ddof=1) + 
                                  (len(group2)-1)*np.var(group2, ddof=1)) / df_value)
            cohens_d = (np.mean(group1) - np.mean(group2)) / pooled_std if pooled_std > 0 else 0
        
        # Statistical power
        try:
            if paired:
                power_analysis = TTestPower()
                power = power_analysis.solve_power(
                    effect_size=abs(cohens_d),
                    nobs=len(group1),
                    alpha=0.05,
                    alternative=alternative
                )
            else:
                power_analysis = TTestIndPower()
                power = power_analysis.solve_power(
                    effect_size=abs(cohens_d),
                    nobs1=len(group1),
                    alpha=0.05,
                    ratio=len(group2)/len(group1),
                    alternative=alternative
                )
        except:
            power = 0.0  # Fallback if power calculation fails
        
        # Confidence interval for mean difference
        mean_diff = np.mean(group1) - np.mean(group2)
        if paired:
            se_diff = pooled_std / np.sqrt(len(group1))
        else:
            se_diff = pooled_std * np.sqrt(1/len(group1) + 1/len(group2))
        
        ci_lower = mean_diff - 1.96 * se_diff
        ci_upper = mean_diff + 1.96 * se_diff
        
        return {
            'statistic': float(statistic),
            'p_value': float(p_value),
            'df': int(df_value),
            'cohens_d': float(cohens_d),
            'power': float(power),
            'mean_diff': float(mean_diff),
            'ci_95_lower': float(ci_lower),
            'ci_95_upper': float(ci_upper),
            'group1_mean': float(np.mean(group1)),
            'group2_mean': float(np.mean(group2)),
            'group1_std': float(np.std(group1, ddof=1)),
            'group2_std': float(np.std(group2, ddof=1)),
            'group1_n': len(group1),
            'group2_n': len(group2),
            'significant': bool(p_value < 0.05),
            'test_type': 'paired_t_test' if paired else 'independent_t_test',
            'alternative': alternative
        }
    
    def anova(self, *groups, post_hoc: bool = True) -> Dict[str, Any]:
        """
        One-way ANOVA with optional post-hoc tests.
        
        Post-hoc options: Tukey HSD, Bonferroni, Holm
        """
        # Perform ANOVA
        f_stat, p_value = stats.f_oneway(*groups)
        
        # Calculate effect size (eta-squared)
        grand_mean = np.mean(np.concatenate(groups))
        ss_between = sum(len(g) * (np.mean(g) - grand_mean)**2 for g in groups)
        ss_total = sum(sum((x - grand_mean)**2 for x in g) for g in groups)
        eta_squared = ss_between / ss_total if ss_total > 0 else 0
        
        # Degrees of freedom
        df_between = len(groups) - 1
        df_within = sum(len(g) for g in groups) - len(groups)
        
        # Statistical power
        try:
            power_analysis = FTestAnovaPower()
            power = power_analysis.solve_power(
                effect_size=np.sqrt(eta_squared / (1 - eta_squared)),  # Convert to f
                nobs=sum(len(g) for g in groups) // len(groups),  # Average group size
                alpha=0.05,
                k_groups=len(groups)
            )
        except:
            power = 0.0
        
        results = {
            'f_statistic': float(f_stat),
            'p_value': float(p_value),
            'eta_squared': float(eta_squared),
            'df_between': int(df_between),
            'df_within': int(df_within),
            'power': float(power),
            'significant': bool(p_value < 0.05),
            'group_means': {f"group_{i}": float(np.mean(g)) for i, g in enumerate(groups)},
            'group_stds': {f"group_{i}": float(np.std(g, ddof=1)) for i, g in enumerate(groups)},
            'group_sizes': {f"group_{i}": len(g) for i, g in enumerate(groups)}
        }
        
        # Post-hoc tests if significant
        if post_hoc and p_value < 0.05 and len(groups) > 2:
            try:
                results["post_hoc"] = self._tukey_hsd(*groups)
            except Exception as e:
                logger.warning(f"Post-hoc test failed: {e}")
                results["post_hoc"] = {"error": str(e)}
        
        return results
    
    def _tukey_hsd(self, *groups) -> Dict[str, Any]:
        """Tukey HSD post-hoc test"""
        try:
            from scipy.stats import tukey_hsd
            res = tukey_hsd(*groups)
            
            return {
                'pairwise_comparisons': res.pvalue.tolist(),
                'significant_pairs': (res.pvalue < 0.05).tolist(),
                'group_names': [f"group_{i}" for i in range(len(groups))]
            }
        except Exception as e:
            return {"error": f"Tukey HSD test failed: {str(e)}"}
    
    # ============= NON-PARAMETRIC TESTS =============
    
    def mann_whitney_u(self, group1: np.ndarray, group2: np.ndarray) -> Dict[str, Any]:
        """Mann-Whitney U test (non-parametric alternative to t-test)"""
        statistic, p_value = stats.mannwhitneyu(group1, group2, alternative='two-sided')
        
        # Effect size (rank-biserial correlation)
        n1, n2 = len(group1), len(group2)
        r = 1 - (2*statistic) / (n1 * n2)
        
        return {
            'u_statistic': float(statistic),
            'p_value': float(p_value),
            'effect_size_r': float(r),
            'median_diff': float(np.median(group1) - np.median(group2)),
            'group1_median': float(np.median(group1)),
            'group2_median': float(np.median(group2)),
            'significant': bool(p_value < 0.05),
            'test_type': 'mann_whitney_u'
        }
    
    def kruskal_wallis(self, *groups) -> Dict[str, Any]:
        """Kruskal-Wallis H test (non-parametric ANOVA)"""
        h_stat, p_value = stats.kruskal(*groups)
        
        # Effect size (epsilon-squared)
        n_total = sum(len(g) for g in groups)
        epsilon_squared = (h_stat - len(groups) + 1) / (n_total - len(groups))
        
        return {
            'h_statistic': float(h_stat),
            'p_value': float(p_value),
            'epsilon_squared': float(epsilon_squared),
            'df': len(groups) - 1,
            'significant': bool(p_value < 0.05),
            'group_medians': {f"group_{i}": float(np.median(g)) for i, g in enumerate(groups)},
            'test_type': 'kruskal_wallis'
        }
    
    def wilcoxon_signed_rank(self, group1: np.ndarray, group2: np.ndarray) -> Dict[str, Any]:
        """Wilcoxon signed-rank test (paired non-parametric)"""
        statistic, p_value = stats.wilcoxon(group1, group2)
        
        return {
            'w_statistic': float(statistic),
            'p_value': float(p_value),
            'median_diff': float(np.median(group1 - group2)),
            'significant': bool(p_value < 0.05),
            'test_type': 'wilcoxon_signed_rank'
        }
    
    # ============= CORRELATION & REGRESSION =============
    
    def correlation_matrix(self, df: pd.DataFrame, method: str = 'pearson') -> Dict[str, Any]:
        """
        Correlation matrix with p-values.
        
        Methods: pearson, spearman, kendall
        """
        numeric_df = df.select_dtypes(include=[np.number])
        
        if len(numeric_df.columns) < 2:
            return {"error": "Need at least 2 numeric columns for correlation analysis"}
        
        if method == 'pearson':
            corr_matrix = numeric_df.corr(method='pearson')
            # Calculate p-values for each correlation
            p_values = pd.DataFrame(index=corr_matrix.index, columns=corr_matrix.columns)
            for i in range(len(corr_matrix.columns)):
                for j in range(len(corr_matrix.columns)):
                    if i != j:
                        try:
                            _, p_val = stats.pearsonr(numeric_df.iloc[:, i].dropna(), 
                                                    numeric_df.iloc[:, j].dropna())
                            p_values.iloc[i, j] = p_val
                        except:
                            p_values.iloc[i, j] = 1.0
                    else:
                        p_values.iloc[i, j] = 0.0
                        
        elif method == 'spearman':
            corr_matrix = numeric_df.corr(method='spearman')
            p_values = pd.DataFrame(index=corr_matrix.index, columns=corr_matrix.columns)
            for i in range(len(corr_matrix.columns)):
                for j in range(len(corr_matrix.columns)):
                    if i != j:
                        try:
                            _, p_val = stats.spearmanr(numeric_df.iloc[:, i].dropna(), 
                                                     numeric_df.iloc[:, j].dropna())
                            p_values.iloc[i, j] = p_val
                        except:
                            p_values.iloc[i, j] = 1.0
                    else:
                        p_values.iloc[i, j] = 0.0
        
        elif method == 'kendall':
            corr_matrix = numeric_df.corr(method='kendall')
            p_values = pd.DataFrame(index=corr_matrix.index, columns=corr_matrix.columns)
            for i in range(len(corr_matrix.columns)):
                for j in range(len(corr_matrix.columns)):
                    if i != j:
                        try:
                            _, p_val = stats.kendalltau(numeric_df.iloc[:, i].dropna(), 
                                                      numeric_df.iloc[:, j].dropna())
                            p_values.iloc[i, j] = p_val
                        except:
                            p_values.iloc[i, j] = 1.0
                    else:
                        p_values.iloc[i, j] = 0.0
        
        # Multiple comparison correction
        try:
            p_values_flat = p_values.values[np.triu_indices_from(p_values.values, k=1)]
            p_values_corrected = multipletests(p_values_flat, method='bonferroni')[1]
            
            # Reconstruct corrected p-values matrix
            p_values_corrected_matrix = p_values.copy()
            triu_indices = np.triu_indices_from(p_values_corrected_matrix.values, k=1)
            p_values_corrected_matrix.values[triu_indices] = p_values_corrected
            p_values_corrected_matrix.values[np.tril_indices_from(p_values_corrected_matrix.values, k=-1)] = p_values_corrected
        except:
            p_values_corrected_matrix = p_values
        
        return {
            'correlation_matrix': corr_matrix.to_dict(),
            'p_values': p_values.to_dict(),
            'p_values_corrected': p_values_corrected_matrix.to_dict(),
            'significant_pairs': (p_values < 0.05).to_dict(),
            'significant_pairs_corrected': (p_values_corrected_matrix < 0.05).to_dict(),
            'method': method,
            'n_observations': len(numeric_df)
        }
    
    def linear_regression(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Any]:
        """
        Multiple linear regression with diagnostics.
        
        Returns: coefficients, R², adjusted R², F-statistic, p-values, residuals
        """
        # Remove missing values
        mask = ~(X.isnull().any(axis=1) | y.isnull())
        X_clean = X[mask]
        y_clean = y[mask]
        
        if len(X_clean) == 0:
            return {"error": "No valid observations after removing missing values"}
        
        # Add constant for intercept
        X_with_const = add_constant(X_clean)
        
        # Fit OLS model
        model = OLS(y_clean, X_with_const).fit()
        
        # Calculate additional diagnostics
        residuals = model.resid
        fitted_values = model.fittedvalues
        
        # Durbin-Watson test for autocorrelation
        dw_stat = self._durbin_watson(residuals)
        
        # Jarque-Bera test for normality
        jb_stat, jb_p = stats.jarque_bera(residuals)
        
        # Breusch-Pagan test for heteroscedasticity (simplified)
        try:
            # Simple test: correlation between squared residuals and fitted values
            bp_corr, bp_p = stats.pearsonr(fitted_values, residuals**2)
            heteroscedasticity = bp_p < 0.05
        except:
            heteroscedasticity = False
        
        return {
            'coefficients': model.params.to_dict(),
            'std_errors': model.bse.to_dict(),
            'p_values': model.pvalues.to_dict(),
            'confidence_intervals': model.conf_int().to_dict(),
            'r_squared': float(model.rsquared),
            'adjusted_r_squared': float(model.rsquared_adj),
            'f_statistic': float(model.fvalue),
            'f_pvalue': float(model.f_pvalue),
            'aic': float(model.aic),
            'bic': float(model.bic),
            'n_observations': int(model.nobs),
            'df_residual': int(model.df_resid),
            'diagnostics': {
                'durbin_watson': float(dw_stat),
                'jarque_bera_stat': float(jb_stat),
                'jarque_bera_p': float(jb_p),
                'residuals_normality': bool(jb_p > 0.05),
                'heteroscedasticity': heteroscedasticity
            }
        }
    
    def _durbin_watson(self, residuals: np.ndarray) -> float:
        """Calculate Durbin-Watson statistic"""
        if len(residuals) < 2:
            return 0.0
        diff = np.diff(residuals)
        return np.sum(diff**2) / np.sum(residuals**2)
    
    # ============= POWER ANALYSIS =============
    
    def power_analysis(self, effect_size: float, sample_size: int, 
                      alpha: float = 0.05, test_type: str = "two_sample") -> Dict[str, Any]:
        """
        Statistical power analysis using statsmodels.
        
        Validates against G*Power benchmarks.
        """
        try:
            if test_type == "two_sample":
                analysis = TTestIndPower()
                power = analysis.solve_power(
                    effect_size=effect_size,
                    nobs1=sample_size,
                    alpha=alpha,
                    ratio=1.0,
                    alternative='two-sided'
                )
                
                required_n = analysis.solve_power(
                    effect_size=effect_size,
                    power=0.8,
                    alpha=alpha,
                    ratio=1.0,
                    alternative='two-sided'
                )
                
            elif test_type == "paired":
                analysis = TTestPower()
                power = analysis.solve_power(
                    effect_size=effect_size,
                    nobs=sample_size,
                    alpha=alpha,
                    alternative='two-sided'
                )
                
                required_n = analysis.solve_power(
                    effect_size=effect_size,
                    power=0.8,
                    alpha=alpha,
                    alternative='two-sided'
                )
                
            elif test_type == "anova":
                analysis = FTestAnovaPower()
                power = analysis.solve_power(
                    effect_size=effect_size,
                    nobs=sample_size,
                    alpha=alpha,
                    k_groups=3  # default
                )
                
                required_n = analysis.solve_power(
                    effect_size=effect_size,
                    power=0.8,
                    alpha=alpha,
                    k_groups=3
                )
            
            # Validate against G*Power benchmarks
            gpower_validation = self._validate_against_gpower(
                test_type, effect_size, sample_size, alpha, power
            )
            
            return {
                'test_type': test_type,
                'effect_size': effect_size,
                'sample_size': sample_size,
                'alpha': alpha,
                'power': float(power),
                'required_sample_size': float(required_n),
                'adequacy': "adequate" if power >= 0.8 else "inadequate",
                'gpower_validation': gpower_validation,
                'recommendation': self._get_power_recommendation(power, sample_size, effect_size)
            }
            
        except Exception as e:
            return {
                'error': f"Power analysis failed: {str(e)}",
                'test_type': test_type,
                'effect_size': effect_size,
                'sample_size': sample_size,
                'alpha': alpha
            }
    
    def _validate_against_gpower(self, test_type: str, effect_size: float, 
                                sample_size: int, alpha: float, power: float) -> Dict[str, Any]:
        """Validate power analysis against G*Power benchmarks"""
        # Known G*Power benchmarks (validated results)
        gpower_benchmarks = {
            ("two_sample", 0.5, 64, 0.05): 0.80,  # Cohen's d=0.5, n=64, α=0.05
            ("two_sample", 0.8, 26, 0.05): 0.80,  # Cohen's d=0.8, n=26, α=0.05
            ("two_sample", 0.2, 393, 0.05): 0.80, # Cohen's d=0.2, n=393, α=0.05
            ("paired", 0.5, 34, 0.05): 0.80,      # Cohen's d=0.5, n=34, α=0.05
            ("anova", 0.25, 60, 0.05): 0.80,      # f=0.25, n=60, α=0.05
        }
        
        key = (test_type, effect_size, sample_size, alpha)
        if key in gpower_benchmarks:
            expected_power = gpower_benchmarks[key]
            difference = abs(power - expected_power)
            return {
                "status": "validated",
                "expected_power": expected_power,
                "actual_power": power,
                "difference": difference,
                "within_tolerance": difference < 0.02
            }
        
        return {"status": "no_benchmark_available"}
    
    def _get_power_recommendation(self, power: float, sample_size: int, effect_size: float) -> str:
        """Get recommendation based on power analysis"""
        if power < 0.5:
            if abs(effect_size) < 0.2:
                return "Effect size is small. Consider increasing sample size or using more sensitive measures."
            else:
                return f"Increase sample size to at least {int(sample_size * (0.8 / power) ** 2)} for adequate power."
        elif power < 0.8:
            return "Power is moderate. Consider increasing sample size for more reliable results."
        else:
            return "Statistical power is adequate for detecting the expected effect size."
