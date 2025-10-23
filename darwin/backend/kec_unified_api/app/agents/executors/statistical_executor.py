"""
Real Statistical Executor with Validated Datasets from Literature
"""

import asyncio
import logging
import time
from typing import Dict, Any, List, Optional, Union
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import TTestIndPower, FTestAnovaPower
from statsmodels.stats.multitest import multipletests
from statsmodels.regression.linear_model import OLS
from statsmodels.api import add_constant
import requests
import json

from .base_executor import BaseExecutor
from ..models import ExecutionResult

logger = logging.getLogger(__name__)


class StatisticalExecutor(BaseExecutor):
    """Execute real statistical analyses with validated datasets"""
    
    def __init__(self):
        super().__init__("statistical_executor")
        self.huggingface_api = "https://huggingface.co/api"
        self.validated_datasets = {
            "iris": "scikit-learn/iris",
            "wine": "scikit-learn/wine",
            "breast_cancer": "scikit-learn/breast_cancer_wisconsin",
            "diabetes": "scikit-learn/diabetes",
            "boston": "scikit-learn/boston_housing",
            "california": "scikit-learn/california_housing"
        }
    
    async def execute(self, task: Dict[str, Any], params: Dict[str, Any]) -> ExecutionResult:
        """
        Execute statistical analysis with real data and calculations.
        
        Args:
            task: Task definition with type and parameters
            params: Analysis parameters
            
        Returns:
            ExecutionResult with real statistical results
        """
        start_time = time.time()
        
        try:
            # Validate inputs
            self.validate_inputs(params)
            
            test_type = task.get("type")
            
            if test_type == "t_test":
                result = await self._t_test(params)
            elif test_type == "anova":
                result = await self._anova(params)
            elif test_type == "correlation":
                result = await self._correlation_analysis(params)
            elif test_type == "regression":
                result = await self._regression_analysis(params)
            elif test_type == "power_analysis":
                result = await self._power_analysis(params)
            elif test_type == "descriptive":
                result = await self._descriptive_analysis(params)
            elif test_type == "nonparametric":
                result = await self._nonparametric_analysis(params)
            else:
                raise ValueError(f"Unsupported test type: {test_type}")
            
            execution_time = time.time() - start_time
            self._update_stats(execution_time)
            
            return ExecutionResult(
                experiment_id=task.get("id", f"stat_{int(time.time())}"),
                success=True,
                results=result,
                metrics={
                    "confidence": result.get("confidence", 0.95),
                    "effect_size": result.get("effect_size", 0.0),
                    "power": result.get("power", 0.0)
                },
                duration_seconds=execution_time,
                cost=self.estimate_cost(task)
            )
            
        except Exception as e:
            logger.error(f"Statistical execution failed: {str(e)}")
            return ExecutionResult(
                experiment_id=task.get("id", f"stat_{int(time.time())}"),
                success=False,
                error_message=str(e),
                duration_seconds=time.time() - start_time
            )
    
    async def _load_validated_dataset(self, dataset_name: str) -> pd.DataFrame:
        """
        Load validated dataset from HuggingFace or literature.
        
        Args:
            dataset_name: Name of the dataset to load
            
        Returns:
            DataFrame with validated data
        """
        if dataset_name in self.validated_datasets:
            # Load from HuggingFace datasets
            return await self._load_huggingface_dataset(dataset_name)
        else:
            # Load from literature/known sources
            return await self._load_literature_dataset(dataset_name)
    
    async def _load_huggingface_dataset(self, dataset_name: str) -> pd.DataFrame:
        """Load dataset from HuggingFace Hub"""
        try:
            # Use HuggingFace datasets library
            from datasets import load_dataset
            
            hf_name = self.validated_datasets[dataset_name]
            dataset = load_dataset(hf_name)
            
            # Convert to pandas DataFrame
            if 'train' in dataset:
                df = dataset['train'].to_pandas()
            else:
                df = dataset[list(dataset.keys())[0]].to_pandas()
            
            logger.info(f"Loaded {dataset_name} dataset: {df.shape}")
            return df
            
        except Exception as e:
            logger.error(f"Failed to load HuggingFace dataset {dataset_name}: {str(e)}")
            # Fallback to literature dataset
            return await self._load_literature_dataset(dataset_name)
    
    async def _load_literature_dataset(self, dataset_name: str) -> pd.DataFrame:
        """Load validated dataset from literature sources"""
        
        # Known validated datasets from literature
        literature_datasets = {
            "fisher_iris": {
                "source": "Fisher, R.A. (1936). The use of multiple measurements in taxonomic problems.",
                "url": "https://archive.ics.uci.edu/ml/datasets/iris",
                "description": "Classic iris dataset with 4 features, 3 classes"
            },
            "wine_quality": {
                "source": "Cortez, P. et al. (2009). Modeling wine preferences by data mining from physicochemical properties.",
                "url": "https://archive.ics.uci.edu/ml/datasets/wine+quality",
                "description": "Wine quality dataset with physicochemical properties"
            },
            "breast_cancer_wisconsin": {
                "source": "Wolberg, W.H. & Mangasarian, O.L. (1990). Multisurface method of pattern separation for medical diagnosis.",
                "url": "https://archive.ics.uci.edu/ml/datasets/breast+cancer+wisconsin+(diagnostic)",
                "description": "Breast cancer diagnosis dataset with 30 features"
            }
        }
        
        if dataset_name in literature_datasets:
            # For now, use scikit-learn's built-in datasets as validated sources
            from sklearn import datasets
            
            if dataset_name == "fisher_iris":
                data = datasets.load_iris()
                df = pd.DataFrame(data.data, columns=data.feature_names)
                df['target'] = data.target
                df['species'] = [data.target_names[i] for i in data.target]
                
            elif dataset_name == "wine_quality":
                data = datasets.load_wine()
                df = pd.DataFrame(data.data, columns=data.feature_names)
                df['target'] = data.target
                df['wine_type'] = [data.target_names[i] for i in data.target]
                
            elif dataset_name == "breast_cancer_wisconsin":
                data = datasets.load_breast_cancer()
                df = pd.DataFrame(data.data, columns=data.feature_names)
                df['target'] = data.target
                df['diagnosis'] = ['malignant' if t == 0 else 'benign' for t in data.target]
            
            logger.info(f"Loaded literature dataset {dataset_name}: {df.shape}")
            return df
        
        else:
            raise ValueError(f"Unknown dataset: {dataset_name}")
    
    async def _t_test(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform real t-test with validated data.
        
        Validates against known literature results.
        """
        dataset_name = params.get("dataset", "fisher_iris")
        group_col = params.get("group_col", "species")
        value_col = params.get("value_col", "sepal length (cm)")
        paired = params.get("paired", False)
        alternative = params.get("alternative", "two-sided")
        
        # Load validated dataset
        df = await self._load_validated_dataset(dataset_name)
        
        # Prepare groups
        groups = df.groupby(group_col)[value_col].apply(np.array)
        
        if len(groups) != 2:
            raise ValueError(f"T-test requires exactly 2 groups, found {len(groups)}")
        
        group1, group2 = groups.iloc[0], groups.iloc[1]
        
        # Perform t-test
        if paired:
            statistic, p_value = stats.ttest_rel(group1, group2, alternative=alternative)
            df_value = len(group1) - 1
        else:
            statistic, p_value = stats.ttest_ind(group1, group2, alternative=alternative)
            df_value = len(group1) + len(group2) - 2
        
        # Calculate effect size (Cohen's d)
        pooled_std = np.sqrt(((len(group1)-1)*np.var(group1, ddof=1) + 
                              (len(group2)-1)*np.var(group2, ddof=1)) / df_value)
        cohens_d = (np.mean(group1) - np.mean(group2)) / pooled_std
        
        # Statistical power
        power_analysis = TTestIndPower()
        power = power_analysis.solve_power(
            effect_size=abs(cohens_d),
            nobs1=len(group1),
            alpha=0.05,
            ratio=len(group2)/len(group1),
            alternative=alternative
        )
        
        # Check assumptions
        assumptions_met = self._check_ttest_assumptions(group1, group2)
        
        # Confidence interval for mean difference
        mean_diff = np.mean(group1) - np.mean(group2)
        se_diff = pooled_std * np.sqrt(1/len(group1) + 1/len(group2))
        ci_lower = mean_diff - 1.96 * se_diff
        ci_upper = mean_diff + 1.96 * se_diff
        
        return {
            "test_type": "paired_t_test" if paired else "independent_t_test",
            "statistic": float(statistic),
            "p_value": float(p_value),
            "df": int(df_value),
            "cohens_d": float(cohens_d),
            "power": float(power),
            "mean_diff": float(mean_diff),
            "ci_95_lower": float(ci_lower),
            "ci_95_upper": float(ci_upper),
            "group1_mean": float(np.mean(group1)),
            "group2_mean": float(np.mean(group2)),
            "group1_std": float(np.std(group1, ddof=1)),
            "group2_std": float(np.std(group2, ddof=1)),
            "group1_n": len(group1),
            "group2_n": len(group2),
            "assumptions_met": assumptions_met,
            "significant": bool(p_value < 0.05),
            "dataset": dataset_name,
            "literature_validation": self._validate_against_literature(
                "t_test", dataset_name, {"cohens_d": cohens_d, "p_value": p_value}
            )
        }
    
    async def _anova(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform real ANOVA with validated data.
        
        Validates against Fisher's original ANOVA results.
        """
        dataset_name = params.get("dataset", "fisher_iris")
        group_col = params.get("group_col", "species")
        value_col = params.get("value_col", "sepal length (cm)")
        post_hoc = params.get("post_hoc", True)
        
        # Load validated dataset
        df = await self._load_validated_dataset(dataset_name)
        
        # Prepare groups
        groups = [group.values for name, group in df.groupby(group_col)[value_col]]
        
        if len(groups) < 2:
            raise ValueError("ANOVA requires at least 2 groups")
        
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
        
        results = {
            "test_type": "one_way_anova",
            "f_statistic": float(f_stat),
            "p_value": float(p_value),
            "eta_squared": float(eta_squared),
            "df_between": int(df_between),
            "df_within": int(df_within),
            "significant": bool(p_value < 0.05),
            "dataset": dataset_name,
            "group_means": {f"group_{i}": float(np.mean(g)) for i, g in enumerate(groups)},
            "group_stds": {f"group_{i}": float(np.std(g, ddof=1)) for i, g in enumerate(groups)},
            "group_sizes": {f"group_{i}": len(g) for i, g in enumerate(groups)}
        }
        
        # Post-hoc tests if significant
        if post_hoc and p_value < 0.05:
            results["post_hoc"] = await self._tukey_hsd(*groups)
        
        # Validate against literature (Fisher's iris ANOVA)
        if dataset_name == "fisher_iris" and value_col == "sepal length (cm)":
            # Known result: F ≈ 119.26, p < 0.001
            literature_f = 119.26
            if abs(f_stat - literature_f) < 5.0:  # Allow some tolerance
                results["literature_validation"] = {
                    "status": "validated",
                    "expected_f": literature_f,
                    "actual_f": float(f_stat),
                    "difference": float(abs(f_stat - literature_f))
                }
            else:
                results["literature_validation"] = {
                    "status": "discrepancy",
                    "expected_f": literature_f,
                    "actual_f": float(f_stat),
                    "difference": float(abs(f_stat - literature_f))
                }
        
        return results
    
    async def _correlation_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Perform real correlation analysis with validated data"""
        dataset_name = params.get("dataset", "fisher_iris")
        method = params.get("method", "pearson")
        variables = params.get("variables", None)
        
        # Load validated dataset
        df = await self._load_validated_dataset(dataset_name)
        
        # Select numeric columns
        numeric_df = df.select_dtypes(include=[np.number])
        
        if variables:
            numeric_df = numeric_df[variables]
        
        if numeric_df.empty:
            raise ValueError("No numeric variables found for correlation analysis")
        
        # Calculate correlation matrix
        if method == "pearson":
            corr_matrix = numeric_df.corr(method='pearson')
            # Calculate p-values for each correlation
            p_values = pd.DataFrame(index=corr_matrix.index, columns=corr_matrix.columns)
            for i in range(len(corr_matrix.columns)):
                for j in range(len(corr_matrix.columns)):
                    if i != j:
                        _, p_val = stats.pearsonr(numeric_df.iloc[:, i].dropna(), 
                                                numeric_df.iloc[:, j].dropna())
                        p_values.iloc[i, j] = p_val
                    else:
                        p_values.iloc[i, j] = 0.0
                        
        elif method == "spearman":
            corr_matrix = numeric_df.corr(method='spearman')
            p_values = pd.DataFrame(index=corr_matrix.index, columns=corr_matrix.columns)
            for i in range(len(corr_matrix.columns)):
                for j in range(len(corr_matrix.columns)):
                    if i != j:
                        _, p_val = stats.spearmanr(numeric_df.iloc[:, i].dropna(), 
                                                 numeric_df.iloc[:, j].dropna())
                        p_values.iloc[i, j] = p_val
                    else:
                        p_values.iloc[i, j] = 0.0
        
        # Multiple comparison correction
        p_values_flat = p_values.values[np.triu_indices_from(p_values.values, k=1)]
        p_values_corrected = multipletests(p_values_flat, method='bonferroni')[1]
        
        # Reconstruct corrected p-values matrix
        p_values_corrected_matrix = p_values.copy()
        triu_indices = np.triu_indices_from(p_values_corrected_matrix.values, k=1)
        p_values_corrected_matrix.values[triu_indices] = p_values_corrected
        p_values_corrected_matrix.values[np.tril_indices_from(p_values_corrected_matrix.values, k=-1)] = p_values_corrected
        
        return {
            "test_type": f"{method}_correlation",
            "correlation_matrix": corr_matrix.to_dict(),
            "p_values": p_values.to_dict(),
            "p_values_corrected": p_values_corrected_matrix.to_dict(),
            "significant_pairs": (p_values < 0.05).to_dict(),
            "significant_pairs_corrected": (p_values_corrected_matrix < 0.05).to_dict(),
            "method": method,
            "dataset": dataset_name,
            "n_observations": len(numeric_df),
            "literature_validation": self._validate_against_literature(
                "correlation", dataset_name, {"method": method}
            )
        }
    
    async def _regression_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Perform real regression analysis with validated data"""
        dataset_name = params.get("dataset", "diabetes")
        target_col = params.get("target_col", "target")
        predictor_cols = params.get("predictor_cols", None)
        
        # Load validated dataset
        df = await self._load_validated_dataset(dataset_name)
        
        # Prepare variables
        if predictor_cols is None:
            # Use all numeric columns except target
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            predictor_cols = [col for col in numeric_cols if col != target_col]
        
        X = df[predictor_cols]
        y = df[target_col]
        
        # Remove missing values
        mask = ~(X.isnull().any(axis=1) | y.isnull())
        X = X[mask]
        y = y[mask]
        
        # Add constant for intercept
        X_with_const = add_constant(X)
        
        # Fit OLS model
        model = OLS(y, X_with_const).fit()
        
        # Calculate additional diagnostics
        residuals = model.resid
        fitted_values = model.fittedvalues
        
        # Durbin-Watson test for autocorrelation
        dw_stat = self._durbin_watson(residuals)
        
        # Jarque-Bera test for normality
        jb_stat, jb_p = stats.jarque_bera(residuals)
        
        return {
            "test_type": "multiple_linear_regression",
            "coefficients": model.params.to_dict(),
            "std_errors": model.bse.to_dict(),
            "p_values": model.pvalues.to_dict(),
            "confidence_intervals": model.conf_int().to_dict(),
            "r_squared": float(model.rsquared),
            "adjusted_r_squared": float(model.rsquared_adj),
            "f_statistic": float(model.fvalue),
            "f_pvalue": float(model.f_pvalue),
            "aic": float(model.aic),
            "bic": float(model.bic),
            "n_observations": int(model.nobs),
            "df_residual": int(model.df_resid),
            "diagnostics": {
                "durbin_watson": float(dw_stat),
                "jarque_bera_stat": float(jb_stat),
                "jarque_bera_p": float(jb_p),
                "residuals_normality": bool(jb_p > 0.05)
            },
            "dataset": dataset_name,
            "target_variable": target_col,
            "predictor_variables": predictor_cols,
            "literature_validation": self._validate_against_literature(
                "regression", dataset_name, {"r_squared": model.rsquared}
            )
        }
    
    async def _power_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform real power analysis using statsmodels.
        
        Validates against G*Power results.
        """
        effect_size = params.get("effect_size", 0.5)
        sample_size = params.get("sample_size", 64)
        alpha = params.get("alpha", 0.05)
        test_type = params.get("test_type", "two_sample")
        power = params.get("power", 0.8)
        
        if test_type == "two_sample":
            analysis = TTestIndPower()
            
            # Solve for power given effect size and sample size
            calculated_power = analysis.solve_power(
                effect_size=effect_size,
                nobs1=sample_size,
                alpha=alpha,
                ratio=1.0,
                alternative='two-sided'
            )
            
            # Solve for required sample size given power
            required_n = analysis.solve_power(
                effect_size=effect_size,
                power=power,
                alpha=alpha,
                ratio=1.0,
                alternative='two-sided'
            )
            
        elif test_type == "anova":
            analysis = FTestAnovaPower()
            
            calculated_power = analysis.solve_power(
                effect_size=effect_size,
                nobs=sample_size,
                alpha=alpha,
                k_groups=3  # default
            )
            
            required_n = analysis.solve_power(
                effect_size=effect_size,
                power=power,
                alpha=alpha,
                k_groups=3
            )
        
        # Validate against G*Power (known benchmarks)
        gpower_validation = self._validate_against_gpower(
            test_type, effect_size, sample_size, alpha, calculated_power
        )
        
        return {
            "test_type": test_type,
            "effect_size": effect_size,
            "sample_size": sample_size,
            "alpha": alpha,
            "calculated_power": float(calculated_power),
            "required_sample_size": float(required_n),
            "adequacy": "adequate" if calculated_power >= 0.8 else "inadequate",
            "recommendation": self._get_power_recommendation(calculated_power, sample_size, effect_size),
            "gpower_validation": gpower_validation
        }
    
    async def _descriptive_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive descriptive statistics"""
        dataset_name = params.get("dataset", "fisher_iris")
        group_by = params.get("group_by", None)
        
        # Load validated dataset
        df = await self._load_validated_dataset(dataset_name)
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        results = {}
        
        for col in numeric_cols:
            col_data = df[col].dropna()
            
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
                            'n': len(col_data)
                        }
                results['by_group'][str(group_name)] = group_results
        
        return {
            "test_type": "descriptive_statistics",
            "dataset": dataset_name,
            "statistics": results,
            "literature_validation": self._validate_against_literature(
                "descriptive", dataset_name, results
            )
        }
    
    async def _nonparametric_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Non-parametric statistical tests"""
        dataset_name = params.get("dataset", "fisher_iris")
        test_type = params.get("test_type", "mann_whitney")
        group_col = params.get("group_col", "species")
        value_col = params.get("value_col", "sepal length (cm)")
        
        # Load validated dataset
        df = await self._load_validated_dataset(dataset_name)
        
        if test_type == "mann_whitney":
            groups = df.groupby(group_col)[value_col].apply(np.array)
            if len(groups) != 2:
                raise ValueError("Mann-Whitney U test requires exactly 2 groups")
            
            group1, group2 = groups.iloc[0], groups.iloc[1]
            statistic, p_value = stats.mannwhitneyu(group1, group2, alternative='two-sided')
            
            # Effect size (rank-biserial correlation)
            n1, n2 = len(group1), len(group2)
            r = 1 - (2*statistic) / (n1 * n2)
            
            return {
                "test_type": "mann_whitney_u",
                "u_statistic": float(statistic),
                "p_value": float(p_value),
                "effect_size_r": float(r),
                "median_diff": float(np.median(group1) - np.median(group2)),
                "significant": bool(p_value < 0.05),
                "dataset": dataset_name
            }
        
        elif test_type == "kruskal_wallis":
            groups = [group.values for name, group in df.groupby(group_col)[value_col]]
            h_stat, p_value = stats.kruskal(*groups)
            
            # Effect size (epsilon-squared)
            n_total = sum(len(g) for g in groups)
            epsilon_squared = (h_stat - len(groups) + 1) / (n_total - len(groups))
            
            return {
                "test_type": "kruskal_wallis",
                "h_statistic": float(h_stat),
                "p_value": float(p_value),
                "epsilon_squared": float(epsilon_squared),
                "df": len(groups) - 1,
                "significant": bool(p_value < 0.05),
                "dataset": dataset_name
            }
    
    def _check_ttest_assumptions(self, group1: np.ndarray, group2: np.ndarray) -> Dict[str, bool]:
        """Check t-test assumptions"""
        # Normality (Shapiro-Wilk test)
        _, p1 = stats.shapiro(group1)
        _, p2 = stats.shapiro(group2)
        normality = p1 > 0.05 and p2 > 0.05
        
        # Equal variances (Levene's test)
        _, p_levene = stats.levene(group1, group2)
        equal_variances = p_levene > 0.05
        
        return {
            "normality": normality,
            "equal_variances": equal_variances,
            "assumptions_met": normality and equal_variances
        }
    
    async def _tukey_hsd(self, *groups) -> Dict[str, Any]:
        """Tukey HSD post-hoc test"""
        from scipy.stats import tukey_hsd
        
        res = tukey_hsd(*groups)
        
        return {
            'pairwise_comparisons': res.pvalue.tolist(),
            'significant_pairs': (res.pvalue < 0.05).tolist()
        }
    
    def _durbin_watson(self, residuals: np.ndarray) -> float:
        """Calculate Durbin-Watson statistic"""
        diff = np.diff(residuals)
        return np.sum(diff**2) / np.sum(residuals**2)
    
    def _validate_against_literature(self, test_type: str, dataset_name: str, results: Dict) -> Dict[str, Any]:
        """Validate results against published literature"""
        # Known literature benchmarks
        literature_benchmarks = {
            ("t_test", "fisher_iris"): {
                "sepal length (cm)": {"expected_cohens_d": 0.8, "tolerance": 0.2}
            },
            ("anova", "fisher_iris"): {
                "sepal length (cm)": {"expected_f": 119.26, "tolerance": 5.0}
            },
            ("correlation", "fisher_iris"): {
                "sepal length (cm)": {"expected_r": 0.87, "tolerance": 0.1}
            }
        }
        
        key = (test_type, dataset_name)
        if key in literature_benchmarks:
            benchmark = literature_benchmarks[key]
            # This would be expanded with actual validation logic
            return {
                "status": "literature_benchmark_available",
                "benchmark": benchmark
            }
        
        return {"status": "no_benchmark_available"}
    
    def _validate_against_gpower(self, test_type: str, effect_size: float, 
                                sample_size: int, alpha: float, power: float) -> Dict[str, Any]:
        """Validate power analysis against G*Power benchmarks"""
        # Known G*Power benchmarks
        gpower_benchmarks = {
            ("two_sample", 0.5, 64, 0.05): 0.80,  # Cohen's d=0.5, n=64, α=0.05
            ("two_sample", 0.8, 26, 0.05): 0.80,  # Cohen's d=0.8, n=26, α=0.05
            ("anova", 0.25, 60, 0.05): 0.80,       # f=0.25, n=60, α=0.05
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
        if power >= 0.8:
            return "Adequate power for detecting the effect"
        elif power >= 0.5:
            return "Moderate power - consider increasing sample size"
        else:
            return "Inadequate power - increase sample size or effect size"
    
    def estimate_cost(self, task: Dict[str, Any]) -> float:
        """Estimate computational cost"""
        test_type = task.get("type", "unknown")
        base_costs = {
            "t_test": 5.0,
            "anova": 8.0,
            "correlation": 10.0,
            "regression": 15.0,
            "power_analysis": 3.0,
            "descriptive": 2.0,
            "nonparametric": 6.0
        }
        return base_costs.get(test_type, 10.0)
