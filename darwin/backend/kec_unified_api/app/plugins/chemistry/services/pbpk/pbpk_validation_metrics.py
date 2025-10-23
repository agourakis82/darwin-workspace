"""
PBPK Rigorous Validation Metrics - Q1/Nature-Level Standards

Implements comprehensive validation metrics following:
- FDA PBPK Guidance (2020)
- EMA PBPK Qualification Guidance (2018)
- ICH M9 Biopharmaceutics Classification
- Guest et al. (2011) CPT: Pharmacometrics & Systems Pharmacology

Metrics exceed standard 2-fold criteria, targeting:
- R² > 0.90 (excellent fit)
- RMSE < 15% of mean observed
- AFE (Average Fold Error) < 1.3
- AAFE (Absolute AFE) < 1.5
- 90% predictions within 0.8-1.25 fold
- Geometric mean fold error: 0.8-1.25

Authors: DARWIN Research Team
Date: October 2025
"""

import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import numpy as np
from scipy import stats

logger = logging.getLogger(__name__)


@dataclass
class ComprehensiveMetrics:
    """
    Comprehensive validation metrics for PBPK models
    
    Attributes:
        r_squared: Coefficient of determination (target: >0.90)
        rmse: Root Mean Square Error
        rmse_percent: RMSE as % of mean observed (target: <15%)
        mae: Mean Absolute Error
        afe: Average Fold Error (target: <1.3)
        aafe: Absolute Average Fold Error (target: <1.5)
        gmfe: Geometric Mean Fold Error (target: 0.8-1.25)
        percent_within_1_25fold: % predictions within 0.8-1.25 fold (target: >90%)
        percent_within_2fold: % predictions within 0.5-2.0 fold
        shapiro_wilk_p: Normality test p-value for residuals
        paired_t_test_p: Paired t-test p-value (null: no bias)
        bias: Systematic bias (predicted - observed mean)
        precision: Precision (SD of fold errors)
        status: Overall validation status
        notes: List of notable findings
    """
    r_squared: float
    rmse: float
    rmse_percent: float
    mae: float
    afe: float
    aafe: float
    gmfe: float
    percent_within_1_25fold: float
    percent_within_2fold: float
    shapiro_wilk_p: float
    paired_t_test_p: float
    bias: float
    precision: float
    status: str  # 'excellent', 'good', 'acceptable', 'failed'
    notes: List[str]


