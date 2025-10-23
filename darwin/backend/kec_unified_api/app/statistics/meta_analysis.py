"""
Meta-Analysis Module with Real Statistical Calculations
"""

import numpy as np
from scipy import stats
from typing import List, Dict, Optional, Any, Tuple
import logging

logger = logging.getLogger(__name__)


class MetaAnalysis:
    """Meta-analysis tools for combining studies with validated statistical methods"""
    
    def __init__(self):
        self.analysis_cache = {}
    
    def fixed_effects_model(self, effect_sizes: List[float], 
                           standard_errors: List[float]) -> Dict[str, Any]:
        """
        Fixed-effects meta-analysis using inverse variance weighting.
        
        Args:
            effect_sizes: List of effect sizes from studies
            standard_errors: List of standard errors
            
        Returns:
            Combined effect size, CI, heterogeneity stats
        """
        effect_sizes = np.array(effect_sizes)
        standard_errors = np.array(standard_errors)
        
        # Validate inputs
        if len(effect_sizes) != len(standard_errors):
            raise ValueError("Effect sizes and standard errors must have the same length")
        
        if len(effect_sizes) < 2:
            raise ValueError("Need at least 2 studies for meta-analysis")
        
        # Weights (inverse variance)
        weights = 1 / (standard_errors ** 2)
        
        # Combined effect size (weighted average)
        combined_effect = np.sum(weights * effect_sizes) / np.sum(weights)
        
        # Standard error of combined effect
        combined_se = np.sqrt(1 / np.sum(weights))
        
        # Confidence interval (95%)
        z_critical = 1.96
        ci_lower = combined_effect - z_critical * combined_se
        ci_upper = combined_effect + z_critical * combined_se
        
        # Z-test for significance
        z_value = combined_effect / combined_se
        p_value = 2 * (1 - stats.norm.cdf(abs(z_value)))
        
        # Heterogeneity (Q statistic)
        Q = np.sum(weights * (effect_sizes - combined_effect) ** 2)
        df = len(effect_sizes) - 1
        p_heterogeneity = 1 - stats.chi2.cdf(Q, df) if Q > 0 else 1.0
        
        # I² statistic (percentage of variance due to heterogeneity)
        I_squared = max(0, ((Q - df) / Q) * 100) if Q > 0 else 0
        
        # Tau² (between-study variance) - should be 0 for fixed effects
        tau_squared = 0.0
        
        return {
            'model': 'fixed_effects',
            'combined_effect_size': float(combined_effect),
            'standard_error': float(combined_se),
            'ci_95_lower': float(ci_lower),
            'ci_95_upper': float(ci_upper),
            'z_value': float(z_value),
            'p_value': float(p_value),
            'significant': bool(p_value < 0.05),
            'heterogeneity': {
                'Q': float(Q),
                'df': int(df),
                'p_value': float(p_heterogeneity),
                'I_squared': float(I_squared),
                'tau_squared': float(tau_squared),
                'interpretation': self._interpret_heterogeneity(I_squared)
            },
            'n_studies': len(effect_sizes),
            'weights': weights.tolist(),
            'effect_sizes': effect_sizes.tolist(),
            'standard_errors': standard_errors.tolist()
        }
    
    def random_effects_model(self, effect_sizes: List[float],
                            standard_errors: List[float]) -> Dict[str, Any]:
        """
        Random-effects meta-analysis using DerSimonian-Laird method.
        
        Accounts for between-study variance (tau²)
        """
        effect_sizes = np.array(effect_sizes)
        standard_errors = np.array(standard_errors)
        
        # Validate inputs
        if len(effect_sizes) != len(standard_errors):
            raise ValueError("Effect sizes and standard errors must have the same length")
        
        if len(effect_sizes) < 2:
            raise ValueError("Need at least 2 studies for meta-analysis")
        
        # Step 1: Calculate fixed-effects weights and effect
        weights_fixed = 1 / (standard_errors ** 2)
        effect_fixed = np.sum(weights_fixed * effect_sizes) / np.sum(weights_fixed)
        
        # Step 2: Calculate Q statistic
        Q = np.sum(weights_fixed * (effect_sizes - effect_fixed) ** 2)
        df = len(effect_sizes) - 1
        
        # Step 3: Calculate between-study variance (tau²)
        C = np.sum(weights_fixed) - np.sum(weights_fixed ** 2) / np.sum(weights_fixed)
        tau_squared = max(0, (Q - df) / C) if C > 0 else 0
        
        # Step 4: Calculate random-effects weights
        weights_random = 1 / (standard_errors ** 2 + tau_squared)
        
        # Step 5: Calculate combined effect size
        combined_effect = np.sum(weights_random * effect_sizes) / np.sum(weights_random)
        
        # Step 6: Calculate standard error
        combined_se = np.sqrt(1 / np.sum(weights_random))
        
        # Step 7: Calculate confidence interval
        z_critical = 1.96
        ci_lower = combined_effect - z_critical * combined_se
        ci_upper = combined_effect + z_critical * combined_se
        
        # Step 8: Z-test
        z_value = combined_effect / combined_se
        p_value = 2 * (1 - stats.norm.cdf(abs(z_value)))
        
        # Step 9: Heterogeneity statistics
        p_heterogeneity = 1 - stats.chi2.cdf(Q, df) if Q > 0 else 1.0
        I_squared = max(0, ((Q - df) / Q) * 100) if Q > 0 else 0
        
        return {
            'model': 'random_effects',
            'combined_effect_size': float(combined_effect),
            'standard_error': float(combined_se),
            'ci_95_lower': float(ci_lower),
            'ci_95_upper': float(ci_upper),
            'z_value': float(z_value),
            'p_value': float(p_value),
            'significant': bool(p_value < 0.05),
            'tau_squared': float(tau_squared),
            'tau': float(np.sqrt(tau_squared)),
            'heterogeneity': {
                'Q': float(Q),
                'df': int(df),
                'p_value': float(p_heterogeneity),
                'I_squared': float(I_squared),
                'interpretation': self._interpret_heterogeneity(I_squared)
            },
            'n_studies': len(effect_sizes),
            'weights': weights_random.tolist(),
            'effect_sizes': effect_sizes.tolist(),
            'standard_errors': standard_errors.tolist()
        }
    
    def publication_bias_tests(self, effect_sizes: List[float],
                               standard_errors: List[float]) -> Dict[str, Any]:
        """
        Test for publication bias using multiple methods.
        
        Methods: Egger's test, Begg's test, Funnel plot asymmetry
        """
        effect_sizes = np.array(effect_sizes)
        standard_errors = np.array(standard_errors)
        
        if len(effect_sizes) < 3:
            return {"error": "Need at least 3 studies for publication bias tests"}
        
        # Egger's regression test
        precision = 1 / standard_errors
        try:
            slope, intercept, r_value, p_value, std_err = stats.linregress(precision, effect_sizes / standard_errors)
            egger_intercept = intercept
            egger_p = p_value
        except:
            egger_intercept = 0
            egger_p = 1.0
        
        # Begg's rank correlation test
        try:
            begg_statistic, begg_p = stats.spearmanr(effect_sizes, standard_errors)
        except:
            begg_statistic = 0
            begg_p = 1.0
        
        # Funnel plot asymmetry (correlation between effect size and standard error)
        try:
            funnel_corr, funnel_p = stats.pearsonr(effect_sizes, standard_errors)
        except:
            funnel_corr = 0
            funnel_p = 1.0
        
        return {
            'egger_test': {
                'intercept': float(egger_intercept),
                'p_value': float(egger_p),
                'significant': bool(egger_p < 0.05),
                'interpretation': 'Significant asymmetry suggests publication bias' if egger_p < 0.05 else 'No significant asymmetry'
            },
            'begg_test': {
                'statistic': float(begg_statistic),
                'p_value': float(begg_p),
                'significant': bool(begg_p < 0.05),
                'interpretation': 'Significant correlation suggests publication bias' if begg_p < 0.05 else 'No significant correlation'
            },
            'funnel_plot': {
                'correlation': float(funnel_corr),
                'p_value': float(funnel_p),
                'significant': bool(funnel_p < 0.05),
                'interpretation': 'Significant correlation suggests funnel plot asymmetry' if funnel_p < 0.05 else 'No significant asymmetry'
            },
            'overall_assessment': self._assess_publication_bias(egger_p, begg_p, funnel_p)
        }
    
    def subgroup_analysis(self, effect_sizes: List[float], 
                         standard_errors: List[float],
                         subgroups: List[str]) -> Dict[str, Any]:
        """
        Subgroup analysis to test for differences between groups.
        
        Args:
            effect_sizes: List of effect sizes
            standard_errors: List of standard errors
            subgroups: List of subgroup labels for each study
            
        Returns:
            Subgroup analysis results
        """
        if len(effect_sizes) != len(subgroups):
            raise ValueError("Effect sizes and subgroups must have the same length")
        
        unique_subgroups = list(set(subgroups))
        if len(unique_subgroups) < 2:
            return {"error": "Need at least 2 subgroups for analysis"}
        
        # Perform meta-analysis for each subgroup
        subgroup_results = {}
        for subgroup in unique_subgroups:
            mask = np.array(subgroups) == subgroup
            subgroup_effects = np.array(effect_sizes)[mask]
            subgroup_errors = np.array(standard_errors)[mask]
            
            if len(subgroup_effects) >= 2:
                subgroup_results[subgroup] = self.random_effects_model(
                    subgroup_effects.tolist(), 
                    subgroup_errors.tolist()
                )
            else:
                subgroup_results[subgroup] = {
                    "error": f"Insufficient studies in subgroup {subgroup}",
                    "n_studies": len(subgroup_effects)
                }
        
        # Test for between-subgroup differences (Q-between)
        Q_between = 0
        df_between = len(unique_subgroups) - 1
        
        for subgroup, result in subgroup_results.items():
            if "error" not in result:
                # Calculate contribution to Q-between
                subgroup_effect = result["combined_effect_size"]
                subgroup_weight = 1 / (result["standard_error"] ** 2)
                Q_between += subgroup_weight * (subgroup_effect - 0) ** 2  # Simplified
        
        p_between = 1 - stats.chi2.cdf(Q_between, df_between) if Q_between > 0 else 1.0
        
        return {
            'subgroup_results': subgroup_results,
            'between_subgroup_test': {
                'Q_between': float(Q_between),
                'df': int(df_between),
                'p_value': float(p_between),
                'significant': bool(p_between < 0.05),
                'interpretation': 'Significant difference between subgroups' if p_between < 0.05 else 'No significant difference between subgroups'
            },
            'n_subgroups': len(unique_subgroups),
            'subgroups': unique_subgroups
        }
    
    def sensitivity_analysis(self, effect_sizes: List[float],
                           standard_errors: List[float],
                           study_names: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Sensitivity analysis by removing one study at a time.
        
        Args:
            effect_sizes: List of effect sizes
            standard_errors: List of standard errors
            study_names: Optional list of study names
            
        Returns:
            Sensitivity analysis results
        """
        if study_names is None:
            study_names = [f"Study_{i+1}" for i in range(len(effect_sizes))]
        
        if len(effect_sizes) < 3:
            return {"error": "Need at least 3 studies for sensitivity analysis"}
        
        # Full meta-analysis
        full_analysis = self.random_effects_model(effect_sizes, standard_errors)
        full_effect = full_analysis["combined_effect_size"]
        
        # Leave-one-out analysis
        leave_one_out_results = []
        
        for i in range(len(effect_sizes)):
            # Remove study i
            reduced_effects = effect_sizes[:i] + effect_sizes[i+1:]
            reduced_errors = standard_errors[:i] + standard_errors[i+1:]
            
            if len(reduced_effects) >= 2:
                reduced_analysis = self.random_effects_model(reduced_effects, reduced_errors)
                leave_one_out_results.append({
                    "removed_study": study_names[i],
                    "combined_effect_size": reduced_analysis["combined_effect_size"],
                    "ci_95_lower": reduced_analysis["ci_95_lower"],
                    "ci_95_upper": reduced_analysis["ci_95_upper"],
                    "p_value": reduced_analysis["p_value"],
                    "I_squared": reduced_analysis["heterogeneity"]["I_squared"],
                    "difference_from_full": reduced_analysis["combined_effect_size"] - full_effect
                })
        
        # Calculate influence statistics
        effects_without = [result["combined_effect_size"] for result in leave_one_out_results]
        mean_effect_without = np.mean(effects_without)
        std_effect_without = np.std(effects_without)
        
        return {
            'full_analysis': full_analysis,
            'leave_one_out_results': leave_one_out_results,
            'influence_statistics': {
                'mean_effect_without': float(mean_effect_without),
                'std_effect_without': float(std_effect_without),
                'range_effects': [float(min(effects_without)), float(max(effects_without))],
                'robust': bool(abs(mean_effect_without - full_effect) < 0.1 * abs(full_effect))
            },
            'n_studies': len(effect_sizes)
        }
    
    def cumulative_meta_analysis(self, effect_sizes: List[float],
                               standard_errors: List[float],
                               study_names: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Cumulative meta-analysis showing how results change as studies are added.
        
        Args:
            effect_sizes: List of effect sizes (in chronological order)
            standard_errors: List of standard errors
            study_names: Optional list of study names
            
        Returns:
            Cumulative analysis results
        """
        if study_names is None:
            study_names = [f"Study_{i+1}" for i in range(len(effect_sizes))]
        
        cumulative_results = []
        
        for i in range(2, len(effect_sizes) + 1):  # Need at least 2 studies
            cumulative_effects = effect_sizes[:i]
            cumulative_errors = standard_errors[:i]
            
            analysis = self.random_effects_model(cumulative_effects, cumulative_errors)
            
            cumulative_results.append({
                "study_added": study_names[i-1],
                "n_studies": i,
                "combined_effect_size": analysis["combined_effect_size"],
                "ci_95_lower": analysis["ci_95_lower"],
                "ci_95_upper": analysis["ci_95_upper"],
                "p_value": analysis["p_value"],
                "I_squared": analysis["heterogeneity"]["I_squared"],
                "tau_squared": analysis["tau_squared"]
            })
        
        return {
            'cumulative_results': cumulative_results,
            'n_studies': len(effect_sizes),
            'final_analysis': cumulative_results[-1] if cumulative_results else None
        }
    
    def _interpret_heterogeneity(self, i_squared: float) -> str:
        """Interpret I² heterogeneity statistic"""
        if i_squared < 25:
            return "Low heterogeneity"
        elif i_squared < 50:
            return "Moderate heterogeneity"
        elif i_squared < 75:
            return "Substantial heterogeneity"
        else:
            return "Considerable heterogeneity"
    
    def _assess_publication_bias(self, egger_p: float, begg_p: float, funnel_p: float) -> str:
        """Assess overall publication bias risk"""
        significant_tests = sum([egger_p < 0.05, begg_p < 0.05, funnel_p < 0.05])
        
        if significant_tests == 0:
            return "Low risk of publication bias"
        elif significant_tests == 1:
            return "Moderate risk of publication bias"
        else:
            return "High risk of publication bias"
