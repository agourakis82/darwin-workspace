"""
Maximum Entropy (MaxEnt) Estimation for PBPK

Estimates probability distributions with minimal assumptions:
- MaxEnt principle: maximize entropy subject to constraints
- Optimal for incomplete/sparse data
- Bayesian updating as new data arrives
- Uncertainty quantification
- Prior distribution generation

Critical for parameter estimation with limited clinical data.

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp
from scipy.stats import gaussian_kde
from typing import Dict, List, Tuple, Optional, Callable
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')


@dataclass
class MaxEntDistribution:
    """Maximum entropy distribution"""
    support: np.ndarray  # x values
    probabilities: np.ndarray  # p(x)
    lagrange_multipliers: np.ndarray
    constraints: List[str]
    entropy: float


class MaxEntEstimator:
    """
    Maximum Entropy estimation for PBPK parameters.
    
    Principle: Among all distributions satisfying constraints,
    choose the one with maximum entropy (least assumptions).
    
    H = -Σ p(x) log p(x)
    
    Features:
    - Estimate distributions from moments (mean, variance)
    - Bayesian updating with new data
    - Uncertainty quantification
    - Prior generation for Bayesian PBPK
    """
    
    def __init__(self):
        pass
    
    def maxent_from_moments(self, mean: float, std: float, 
                           support: np.ndarray) -> MaxEntDistribution:
        """
        Find MaxEnt distribution given mean and std constraints.
        
        Constraints:
        1. Normalization: Σ p(x) = 1
        2. Mean: Σ x × p(x) = mean
        3. Variance: Σ (x - mean)² × p(x) = std²
        
        Result: Gaussian distribution (MaxEnt for mean + variance)
        
        Args:
            mean: Desired mean
            std: Desired standard deviation
            support: x values (discretized domain)
            
        Returns:
            MaxEntDistribution
        """
        # For mean + variance constraints, MaxEnt → Gaussian
        probabilities = np.exp(-0.5 * ((support - mean) / std)**2)
        probabilities /= (np.sum(probabilities) * (support[1] - support[0]))  # Normalize
        
        # Calculate entropy
        entropy = -np.sum(probabilities * np.log(probabilities + 1e-10)) * (support[1] - support[0])
        
        return MaxEntDistribution(
            support=support,
            probabilities=probabilities,
            lagrange_multipliers=np.array([0, 1/(std**2), mean/(std**2)]),
            constraints=['normalization', 'mean', 'variance'],
            entropy=entropy
        )
    
    def maxent_from_quantiles(self, quantiles: Dict[float, float],
                             support: np.ndarray,
                             max_iter: int = 1000) -> MaxEntDistribution:
        """
        Find MaxEnt distribution given quantile constraints.
        
        Example: P(X < 10) = 0.25, P(X < 50) = 0.75
        
        Args:
            quantiles: Dict {quantile_value: probability}, e.g., {10: 0.25, 50: 0.75}
            support: x values
            max_iter: Maximum iterations for optimization
            
        Returns:
            MaxEntDistribution
        """
        n = len(support)
        
        # Objective: maximize entropy = -Σ p log p
        def negative_entropy(p):
            p_safe = np.clip(p, 1e-10, 1)
            return np.sum(p_safe * np.log(p_safe))
        
        # Constraints
        constraints = []
        
        # 1. Normalization: Σ p = 1
        constraints.append({
            'type': 'eq',
            'fun': lambda p: np.sum(p) - 1.0
        })
        
        # 2. Quantile constraints
        for quantile_value, probability in quantiles.items():
            # P(X <= quantile_value) = probability
            idx = np.searchsorted(support, quantile_value)
            if idx > 0:
                constraints.append({
                    'type': 'eq',
                    'fun': lambda p, idx=idx: np.sum(p[:idx]) - probability
                })
        
        # Initial guess: uniform
        p0 = np.ones(n) / n
        
        # Bounds: probabilities between 0 and 1
        bounds = [(0, 1) for _ in range(n)]
        
        # Optimize
        result = minimize(
            negative_entropy,
            p0,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints,
            options={'maxiter': max_iter, 'ftol': 1e-9}
        )
        
        probabilities = result.x
        probabilities /= np.sum(probabilities)  # Ensure normalization
        
        entropy = -negative_entropy(probabilities)
        
        return MaxEntDistribution(
            support=support,
            probabilities=probabilities,
            lagrange_multipliers=np.array([0]),  # Not computed explicitly
            constraints=['normalization'] + [f'quantile_{q}' for q in quantiles.keys()],
            entropy=entropy
        )
    
    def bayesian_update(self, prior: MaxEntDistribution, 
                       observations: np.ndarray) -> MaxEntDistribution:
        """
        Bayesian update of MaxEnt distribution with new observations.
        
        posterior(x) ∝ prior(x) × likelihood(x | data)
        
        Args:
            prior: Prior MaxEnt distribution
            observations: New observed data points
            
        Returns:
            Updated (posterior) MaxEntDistribution
        """
        # Likelihood: use kernel density estimation from observations
        if len(observations) < 2:
            # Not enough data, return prior
            return prior
        
        kde = gaussian_kde(observations, bw_method='scott')
        likelihood = kde(prior.support)
        
        # Posterior: prior × likelihood
        posterior_unnormalized = prior.probabilities * likelihood
        
        # Normalize
        dx = prior.support[1] - prior.support[0]
        posterior = posterior_unnormalized / (np.sum(posterior_unnormalized) * dx)
        
        # Calculate entropy
        entropy = -np.sum(posterior * np.log(posterior + 1e-10)) * dx
        
        return MaxEntDistribution(
            support=prior.support,
            probabilities=posterior,
            lagrange_multipliers=np.array([0]),  # Not computed
            constraints=prior.constraints + ['bayesian_update'],
            entropy=entropy
        )
    
    def estimate_clearance_distribution(self, sparse_data: Dict[str, float],
                                       support: Optional[np.ndarray] = None) -> MaxEntDistribution:
        """
        Estimate clearance distribution from sparse clinical data.
        
        Typical scenario:
        - Know: population mean CL, approximate std
        - Constraint: CL > 0 (positive)
        - Constraint: 90% of patients have CL between 5-20 L/h
        
        Args:
            sparse_data: Dict with 'mean', 'std', optional quantiles
            support: CL values (L/h)
            
        Returns:
            MaxEnt distribution for clearance
        """
        if support is None:
            # Default: 0-50 L/h
            support = np.linspace(0.1, 50, 500)
        
        mean = sparse_data.get('mean', 10.0)
        std = sparse_data.get('std', 3.0)
        
        # Start with mean + std MaxEnt (Gaussian)
        dist = self.maxent_from_moments(mean, std, support)
        
        # Apply additional constraints if available
        if 'min_value' in sparse_data:
            # Truncate at minimum
            min_val = sparse_data['min_value']
            mask = support >= min_val
            dist.probabilities[~mask] = 0
            dist.probabilities /= (np.sum(dist.probabilities) * (support[1] - support[0]))
        
        return dist
    
    def uncertainty_quantification(self, distribution: MaxEntDistribution,
                                   confidence_level: float = 0.90) -> Dict[str, float]:
        """
        Quantify uncertainty from MaxEnt distribution.
        
        Args:
            distribution: MaxEnt distribution
            confidence_level: Confidence level (e.g., 0.90 for 90%)
            
        Returns:
            Dict with mean, std, credible interval, entropy
        """
        support = distribution.support
        probs = distribution.probabilities
        dx = support[1] - support[0]
        
        # Mean
        mean = np.sum(support * probs * dx)
        
        # Variance
        variance = np.sum((support - mean)**2 * probs * dx)
        std = np.sqrt(variance)
        
        # Credible interval
        cumulative = np.cumsum(probs * dx)
        alpha = (1 - confidence_level) / 2
        
        lower_idx = min(np.searchsorted(cumulative, alpha), len(support) - 1)
        upper_idx = min(np.searchsorted(cumulative, 1 - alpha), len(support) - 1)
        
        lower_bound = support[lower_idx]
        upper_bound = support[upper_idx]
        
        # Coefficient of variation
        cv = (std / mean * 100) if mean > 0 else 0
        
        return {
            'mean': mean,
            'std': std,
            'cv_percent': cv,
            f'credible_interval_{int(confidence_level*100)}': (lower_bound, upper_bound),
            'entropy': distribution.entropy
        }


def demo_maxent_estimation():
    """Demonstration of MaxEnt estimation"""
    print("="*80)
    print("MAXIMUM ENTROPY ESTIMATION FOR PBPK")
    print("="*80)
    
    estimator = MaxEntEstimator()
    
    # 1. MaxEnt from moments (Gaussian)
    print("\n📊 MAXENT FROM MOMENTS (Mean + Std):")
    print("="*80)
    
    support = np.linspace(0, 30, 300)
    dist_moments = estimator.maxent_from_moments(mean=10.0, std=3.0, support=support)
    
    uncertainty = estimator.uncertainty_quantification(dist_moments)
    print(f"\n   Mean CL: {uncertainty['mean']:.2f} L/h")
    print(f"   Std: {uncertainty['std']:.2f} L/h")
    print(f"   CV: {uncertainty['cv_percent']:.1f}%")
    print(f"   90% CI: [{uncertainty['credible_interval_90'][0]:.2f}, {uncertainty['credible_interval_90'][1]:.2f}] L/h")
    print(f"   Entropy: {uncertainty['entropy']:.3f} nats")
    print(f"   → Result: Gaussian distribution (MaxEnt for mean + variance)")
    
    # 2. MaxEnt from quantiles
    print("\n" + "="*80)
    print("MAXENT FROM QUANTILES (Sparse Data):")
    print("="*80)
    print("\n   Given constraints:")
    print("   - 25% of patients have CL < 8 L/h")
    print("   - 75% of patients have CL < 15 L/h")
    
    quantiles = {8.0: 0.25, 15.0: 0.75}
    dist_quantiles = estimator.maxent_from_quantiles(quantiles, support)
    
    uncertainty_q = estimator.uncertainty_quantification(dist_quantiles)
    print(f"\n   Estimated mean CL: {uncertainty_q['mean']:.2f} L/h")
    print(f"   Estimated std: {uncertainty_q['std']:.2f} L/h")
    print(f"   90% CI: [{uncertainty_q['credible_interval_90'][0]:.2f}, {uncertainty_q['credible_interval_90'][1]:.2f}] L/h")
    print(f"   Entropy: {uncertainty_q['entropy']:.3f} nats")
    
    # 3. Bayesian updating
    print("\n" + "="*80)
    print("BAYESIAN UPDATING (Learning from New Data):")
    print("="*80)
    
    # Start with prior
    prior = dist_moments
    print(f"\n   Prior (from literature):")
    print(f"      Mean: {uncertainty['mean']:.2f} L/h")
    print(f"      Std: {uncertainty['std']:.2f} L/h")
    
    # New observations from 10 patients
    np.random.seed(42)
    observations = np.random.normal(12.0, 2.5, 10)  # True mean shifted to 12
    print(f"\n   New observations (10 patients): {[f'{obs:.1f}' for obs in observations[:5]]}...")
    
    # Update
    posterior = estimator.bayesian_update(prior, observations)
    uncertainty_post = estimator.uncertainty_quantification(posterior)
    
    print(f"\n   Posterior (after update):")
    print(f"      Mean: {uncertainty_post['mean']:.2f} L/h  (shifted from {uncertainty['mean']:.2f})")
    print(f"      Std: {uncertainty_post['std']:.2f} L/h  (reduced from {uncertainty['std']:.2f})")
    print(f"      Entropy: {uncertainty_post['entropy']:.3f} nats  (reduced from {uncertainty['entropy']:.3f})")
    print(f"      → Uncertainty reduced by {(1 - uncertainty_post['entropy']/uncertainty['entropy'])*100:.1f}%")
    
    # 4. Clinical application: Clearance estimation
    print("\n" + "="*80)
    print("CLINICAL APPLICATION: Clearance Distribution Estimation")
    print("="*80)
    
    sparse_clinical_data = {
        'mean': 15.0,  # L/h (from population PK study)
        'std': 5.0,  # L/h (high variability)
        'min_value': 2.0  # Physiological minimum
    }
    
    print("\n   Available data:")
    print(f"      Population mean: {sparse_clinical_data['mean']:.1f} L/h")
    print(f"      Population std: {sparse_clinical_data['std']:.1f} L/h")
    print(f"      Physiological minimum: {sparse_clinical_data['min_value']:.1f} L/h")
    
    CL_dist = estimator.estimate_clearance_distribution(sparse_clinical_data)
    CL_uncertainty = estimator.uncertainty_quantification(CL_dist)
    
    print(f"\n   MaxEnt estimate:")
    print(f"      Mean: {CL_uncertainty['mean']:.2f} L/h")
    print(f"      Std: {CL_uncertainty['std']:.2f} L/h")
    print(f"      90% CI: [{CL_uncertainty['credible_interval_90'][0]:.2f}, {CL_uncertainty['credible_interval_90'][1]:.2f}] L/h")
    print(f"      CV: {CL_uncertainty['cv_percent']:.1f}%")
    
    # Risk assessment
    support_CL = CL_dist.support
    prob_high_CL = np.sum(CL_dist.probabilities[support_CL > 25] * (support_CL[1] - support_CL[0]))
    prob_low_CL = np.sum(CL_dist.probabilities[support_CL < 5] * (support_CL[1] - support_CL[0]))
    
    print(f"\n   Risk assessment:")
    print(f"      P(CL > 25 L/h): {prob_high_CL*100:.1f}%  (potential underdosing)")
    print(f"      P(CL < 5 L/h): {prob_low_CL*100:.1f}%  (potential overdosing)")
    
    print("\n" + "="*80)
    print("✅ MAXENT ESTIMATION COMPLETE")
    print("="*80)
    print("\n💡 KEY INSIGHTS:")
    print("   - MaxEnt: least assumptions, maximum entropy")
    print("   - Gaussian optimal for mean + variance constraints")
    print("   - Bayesian updating reduces uncertainty with data")
    print("   - Entropy quantifies remaining uncertainty")
    print("   - Critical for sparse clinical data (common scenario)")
    print("   - Generates priors for Bayesian PBPK")
    print("="*80)


if __name__ == "__main__":
    demo_maxent_estimation()

