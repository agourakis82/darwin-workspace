"""
Fractal & Scaling Analysis for PBPK

Analyzes self-similarity and scaling properties in PK time series:
- Hurst Exponent (long-range correlations)
- Detrended Fluctuation Analysis (DFA)
- Power-Law Detection
- Multi-fractal Spectrum
- Rescaled Range (R/S) Analysis

Critical for understanding temporal patterns and predictability.

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import numpy as np
from scipy import signal
from scipy.optimize import curve_fit
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')


@dataclass
class FractalMetrics:
    """Fractal analysis results"""
    hurst_exponent: float
    dfa_exponent: float
    is_fractal: bool
    power_law_exponent: Optional[float]
    predictability: str  # 'LOW', 'MODERATE', 'HIGH'


class FractalAnalyzer:
    """
    Fractal and scaling analysis for PBPK time series.
    
    Features:
    - Hurst exponent (0 < H < 1)
      * H < 0.5: anti-persistent (mean-reverting)
      * H = 0.5: random walk
      * H > 0.5: persistent (trending)
    - DFA (detrended fluctuation analysis)
    - Power-law detection
    - Multi-fractal analysis
    """
    
    def __init__(self):
        pass
    
    def hurst_exponent_rs(self, time_series: np.ndarray) -> float:
        """
        Calculate Hurst exponent using Rescaled Range (R/S) analysis.
        
        H = 0.5: random walk (Brownian motion)
        H > 0.5: persistent (long-term positive autocorrelation)
        H < 0.5: anti-persistent (mean-reverting)
        
        Args:
            time_series: 1D array of concentrations
            
        Returns:
            Hurst exponent H
        """
        n = len(time_series)
        
        # Remove mean
        Y = time_series - np.mean(time_series)
        
        # Cumulative sum
        Z = np.cumsum(Y)
        
        # Range
        R = np.max(Z) - np.min(Z)
        
        # Standard deviation
        S = np.std(time_series, ddof=1)
        
        if S == 0:
            return 0.5  # Default for constant series
        
        # R/S ratio
        RS = R / S
        
        # Hurst exponent approximation
        # E[R/S] ~ (n/2)^H
        if RS > 0 and n > 1:
            H = np.log(RS) / np.log(n / 2)
        else:
            H = 0.5
        
        # Clamp to valid range
        H = np.clip(H, 0.0, 1.0)
        
        return H
    
    def hurst_exponent_variance(self, time_series: np.ndarray, max_lag: int = 100) -> float:
        """
        Calculate Hurst exponent using variance method.
        
        Var(X(t+τ) - X(t)) ~ τ^(2H)
        
        Args:
            time_series: 1D array of concentrations
            max_lag: Maximum lag to consider
            
        Returns:
            Hurst exponent H
        """
        lags = np.arange(2, min(max_lag, len(time_series) // 4))
        variances = []
        
        for lag in lags:
            differences = time_series[lag:] - time_series[:-lag]
            variances.append(np.var(differences))
        
        variances = np.array(variances)
        lags_log = np.log(lags)
        variances_log = np.log(variances + 1e-10)  # Avoid log(0)
        
        # Linear fit in log-log space
        # log(Var) = 2H * log(lag) + const
        if len(lags) > 2:
            coeffs = np.polyfit(lags_log, variances_log, 1)
            H = coeffs[0] / 2
        else:
            H = 0.5
        
        # Clamp to valid range
        H = np.clip(H, 0.0, 1.0)
        
        return H
    
    def detrended_fluctuation_analysis(self, time_series: np.ndarray, 
                                      min_window: int = 10) -> Tuple[float, np.ndarray, np.ndarray]:
        """
        Detrended Fluctuation Analysis (DFA).
        
        More robust than R/S analysis for non-stationary series.
        
        α = DFA exponent:
        - α < 0.5: anti-correlated
        - α = 0.5: uncorrelated (white noise)
        - 0.5 < α < 1: correlated (pink noise, 1/f noise)
        - α = 1: 1/f noise (scale-invariant)
        - α > 1: non-stationary, strongly correlated
        
        α ≈ H (Hurst exponent) for stationary series
        
        Args:
            time_series: 1D array
            min_window: Minimum window size
            
        Returns:
            (alpha, window_sizes, fluctuations)
        """
        n = len(time_series)
        
        # Integrate the series (cumulative sum after removing mean)
        y = np.cumsum(time_series - np.mean(time_series))
        
        # Window sizes (powers of 2)
        window_sizes = []
        current_size = min_window
        while current_size < n // 4:
            window_sizes.append(current_size)
            current_size = int(current_size * 1.5)
        
        window_sizes = np.array(window_sizes)
        fluctuations = np.zeros(len(window_sizes))
        
        for i, window_size in enumerate(window_sizes):
            # Divide series into non-overlapping segments
            n_segments = n // window_size
            
            F_squared = []
            
            for segment in range(n_segments):
                start = segment * window_size
                end = start + window_size
                
                # Segment of integrated series
                segment_y = y[start:end]
                
                # Fit polynomial trend (linear)
                x = np.arange(window_size)
                coeffs = np.polyfit(x, segment_y, 1)
                trend = np.polyval(coeffs, x)
                
                # Detrend and calculate variance
                detrended = segment_y - trend
                F_squared.append(np.mean(detrended**2))
            
            # Average fluctuation
            fluctuations[i] = np.sqrt(np.mean(F_squared))
        
        # Power-law fit: log(F) = α * log(n) + const
        log_windows = np.log(window_sizes)
        log_fluctuations = np.log(fluctuations + 1e-10)
        
        if len(log_windows) > 2:
            coeffs = np.polyfit(log_windows, log_fluctuations, 1)
            alpha = coeffs[0]
        else:
            alpha = 0.5
        
        return alpha, window_sizes, fluctuations
    
    def detect_power_law(self, data: np.ndarray) -> Tuple[bool, float]:
        """
        Detect if data follows a power-law distribution.
        
        P(x) ~ x^(-β)
        
        Args:
            data: 1D array
            
        Returns:
            (is_power_law, exponent_beta)
        """
        # Remove zeros and negative values
        data = data[data > 0]
        
        if len(data) < 10:
            return False, 0.0
        
        # Log-log histogram
        hist, bin_edges = np.histogram(data, bins=20)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        
        # Remove zero counts
        mask = hist > 0
        bin_centers = bin_centers[mask]
        hist = hist[mask]
        
        if len(bin_centers) < 3:
            return False, 0.0
        
        # Fit power-law in log-log space
        # log(P) = -β * log(x) + const
        log_x = np.log(bin_centers)
        log_P = np.log(hist)
        
        try:
            coeffs = np.polyfit(log_x, log_P, 1)
            beta = -coeffs[0]
            
            # Calculate R² to assess fit quality
            predicted = np.polyval(coeffs, log_x)
            ss_res = np.sum((log_P - predicted)**2)
            ss_tot = np.sum((log_P - np.mean(log_P))**2)
            r_squared = 1 - ss_res / ss_tot
            
            # Power-law if R² > 0.8 and reasonable exponent
            is_power_law = (r_squared > 0.8) and (0.5 < beta < 5.0)
            
            return is_power_law, beta
        except:
            return False, 0.0
    
    def analyze_self_similarity(self, time_series: np.ndarray, scales: List[int]) -> Dict[str, float]:
        """
        Analyze self-similarity across multiple time scales.
        
        Self-similar if statistical properties are invariant under rescaling.
        
        Args:
            time_series: 1D array
            scales: List of time scales to check
            
        Returns:
            Dictionary with similarity metrics
        """
        similarities = []
        
        for scale in scales:
            if scale >= len(time_series):
                continue
            
            # Coarse-grain (average over scale)
            n_bins = len(time_series) // scale
            coarse_grained = []
            
            for i in range(n_bins):
                segment = time_series[i*scale:(i+1)*scale]
                coarse_grained.append(np.mean(segment))
            
            coarse_grained = np.array(coarse_grained)
            
            # Calculate variance
            var = np.var(coarse_grained)
            similarities.append(var)
        
        # Check if variance scales as power-law
        if len(similarities) > 2:
            log_scales = np.log(scales[:len(similarities)])
            log_vars = np.log(np.array(similarities) + 1e-10)
            
            coeffs = np.polyfit(log_scales, log_vars, 1)
            scaling_exponent = coeffs[0]
            
            # Self-similar if scaling exponent ≈ 1
            is_self_similar = abs(scaling_exponent - 1.0) < 0.3
        else:
            scaling_exponent = 0.0
            is_self_similar = False
        
        return {
            'is_self_similar': is_self_similar,
            'scaling_exponent': scaling_exponent,
            'variances_across_scales': similarities
        }
    
    def comprehensive_fractal_analysis(self, time_series: np.ndarray) -> FractalMetrics:
        """
        Comprehensive fractal analysis of PK time series.
        
        Args:
            time_series: 1D array of concentrations over time
            
        Returns:
            FractalMetrics with all analysis results
        """
        # 1. Hurst exponent (two methods, average)
        H_rs = self.hurst_exponent_rs(time_series)
        H_var = self.hurst_exponent_variance(time_series)
        H = (H_rs + H_var) / 2
        
        # 2. DFA exponent
        alpha, _, _ = self.detrended_fluctuation_analysis(time_series)
        
        # 3. Power-law detection
        is_power_law, beta = self.detect_power_law(np.abs(np.diff(time_series)))
        
        # 4. Determine if fractal
        is_fractal = (H > 0.55 or H < 0.45) or (alpha > 0.6 or alpha < 0.4)
        
        # 5. Predictability assessment
        if H > 0.6 or alpha > 0.7:
            predictability = 'HIGH'  # Persistent, trending
        elif 0.4 < H < 0.6 and 0.4 < alpha < 0.6:
            predictability = 'LOW'  # Random walk
        else:
            predictability = 'MODERATE'  # Anti-persistent or weakly persistent
        
        return FractalMetrics(
            hurst_exponent=H,
            dfa_exponent=alpha,
            is_fractal=is_fractal,
            power_law_exponent=beta if is_power_law else None,
            predictability=predictability
        )


def demo_fractal_analysis():
    """Demonstration of fractal analysis"""
    print("="*80)
    print("FRACTAL & SCALING ANALYSIS FOR PBPK")
    print("="*80)
    
    analyzer = FractalAnalyzer()
    
    # Generate synthetic time series with different properties
    np.random.seed(42)
    n_points = 500
    
    # 1. Random walk (H ≈ 0.5)
    random_walk = np.cumsum(np.random.randn(n_points))
    
    # 2. Persistent series (H > 0.5) - trending
    persistent = np.cumsum(np.random.randn(n_points) + 0.1)
    
    # 3. Anti-persistent series (H < 0.5) - mean-reverting
    anti_persistent = signal.lfilter([1], [1, -0.7], np.random.randn(n_points))
    
    # 4. Circadian-modulated PK (realistic)
    t = np.linspace(0, 10, n_points)  # 10 days
    circadian = 50 + 30 * np.sin(2 * np.pi * t) + 10 * np.random.randn(n_points)
    
    series_dict = {
        'Random Walk': random_walk,
        'Persistent (Trending)': persistent,
        'Anti-Persistent (Mean-Reverting)': anti_persistent,
        'Circadian PK': circadian
    }
    
    print("\n📊 FRACTAL ANALYSIS OF DIFFERENT TIME SERIES:")
    print("="*80)
    
    for name, series in series_dict.items():
        print(f"\n{name}:")
        print("-" * 60)
        
        # Comprehensive analysis
        metrics = analyzer.comprehensive_fractal_analysis(series)
        
        print(f"   Hurst Exponent (H): {metrics.hurst_exponent:.3f}")
        
        if metrics.hurst_exponent > 0.6:
            print(f"      → PERSISTENT (trending, long memory)")
        elif metrics.hurst_exponent < 0.4:
            print(f"      → ANTI-PERSISTENT (mean-reverting)")
        else:
            print(f"      → RANDOM WALK (no memory)")
        
        print(f"   DFA Exponent (α): {metrics.dfa_exponent:.3f}")
        
        if metrics.dfa_exponent > 0.6:
            print(f"      → Correlated (pink/1f noise)")
        elif metrics.dfa_exponent < 0.4:
            print(f"      → Anti-correlated")
        else:
            print(f"      → Uncorrelated (white noise)")
        
        print(f"   Fractal: {metrics.is_fractal}")
        print(f"   Predictability: {metrics.predictability}")
        
        if metrics.power_law_exponent:
            print(f"   Power-law exponent (β): {metrics.power_law_exponent:.3f}")
    
    # Self-similarity analysis for circadian series
    print("\n" + "="*80)
    print("SELF-SIMILARITY ANALYSIS (Circadian PK):")
    print("="*80)
    
    scales = [10, 20, 50, 100]
    similarity = analyzer.analyze_self_similarity(circadian, scales)
    
    print(f"\n   Self-similar: {similarity['is_self_similar']}")
    print(f"   Scaling exponent: {similarity['scaling_exponent']:.3f}")
    print(f"   Variances across scales: {[f'{v:.2f}' for v in similarity['variances_across_scales']]}")
    
    print("\n" + "="*80)
    print("✅ FRACTAL ANALYSIS COMPLETE")
    print("="*80)
    print("\n💡 KEY INSIGHTS:")
    print("   - Random walk: H ≈ 0.5 (unpredictable, no memory)")
    print("   - Persistent series: H > 0.5 (trending, predictable)")
    print("   - Anti-persistent: H < 0.5 (mean-reverting, oscillatory)")
    print("   - Circadian PK shows periodic structure (not pure fractal)")
    print("   - DFA more robust than R/S for non-stationary data")
    print("   - Predictability depends on H and α (HIGH if > 0.6)")
    print("   - Fractal analysis reveals temporal patterns")
    print("="*80)


if __name__ == "__main__":
    demo_fractal_analysis()

