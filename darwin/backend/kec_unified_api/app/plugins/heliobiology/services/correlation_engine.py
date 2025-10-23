"""
Correlation Engine for Geomagnetic-Mental State Analysis
Statistical analysis of temporal correlations between space weather and mental health data
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import numpy as np
from scipy import stats
from loguru import logger

from ..config import (
    HELIO_CORRELATIONS,
    CORRELATION_WINDOW_DAYS,
    CORRELATION_LAG_HOURS,
    MIN_CORRELATION_THRESHOLD,
    GEOMAGNETIC_INDICES
)


class CorrelationEngine:
    """
    Correlate geomagnetic activity with mental state patterns

    Methods:
    - Pearson correlation with time lags
    - Cross-correlation analysis
    - Granger causality testing
    - Temporal pattern detection
    - Confidence interval calculation
    """

    def __init__(self):
        self.correlations_dir = HELIO_CORRELATIONS
        self.cache = {}
        logger.info("📊 Correlation engine initialized")

    async def compute_correlation(
        self,
        geomagnetic_data: List[Dict],
        mental_state_data: List[Dict],
        lag_hours: int = 0
    ) -> Dict:
        """
        Compute correlation between geomagnetic activity and mental states

        Args:
            geomagnetic_data: Time series of geomagnetic indices (Kp, Dst, etc.)
            mental_state_data: Time series of mental state metrics
            lag_hours: Time lag to test (mental states lagged by X hours after geomagnetic event)

        Returns:
            Correlation results with statistical significance
        """
        try:
            # Align time series
            geo_series, mental_series = self._align_time_series(
                geomagnetic_data,
                mental_state_data,
                lag_hours
            )

            if len(geo_series) < 10:
                return {
                    "error": "Insufficient data points for correlation",
                    "min_required": 10,
                    "available": len(geo_series)
                }

            # Compute Pearson correlation
            correlation, p_value = stats.pearsonr(geo_series, mental_series)

            # Compute Spearman (rank-based, more robust to outliers)
            spearman_corr, spearman_p = stats.spearmanr(geo_series, mental_series)

            # Compute confidence interval
            ci_lower, ci_upper = self._compute_confidence_interval(
                correlation,
                len(geo_series)
            )

            # Determine significance
            is_significant = p_value < 0.05
            is_strong = abs(correlation) >= MIN_CORRELATION_THRESHOLD

            return {
                "correlation": {
                    "pearson_r": float(correlation),
                    "spearman_rho": float(spearman_corr),
                    "p_value": float(p_value),
                    "spearman_p_value": float(spearman_p)
                },
                "statistics": {
                    "n_samples": len(geo_series),
                    "lag_hours": lag_hours,
                    "confidence_interval_95": {
                        "lower": float(ci_lower),
                        "upper": float(ci_upper)
                    }
                },
                "interpretation": {
                    "is_significant": is_significant,
                    "is_strong_correlation": is_strong,
                    "strength": self._interpret_correlation_strength(correlation),
                    "direction": "positive" if correlation > 0 else "negative",
                    "explanation": self._generate_explanation(
                        correlation,
                        p_value,
                        lag_hours
                    )
                },
                "metadata": {
                    "computed_at": datetime.utcnow().isoformat(),
                    "lag_hours": lag_hours
                }
            }

        except Exception as e:
            logger.error(f"Error computing correlation: {e}")
            return {"error": str(e)}

    async def compute_lagged_correlations(
        self,
        geomagnetic_data: List[Dict],
        mental_state_data: List[Dict],
        max_lag_hours: int = 72
    ) -> List[Dict]:
        """
        Compute correlations across multiple time lags

        Identifies optimal lag time for maximum correlation
        """
        results = []

        for lag in CORRELATION_LAG_HOURS:
            if lag > max_lag_hours:
                break

            correlation_result = await self.compute_correlation(
                geomagnetic_data,
                mental_state_data,
                lag_hours=lag
            )

            results.append({
                "lag_hours": lag,
                **correlation_result
            })

        # Find optimal lag
        valid_results = [r for r in results if "correlation" in r]
        if valid_results:
            optimal = max(
                valid_results,
                key=lambda x: abs(x["correlation"]["pearson_r"])
            )

            return {
                "all_lags": results,
                "optimal_lag": {
                    "lag_hours": optimal["lag_hours"],
                    "correlation": optimal["correlation"]["pearson_r"],
                    "p_value": optimal["correlation"]["p_value"],
                    "interpretation": optimal["interpretation"]
                },
                "summary": self._summarize_lag_analysis(results)
            }

        return {"all_lags": results, "error": "No valid correlations computed"}

    async def cross_correlation_analysis(
        self,
        geomagnetic_data: List[Dict],
        mental_state_data: List[Dict],
        max_lag: int = 72
    ) -> Dict:
        """
        Cross-correlation function (CCF) analysis

        Computes correlations across all possible lags to identify
        temporal patterns and delayed effects
        """
        try:
            # Prepare time series
            geo_values = [d["value"] for d in geomagnetic_data]
            mental_values = [d["value"] for d in mental_state_data]

            # Normalize
            geo_normalized = (np.array(geo_values) - np.mean(geo_values)) / np.std(geo_values)
            mental_normalized = (np.array(mental_values) - np.mean(mental_values)) / np.std(mental_values)

            # Compute cross-correlation
            ccf = np.correlate(mental_normalized, geo_normalized, mode='full')
            ccf = ccf / len(geo_normalized)

            # Extract relevant lags
            mid = len(ccf) // 2
            lag_range = min(max_lag, mid)

            lags = list(range(-lag_range, lag_range + 1))
            ccf_values = ccf[mid - lag_range:mid + lag_range + 1]

            # Find peaks
            peaks = self._find_correlation_peaks(lags, ccf_values)

            return {
                "cross_correlation": [
                    {"lag": lag, "ccf": float(ccf_val)}
                    for lag, ccf_val in zip(lags, ccf_values)
                ],
                "peaks": peaks,
                "interpretation": self._interpret_ccf(peaks)
            }

        except Exception as e:
            logger.error(f"Error in cross-correlation analysis: {e}")
            return {"error": str(e)}

    async def granger_causality_test(
        self,
        geomagnetic_data: List[Dict],
        mental_state_data: List[Dict],
        max_lag: int = 24
    ) -> Dict:
        """
        Granger causality test

        Tests whether geomagnetic activity "Granger-causes" mental state changes
        (i.e., past geomagnetic values help predict future mental states)
        """
        # Note: Full implementation would use statsmodels.tsa.stattools.grangercausalitytests
        # This is a simplified version

        return {
            "test": "granger_causality",
            "status": "not_implemented",
            "note": "Requires statsmodels library - implement when needed"
        }

    async def windowed_correlation(
        self,
        geomagnetic_data: List[Dict],
        mental_state_data: List[Dict],
        window_days: int = CORRELATION_WINDOW_DAYS,
        step_days: int = 1
    ) -> List[Dict]:
        """
        Sliding window correlation analysis

        Computes correlations over moving time windows to detect
        temporal changes in correlation strength
        """
        results = []

        # Sort data by timestamp
        geo_sorted = sorted(geomagnetic_data, key=lambda x: x["timestamp"])
        mental_sorted = sorted(mental_state_data, key=lambda x: x["timestamp"])

        # Get date range
        start_date = datetime.fromisoformat(geo_sorted[0]["timestamp"])
        end_date = datetime.fromisoformat(geo_sorted[-1]["timestamp"])

        current_date = start_date
        window_delta = timedelta(days=window_days)
        step_delta = timedelta(days=step_days)

        while current_date + window_delta <= end_date:
            window_end = current_date + window_delta

            # Filter data for current window
            geo_window = [
                d for d in geo_sorted
                if current_date <= datetime.fromisoformat(d["timestamp"]) < window_end
            ]
            mental_window = [
                d for d in mental_sorted
                if current_date <= datetime.fromisoformat(d["timestamp"]) < window_end
            ]

            # Compute correlation for window
            if len(geo_window) >= 10 and len(mental_window) >= 10:
                correlation = await self.compute_correlation(
                    geo_window,
                    mental_window,
                    lag_hours=0
                )

                results.append({
                    "window_start": current_date.isoformat(),
                    "window_end": window_end.isoformat(),
                    "correlation": correlation
                })

            current_date += step_delta

        return {
            "windowed_correlations": results,
            "window_days": window_days,
            "step_days": step_days,
            "total_windows": len(results)
        }

    def _align_time_series(
        self,
        geo_data: List[Dict],
        mental_data: List[Dict],
        lag_hours: int
    ) -> Tuple[List[float], List[float]]:
        """
        Align two time series with specified lag

        Returns parallel arrays of values aligned in time
        """
        # Apply lag to mental state data
        lag_delta = timedelta(hours=lag_hours)

        aligned_geo = []
        aligned_mental = []

        for mental_point in mental_data:
            mental_time = datetime.fromisoformat(mental_point["timestamp"])
            target_geo_time = mental_time - lag_delta

            # Find closest geomagnetic reading
            closest_geo = min(
                geo_data,
                key=lambda g: abs(
                    datetime.fromisoformat(g["timestamp"]) - target_geo_time
                )
            )

            # Only include if time difference is small (< 1 hour)
            time_diff = abs(
                datetime.fromisoformat(closest_geo["timestamp"]) - target_geo_time
            )

            if time_diff < timedelta(hours=1):
                aligned_geo.append(closest_geo["value"])
                aligned_mental.append(mental_point["value"])

        return aligned_geo, aligned_mental

    def _compute_confidence_interval(
        self,
        r: float,
        n: int,
        confidence: float = 0.95
    ) -> Tuple[float, float]:
        """Compute confidence interval for correlation coefficient"""
        # Fisher z-transformation
        z = np.arctanh(r)
        se = 1 / np.sqrt(n - 3)

        # Z-score for confidence level
        z_score = stats.norm.ppf((1 + confidence) / 2)

        # Confidence interval in z-space
        z_lower = z - z_score * se
        z_upper = z + z_score * se

        # Transform back to correlation space
        r_lower = np.tanh(z_lower)
        r_upper = np.tanh(z_upper)

        return r_lower, r_upper

    def _interpret_correlation_strength(self, r: float) -> str:
        """Interpret correlation coefficient magnitude"""
        abs_r = abs(r)

        if abs_r >= 0.7:
            return "strong"
        elif abs_r >= 0.4:
            return "moderate"
        elif abs_r >= 0.3:
            return "weak"
        else:
            return "very weak"

    def _generate_explanation(self, r: float, p_value: float, lag: int) -> str:
        """Generate human-readable explanation"""
        strength = self._interpret_correlation_strength(r)
        direction = "positive" if r > 0 else "negative"
        significance = "statistically significant" if p_value < 0.05 else "not statistically significant"

        if lag == 0:
            lag_text = "with no time lag"
        else:
            lag_text = f"with mental states lagging {lag} hours after geomagnetic activity"

        return (
            f"Found a {strength} {direction} correlation (r={r:.3f}) "
            f"that is {significance} (p={p_value:.4f}) {lag_text}."
        )

    def _find_correlation_peaks(
        self,
        lags: List[int],
        ccf_values: np.ndarray
    ) -> List[Dict]:
        """Find peaks in cross-correlation function"""
        peaks = []

        for i in range(1, len(ccf_values) - 1):
            if ccf_values[i] > ccf_values[i - 1] and ccf_values[i] > ccf_values[i + 1]:
                if abs(ccf_values[i]) >= MIN_CORRELATION_THRESHOLD:
                    peaks.append({
                        "lag_hours": lags[i],
                        "ccf_value": float(ccf_values[i]),
                        "type": "positive" if ccf_values[i] > 0 else "negative"
                    })

        # Sort by absolute magnitude
        peaks.sort(key=lambda x: abs(x["ccf_value"]), reverse=True)

        return peaks[:5]  # Return top 5 peaks

    def _interpret_ccf(self, peaks: List[Dict]) -> str:
        """Interpret cross-correlation peaks"""
        if not peaks:
            return "No significant correlation peaks detected"

        strongest = peaks[0]
        lag = strongest["lag_hours"]
        ccf = strongest["ccf_value"]

        if lag > 0:
            return f"Strongest correlation at +{lag}h lag (mental states follow geomagnetic activity)"
        elif lag < 0:
            return f"Strongest correlation at {lag}h lag (mental states precede geomagnetic activity - unusual)"
        else:
            return "Strongest correlation at zero lag (simultaneous effects)"

    def _summarize_lag_analysis(self, results: List[Dict]) -> str:
        """Generate summary of lagged correlation analysis"""
        valid = [r for r in results if "correlation" in r]

        if not valid:
            return "No significant correlations found across any time lag"

        # Find strongest correlation
        strongest = max(valid, key=lambda x: abs(x["correlation"]["pearson_r"]))

        return (
            f"Optimal correlation found at {strongest['lag_hours']}h lag "
            f"(r={strongest['correlation']['pearson_r']:.3f}, "
            f"p={strongest['correlation']['p_value']:.4f})"
        )