class RigorousValidationMetrics:
    """
    Q1/Nature-level validation metrics for PBPK models
    
    Implements standards from:
    - FDA (2020) Physiologically Based Pharmacokinetic Analyses
    - EMA (2018) Guideline on qualification of PBPK models
    - Guest et al. (2011) "Critique of the two-fold measure of prediction success"
    """
    
    def __init__(self):
        """Initialize metrics calculator"""
        logger.info("Rigorous PBPK Validation Metrics initialized")
        
        # Thresholds for Q1-level acceptance
        self.thresholds = {
            "r_squared_excellent": 0.90,
            "r_squared_good": 0.80,
            "r_squared_acceptable": 0.70,
            "rmse_percent_excellent": 10.0,
            "rmse_percent_acceptable": 15.0,
            "afe_excellent": 1.2,
            "afe_acceptable": 1.3,
            "aafe_excellent": 1.3,
            "aafe_acceptable": 1.5,
            "gmfe_lower": 0.8,
            "gmfe_upper": 1.25,
            "within_1_25fold_target": 90.0,
            "within_2fold_minimum": 80.0,
        }
    
    def calculate_comprehensive_metrics(
        self,
        predicted: np.ndarray,
        observed: np.ndarray,
        param_names: Optional[List[str]] = None
    ) -> ComprehensiveMetrics:
        """
        Calculate comprehensive validation metrics
        
        Args:
            predicted: Array of predicted values
            observed: Array of observed values
            param_names: Optional names of parameters for detailed notes
        
        Returns:
            ComprehensiveMetrics object with all metrics
        """
        if len(predicted) != len(observed):
            raise ValueError("Predicted and observed arrays must have same length")
        
        if len(predicted) < 3:
            raise ValueError("Need at least 3 data points for meaningful statistics")
        
        # Remove any NaN or inf values
        mask = np.isfinite(predicted) & np.isfinite(observed) & (observed > 0)
        pred_clean = predicted[mask]
        obs_clean = observed[mask]
        
        if len(pred_clean) == 0:
            raise ValueError("No valid data points after cleaning")
        
        # Calculate all metrics
        r2 = self._r_squared(pred_clean, obs_clean)
        rmse = self._rmse(pred_clean, obs_clean)
        rmse_pct = self._rmse_percent(pred_clean, obs_clean)
        mae = self._mae(pred_clean, obs_clean)
        afe = self._average_fold_error(pred_clean, obs_clean)
        aafe = self._absolute_afe(pred_clean, obs_clean)
        gmfe = self._geometric_mean_fold_error(pred_clean, obs_clean)
        pct_125 = self._percent_within_fold(pred_clean, obs_clean, 1.25)
        pct_2fold = self._percent_within_fold(pred_clean, obs_clean, 2.0)
        
        # Statistical tests
        shapiro_p = self._shapiro_wilk_test(pred_clean, obs_clean)
        paired_t_p = self._paired_t_test(pred_clean, obs_clean)
        
        # Bias and precision
        bias = self._bias(pred_clean, obs_clean)
        precision = self._precision(pred_clean, obs_clean)
        
        # Determine status
        status, notes = self._determine_status(
            r2, rmse_pct, afe, aafe, gmfe, pct_125, pct_2fold
        )
        
        # Add parameter-specific notes
        if param_names:
            fold_errors = pred_clean / obs_clean
            for i, (name, fe) in enumerate(zip(param_names, fold_errors)):
                if fe < 0.8 or fe > 1.25:
                    notes.append(f"{name}: fold error {fe:.2f} outside 0.8-1.25 range")
        
        return ComprehensiveMetrics(
            r_squared=r2,
            rmse=rmse,
            rmse_percent=rmse_pct,
            mae=mae,
            afe=afe,
            aafe=aafe,
            gmfe=gmfe,
            percent_within_1_25fold=pct_125,
            percent_within_2fold=pct_2fold,
            shapiro_wilk_p=shapiro_p,
            paired_t_test_p=paired_t_p,
            bias=bias,
            precision=precision,
            status=status,
            notes=notes
        )
    
    def _r_squared(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Calculate R² (coefficient of determination)
        
        R² = 1 - (SS_res / SS_tot)
        
        Target: >0.90 for Q1-level
        """
        ss_res = np.sum((observed - predicted) ** 2)
        ss_tot = np.sum((observed - np.mean(observed)) ** 2)
        
        if ss_tot == 0:
            return 0.0
        
        r2 = 1 - (ss_res / ss_tot)
        return float(r2)
    
    def _rmse(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Root Mean Square Error
        
        RMSE = sqrt(mean((predicted - observed)²))
        """
        mse = np.mean((predicted - observed) ** 2)
        return float(np.sqrt(mse))
    
    def _rmse_percent(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        RMSE as percentage of mean observed value
        
        Target: <15% for Q1-level (<10% excellent)
        """
        rmse = self._rmse(predicted, observed)
        mean_obs = np.mean(observed)
        
        if mean_obs == 0:
            return np.inf
        
        return float((rmse / mean_obs) * 100)
    
    def _mae(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """Mean Absolute Error"""
        return float(np.mean(np.abs(predicted - observed)))
    
    def _average_fold_error(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Average Fold Error (AFE)
        
        AFE = 10^(mean(log10(predicted/observed)))
        
        Interpretation:
        - AFE = 1.0: no bias
        - AFE > 1.0: overprediction
        - AFE < 1.0: underprediction
        
        Target: <1.3 (acceptable), <1.2 (excellent)
        
        Reference: Guest et al. (2011) CPT:PSP
        """
        fold_errors = predicted / observed
        log_fold_errors = np.log10(fold_errors)
        afe = 10 ** np.mean(log_fold_errors)
        return float(afe)
    
    def _absolute_afe(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Absolute Average Fold Error (AAFE)
        
        AAFE = 10^(mean(|log10(predicted/observed)|))
        
        Measures magnitude of error regardless of direction
        
        Target: <1.5 (acceptable), <1.3 (excellent)
        
        Reference: Guest et al. (2011) CPT:PSP
        """
        fold_errors = predicted / observed
        abs_log_fold_errors = np.abs(np.log10(fold_errors))
        aafe = 10 ** np.mean(abs_log_fold_errors)
        return float(aafe)
    
    def _geometric_mean_fold_error(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Geometric Mean Fold Error (GMFE)
        
        GMFE = exp(mean(log(predicted/observed)))
        
        Alternative to AFE, similar interpretation
        
        Target: 0.8-1.25
        """
        fold_errors = predicted / observed
        log_fold_errors = np.log(fold_errors)
        gmfe = np.exp(np.mean(log_fold_errors))
        return float(gmfe)
    
    def _percent_within_fold(
        self,
        predicted: np.ndarray,
        observed: np.ndarray,
        fold: float
    ) -> float:
        """
        Percentage of predictions within specified fold range
        
        Args:
            fold: Fold range (e.g., 1.25 means 0.8-1.25, 2.0 means 0.5-2.0)
        
        Returns:
            Percentage (0-100)
        
        Targets:
        - 1.25-fold: >90% for Q1-level
        - 2-fold: >95% minimum
        """
        fold_errors = predicted / observed
        lower = 1.0 / fold
        upper = fold
        
        within_range = np.sum((fold_errors >= lower) & (fold_errors <= upper))
        percentage = (within_range / len(fold_errors)) * 100
        
        return float(percentage)
    
    def _shapiro_wilk_test(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Shapiro-Wilk test for normality of residuals
        
        Tests if residuals are normally distributed
        
        Returns: p-value (>0.05 suggests normality)
        """
        residuals = predicted - observed
        
        if len(residuals) < 3:
            return np.nan
        
        try:
            statistic, p_value = stats.shapiro(residuals)
            return float(p_value)
        except Exception as e:
            logger.warning(f"Shapiro-Wilk test failed: {e}")
            return np.nan
    
    def _paired_t_test(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Paired t-test to detect systematic bias
        
        Null hypothesis: mean(predicted - observed) = 0
        
        Returns: p-value (>0.05 suggests no significant bias)
        """
        try:
            statistic, p_value = stats.ttest_rel(predicted, observed)
            return float(p_value)
        except Exception as e:
            logger.warning(f"Paired t-test failed: {e}")
            return np.nan
    
    def _bias(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Systematic bias (mean prediction error)
        
        Bias = mean(predicted - observed)
        
        Positive: overprediction, Negative: underprediction
        """
        return float(np.mean(predicted - observed))
    
    def _precision(self, predicted: np.ndarray, observed: np.ndarray) -> float:
        """
        Precision (standard deviation of fold errors)
        
        Lower is better
        """
        fold_errors = predicted / observed
        return float(np.std(fold_errors))
    
    def _determine_status(
        self,
        r2: float,
        rmse_pct: float,
        afe: float,
        aafe: float,
        gmfe: float,
        pct_125: float,
        pct_2fold: float
    ) -> Tuple[str, List[str]]:
        """
        Determine overall validation status based on all metrics
        
        Status levels:
        - 'excellent': Exceeds Q1-level criteria
        - 'good': Meets Q1-level criteria
        - 'acceptable': Passes but below Q1-level
        - 'failed': Does not meet minimum criteria
        
        Returns:
            (status, notes)
        """
        notes = []
        
        # Count how many Q1-level criteria are met
        q1_criteria_met = 0
        q1_criteria_total = 6
        
        # R² criterion
        if r2 >= self.thresholds["r_squared_excellent"]:
            q1_criteria_met += 1
            notes.append(f"✓ Excellent R² = {r2:.3f} (>0.90)")
        elif r2 >= self.thresholds["r_squared_good"]:
            notes.append(f"Good R² = {r2:.3f} (0.80-0.90)")
        elif r2 >= self.thresholds["r_squared_acceptable"]:
            notes.append(f"⚠ Acceptable R² = {r2:.3f} (0.70-0.80)")
        else:
            notes.append(f"✗ Poor R² = {r2:.3f} (<0.70)")
        
        # RMSE % criterion
        if rmse_pct <= self.thresholds["rmse_percent_excellent"]:
            q1_criteria_met += 1
            notes.append(f"✓ Excellent RMSE = {rmse_pct:.1f}% (<10%)")
        elif rmse_pct <= self.thresholds["rmse_percent_acceptable"]:
            notes.append(f"Good RMSE = {rmse_pct:.1f}% (10-15%)")
        else:
            notes.append(f"⚠ High RMSE = {rmse_pct:.1f}% (>15%)")
        
        # AFE criterion
        if afe <= self.thresholds["afe_excellent"]:
            q1_criteria_met += 1
            notes.append(f"✓ Excellent AFE = {afe:.2f} (<1.2)")
        elif afe <= self.thresholds["afe_acceptable"]:
            notes.append(f"Good AFE = {afe:.2f} (1.2-1.3)")
        else:
            notes.append(f"⚠ High AFE = {afe:.2f} (>1.3)")
        
        # AAFE criterion
        if aafe <= self.thresholds["aafe_excellent"]:
            q1_criteria_met += 1
            notes.append(f"✓ Excellent AAFE = {aafe:.2f} (<1.3)")
        elif aafe <= self.thresholds["aafe_acceptable"]:
            notes.append(f"Good AAFE = {aafe:.2f} (1.3-1.5)")
        else:
            notes.append(f"⚠ High AAFE = {aafe:.2f} (>1.5)")
        
        # GMFE criterion
        if self.thresholds["gmfe_lower"] <= gmfe <= self.thresholds["gmfe_upper"]:
            q1_criteria_met += 1
            notes.append(f"✓ Excellent GMFE = {gmfe:.2f} (0.8-1.25)")
        else:
            notes.append(f"⚠ GMFE = {gmfe:.2f} outside 0.8-1.25 range")
        
        # 1.25-fold criterion
        if pct_125 >= self.thresholds["within_1_25fold_target"]:
            q1_criteria_met += 1
            notes.append(f"✓ Excellent: {pct_125:.1f}% within 1.25-fold (>90%)")
        elif pct_125 >= self.thresholds["within_2fold_minimum"]:
            notes.append(f"Good: {pct_125:.1f}% within 1.25-fold (80-90%)")
        else:
            notes.append(f"⚠ Only {pct_125:.1f}% within 1.25-fold (<80%)")
        
        # 2-fold check (minimum acceptable)
        if pct_2fold < self.thresholds["within_2fold_minimum"]:
            notes.append(f"✗ Critical: Only {pct_2fold:.1f}% within 2-fold (<80%)")
        
        # Determine overall status
        if q1_criteria_met >= 5 and pct_2fold >= 95:
            status = "excellent"
            notes.insert(0, "🌟 EXCELLENT: Exceeds Q1/Nature-level criteria")
        elif q1_criteria_met >= 4 and pct_2fold >= 90:
            status = "good"
            notes.insert(0, "✓ GOOD: Meets Q1-level criteria")
        elif q1_criteria_met >= 2 and pct_2fold >= 80:
            status = "acceptable"
            notes.insert(0, "⚠ ACCEPTABLE: Passes but below Q1-level")
        else:
            status = "failed"
            notes.insert(0, "✗ FAILED: Does not meet minimum criteria")
        
        return status, notes
    
    def generate_validation_report(
        self,
        metrics: ComprehensiveMetrics,
        drug_name: str,
        parameter_metrics: Optional[Dict[str, ComprehensiveMetrics]] = None
    ) -> str:
        """
        Generate human-readable validation report
        
        Args:
            metrics: Overall metrics
            drug_name: Name of drug validated
            parameter_metrics: Optional dict of per-parameter metrics
        
        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 80)
        report.append(f"PBPK VALIDATION REPORT - {drug_name}")
        report.append("=" * 80)
        report.append(f"\nOVERALL STATUS: {metrics.status.upper()}")
        report.append("\n" + "-" * 80)
        
        # Summary metrics
        report.append("\nKEY METRICS:")
        report.append(f"  R² = {metrics.r_squared:.4f} (target: >0.90)")
        report.append(f"  RMSE% = {metrics.rmse_percent:.2f}% (target: <15%)")
        report.append(f"  AFE = {metrics.afe:.3f} (target: <1.3)")
        report.append(f"  AAFE = {metrics.aafe:.3f} (target: <1.5)")
        report.append(f"  GMFE = {metrics.gmfe:.3f} (target: 0.8-1.25)")
        report.append(f"  Within 1.25-fold: {metrics.percent_within_1_25fold:.1f}% (target: >90%)")
        report.append(f"  Within 2-fold: {metrics.percent_within_2fold:.1f}%")
        
        # Statistical tests
        report.append("\nSTATISTICAL TESTS:")
        report.append(f"  Shapiro-Wilk p-value: {metrics.shapiro_wilk_p:.4f}")
        report.append(f"  Paired t-test p-value: {metrics.paired_t_test_p:.4f}")
        report.append(f"  Bias: {metrics.bias:.4f}")
        report.append(f"  Precision (SD fold error): {metrics.precision:.4f}")
        
        # Notes
        if metrics.notes:
            report.append("\nDETAILED FINDINGS:")
            for note in metrics.notes:
                report.append(f"  {note}")
        
        # Per-parameter metrics if provided
        if parameter_metrics:
            report.append("\n" + "-" * 80)
            report.append("PER-PARAMETER METRICS:")
            for param, pm in parameter_metrics.items():
                report.append(f"\n  {param}:")
                report.append(f"    R² = {pm.r_squared:.3f}, AAFE = {pm.aafe:.2f}, Status: {pm.status}")
        
        report.append("\n" + "=" * 80)
        
        return "\n".join(report)


def get_rigorous_validator() -> RigorousValidationMetrics:
    """
    Get singleton instance of rigorous validation metrics calculator
    
    Returns:
        RigorousValidationMetrics instance
    """
    return RigorousValidationMetrics()




