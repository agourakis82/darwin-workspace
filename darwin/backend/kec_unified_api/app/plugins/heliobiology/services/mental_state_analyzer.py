"""
Mental State Analyzer for Heliobiology Research
Analyze behavioral patterns, mental state metrics, and psychiatric indicators
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path
import numpy as np
from loguru import logger

from ..config import (
    HELIO_MENTAL_STATE_DATA,
    MENTAL_STATE_CATEGORIES
)


class MentalStateAnalyzer:
    """
    Analyze mental state patterns for correlation with geomagnetic activity

    Metrics tracked:
    - Anxiety levels
    - Depression indicators
    - Mania/hypomania episodes
    - Psychotic symptoms
    - Sleep disturbances
    - Mood instability
    - Cognitive performance
    """

    def __init__(self):
        self.data_dir = HELIO_MENTAL_STATE_DATA
        self.categories = MENTAL_STATE_CATEGORIES
        logger.info("🧠 Mental state analyzer initialized")

    async def analyze_mental_state_time_series(
        self,
        user_id: str,
        start_date: str,
        end_date: str,
        categories: Optional[List[str]] = None
    ) -> Dict:
        """
        Analyze mental state metrics over time period

        Args:
            user_id: User identifier (anonymized)
            start_date: ISO format date string
            end_date: ISO format date string
            categories: Specific mental state categories to analyze

        Returns:
            Time series data with aggregated metrics
        """
        try:
            # Load user mental state data
            user_data = await self._load_user_data(user_id, start_date, end_date)

            if not user_data:
                return {
                    "error": "No data found for user",
                    "user_id": user_id,
                    "period": {"start": start_date, "end": end_date}
                }

            # Filter by categories if specified
            if categories:
                user_data = [
                    d for d in user_data
                    if d.get("category") in categories
                ]

            # Generate time series
            time_series = self._generate_time_series(user_data)

            # Compute statistics
            statistics = self._compute_statistics(time_series)

            # Detect patterns
            patterns = await self._detect_patterns(time_series)

            return {
                "user_id": user_id,
                "period": {
                    "start": start_date,
                    "end": end_date,
                    "days": (
                        datetime.fromisoformat(end_date) -
                        datetime.fromisoformat(start_date)
                    ).days
                },
                "time_series": time_series,
                "statistics": statistics,
                "patterns": patterns,
                "metadata": {
                    "total_data_points": len(user_data),
                    "categories_analyzed": categories or self.categories
                }
            }

        except Exception as e:
            logger.error(f"Error analyzing mental state time series: {e}")
            return {"error": str(e)}

    async def aggregate_cohort_data(
        self,
        start_date: str,
        end_date: str,
        category: str,
        anonymized: bool = True
    ) -> Dict:
        """
        Aggregate mental state data across cohort

        Used for population-level correlation analysis
        """
        try:
            # Load all users' data for period
            cohort_data = await self._load_cohort_data(start_date, end_date, category)

            if not cohort_data:
                return {
                    "error": "No cohort data available",
                    "period": {"start": start_date, "end": end_date},
                    "category": category
                }

            # Aggregate by day
            daily_aggregates = self._aggregate_by_day(cohort_data)

            # Compute population statistics
            population_stats = self._compute_population_statistics(daily_aggregates)

            return {
                "category": category,
                "period": {"start": start_date, "end": end_date},
                "cohort_size": len(set(d["user_id"] for d in cohort_data)),
                "daily_aggregates": daily_aggregates,
                "population_statistics": population_stats,
                "anonymized": anonymized
            }

        except Exception as e:
            logger.error(f"Error aggregating cohort data: {e}")
            return {"error": str(e)}

    async def detect_anomalies(
        self,
        time_series: List[Dict],
        threshold_std: float = 2.0
    ) -> List[Dict]:
        """
        Detect anomalous mental state readings

        Uses statistical outlier detection (Z-score method)
        """
        if not time_series:
            return []

        values = [d["value"] for d in time_series]

        mean = np.mean(values)
        std = np.std(values)

        anomalies = []

        for data_point in time_series:
            z_score = abs((data_point["value"] - mean) / std) if std > 0 else 0

            if z_score > threshold_std:
                anomalies.append({
                    "timestamp": data_point["timestamp"],
                    "value": data_point["value"],
                    "z_score": float(z_score),
                    "deviation_from_mean": float(data_point["value"] - mean),
                    "severity": self._classify_anomaly_severity(z_score)
                })

        return anomalies

    async def compute_baseline_metrics(
        self,
        user_id: str,
        baseline_days: int = 30
    ) -> Dict:
        """
        Compute baseline mental state metrics for user

        Used to detect deviations during high geomagnetic activity
        """
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=baseline_days)

            # Load baseline data
            baseline_data = await self._load_user_data(
                user_id,
                start_date.isoformat(),
                end_date.isoformat()
            )

            if not baseline_data:
                return {"error": "Insufficient baseline data"}

            # Compute metrics per category
            baseline_metrics = {}

            for category in self.categories:
                category_data = [
                    d for d in baseline_data
                    if d.get("category") == category
                ]

                if category_data:
                    values = [d["value"] for d in category_data]

                    baseline_metrics[category] = {
                        "mean": float(np.mean(values)),
                        "std": float(np.std(values)),
                        "median": float(np.median(values)),
                        "min": float(np.min(values)),
                        "max": float(np.max(values)),
                        "n_samples": len(values)
                    }

            return {
                "user_id": user_id,
                "baseline_period_days": baseline_days,
                "period": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat()
                },
                "baseline_metrics": baseline_metrics
            }

        except Exception as e:
            logger.error(f"Error computing baseline metrics: {e}")
            return {"error": str(e)}

    async def compare_to_baseline(
        self,
        user_id: str,
        current_values: Dict[str, float],
        baseline_metrics: Dict
    ) -> Dict:
        """
        Compare current mental state to baseline

        Returns deviation scores for each category
        """
        deviations = {}

        for category, current_value in current_values.items():
            if category in baseline_metrics:
                baseline = baseline_metrics[category]

                # Compute Z-score
                mean = baseline["mean"]
                std = baseline["std"]

                z_score = (current_value - mean) / std if std > 0 else 0

                deviations[category] = {
                    "current_value": current_value,
                    "baseline_mean": mean,
                    "deviation_std": float(z_score),
                    "severity": self._classify_deviation_severity(z_score),
                    "interpretation": self._interpret_deviation(category, z_score)
                }

        return {
            "user_id": user_id,
            "deviations": deviations,
            "overall_severity": self._compute_overall_severity(deviations)
        }

    async def _load_user_data(
        self,
        user_id: str,
        start_date: str,
        end_date: str
    ) -> List[Dict]:
        """
        Load mental state data for specific user

        In production, this would query a database
        For now, returns simulated data structure
        """
        # TODO: Implement actual data loading from storage/database

        # Return empty list for now - will be populated when integrated with data sources
        logger.warning(f"Mental state data loading not yet implemented - returning empty data")
        return []

    async def _load_cohort_data(
        self,
        start_date: str,
        end_date: str,
        category: str
    ) -> List[Dict]:
        """Load aggregated cohort data"""
        # TODO: Implement cohort data loading
        logger.warning(f"Cohort data loading not yet implemented")
        return []

    def _generate_time_series(self, data: List[Dict]) -> List[Dict]:
        """Generate time series from raw data"""
        if not data:
            return []

        # Sort by timestamp
        sorted_data = sorted(data, key=lambda x: x["timestamp"])

        # Group by day and compute daily aggregates
        time_series = []
        current_day = None
        day_values = []

        for point in sorted_data:
            timestamp = datetime.fromisoformat(point["timestamp"])
            day = timestamp.date()

            if day != current_day:
                if day_values:
                    time_series.append({
                        "timestamp": current_day.isoformat(),
                        "value": np.mean(day_values),
                        "n_samples": len(day_values)
                    })

                current_day = day
                day_values = []

            day_values.append(point["value"])

        # Add last day
        if day_values:
            time_series.append({
                "timestamp": current_day.isoformat(),
                "value": np.mean(day_values),
                "n_samples": len(day_values)
            })

        return time_series

    def _compute_statistics(self, time_series: List[Dict]) -> Dict:
        """Compute statistical summary"""
        if not time_series:
            return {}

        values = [d["value"] for d in time_series]

        return {
            "mean": float(np.mean(values)),
            "std": float(np.std(values)),
            "median": float(np.median(values)),
            "min": float(np.min(values)),
            "max": float(np.max(values)),
            "range": float(np.max(values) - np.min(values)),
            "variance": float(np.var(values)),
            "coefficient_of_variation": float(np.std(values) / np.mean(values)) if np.mean(values) > 0 else 0
        }

    async def _detect_patterns(self, time_series: List[Dict]) -> Dict:
        """Detect temporal patterns in mental state data"""
        if len(time_series) < 7:
            return {"note": "Insufficient data for pattern detection"}

        values = [d["value"] for d in time_series]

        # Detect trend
        trend = self._detect_trend(values)

        # Detect periodicity (simplified)
        periodicity = self._detect_periodicity(values)

        # Detect volatility
        volatility = self._compute_volatility(values)

        return {
            "trend": trend,
            "periodicity": periodicity,
            "volatility": volatility
        }

    def _detect_trend(self, values: List[float]) -> str:
        """Detect overall trend in time series"""
        if len(values) < 3:
            return "insufficient_data"

        # Linear regression slope
        x = np.arange(len(values))
        slope = np.polyfit(x, values, 1)[0]

        if abs(slope) < 0.01:
            return "stable"
        elif slope > 0:
            return "increasing"
        else:
            return "decreasing"

    def _detect_periodicity(self, values: List[float]) -> Dict:
        """Detect periodic patterns (simplified)"""
        # In production, use FFT or autocorrelation
        # For now, return placeholder

        return {
            "detected": False,
            "note": "Full periodicity detection requires more data"
        }

    def _compute_volatility(self, values: List[float]) -> Dict:
        """Compute volatility metrics"""
        # Standard deviation of day-to-day changes
        changes = np.diff(values)

        return {
            "change_std": float(np.std(changes)),
            "max_change": float(np.max(np.abs(changes))),
            "mean_abs_change": float(np.mean(np.abs(changes)))
        }

    def _aggregate_by_day(self, cohort_data: List[Dict]) -> List[Dict]:
        """Aggregate cohort data by day"""
        daily_map = {}

        for point in cohort_data:
            timestamp = datetime.fromisoformat(point["timestamp"])
            day = timestamp.date().isoformat()

            if day not in daily_map:
                daily_map[day] = []

            daily_map[day].append(point["value"])

        return [
            {
                "date": day,
                "mean": float(np.mean(values)),
                "std": float(np.std(values)),
                "n_users": len(values)
            }
            for day, values in sorted(daily_map.items())
        ]

    def _compute_population_statistics(self, daily_aggregates: List[Dict]) -> Dict:
        """Compute population-level statistics"""
        if not daily_aggregates:
            return {}

        means = [d["mean"] for d in daily_aggregates]

        return {
            "overall_mean": float(np.mean(means)),
            "overall_std": float(np.std(means)),
            "max_daily_mean": float(np.max(means)),
            "min_daily_mean": float(np.min(means))
        }

    def _classify_anomaly_severity(self, z_score: float) -> str:
        """Classify anomaly severity"""
        if z_score > 3:
            return "severe"
        elif z_score > 2.5:
            return "moderate"
        else:
            return "mild"

    def _classify_deviation_severity(self, z_score: float) -> str:
        """Classify baseline deviation severity"""
        abs_z = abs(z_score)

        if abs_z > 2.5:
            return "high"
        elif abs_z > 1.5:
            return "moderate"
        elif abs_z > 1.0:
            return "mild"
        else:
            return "normal"

    def _interpret_deviation(self, category: str, z_score: float) -> str:
        """Generate interpretation of deviation"""
        abs_z = abs(z_score)
        direction = "elevated" if z_score > 0 else "reduced"

        if abs_z > 2.5:
            severity = "significantly"
        elif abs_z > 1.5:
            severity = "moderately"
        else:
            severity = "slightly"

        return f"{category.replace('_', ' ').title()} is {severity} {direction} compared to baseline"

    def _compute_overall_severity(self, deviations: Dict) -> str:
        """Compute overall severity across all categories"""
        if not deviations:
            return "normal"

        # Count categories by severity
        severity_counts = {"high": 0, "moderate": 0, "mild": 0, "normal": 0}

        for category_data in deviations.values():
            severity = category_data["severity"]
            severity_counts[severity] += 1

        if severity_counts["high"] >= 2:
            return "high"
        elif severity_counts["high"] >= 1 or severity_counts["moderate"] >= 3:
            return "moderate"
        elif severity_counts["moderate"] >= 1 or severity_counts["mild"] >= 2:
            return "mild"
        else:
            return "normal"
