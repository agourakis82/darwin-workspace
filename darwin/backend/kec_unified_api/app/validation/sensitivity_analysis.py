"""
Sensitivity Analysis Module for KEC Validation
Provides sensitivity analysis functions for validation metrics

Features:
- Parameter sensitivity analysis
- Uncertainty quantification
- Robustness testing
- Sensitivity indices calculation
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import math

try:
    import numpy as np
    from scipy import stats
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class SensitivityResult:
    """
    Sensitivity analysis result
    """
    parameter_name: str
    sensitivity_index: float
    uncertainty: float
    robustness_score: float
    importance_rank: int


def calculate_parameter_sensitivity(
    parameter_values: List[float],
    output_values: List[float]
) -> float:
    """
    Calculate parameter sensitivity using correlation analysis
    
    Args:
        parameter_values: List of parameter values
        output_values: List of corresponding output values
    
    Returns:
        Sensitivity index (0-1 scale)
    """
    if len(parameter_values) != len(output_values):
        raise ValueError("Parameter and output lists must have the same length")
    
    if not SCIPY_AVAILABLE:
        # Fallback calculation without scipy
        n = len(parameter_values)
        if n < 2:
            return 0.0
        
        # Simple correlation calculation
        param_mean = sum(parameter_values) / n
        output_mean = sum(output_values) / n
        
        numerator = sum((p - param_mean) * (o - output_mean) for p, o in zip(parameter_values, output_values))
        param_var = sum((p - param_mean) ** 2 for p in parameter_values)
        output_var = sum((o - output_mean) ** 2 for o in output_values)
        
        if param_var == 0 or output_var == 0:
            return 0.0
        
        correlation = numerator / math.sqrt(param_var * output_var)
        return abs(correlation)
    
    param_array = np.array(parameter_values)
    output_array = np.array(output_values)
    
    correlation, _ = stats.pearsonr(param_array, output_array)
    return abs(correlation)


def calculate_uncertainty_quantification(
    parameter_values: List[float],
    output_values: List[float]
) -> float:
    """
    Calculate uncertainty quantification
    
    Args:
        parameter_values: List of parameter values
        output_values: List of corresponding output values
    
    Returns:
        Uncertainty measure (0-1 scale)
    """
    if len(parameter_values) != len(output_values):
        raise ValueError("Parameter and output lists must have the same length")
    
    if not SCIPY_AVAILABLE:
        # Fallback calculation without scipy
        n = len(output_values)
        if n < 2:
            return 0.0
        
        output_mean = sum(output_values) / n
        output_var = sum((o - output_mean) ** 2 for o in output_values) / (n - 1)
        output_std = math.sqrt(output_var)
        
        # Coefficient of variation as uncertainty measure
        return output_std / output_mean if output_mean != 0 else 0.0
    
    output_array = np.array(output_values)
    output_std = np.std(output_array, ddof=1)
    output_mean = np.mean(output_array)
    
    # Coefficient of variation as uncertainty measure
    return output_std / output_mean if output_mean != 0 else 0.0


def calculate_robustness_score(
    parameter_values: List[float],
    output_values: List[float],
    threshold: float = 0.1
) -> float:
    """
    Calculate robustness score
    
    Args:
        parameter_values: List of parameter values
        output_values: List of corresponding output values
        threshold: Threshold for robustness (default: 0.1)
    
    Returns:
        Robustness score (0-1 scale)
    """
    if len(parameter_values) != len(output_values):
        raise ValueError("Parameter and output lists must have the same length")
    
    n = len(output_values)
    if n < 2:
        return 0.0
    
    # Calculate output variability
    output_mean = sum(output_values) / n
    output_var = sum((o - output_mean) ** 2 for o in output_values) / (n - 1)
    output_std = math.sqrt(output_var)
    
    # Robustness score based on coefficient of variation
    cv = output_std / output_mean if output_mean != 0 else 0.0
    
    # Higher robustness for lower coefficient of variation
    robustness = max(0.0, 1.0 - cv / threshold)
    return min(1.0, robustness)


def perform_sensitivity_analysis(
    parameters: Dict[str, List[float]],
    outputs: Dict[str, List[float]]
) -> Dict[str, SensitivityResult]:
    """
    Perform comprehensive sensitivity analysis
    
    Args:
        parameters: Dictionary with parameter names and values
        outputs: Dictionary with output names and values
    
    Returns:
        Dictionary with sensitivity results
    """
    results = {}
    
    for param_name, param_values in parameters.items():
        if param_name not in outputs:
            continue
        
        output_values = outputs[param_name]
        
        # Calculate sensitivity metrics
        sensitivity_index = calculate_parameter_sensitivity(param_values, output_values)
        uncertainty = calculate_uncertainty_quantification(param_values, output_values)
        robustness_score = calculate_robustness_score(param_values, output_values)
        
        results[param_name] = SensitivityResult(
            parameter_name=param_name,
            sensitivity_index=sensitivity_index,
            uncertainty=uncertainty,
            robustness_score=robustness_score,
            importance_rank=0  # Will be set later
        )
    
    # Rank parameters by importance (sensitivity index)
    sorted_results = sorted(results.items(), key=lambda x: x[1].sensitivity_index, reverse=True)
    
    for rank, (param_name, result) in enumerate(sorted_results, 1):
        result.importance_rank = rank
    
    return results


def calculate_global_sensitivity(
    parameters: Dict[str, List[float]],
    outputs: Dict[str, List[float]]
) -> Dict[str, float]:
    """
    Calculate global sensitivity indices
    
    Args:
        parameters: Dictionary with parameter names and values
        outputs: Dictionary with output names and values
    
    Returns:
        Dictionary with global sensitivity indices
    """
    global_sensitivity = {}
    
    for param_name, param_values in parameters.items():
        if param_name not in outputs:
            continue
        
        output_values = outputs[param_name]
        
        # Calculate variance-based sensitivity
        if not SCIPY_AVAILABLE:
            # Fallback calculation
            n = len(output_values)
            if n < 2:
                global_sensitivity[param_name] = 0.0
                continue
            
            output_mean = sum(output_values) / n
            total_var = sum((o - output_mean) ** 2 for o in output_values) / (n - 1)
            
            # Simplified global sensitivity
            global_sensitivity[param_name] = min(1.0, total_var / (output_mean ** 2) if output_mean != 0 else 0.0)
        else:
            output_array = np.array(output_values)
            total_var = np.var(output_array, ddof=1)
            output_mean = np.mean(output_array)
            
            # Global sensitivity index
            global_sensitivity[param_name] = min(1.0, total_var / (output_mean ** 2) if output_mean != 0 else 0.0)
    
    return global_sensitivity


def identify_critical_parameters(
    sensitivity_results: Dict[str, SensitivityResult],
    threshold: float = 0.5
) -> List[str]:
    """
    Identify critical parameters based on sensitivity analysis
    
    Args:
        sensitivity_results: Dictionary with sensitivity results
        threshold: Sensitivity threshold for critical parameters
    
    Returns:
        List of critical parameter names
    """
    critical_parameters = []
    
    for param_name, result in sensitivity_results.items():
        if result.sensitivity_index >= threshold:
            critical_parameters.append(param_name)
    
    return critical_parameters


def calculate_interaction_effects(
    parameters: Dict[str, List[float]],
    outputs: Dict[str, List[float]]
) -> Dict[str, float]:
    """
    Calculate interaction effects between parameters
    
    Args:
        parameters: Dictionary with parameter names and values
        outputs: Dictionary with output names and values
    
    Returns:
        Dictionary with interaction effects
    """
    interaction_effects = {}
    
    param_names = list(parameters.keys())
    
    for i, param1 in enumerate(param_names):
        for param2 in param_names[i+1:]:
            if param1 not in outputs or param2 not in outputs:
                continue
            
            # Calculate interaction effect (simplified)
            output1 = outputs[param1]
            output2 = outputs[param2]
            
            if len(output1) != len(output2):
                continue
            
            # Simple interaction measure
            interaction = 0.0
            for o1, o2 in zip(output1, output2):
                interaction += abs(o1 - o2)
            
            interaction_effects[f"{param1}_{param2}"] = interaction / len(output1)
    
    return interaction_effects


def generate_sensitivity_report(
    sensitivity_results: Dict[str, SensitivityResult],
    global_sensitivity: Dict[str, float],
    critical_parameters: List[str],
    interaction_effects: Dict[str, float]
) -> Dict[str, Any]:
    """
    Generate comprehensive sensitivity analysis report
    
    Args:
        sensitivity_results: Dictionary with sensitivity results
        global_sensitivity: Dictionary with global sensitivity indices
        critical_parameters: List of critical parameter names
        interaction_effects: Dictionary with interaction effects
    
    Returns:
        Dictionary with sensitivity analysis report
    """
    # Calculate summary statistics
    sensitivity_indices = [result.sensitivity_index for result in sensitivity_results.values()]
    uncertainty_values = [result.uncertainty for result in sensitivity_results.values()]
    robustness_scores = [result.robustness_score for result in sensitivity_results.values()]
    
    summary_stats = {
        "total_parameters": len(sensitivity_results),
        "critical_parameters": len(critical_parameters),
        "average_sensitivity": sum(sensitivity_indices) / len(sensitivity_indices) if sensitivity_indices else 0.0,
        "average_uncertainty": sum(uncertainty_values) / len(uncertainty_values) if uncertainty_values else 0.0,
        "average_robustness": sum(robustness_scores) / len(robustness_scores) if robustness_scores else 0.0,
        "max_sensitivity": max(sensitivity_indices) if sensitivity_indices else 0.0,
        "min_sensitivity": min(sensitivity_indices) if sensitivity_indices else 0.0
    }
    
    # Detailed results
    detailed_results = {}
    for param_name, result in sensitivity_results.items():
        detailed_results[param_name] = {
            "sensitivity_index": result.sensitivity_index,
            "uncertainty": result.uncertainty,
            "robustness_score": result.robustness_score,
            "importance_rank": result.importance_rank,
            "global_sensitivity": global_sensitivity.get(param_name, 0.0),
            "is_critical": param_name in critical_parameters
        }
    
    return {
        "summary_statistics": summary_stats,
        "detailed_results": detailed_results,
        "critical_parameters": critical_parameters,
        "interaction_effects": interaction_effects,
        "recommendations": _generate_recommendations(sensitivity_results, critical_parameters)
    }


def _generate_recommendations(
    sensitivity_results: Dict[str, SensitivityResult],
    critical_parameters: List[str]
) -> List[str]:
    """
    Generate recommendations based on sensitivity analysis
    
    Args:
        sensitivity_results: Dictionary with sensitivity results
        critical_parameters: List of critical parameter names
    
    Returns:
        List of recommendations
    """
    recommendations = []
    
    if critical_parameters:
        recommendations.append(f"Focus on {len(critical_parameters)} critical parameters: {', '.join(critical_parameters)}")
    
    # Find parameters with high uncertainty
    high_uncertainty_params = [
        param for param, result in sensitivity_results.items()
        if result.uncertainty > 0.2
    ]
    
    if high_uncertainty_params:
        recommendations.append(f"Reduce uncertainty in parameters: {', '.join(high_uncertainty_params)}")
    
    # Find parameters with low robustness
    low_robustness_params = [
        param for param, result in sensitivity_results.items()
        if result.robustness_score < 0.5
    ]
    
    if low_robustness_params:
        recommendations.append(f"Improve robustness for parameters: {', '.join(low_robustness_params)}")
    
    if not recommendations:
        recommendations.append("System shows good sensitivity characteristics")
    
    return recommendations


class SensitivityAnalyzer:
    """
    Sensitivity analyzer for KEC validation
    """
    
    def __init__(self):
        """Initialize sensitivity analyzer"""
        self.sensitivity_results: Dict[str, SensitivityResult] = {}
        self.global_sensitivity: Dict[str, float] = {}
        self.critical_parameters: List[str] = []
        self.interaction_effects: Dict[str, float] = {}
        logger.info("Sensitivity analyzer initialized")
    
    def analyze_parameter_sensitivity(
        self,
        parameters: Dict[str, List[float]],
        outputs: Dict[str, List[float]]
    ) -> Dict[str, SensitivityResult]:
        """
        Analyze parameter sensitivity
        
        Args:
            parameters: Dictionary with parameter names and values
            outputs: Dictionary with output names and values
        
        Returns:
            Dictionary with sensitivity results
        """
        self.sensitivity_results = perform_sensitivity_analysis(parameters, outputs)
        return self.sensitivity_results
    
    def calculate_global_sensitivity(
        self,
        parameters: Dict[str, List[float]],
        outputs: Dict[str, List[float]]
    ) -> Dict[str, float]:
        """
        Calculate global sensitivity indices
        
        Args:
            parameters: Dictionary with parameter names and values
            outputs: Dictionary with output names and values
        
        Returns:
            Dictionary with global sensitivity indices
        """
        self.global_sensitivity = calculate_global_sensitivity(parameters, outputs)
        return self.global_sensitivity
    
    def identify_critical_parameters(self, threshold: float = 0.5) -> List[str]:
        """
        Identify critical parameters
        
        Args:
            threshold: Sensitivity threshold for critical parameters
        
        Returns:
            List of critical parameter names
        """
        self.critical_parameters = identify_critical_parameters(self.sensitivity_results, threshold)
        return self.critical_parameters
    
    def calculate_interaction_effects(
        self,
        parameters: Dict[str, List[float]],
        outputs: Dict[str, List[float]]
    ) -> Dict[str, float]:
        """
        Calculate interaction effects
        
        Args:
            parameters: Dictionary with parameter names and values
            outputs: Dictionary with output names and values
        
        Returns:
            Dictionary with interaction effects
        """
        self.interaction_effects = calculate_interaction_effects(parameters, outputs)
        return self.interaction_effects
    
    def generate_comprehensive_report(
        self,
        parameters: Dict[str, List[float]],
        outputs: Dict[str, List[float]],
        threshold: float = 0.5
    ) -> Dict[str, Any]:
        """
        Generate comprehensive sensitivity analysis report
        
        Args:
            parameters: Dictionary with parameter names and values
            outputs: Dictionary with output names and values
            threshold: Sensitivity threshold for critical parameters
        
        Returns:
            Dictionary with comprehensive sensitivity analysis report
        """
        # Perform all analyses
        self.analyze_parameter_sensitivity(parameters, outputs)
        self.calculate_global_sensitivity(parameters, outputs)
        self.identify_critical_parameters(threshold)
        self.calculate_interaction_effects(parameters, outputs)
        
        # Generate report
        report = generate_sensitivity_report(
            self.sensitivity_results,
            self.global_sensitivity,
            self.critical_parameters,
            self.interaction_effects
        )
        
        return report
    
    def get_sensitivity_summary(self) -> Dict[str, Any]:
        """
        Get sensitivity analysis summary
        
        Returns:
            Dictionary with sensitivity analysis summary
        """
        if not self.sensitivity_results:
            return {"error": "No sensitivity analysis performed"}
        
        sensitivity_indices = [result.sensitivity_index for result in self.sensitivity_results.values()]
        uncertainty_values = [result.uncertainty for result in self.sensitivity_results.values()]
        robustness_scores = [result.robustness_score for result in self.sensitivity_results.values()]
        
        return {
            "total_parameters": len(self.sensitivity_results),
            "critical_parameters": len(self.critical_parameters),
            "average_sensitivity": sum(sensitivity_indices) / len(sensitivity_indices) if sensitivity_indices else 0.0,
            "average_uncertainty": sum(uncertainty_values) / len(uncertainty_values) if uncertainty_values else 0.0,
            "average_robustness": sum(robustness_scores) / len(robustness_scores) if robustness_scores else 0.0,
            "max_sensitivity": max(sensitivity_indices) if sensitivity_indices else 0.0,
            "min_sensitivity": min(sensitivity_indices) if sensitivity_indices else 0.0,
            "critical_parameters_list": self.critical_parameters
        }


# Singleton instance
_sensitivity_analyzer: Optional[SensitivityAnalyzer] = None


def get_sensitivity_analyzer() -> SensitivityAnalyzer:
    """Get or create singleton sensitivity analyzer"""
    global _sensitivity_analyzer
    if _sensitivity_analyzer is None:
        _sensitivity_analyzer = SensitivityAnalyzer()
    return _sensitivity_analyzer


if __name__ == "__main__":
    # Example usage
    parameters = {
        "curvature": [0.01, 0.012, 0.014, 0.016, 0.018],
        "entropy": [4.0, 4.2, 4.4, 4.6, 4.8],
        "coherence": [0.8, 0.82, 0.84, 0.86, 0.88]
    }
    
    outputs = {
        "curvature": [0.95, 0.92, 0.89, 0.86, 0.83],
        "entropy": [0.88, 0.85, 0.82, 0.79, 0.76],
        "coherence": [0.92, 0.89, 0.86, 0.83, 0.80]
    }
    
    # Perform sensitivity analysis
    sensitivity_results = perform_sensitivity_analysis(parameters, outputs)
    
    # Calculate global sensitivity
    global_sensitivity = calculate_global_sensitivity(parameters, outputs)
    
    # Identify critical parameters
    critical_parameters = identify_critical_parameters(sensitivity_results, threshold=0.5)
    
    # Calculate interaction effects
    interaction_effects = calculate_interaction_effects(parameters, outputs)
    
    # Generate report
    report = generate_sensitivity_report(
        sensitivity_results,
        global_sensitivity,
        critical_parameters,
        interaction_effects
    )
    
    print("Sensitivity Analysis Report:")
    print(f"Summary: {report['summary_statistics']}")
    print(f"Critical Parameters: {report['critical_parameters']}")
    print(f"Recommendations: {report['recommendations']}")
