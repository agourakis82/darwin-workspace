"""
PBPK Validation Metrics Module
===============================

Standard pharmacokinetic validation metrics following EMA/FDA guidelines
and literature standards (Simcyp, GastroPlus benchmarks).

References:
-----------
1. Guest et al. (2011): "Critique of the two-fold measure of prediction success for ratios"
2. Sheiner & Beal (1981): "Some suggestions for measuring predictive performance"
3. EMA (2018): "Guideline on the reporting of physiologically based pharmacokinetic (PBPK) modelling"
4. FDA (2020): "Physiologically Based Pharmacokinetic Analyses — Format and Content"
5. Rowland & Peck (2011): "Using PBPK modeling"

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class PBPKMetrics:
    """
    Comprehensive PBPK validation metrics
    
    Attributes:
    -----------
    n_samples : int
        Number of samples
    within_2fold_percent : float
        Percentage within 2-fold (0.5 <= pred/obs <= 2.0)
    within_3fold_percent : float
        Percentage within 3-fold (0.33 <= pred/obs <= 3.0)
    afe : float
        Average Fold Error (geometric mean of pred/obs)
    aafe : float
        Average Absolute Fold Error
    gmfe : float
        Geometric Mean Fold Error
    rmse : float
        Root Mean Square Error
    mae : float
        Mean Absolute Error
    mape : float
        Mean Absolute Percentage Error
    r_squared : float
        Coefficient of determination
    bias : float
        Mean bias (predicted - observed)
    precision : float
        Standard deviation of errors
    """
    n_samples: int
    within_2fold_percent: float
    within_3fold_percent: float
    afe: float
    aafe: float
    gmfe: float
    rmse: float
    mae: float
    mape: float
    r_squared: float
    bias: float
    precision: float
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "n_samples": self.n_samples,
            "within_2fold_percent": self.within_2fold_percent,
            "within_3fold_percent": self.within_3fold_percent,
            "afe": self.afe,
            "aafe": self.aafe,
            "gmfe": self.gmfe,
            "rmse": self.rmse,
            "mae": self.mae,
            "mape": self.mape,
            "r_squared": self.r_squared,
            "bias": self.bias,
            "precision": self.precision
        }
    
    def grade(self) -> str:
        """
        Grade prediction quality based on literature standards
        
        Returns:
        --------
        str : Grade (EXCELLENT, GOOD, ACCEPTABLE, POOR)
        
        Criteria (based on EMA/FDA guidelines):
        - EXCELLENT: ≥80% within 2-fold, AAFE < 1.25
        - GOOD: ≥70% within 2-fold, AAFE < 1.5
        - ACCEPTABLE: ≥60% within 2-fold, AAFE < 2.0
        - POOR: < 60% within 2-fold or AAFE ≥ 2.0
        """
        if self.within_2fold_percent >= 80 and self.aafe < 1.25:
            return "EXCELLENT"
        elif self.within_2fold_percent >= 70 and self.aafe < 1.5:
            return "GOOD"
        elif self.within_2fold_percent >= 60 and self.aafe < 2.0:
            return "ACCEPTABLE"
        else:
            return "POOR"


def calculate_fold_errors(predicted: np.ndarray, observed: np.ndarray) -> np.ndarray:
    """
    Calculate fold errors (predicted / observed)
    
    Parameters:
    -----------
    predicted : np.ndarray
        Predicted values
    observed : np.ndarray
        Observed values
        
    Returns:
    --------
    np.ndarray : Fold errors
    """
    # Avoid division by zero
    mask = observed > 0
    fold_errors = np.zeros_like(predicted, dtype=float)
    fold_errors[mask] = predicted[mask] / observed[mask]
    fold_errors[~mask] = np.nan
    
    return fold_errors


def within_n_fold(fold_errors: np.ndarray, n: float = 2.0) -> float:
    """
    Calculate percentage within n-fold
    
    Parameters:
    -----------
    fold_errors : np.ndarray
        Fold errors (pred/obs)
    n : float
        Fold threshold (default: 2.0)
        
    Returns:
    --------
    float : Percentage within n-fold
    """
    # Remove NaN values
    valid_errors = fold_errors[~np.isnan(fold_errors)]
    
    if len(valid_errors) == 0:
        return 0.0
    
    # Within n-fold: 1/n <= fold_error <= n
    within = np.sum((valid_errors >= 1/n) & (valid_errors <= n))
    return 100 * within / len(valid_errors)


def calculate_afe(fold_errors: np.ndarray) -> float:
    """
    Calculate Average Fold Error (AFE)
    
    AFE = 10^(mean(log10(pred/obs)))
    
    This is the geometric mean of fold errors.
    
    Reference: Guest et al. (2011)
    
    Interpretation:
    - AFE = 1.0: Perfect prediction (no bias)
    - AFE > 1.0: Overprediction
    - AFE < 1.0: Underprediction
    
    Parameters:
    -----------
    fold_errors : np.ndarray
        Fold errors (pred/obs)
        
    Returns:
    --------
    float : AFE
    """
    valid_errors = fold_errors[~np.isnan(fold_errors)]
    
    if len(valid_errors) == 0:
        return np.nan
    
    # Remove zeros and negative values
    valid_errors = valid_errors[valid_errors > 0]
    
    if len(valid_errors) == 0:
        return np.nan
    
    return 10 ** np.mean(np.log10(valid_errors))


def calculate_aafe(fold_errors: np.ndarray) -> float:
    """
    Calculate Average Absolute Fold Error (AAFE)
    
    AAFE = 10^(mean(|log10(pred/obs)|))
    
    This measures average magnitude of error regardless of direction.
    
    Reference: Guest et al. (2011)
    
    Interpretation:
    - AAFE = 1.0: Perfect prediction
    - AAFE < 1.25: Excellent (within 25% on average)
    - AAFE < 1.5: Good
    - AAFE < 2.0: Acceptable
    - AAFE ≥ 2.0: Poor
    
    Parameters:
    -----------
    fold_errors : np.ndarray
        Fold errors (pred/obs)
        
    Returns:
    --------
    float : AAFE
    """
    valid_errors = fold_errors[~np.isnan(fold_errors)]
    
    if len(valid_errors) == 0:
        return np.nan
    
    # Remove zeros and negative values
    valid_errors = valid_errors[valid_errors > 0]
    
    if len(valid_errors) == 0:
        return np.nan
    
    return 10 ** np.mean(np.abs(np.log10(valid_errors)))


def calculate_gmfe(fold_errors: np.ndarray) -> float:
    """
    Calculate Geometric Mean Fold Error (GMFE)
    
    GMFE = exp(mean(ln(pred/obs)))
    
    Alternative to AFE using natural logarithm.
    
    Parameters:
    -----------
    fold_errors : np.ndarray
        Fold errors (pred/obs)
        
    Returns:
    --------
    float : GMFE
    """
    valid_errors = fold_errors[~np.isnan(fold_errors)]
    
    if len(valid_errors) == 0:
        return np.nan
    
    # Remove zeros and negative values
    valid_errors = valid_errors[valid_errors > 0]
    
    if len(valid_errors) == 0:
        return np.nan
    
    return np.exp(np.mean(np.log(valid_errors)))


def calculate_rmse(predicted: np.ndarray, observed: np.ndarray) -> float:
    """
    Calculate Root Mean Square Error (RMSE)
    
    RMSE = sqrt(mean((pred - obs)^2))
    
    Parameters:
    -----------
    predicted : np.ndarray
        Predicted values
    observed : np.ndarray
        Observed values
        
    Returns:
    --------
    float : RMSE
    """
    return np.sqrt(np.mean((predicted - observed) ** 2))


def calculate_mae(predicted: np.ndarray, observed: np.ndarray) -> float:
    """
    Calculate Mean Absolute Error (MAE)
    
    MAE = mean(|pred - obs|)
    
    Parameters:
    -----------
    predicted : np.ndarray
        Predicted values
    observed : np.ndarray
        Observed values
        
    Returns:
    --------
    float : MAE
    """
    return np.mean(np.abs(predicted - observed))


def calculate_mape(predicted: np.ndarray, observed: np.ndarray) -> float:
    """
    Calculate Mean Absolute Percentage Error (MAPE)
    
    MAPE = mean(|pred - obs| / obs) * 100
    
    Parameters:
    -----------
    predicted : np.ndarray
        Predicted values
    observed : np.ndarray
        Observed values
        
    Returns:
    --------
    float : MAPE (percentage)
    """
    # Avoid division by zero
    mask = observed > 0
    if np.sum(mask) == 0:
        return np.nan
    
    return 100 * np.mean(np.abs((predicted[mask] - observed[mask]) / observed[mask]))


def calculate_r_squared(predicted: np.ndarray, observed: np.ndarray) -> float:
    """
    Calculate coefficient of determination (R²)
    
    R² = 1 - SS_res / SS_tot
    
    Parameters:
    -----------
    predicted : np.ndarray
        Predicted values
    observed : np.ndarray
        Observed values
        
    Returns:
    --------
    float : R²
    """
    ss_res = np.sum((observed - predicted) ** 2)
    ss_tot = np.sum((observed - np.mean(observed)) ** 2)
    
    if ss_tot == 0:
        return 0.0
    
    return 1 - (ss_res / ss_tot)


def calculate_bias(predicted: np.ndarray, observed: np.ndarray) -> float:
    """
    Calculate mean bias
    
    Bias = mean(pred - obs)
    
    Parameters:
    -----------
    predicted : np.ndarray
        Predicted values
    observed : np.ndarray
        Observed values
        
    Returns:
    --------
    float : Bias
    """
    return np.mean(predicted - observed)


def calculate_precision(predicted: np.ndarray, observed: np.ndarray) -> float:
    """
    Calculate precision (standard deviation of errors)
    
    Precision = std(pred - obs)
    
    Parameters:
    -----------
    predicted : np.ndarray
        Predicted values
    observed : np.ndarray
        Observed values
        
    Returns:
    --------
    float : Precision
    """
    return np.std(predicted - observed, ddof=1)


def calculate_pbpk_metrics(
    predicted: List[float],
    observed: List[float]
) -> PBPKMetrics:
    """
    Calculate comprehensive PBPK validation metrics
    
    This function calculates all standard PBPK validation metrics
    following EMA/FDA guidelines and literature standards.
    
    Parameters:
    -----------
    predicted : List[float]
        Predicted values
    observed : List[float]
        Observed values
        
    Returns:
    --------
    PBPKMetrics : Object containing all metrics
    
    Example:
    --------
    >>> predicted = [1.2, 2.1, 3.5, 4.8]
    >>> observed = [1.0, 2.0, 3.0, 4.0]
    >>> metrics = calculate_pbpk_metrics(predicted, observed)
    >>> print(f"Within 2-fold: {metrics.within_2fold_percent:.1f}%")
    >>> print(f"Grade: {metrics.grade()}")
    """
    # Convert to numpy arrays
    pred_array = np.array(predicted)
    obs_array = np.array(observed)
    
    # Validate inputs
    if len(pred_array) != len(obs_array):
        raise ValueError("Predicted and observed arrays must have same length")
    
    if len(pred_array) == 0:
        raise ValueError("Input arrays cannot be empty")
    
    # Calculate fold errors
    fold_errors = calculate_fold_errors(pred_array, obs_array)
    
    # Calculate all metrics
    metrics = PBPKMetrics(
        n_samples=len(pred_array),
        within_2fold_percent=within_n_fold(fold_errors, n=2.0),
        within_3fold_percent=within_n_fold(fold_errors, n=3.0),
        afe=calculate_afe(fold_errors),
        aafe=calculate_aafe(fold_errors),
        gmfe=calculate_gmfe(fold_errors),
        rmse=calculate_rmse(pred_array, obs_array),
        mae=calculate_mae(pred_array, obs_array),
        mape=calculate_mape(pred_array, obs_array),
        r_squared=calculate_r_squared(pred_array, obs_array),
        bias=calculate_bias(pred_array, obs_array),
        precision=calculate_precision(pred_array, obs_array)
    )
    
    return metrics


def print_metrics_report(metrics: PBPKMetrics, title: str = "PBPK Validation Metrics"):
    """
    Print a formatted report of PBPK metrics
    
    Parameters:
    -----------
    metrics : PBPKMetrics
        Metrics object
    title : str
        Report title
    """
    print("=" * 80)
    print(title)
    print("=" * 80)
    print(f"\nSample Size: {metrics.n_samples}")
    print(f"\n📊 Fold Error Metrics (Primary):")
    print(f"   Within 2-fold: {metrics.within_2fold_percent:.1f}%")
    print(f"   Within 3-fold: {metrics.within_3fold_percent:.1f}%")
    print(f"   AFE:  {metrics.afe:.3f}")
    print(f"   AAFE: {metrics.aafe:.3f}")
    print(f"   GMFE: {metrics.gmfe:.3f}")
    
    print(f"\n📈 Traditional Metrics:")
    print(f"   R²:   {metrics.r_squared:.3f}")
    print(f"   RMSE: {metrics.rmse:.3f}")
    print(f"   MAE:  {metrics.mae:.3f}")
    print(f"   MAPE: {metrics.mape:.1f}%")
    
    print(f"\n🎯 Bias & Precision:")
    print(f"   Bias:      {metrics.bias:.3f}")
    print(f"   Precision: {metrics.precision:.3f}")
    
    grade = metrics.grade()
    print(f"\n🏆 GRADE: {grade}")
    print("=" * 80)


if __name__ == "__main__":
    # Example usage and testing
    print("Testing PBPK Metrics Module\n")
    
    # Test case 1: Perfect predictions
    print("Test 1: Perfect predictions")
    predicted = [1.0, 2.0, 3.0, 4.0, 5.0]
    observed = [1.0, 2.0, 3.0, 4.0, 5.0]
    metrics = calculate_pbpk_metrics(predicted, observed)
    print_metrics_report(metrics, "Test 1: Perfect Predictions")
    
    print("\n" + "=" * 80 + "\n")
    
    # Test case 2: Good predictions (within 2-fold)
    print("Test 2: Good predictions")
    predicted = [1.2, 2.1, 3.5, 4.8, 5.2]
    observed = [1.0, 2.0, 3.0, 4.0, 5.0]
    metrics = calculate_pbpk_metrics(predicted, observed)
    print_metrics_report(metrics, "Test 2: Good Predictions")
    
    print("\n" + "=" * 80 + "\n")
    
    # Test case 3: Poor predictions
    print("Test 3: Poor predictions")
    predicted = [0.5, 4.5, 1.5, 8.0, 2.5]
    observed = [1.0, 2.0, 3.0, 4.0, 5.0]
    metrics = calculate_pbpk_metrics(predicted, observed)
    print_metrics_report(metrics, "Test 3: Poor Predictions")


