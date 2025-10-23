"""
Scientific Validation Framework

Rigorous statistical validation framework for Q1/Nature-level scientific validation
with confidence intervals, power analysis, effect sizes, and reproducibility metrics.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from scipy import stats
from scipy.stats import t as t_dist, norm
import warnings

logger = logging.getLogger(__name__)

class ValidationLevel(Enum):
    """Validation rigor levels"""
    BASIC = "basic"  # Simple comparison
    INTERMEDIATE = "intermediate"  # Statistical tests
    RIGOROUS = "rigorous"  # Full statistical analysis
    PUBLICATION = "publication"  # Q1/Nature level

class StatisticalTest(Enum):
    """Statistical test types"""
    T_TEST = "t_test"
    MANN_WHITNEY = "mann_whitney"
    ANOVA = "anova"
    KRUSKAL_WALLIS = "kruskal_wallis"
    CHI_SQUARE = "chi_square"
    PEARSON_CORRELATION = "pearson"
    SPEARMAN_CORRELATION = "spearman"
    WILCOXON = "wilcoxon"

@dataclass
class ConfidenceInterval:
    """Confidence interval"""
    lower: float
    upper: float
    confidence_level: float
    mean: float
    std_error: float

@dataclass
class EffectSize:
    """Effect size measures"""
    cohens_d: Optional[float] = None
    r_squared: Optional[float] = None
    eta_squared: Optional[float] = None
    cramers_v: Optional[float] = None
    interpretation: str = ""

@dataclass
class PowerAnalysis:
    """Statistical power analysis"""
    statistical_power: float
    sample_size: int
    effect_size: float
    alpha: float
    achieved_power: bool

@dataclass
class ValidationResult:
    """Complete validation result"""
    test_name: str
    statistic: float
    p_value: float
    confidence_interval: Optional[ConfidenceInterval]
    effect_size: Optional[EffectSize]
    power_analysis: Optional[PowerAnalysis]
    is_significant: bool
    alpha: float
    interpretation: str
    recommendations: List[str]
    raw_data: Dict[str, Any] = field(default_factory=dict)

class ScientificValidator:
    """
    Scientific validation framework with Q1/Nature-level rigor
    
    Features:
    - Multiple statistical tests
    - Confidence intervals (95%, 99%)
    - Effect size calculations
    - Power analysis
    - Multiple testing correction
    - Cross-validation
    - Publication-ready reporting
    """
    
    def __init__(
        self,
        default_alpha: float = 0.05,
        default_confidence: float = 0.95,
        correction_method: str = "fdr_bh"  # Benjamini-Hochberg
    ):
        self.default_alpha = default_alpha
        self.default_confidence = default_confidence
        self.correction_method = correction_method
        
        logger.info("Scientific Validator initialized")
    
    def compare_means(
        self,
        group1: np.ndarray,
        group2: np.ndarray,
        paired: bool = False,
        test_type: str = "auto",
        alpha: float = None,
        confidence: float = None
    ) -> ValidationResult:
        """
        Compare means of two groups with full statistical analysis
        
        Args:
            group1: First group data
            group2: Second group data
            paired: Whether samples are paired
            test_type: Test type (auto, parametric, nonparametric)
            alpha: Significance level
            confidence: Confidence level for CI
            
        Returns:
            ValidationResult with complete analysis
        """
        alpha = alpha or self.default_alpha
        confidence = confidence or self.default_confidence
        
        # Check normality
        if test_type == "auto":
            normal1 = self._check_normality(group1)
            normal2 = self._check_normality(group2)
            use_parametric = normal1 and normal2
        else:
            use_parametric = test_type == "parametric"
        
        # Perform appropriate test
        if use_parametric:
            if paired:
                stat, p_value = stats.ttest_rel(group1, group2)
                test_name = "Paired t-test"
            else:
                stat, p_value = stats.ttest_ind(group1, group2)
                test_name = "Independent t-test"
        else:
            if paired:
                stat, p_value = stats.wilcoxon(group1, group2)
                test_name = "Wilcoxon signed-rank test"
            else:
                stat, p_value = stats.mannwhitneyu(group1, group2)
                test_name = "Mann-Whitney U test"
        
        # Calculate confidence interval for mean difference
        ci = self._calculate_mean_difference_ci(group1, group2, confidence)
        
        # Calculate effect size
        effect_size = self._calculate_effect_size_means(group1, group2)
        
        # Power analysis
        power = self._calculate_power_two_sample(group1, group2, alpha)
        
        # Interpretation
        is_significant = p_value < alpha
        interpretation = self._interpret_comparison(
            p_value, alpha, effect_size, ci, is_significant
        )
        
        # Recommendations
        recommendations = self._generate_recommendations_comparison(
            p_value, alpha, effect_size, power, len(group1), len(group2)
        )
        
        return ValidationResult(
            test_name=test_name,
            statistic=float(stat),
            p_value=float(p_value),
            confidence_interval=ci,
            effect_size=effect_size,
            power_analysis=power,
            is_significant=is_significant,
            alpha=alpha,
            interpretation=interpretation,
            recommendations=recommendations,
            raw_data={
                "group1_mean": float(np.mean(group1)),
                "group1_std": float(np.std(group1, ddof=1)),
                "group1_n": len(group1),
                "group2_mean": float(np.mean(group2)),
                "group2_std": float(np.std(group2, ddof=1)),
                "group2_n": len(group2),
                "mean_difference": float(np.mean(group1) - np.mean(group2))
            }
        )
    
    def validate_regression(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        alpha: float = None,
        confidence: float = None
    ) -> ValidationResult:
        """
        Validate regression predictions with comprehensive metrics
        
        Args:
            y_true: True values
            y_pred: Predicted values
            alpha: Significance level
            confidence: Confidence level
            
        Returns:
            ValidationResult with regression metrics
        """
        alpha = alpha or self.default_alpha
        confidence = confidence or self.default_confidence
        
        # Calculate regression metrics
        r_squared = stats.pearsonr(y_true, y_pred)[0] ** 2
        rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
        mae = np.mean(np.abs(y_true - y_pred))
        
        # Adjusted R²
        n = len(y_true)
        p = 1  # Number of predictors (simplified)
        adj_r_squared = 1 - (1 - r_squared) * (n - 1) / (n - p - 1)
        
        # Pearson correlation with significance
        r, p_value = stats.pearsonr(y_true, y_pred)
        
        # Confidence interval for R²
        ci = self._calculate_r_squared_ci(r_squared, n, confidence)
        
        # Effect size
        effect_size = EffectSize(
            r_squared=r_squared,
            interpretation=self._interpret_r_squared(r_squared)
        )
        
        # Interpretation
        is_significant = p_value < alpha
        interpretation = (
            f"R² = {r_squared:.4f} ({effect_size.interpretation}), "
            f"RMSE = {rmse:.4f}, MAE = {mae:.4f}. "
            f"Correlation is {'significant' if is_significant else 'not significant'} "
            f"(p = {p_value:.4f})."
        )
        
        # Recommendations
        recommendations = []
        if r_squared < 0.7:
            recommendations.append("R² < 0.7: Model explains less than 70% of variance. Consider improving model.")
        if rmse > np.std(y_true):
            recommendations.append("RMSE > std(y): Predictions are worse than using mean. Model needs improvement.")
        if p_value >= alpha:
            recommendations.append(f"p-value >= {alpha}: Correlation not statistically significant.")
        
        return ValidationResult(
            test_name="Regression Validation",
            statistic=r,
            p_value=p_value,
            confidence_interval=ci,
            effect_size=effect_size,
            power_analysis=None,
            is_significant=is_significant,
            alpha=alpha,
            interpretation=interpretation,
            recommendations=recommendations,
            raw_data={
                "r_squared": r_squared,
                "adj_r_squared": adj_r_squared,
                "rmse": rmse,
                "mae": mae,
                "mape": float(np.mean(np.abs((y_true - y_pred) / y_true))) * 100,
                "n_samples": n
            }
        )
    
    def validate_classification(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_proba: Optional[np.ndarray] = None,
        alpha: float = None,
        confidence: float = None
    ) -> ValidationResult:
        """
        Validate classification with comprehensive metrics
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_proba: Prediction probabilities (for AUC)
            alpha: Significance level
            confidence: Confidence level
            
        Returns:
            ValidationResult with classification metrics
        """
        alpha = alpha or self.default_alpha
        confidence = confidence or self.default_confidence
        
        # Calculate metrics
        accuracy = np.mean(y_true == y_pred)
        
        # Confusion matrix
        unique_classes = np.unique(np.concatenate([y_true, y_pred]))
        n_classes = len(unique_classes)
        
        # Calculate precision, recall, F1
        metrics_per_class = {}
        for cls in unique_classes:
            tp = np.sum((y_true == cls) & (y_pred == cls))
            fp = np.sum((y_true != cls) & (y_pred == cls))
            fn = np.sum((y_true == cls) & (y_pred != cls))
            tn = np.sum((y_true != cls) & (y_pred != cls))
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            
            metrics_per_class[str(cls)] = {
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "support": int(np.sum(y_true == cls))
            }
        
        # Overall metrics
        macro_precision = np.mean([m["precision"] for m in metrics_per_class.values()])
        macro_recall = np.mean([m["recall"] for m in metrics_per_class.values()])
        macro_f1 = np.mean([m["f1"] for m in metrics_per_class.values()])
        
        # Confidence interval for accuracy
        ci = self._calculate_binomial_ci(
            int(np.sum(y_true == y_pred)),
            len(y_true),
            confidence
        )
        
        # AUC if probabilities provided
        auc_roc = None
        if y_proba is not None and n_classes == 2:
            try:
                from sklearn.metrics import roc_auc_score
                auc_roc = roc_auc_score(y_true, y_proba)
            except:
                logger.warning("sklearn not available for AUC calculation")
        
        # Chi-square test for independence
        stat, p_value = self._chi_square_test(y_true, y_pred)
        
        # Effect size (Cramér's V)
        effect_size = EffectSize(
            cramers_v=self._calculate_cramers_v(y_true, y_pred),
            interpretation=self._interpret_cramers_v(
                self._calculate_cramers_v(y_true, y_pred)
            )
        )
        
        # Interpretation
        is_significant = p_value < alpha
        interpretation = (
            f"Accuracy = {accuracy:.4f} (95% CI: [{ci.lower:.4f}, {ci.upper:.4f}]), "
            f"Macro F1 = {macro_f1:.4f}. "
            + (f"AUC-ROC = {auc_roc:.4f}. " if auc_roc else "")
            + f"Predictions are {'significantly different from random' if is_significant else 'not significantly different from random'} "
            f"(χ² = {stat:.2f}, p = {p_value:.4f})."
        )
        
        # Recommendations
        recommendations = []
        if accuracy < 0.8:
            recommendations.append("Accuracy < 80%: Consider improving model or collecting more data.")
        if ci.upper - ci.lower > 0.2:
            recommendations.append("Wide CI (>0.2): Increase sample size for more precise estimates.")
        if auc_roc and auc_roc < 0.7:
            recommendations.append("AUC-ROC < 0.7: Poor discrimination ability.")
        
        return ValidationResult(
            test_name="Classification Validation",
            statistic=stat,
            p_value=p_value,
            confidence_interval=ci,
            effect_size=effect_size,
            power_analysis=None,
            is_significant=is_significant,
            alpha=alpha,
            interpretation=interpretation,
            recommendations=recommendations,
            raw_data={
                "accuracy": accuracy,
                "macro_precision": macro_precision,
                "macro_recall": macro_recall,
                "macro_f1": macro_f1,
                "auc_roc": auc_roc,
                "n_classes": n_classes,
                "n_samples": len(y_true),
                "per_class_metrics": metrics_per_class
            }
        )
    
    def _check_normality(
        self,
        data: np.ndarray,
        alpha: float = 0.05
    ) -> bool:
        """Check if data is normally distributed (Shapiro-Wilk test)"""
        if len(data) < 3:
            return False
        
        # Shapiro-Wilk test
        stat, p_value = stats.shapiro(data)
        return p_value > alpha
    
    def _calculate_mean_difference_ci(
        self,
        group1: np.ndarray,
        group2: np.ndarray,
        confidence: float
    ) -> ConfidenceInterval:
        """Calculate confidence interval for mean difference"""
        mean_diff = np.mean(group1) - np.mean(group2)
        
        # Pooled standard error
        n1, n2 = len(group1), len(group2)
        var1, var2 = np.var(group1, ddof=1), np.var(group2, ddof=1)
        pooled_se = np.sqrt(var1/n1 + var2/n2)
        
        # Degrees of freedom (Welch)
        df = (var1/n1 + var2/n2)**2 / ((var1/n1)**2/(n1-1) + (var2/n2)**2/(n2-1))
        
        # Critical value
        t_crit = t_dist.ppf((1 + confidence) / 2, df)
        
        # Confidence interval
        margin = t_crit * pooled_se
        
        return ConfidenceInterval(
            lower=mean_diff - margin,
            upper=mean_diff + margin,
            confidence_level=confidence,
            mean=mean_diff,
            std_error=pooled_se
        )
    
    def _calculate_effect_size_means(
        self,
        group1: np.ndarray,
        group2: np.ndarray
    ) -> EffectSize:
        """Calculate Cohen's d effect size"""
        mean_diff = np.mean(group1) - np.mean(group2)
        
        # Pooled standard deviation
        n1, n2 = len(group1), len(group2)
        var1, var2 = np.var(group1, ddof=1), np.var(group2, ddof=1)
        pooled_std = np.sqrt(((n1-1)*var1 + (n2-1)*var2) / (n1+n2-2))
        
        # Cohen's d
        cohens_d = mean_diff / pooled_std if pooled_std > 0 else 0
        
        return EffectSize(
            cohens_d=cohens_d,
            interpretation=self._interpret_cohens_d(cohens_d)
        )
    
    def _calculate_power_two_sample(
        self,
        group1: np.ndarray,
        group2: np.ndarray,
        alpha: float
    ) -> PowerAnalysis:
        """Calculate statistical power for two-sample test"""
        # Effect size
        effect_size_obj = self._calculate_effect_size_means(group1, group2)
        effect_size = abs(effect_size_obj.cohens_d) if effect_size_obj.cohens_d else 0
        
        # Sample sizes
        n1, n2 = len(group1), len(group2)
        n = (n1 + n2) / 2  # Harmonic mean
        
        # Non-centrality parameter
        delta = effect_size * np.sqrt(n / 2)
        
        # Critical value
        t_crit = t_dist.ppf(1 - alpha/2, n1 + n2 - 2)
        
        # Statistical power (simplified)
        # Actual calculation would use non-central t-distribution
        power = 1 - t_dist.cdf(t_crit - delta, n1 + n2 - 2)
        power = min(1.0, max(0.0, power))
        
        return PowerAnalysis(
            statistical_power=power,
            sample_size=n1 + n2,
            effect_size=effect_size,
            alpha=alpha,
            achieved_power=power >= 0.8
        )
    
    def _calculate_binomial_ci(
        self,
        successes: int,
        total: int,
        confidence: float
    ) -> ConfidenceInterval:
        """Calculate confidence interval for proportion (Wilson score)"""
        if total == 0:
            return ConfidenceInterval(0, 0, confidence, 0, 0)
        
        p = successes / total
        z = norm.ppf((1 + confidence) / 2)
        
        # Wilson score interval
        denominator = 1 + z**2 / total
        center = (p + z**2 / (2 * total)) / denominator
        margin = z * np.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / denominator
        
        return ConfidenceInterval(
            lower=max(0, center - margin),
            upper=min(1, center + margin),
            confidence_level=confidence,
            mean=p,
            std_error=np.sqrt(p * (1 - p) / total)
        )
    
    def _calculate_r_squared_ci(
        self,
        r_squared: float,
        n: int,
        confidence: float
    ) -> ConfidenceInterval:
        """Calculate confidence interval for R² (Fisher's z-transformation)"""
        r = np.sqrt(r_squared)
        
        # Fisher's z-transformation
        z = 0.5 * np.log((1 + r) / (1 - r))
        se_z = 1 / np.sqrt(n - 3)
        z_crit = norm.ppf((1 + confidence) / 2)
        
        # CI for z
        z_lower = z - z_crit * se_z
        z_upper = z + z_crit * se_z
        
        # Transform back to r
        r_lower = (np.exp(2 * z_lower) - 1) / (np.exp(2 * z_lower) + 1)
        r_upper = (np.exp(2 * z_upper) - 1) / (np.exp(2 * z_upper) + 1)
        
        # Square for R²
        return ConfidenceInterval(
            lower=max(0, r_lower**2),
            upper=min(1, r_upper**2),
            confidence_level=confidence,
            mean=r_squared,
            std_error=se_z
        )
    
    def _chi_square_test(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray
    ) -> Tuple[float, float]:
        """Perform chi-square test of independence"""
        from scipy.stats import chi2_contingency
        
        # Create contingency table
        unique_true = np.unique(y_true)
        unique_pred = np.unique(y_pred)
        
        contingency = np.zeros((len(unique_true), len(unique_pred)))
        for i, true_class in enumerate(unique_true):
            for j, pred_class in enumerate(unique_pred):
                contingency[i, j] = np.sum((y_true == true_class) & (y_pred == pred_class))
        
        chi2, p_value, dof, expected = chi2_contingency(contingency)
        return chi2, p_value
    
    def _calculate_cramers_v(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray
    ) -> float:
        """Calculate Cramér's V effect size for categorical data"""
        chi2, p_value = self._chi_square_test(y_true, y_pred)
        n = len(y_true)
        
        # Number of categories
        k = min(len(np.unique(y_true)), len(np.unique(y_pred)))
        
        # Cramér's V
        cramers_v = np.sqrt(chi2 / (n * (k - 1))) if k > 1 else 0
        return cramers_v
    
    def multiple_testing_correction(
        self,
        p_values: List[float],
        method: str = None
    ) -> List[float]:
        """
        Apply multiple testing correction
        
        Args:
            p_values: List of p-values
            method: Correction method (bonferroni, fdr_bh, holm)
            
        Returns:
            Corrected p-values
        """
        method = method or self.correction_method
        p_array = np.array(p_values)
        
        if method == "bonferroni":
            return (p_array * len(p_array)).tolist()
        
        elif method == "fdr_bh":  # Benjamini-Hochberg
            n = len(p_array)
            sorted_indices = np.argsort(p_array)
            sorted_p = p_array[sorted_indices]
            
            # BH correction
            corrected = sorted_p * n / (np.arange(1, n + 1))
            corrected = np.minimum.accumulate(corrected[::-1])[::-1]
            
            # Restore original order
            result = np.empty_like(corrected)
            result[sorted_indices] = corrected
            
            return result.tolist()
        
        elif method == "holm":
            n = len(p_array)
            sorted_indices = np.argsort(p_array)
            sorted_p = p_array[sorted_indices]
            
            # Holm correction
            corrected = sorted_p * (n - np.arange(n))
            corrected = np.minimum.accumulate(corrected)
            
            # Restore original order
            result = np.empty_like(corrected)
            result[sorted_indices] = corrected
            
            return result.tolist()
        
        else:
            return p_values
    
    # Interpretation methods
    def _interpret_cohens_d(self, d: float) -> str:
        """Interpret Cohen's d effect size"""
        d_abs = abs(d)
        if d_abs < 0.2:
            return "negligible effect"
        elif d_abs < 0.5:
            return "small effect"
        elif d_abs < 0.8:
            return "medium effect"
        else:
            return "large effect"
    
    def _interpret_r_squared(self, r2: float) -> str:
        """Interpret R² value"""
        if r2 < 0.3:
            return "weak fit"
        elif r2 < 0.5:
            return "moderate fit"
        elif r2 < 0.7:
            return "good fit"
        else:
            return "excellent fit"
    
    def _interpret_cramers_v(self, v: float) -> str:
        """Interpret Cramér's V"""
        if v < 0.1:
            return "negligible association"
        elif v < 0.3:
            return "weak association"
        elif v < 0.5:
            return "moderate association"
        else:
            return "strong association"
    
    def _interpret_comparison(
        self,
        p_value: float,
        alpha: float,
        effect_size: EffectSize,
        ci: ConfidenceInterval,
        is_significant: bool
    ) -> str:
        """Generate interpretation for comparison"""
        interpretation = []
        
        if is_significant:
            interpretation.append(
                f"The difference is statistically significant (p = {p_value:.4f} < {alpha})."
            )
        else:
            interpretation.append(
                f"The difference is not statistically significant (p = {p_value:.4f} >= {alpha})."
            )
        
        if effect_size.cohens_d is not None:
            interpretation.append(
                f"Effect size: Cohen's d = {effect_size.cohens_d:.3f} ({effect_size.interpretation})."
            )
        
        interpretation.append(
            f"95% CI for mean difference: [{ci.lower:.4f}, {ci.upper:.4f}]."
        )
        
        if ci.lower * ci.upper > 0:
            interpretation.append("CI does not include zero, supporting a real difference.")
        else:
            interpretation.append("CI includes zero, difference may not be meaningful.")
        
        return " ".join(interpretation)
    
    def _generate_recommendations_comparison(
        self,
        p_value: float,
        alpha: float,
        effect_size: EffectSize,
        power: PowerAnalysis,
        n1: int,
        n2: int
    ) -> List[str]:
        """Generate recommendations for comparison"""
        recommendations = []
        
        if p_value >= alpha and p_value < alpha * 2:
            recommendations.append(
                f"p-value close to threshold ({p_value:.4f}). Consider collecting more data."
            )
        
        if power and not power.achieved_power:
            recommendations.append(
                f"Statistical power ({power.statistical_power:.2f}) < 0.8. "
                f"Increase sample size for adequate power."
            )
        
        if n1 < 30 or n2 < 30:
            recommendations.append(
                "Small sample size (<30). Results may be unreliable. Collect more data."
            )
        
        if effect_size.cohens_d is not None and abs(effect_size.cohens_d) < 0.2:
            recommendations.append(
                "Very small effect size. Practical significance may be limited."
            )
        
        return recommendations



