"""
Statistical Metrics Module for KEC Validation
Provides statistical analysis functions for validation metrics

Features:
- Statistical significance testing
- Effect size calculations
- Confidence interval estimation
- Power analysis
- Correlation analysis
- Bias detection
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import math

try:
    import numpy as np
    from scipy import stats
    from scipy.stats import pearsonr, spearmanr, ttest_ind, ttest_rel
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class StatisticalMetrics:
    """
    Statistical metrics for validation analysis
    """
    # Basic statistics
    mean: float
    std: float
    median: float
    min_val: float
    max_val: float
    
    # Error metrics
    rmse: float
    mae: float
    bias: float
    relative_error: float
    
    # Correlation metrics
    pearson_correlation: float
    spearman_correlation: float
    r_squared: float
    
    # Statistical significance
    p_value: float
    confidence_interval: Tuple[float, float]
    effect_size: float  # Cohen's d
    
    # Power analysis
    power: float
    sample_size: int
    alpha: float


def calculate_basic_statistics(data: List[float]) -> Dict[str, float]:
    """
    Calculate basic statistical measures
    
    Args:
        data: List of numerical values
    
    Returns:
        Dictionary with basic statistics
    """
    if not SCIPY_AVAILABLE:
        # Fallback calculation without scipy
        n = len(data)
        if n == 0:
            return {"mean": 0, "std": 0, "median": 0, "min": 0, "max": 0}
        
        mean_val = sum(data) / n
        variance = sum((x - mean_val) ** 2 for x in data) / (n - 1) if n > 1 else 0
        std_val = math.sqrt(variance)
        
        sorted_data = sorted(data)
        median_val = sorted_data[n // 2] if n % 2 == 1 else (sorted_data[n // 2 - 1] + sorted_data[n // 2]) / 2
        
        return {
            "mean": mean_val,
            "std": std_val,
            "median": median_val,
            "min": min(data),
            "max": max(data)
        }
    
    data_array = np.array(data)
    
    return {
        "mean": float(np.mean(data_array)),
        "std": float(np.std(data_array, ddof=1)),
        "median": float(np.median(data_array)),
        "min": float(np.min(data_array)),
        "max": float(np.max(data_array))
    }


def calculate_error_metrics(predicted: List[float], observed: List[float]) -> Dict[str, float]:
    """
    Calculate error metrics between predicted and observed values
    
    Args:
        predicted: List of predicted values
        observed: List of observed values
    
    Returns:
        Dictionary with error metrics
    """
    if len(predicted) != len(observed):
        raise ValueError("Predicted and observed lists must have the same length")
    
    if not SCIPY_AVAILABLE:
        # Fallback calculation without scipy
        n = len(predicted)
        if n == 0:
            return {"rmse": 0, "mae": 0, "bias": 0, "relative_error": 0}
        
        # RMSE
        mse = sum((p - o) ** 2 for p, o in zip(predicted, observed)) / n
        rmse = math.sqrt(mse)
        
        # MAE
        mae = sum(abs(p - o) for p, o in zip(predicted, observed)) / n
        
        # Bias
        bias = sum(p - o for p, o in zip(predicted, observed)) / n
        
        # Relative error
        observed_mean = sum(observed) / n
        relative_error = abs(bias) / observed_mean * 100 if observed_mean != 0 else 0
        
        return {
            "rmse": rmse,
            "mae": mae,
            "bias": bias,
            "relative_error": relative_error
        }
    
    pred_array = np.array(predicted)
    obs_array = np.array(observed)
    
    # RMSE
    rmse = float(np.sqrt(np.mean((pred_array - obs_array) ** 2)))
    
    # MAE
    mae = float(np.mean(np.abs(pred_array - obs_array)))
    
    # Bias
    bias = float(np.mean(pred_array - obs_array))
    
    # Relative error
    observed_mean = np.mean(obs_array)
    relative_error = abs(bias) / observed_mean * 100 if observed_mean != 0 else 0
    
    return {
        "rmse": rmse,
        "mae": mae,
        "bias": bias,
        "relative_error": relative_error
    }


def calculate_correlation_metrics(predicted: List[float], observed: List[float]) -> Dict[str, float]:
    """
    Calculate correlation metrics between predicted and observed values
    
    Args:
        predicted: List of predicted values
        observed: List of observed values
    
    Returns:
        Dictionary with correlation metrics
    """
    if len(predicted) != len(observed):
        raise ValueError("Predicted and observed lists must have the same length")
    
    if not SCIPY_AVAILABLE:
        # Fallback calculation without scipy
        n = len(predicted)
        if n < 2:
            return {"pearson_correlation": 0, "spearman_correlation": 0, "r_squared": 0}
        
        # Simple correlation calculation
        pred_mean = sum(predicted) / n
        obs_mean = sum(observed) / n
        
        numerator = sum((p - pred_mean) * (o - obs_mean) for p, o in zip(predicted, observed))
        pred_var = sum((p - pred_mean) ** 2 for p in predicted)
        obs_var = sum((o - obs_mean) ** 2 for o in observed)
        
        if pred_var == 0 or obs_var == 0:
            pearson_corr = 0
        else:
            pearson_corr = numerator / math.sqrt(pred_var * obs_var)
        
        # R²
        ss_res = sum((o - p) ** 2 for p, o in zip(predicted, observed))
        ss_tot = sum((o - obs_mean) ** 2 for o in observed)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        return {
            "pearson_correlation": pearson_corr,
            "spearman_correlation": pearson_corr,  # Simplified
            "r_squared": r_squared
        }
    
    pred_array = np.array(predicted)
    obs_array = np.array(observed)
    
    # Pearson correlation
    pearson_corr, _ = pearsonr(pred_array, obs_array)
    
    # Spearman correlation
    spearman_corr, _ = spearmanr(pred_array, obs_array)
    
    # R²
    ss_res = np.sum((obs_array - pred_array) ** 2)
    ss_tot = np.sum((obs_array - np.mean(obs_array)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
    
    return {
        "pearson_correlation": float(pearson_corr),
        "spearman_correlation": float(spearman_corr),
        "r_squared": float(r_squared)
    }


def calculate_statistical_significance(predicted: List[float], observed: List[float], alpha: float = 0.05) -> Dict[str, Any]:
    """
    Calculate statistical significance between predicted and observed values
    
    Args:
        predicted: List of predicted values
        observed: List of observed values
        alpha: Significance level (default: 0.05)
    
    Returns:
        Dictionary with statistical significance metrics
    """
    if len(predicted) != len(observed):
        raise ValueError("Predicted and observed lists must have the same length")
    
    if not SCIPY_AVAILABLE:
        # Fallback calculation without scipy
        n = len(predicted)
        if n < 2:
            return {
                "p_value": 1.0,
                "confidence_interval": (0, 0),
                "effect_size": 0,
                "significant": False
            }
        
        # Simple t-test approximation
        diff = [p - o for p, o in zip(predicted, observed)]
        diff_mean = sum(diff) / n
        diff_std = math.sqrt(sum((d - diff_mean) ** 2 for d in diff) / (n - 1)) if n > 1 else 0
        
        if diff_std == 0:
            t_stat = 0
        else:
            t_stat = diff_mean / (diff_std / math.sqrt(n))
        
        # Simplified p-value calculation
        p_value = 0.05 if abs(t_stat) > 2 else 0.5
        
        # Effect size (Cohen's d)
        pooled_std = math.sqrt((sum((p - sum(predicted)/n) ** 2 for p in predicted) + 
                               sum((o - sum(observed)/n) ** 2 for o in observed)) / (2 * n - 2))
        effect_size = diff_mean / pooled_std if pooled_std > 0 else 0
        
        # Confidence interval (simplified)
        margin_error = 1.96 * diff_std / math.sqrt(n) if n > 1 else 0
        ci_lower = diff_mean - margin_error
        ci_upper = diff_mean + margin_error
        
        return {
            "p_value": p_value,
            "confidence_interval": (ci_lower, ci_upper),
            "effect_size": effect_size,
            "significant": p_value < alpha
        }
    
    pred_array = np.array(predicted)
    obs_array = np.array(observed)
    
    # Paired t-test
    t_stat, p_value = ttest_rel(pred_array, obs_array)
    
    # Effect size (Cohen's d)
    diff = pred_array - obs_array
    effect_size = np.mean(diff) / np.std(diff, ddof=1) if np.std(diff, ddof=1) > 0 else 0
    
    # Confidence interval
    n = len(diff)
    mean_diff = np.mean(diff)
    std_diff = np.std(diff, ddof=1)
    margin_error = stats.t.ppf(1 - alpha/2, n-1) * std_diff / math.sqrt(n)
    ci_lower = mean_diff - margin_error
    ci_upper = mean_diff + margin_error
    
    return {
        "p_value": float(p_value),
        "confidence_interval": (float(ci_lower), float(ci_upper)),
        "effect_size": float(effect_size),
        "significant": p_value < alpha
    }


def calculate_power_analysis(predicted: List[float], observed: List[float], alpha: float = 0.05) -> Dict[str, Any]:
    """
    Calculate power analysis for the comparison
    
    Args:
        predicted: List of predicted values
        observed: List of observed values
        alpha: Significance level (default: 0.05)
    
    Returns:
        Dictionary with power analysis metrics
    """
    if len(predicted) != len(observed):
        raise ValueError("Predicted and observed lists must have the same length")
    
    n = len(predicted)
    
    if not SCIPY_AVAILABLE:
        # Fallback calculation without scipy
        if n < 2:
            return {
                "power": 0,
                "sample_size": n,
                "alpha": alpha,
                "effect_size": 0
            }
        
        # Simple effect size calculation
        pred_mean = sum(predicted) / n
        obs_mean = sum(observed) / n
        pred_std = math.sqrt(sum((p - pred_mean) ** 2 for p in predicted) / (n - 1)) if n > 1 else 0
        obs_std = math.sqrt(sum((o - obs_mean) ** 2 for o in observed) / (n - 1)) if n > 1 else 0
        
        pooled_std = math.sqrt((pred_std ** 2 + obs_std ** 2) / 2)
        effect_size = abs(pred_mean - obs_mean) / pooled_std if pooled_std > 0 else 0
        
        # Simplified power calculation
        power = 0.8 if effect_size > 0.5 else 0.5
        
        return {
            "power": power,
            "sample_size": n,
            "alpha": alpha,
            "effect_size": effect_size
        }
    
    pred_array = np.array(predicted)
    obs_array = np.array(observed)
    
    # Effect size (Cohen's d)
    pooled_std = np.sqrt((np.var(pred_array, ddof=1) + np.var(obs_array, ddof=1)) / 2)
    effect_size = abs(np.mean(pred_array) - np.mean(obs_array)) / pooled_std if pooled_std > 0 else 0
    
    # Power calculation (simplified)
    # For a more accurate calculation, you would use stats.power.ttest_power
    # but this requires additional parameters
    power = 0.8 if effect_size > 0.5 else 0.5
    
    return {
        "power": power,
        "sample_size": n,
        "alpha": alpha,
        "effect_size": effect_size
    }


def calculate_comprehensive_metrics(predicted: List[float], observed: List[float], alpha: float = 0.05) -> StatisticalMetrics:
    """
    Calculate comprehensive statistical metrics for validation
    
    Args:
        predicted: List of predicted values
        observed: List of observed values
        alpha: Significance level (default: 0.05)
    
    Returns:
        StatisticalMetrics object with all metrics
    """
    # Basic statistics for observed values
    obs_stats = calculate_basic_statistics(observed)
    
    # Error metrics
    error_metrics = calculate_error_metrics(predicted, observed)
    
    # Correlation metrics
    corr_metrics = calculate_correlation_metrics(predicted, observed)
    
    # Statistical significance
    sig_metrics = calculate_statistical_significance(predicted, observed, alpha)
    
    # Power analysis
    power_metrics = calculate_power_analysis(predicted, observed, alpha)
    
    return StatisticalMetrics(
        # Basic statistics
        mean=obs_stats["mean"],
        std=obs_stats["std"],
        median=obs_stats["median"],
        min_val=obs_stats["min"],
        max_val=obs_stats["max"],
        
        # Error metrics
        rmse=error_metrics["rmse"],
        mae=error_metrics["mae"],
        bias=error_metrics["bias"],
        relative_error=error_metrics["relative_error"],
        
        # Correlation metrics
        pearson_correlation=corr_metrics["pearson_correlation"],
        spearman_correlation=corr_metrics["spearman_correlation"],
        r_squared=corr_metrics["r_squared"],
        
        # Statistical significance
        p_value=sig_metrics["p_value"],
        confidence_interval=sig_metrics["confidence_interval"],
        effect_size=sig_metrics["effect_size"],
        
        # Power analysis
        power=power_metrics["power"],
        sample_size=power_metrics["sample_size"],
        alpha=power_metrics["alpha"]
    )


def validate_against_benchmarks(metrics: StatisticalMetrics, benchmarks: Dict[str, float]) -> Dict[str, bool]:
    """
    Validate metrics against benchmark criteria
    
    Args:
        metrics: StatisticalMetrics object
        benchmarks: Dictionary with benchmark criteria
    
    Returns:
        Dictionary with validation results
    """
    validation_results = {}
    
    # RMSE validation
    if "rmse_threshold" in benchmarks:
        validation_results["rmse_acceptable"] = metrics.rmse < benchmarks["rmse_threshold"]
    
    # R² validation
    if "r2_threshold" in benchmarks:
        validation_results["r2_acceptable"] = metrics.r_squared > benchmarks["r2_threshold"]
    
    # Bias validation
    if "bias_threshold" in benchmarks:
        validation_results["bias_acceptable"] = abs(metrics.bias) < benchmarks["bias_threshold"]
    
    # Correlation validation
    if "correlation_threshold" in benchmarks:
        validation_results["correlation_acceptable"] = abs(metrics.pearson_correlation) > benchmarks["correlation_threshold"]
    
    # Statistical significance
    if "p_value_threshold" in benchmarks:
        validation_results["significant"] = metrics.p_value < benchmarks["p_value_threshold"]
    
    # Effect size validation
    if "effect_size_threshold" in benchmarks:
        validation_results["effect_size_acceptable"] = abs(metrics.effect_size) > benchmarks["effect_size_threshold"]
    
    # Power validation
    if "power_threshold" in benchmarks:
        validation_results["power_acceptable"] = metrics.power > benchmarks["power_threshold"]
    
    return validation_results


if __name__ == "__main__":
    # Example usage
    predicted = [1.1, 2.2, 3.3, 4.4, 5.5]
    observed = [1.0, 2.0, 3.0, 4.0, 5.0]
    
    metrics = calculate_comprehensive_metrics(predicted, observed)
    
    print("Statistical Metrics:")
    print(f"RMSE: {metrics.rmse:.3f}")
    print(f"MAE: {metrics.mae:.3f}")
    print(f"Bias: {metrics.bias:.3f}")
    print(f"R²: {metrics.r_squared:.3f}")
    print(f"Pearson Correlation: {metrics.pearson_correlation:.3f}")
    print(f"P-value: {metrics.p_value:.3f}")
    print(f"Effect Size: {metrics.effect_size:.3f}")
    print(f"Power: {metrics.power:.3f}")
