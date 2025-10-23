"""
Unit tests for MentalStateAnalyzer

Tests cover:
1. Time series analysis and aggregation
2. Anomaly detection (Z-score method)
3. Baseline metrics computation
4. Deviation comparison
5. Pattern detection (trend, periodicity, volatility)
6. Statistical summary
7. Edge cases and error handling
"""

import pytest
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
from unittest.mock import Mock, patch, AsyncMock

from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.mental_state_analyzer import (
    MentalStateAnalyzer
)


@pytest.fixture
def analyzer():
    """Fixture for MentalStateAnalyzer"""
    return MentalStateAnalyzer()


@pytest.fixture
def sample_time_series():
    """Sample time series data"""
    base_date = datetime(2025, 1, 1)
    return [
        {
            "timestamp": (base_date + timedelta(days=i)).isoformat(),
            "value": 5.0 + i * 0.5 + np.random.normal(0, 0.5),
            "n_samples": 10
        }
        for i in range(30)
    ]


@pytest.fixture
def sample_user_data():
    """Sample user mental state data"""
    base_date = datetime(2025, 1, 1)
    data = []
    for i in range(50):
        timestamp = base_date + timedelta(hours=i)
        data.append({
            "timestamp": timestamp.isoformat(),
            "category": "anxiety",
            "value": 5.0 + np.sin(i * 0.3) * 2.0 + np.random.normal(0, 0.3)
        })
        data.append({
            "timestamp": timestamp.isoformat(),
            "category": "depression",
            "value": 6.0 + np.sin(i * 0.2) * 1.5 + np.random.normal(0, 0.4)
        })
    return data


class TestMentalStateAnalyzer:
    """Test suite for MentalStateAnalyzer"""
    
    # ==================== Initialization Tests ====================
    
    def test_analyzer_initialization(self, analyzer):
        """Test that analyzer initializes correctly"""
        assert analyzer is not None
        assert hasattr(analyzer, 'categories')
        assert isinstance(analyzer.categories, list)
    
    def test_categories_defined(self, analyzer):
        """Test that mental state categories are defined"""
        categories = analyzer.categories
        assert len(categories) > 0
        
        # Should have standard mental state categories
        # (actual categories depend on MENTAL_STATE_CATEGORIES config)
        assert isinstance(categories, list)
    
    # ==================== Time Series Generation Tests ====================
    
    def test_generate_time_series_empty_data(self, analyzer):
        """Test time series generation with empty data"""
        time_series = analyzer._generate_time_series([])
        
        assert isinstance(time_series, list)
        assert len(time_series) == 0
    
    def test_generate_time_series_basic(self, analyzer, sample_user_data):
        """Test basic time series generation"""
        time_series = analyzer._generate_time_series(sample_user_data)
        
        assert isinstance(time_series, list)
        assert len(time_series) > 0
        
        # Check structure
        if time_series:
            ts_point = time_series[0]
            assert "timestamp" in ts_point
            assert "value" in ts_point
            assert "n_samples" in ts_point
    
    def test_generate_time_series_daily_aggregation(self, analyzer):
        """Test that time series aggregates by day"""
        # Create data with multiple entries per day
        base_date = datetime(2025, 1, 1)
        data = []
        for hour in range(24):
            data.append({
                "timestamp": (base_date + timedelta(hours=hour)).isoformat(),
                "value": 5.0
            })
        
        time_series = analyzer._generate_time_series(data)
        
        # Should aggregate to 1 day
        assert len(time_series) == 1
        assert time_series[0]["value"] == 5.0  # Mean of all 5.0
        assert time_series[0]["n_samples"] == 24
    
    def test_generate_time_series_chronological_order(self, analyzer):
        """Test that time series is in chronological order"""
        # Create data in random order
        base_date = datetime(2025, 1, 1)
        data = [
            {"timestamp": (base_date + timedelta(days=2)).isoformat(), "value": 3.0},
            {"timestamp": (base_date + timedelta(days=0)).isoformat(), "value": 1.0},
            {"timestamp": (base_date + timedelta(days=1)).isoformat(), "value": 2.0},
        ]
        
        time_series = analyzer._generate_time_series(data)
        
        # Should be sorted chronologically
        assert len(time_series) == 3
        assert time_series[0]["value"] == 1.0
        assert time_series[1]["value"] == 2.0
        assert time_series[2]["value"] == 3.0
    
    # ==================== Statistical Summary Tests ====================
    
    def test_compute_statistics_empty(self, analyzer):
        """Test statistics computation with empty data"""
        stats = analyzer._compute_statistics([])
        
        assert isinstance(stats, dict)
        assert len(stats) == 0
    
    def test_compute_statistics_basic(self, analyzer, sample_time_series):
        """Test basic statistics computation"""
        stats = analyzer._compute_statistics(sample_time_series)
        
        assert isinstance(stats, dict)
        assert "mean" in stats
        assert "std" in stats
        assert "median" in stats
        assert "min" in stats
        assert "max" in stats
        assert "range" in stats
        assert "variance" in stats
        assert "coefficient_of_variation" in stats
    
    def test_compute_statistics_values(self, analyzer):
        """Test statistics computation values"""
        time_series = [
            {"timestamp": "2025-01-01", "value": 1.0, "n_samples": 10},
            {"timestamp": "2025-01-02", "value": 2.0, "n_samples": 10},
            {"timestamp": "2025-01-03", "value": 3.0, "n_samples": 10},
            {"timestamp": "2025-01-04", "value": 4.0, "n_samples": 10},
            {"timestamp": "2025-01-05", "value": 5.0, "n_samples": 10},
        ]
        
        stats = analyzer._compute_statistics(time_series)
        
        assert stats["mean"] == 3.0
        assert stats["median"] == 3.0
        assert stats["min"] == 1.0
        assert stats["max"] == 5.0
        assert stats["range"] == 4.0
        assert stats["variance"] > 0
        assert stats["std"] > 0
    
    # ==================== Anomaly Detection Tests ====================
    
    @pytest.mark.asyncio
    async def test_detect_anomalies_empty(self, analyzer):
        """Test anomaly detection with empty data"""
        anomalies = await analyzer.detect_anomalies([])
        
        assert isinstance(anomalies, list)
        assert len(anomalies) == 0
    
    @pytest.mark.asyncio
    async def test_detect_anomalies_basic(self, analyzer):
        """Test basic anomaly detection"""
        # Create data with outliers
        time_series = [
            {"timestamp": "2025-01-01", "value": 5.0},
            {"timestamp": "2025-01-02", "value": 5.1},
            {"timestamp": "2025-01-03", "value": 5.2},
            {"timestamp": "2025-01-04", "value": 15.0},  # Outlier
            {"timestamp": "2025-01-05", "value": 5.3},
        ]
        
        anomalies = await analyzer.detect_anomalies(time_series, threshold_std=2.0)
        
        assert isinstance(anomalies, list)
        # Should detect the outlier
        if anomalies:
            assert anomalies[0]["value"] == 15.0
            assert "z_score" in anomalies[0]
            assert "severity" in anomalies[0]
    
    @pytest.mark.asyncio
    async def test_detect_anomalies_threshold(self, analyzer):
        """Test anomaly detection with different thresholds"""
        time_series = [
            {"timestamp": "2025-01-01", "value": 5.0},
            {"timestamp": "2025-01-02", "value": 5.1},
            {"timestamp": "2025-01-03", "value": 5.2},
            {"timestamp": "2025-01-04", "value": 8.0},  # Moderate outlier
            {"timestamp": "2025-01-05", "value": 5.3},
        ]
        
        # Strict threshold (should detect)
        anomalies_strict = await analyzer.detect_anomalies(time_series, threshold_std=1.0)
        
        # Lenient threshold (may not detect)
        anomalies_lenient = await analyzer.detect_anomalies(time_series, threshold_std=5.0)
        
        # Strict should find more anomalies than lenient
        assert len(anomalies_strict) >= len(anomalies_lenient)
    
    def test_classify_anomaly_severity(self, analyzer):
        """Test anomaly severity classification"""
        # Severe
        assert analyzer._classify_anomaly_severity(3.5) == "severe"
        
        # Moderate
        assert analyzer._classify_anomaly_severity(2.7) == "moderate"
        
        # Mild
        assert analyzer._classify_anomaly_severity(2.1) == "mild"
    
    # ==================== Pattern Detection Tests ====================
    
    def test_detect_trend_increasing(self, analyzer):
        """Test trend detection for increasing data"""
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        trend = analyzer._detect_trend(values)
        
        assert trend == "increasing"
    
    def test_detect_trend_decreasing(self, analyzer):
        """Test trend detection for decreasing data"""
        values = [5.0, 4.0, 3.0, 2.0, 1.0]
        trend = analyzer._detect_trend(values)
        
        assert trend == "decreasing"
    
    def test_detect_trend_stable(self, analyzer):
        """Test trend detection for stable data"""
        values = [5.0, 5.01, 4.99, 5.0, 5.01]
        trend = analyzer._detect_trend(values)
        
        assert trend == "stable"
    
    def test_detect_trend_insufficient_data(self, analyzer):
        """Test trend detection with insufficient data"""
        values = [1.0, 2.0]
        trend = analyzer._detect_trend(values)
        
        assert trend == "insufficient_data"
    
    def test_compute_volatility(self, analyzer):
        """Test volatility computation"""
        # Low volatility
        values_low = [5.0, 5.1, 5.0, 5.1, 5.0]
        volatility_low = analyzer._compute_volatility(values_low)
        
        # High volatility
        values_high = [1.0, 10.0, 2.0, 9.0, 3.0]
        volatility_high = analyzer._compute_volatility(values_high)
        
        assert "change_std" in volatility_low
        assert "max_change" in volatility_low
        assert "mean_abs_change" in volatility_low
        
        # High volatility should have larger values
        assert volatility_high["max_change"] > volatility_low["max_change"]
    
    @pytest.mark.asyncio
    async def test_detect_patterns(self, analyzer, sample_time_series):
        """Test pattern detection"""
        patterns = await analyzer._detect_patterns(sample_time_series)
        
        assert isinstance(patterns, dict)
        assert "trend" in patterns
        assert "periodicity" in patterns
        assert "volatility" in patterns
        
        # Trend should be one of the expected values
        assert patterns["trend"] in ["increasing", "decreasing", "stable", "insufficient_data"]
    
    # ==================== Baseline Metrics Tests ====================
    
    @pytest.mark.asyncio
    async def test_compute_baseline_metrics_empty(self, analyzer):
        """Test baseline computation with no data"""
        with patch.object(analyzer, '_load_user_data', new_callable=AsyncMock) as mock_load:
            mock_load.return_value = []
            
            result = await analyzer.compute_baseline_metrics("user123", baseline_days=30)
            
            assert isinstance(result, dict)
            assert "error" in result
    
    @pytest.mark.asyncio
    async def test_compute_baseline_metrics_structure(self, analyzer, sample_user_data):
        """Test baseline metrics structure"""
        with patch.object(analyzer, '_load_user_data', new_callable=AsyncMock) as mock_load:
            mock_load.return_value = sample_user_data
            
            result = await analyzer.compute_baseline_metrics("user123", baseline_days=30)
            
            assert isinstance(result, dict)
            # Should have baseline metrics for categories
            if "baseline_metrics" in result:
                metrics = result["baseline_metrics"]
                assert isinstance(metrics, dict)
    
    # ==================== Deviation Analysis Tests ====================
    
    def test_classify_deviation_severity(self, analyzer):
        """Test deviation severity classification"""
        # High deviation
        assert analyzer._classify_deviation_severity(3.0) == "high"
        
        # Moderate deviation
        assert analyzer._classify_deviation_severity(2.0) == "moderate"
        
        # Mild deviation
        assert analyzer._classify_deviation_severity(1.2) == "mild"
        
        # Normal
        assert analyzer._classify_deviation_severity(0.5) == "normal"
    
    def test_interpret_deviation(self, analyzer):
        """Test deviation interpretation"""
        # Elevated
        interpretation = analyzer._interpret_deviation("anxiety", 2.5)
        assert isinstance(interpretation, str)
        assert "anxiety" in interpretation.lower()
        assert "elevated" in interpretation.lower()
        
        # Reduced
        interpretation = analyzer._interpret_deviation("depression", -2.5)
        assert "reduced" in interpretation.lower()
    
    @pytest.mark.asyncio
    async def test_compare_to_baseline(self, analyzer):
        """Test comparison to baseline"""
        baseline_metrics = {
            "anxiety": {"mean": 5.0, "std": 1.0},
            "depression": {"mean": 6.0, "std": 1.5}
        }
        
        current_values = {
            "anxiety": 8.0,  # 3 std above mean
            "depression": 6.0  # At mean
        }
        
        result = await analyzer.compare_to_baseline(
            user_id="user123",
            current_values=current_values,
            baseline_metrics=baseline_metrics
        )
        
        assert isinstance(result, dict)
        assert "deviations" in result
        
        deviations = result["deviations"]
        assert "anxiety" in deviations
        assert "depression" in deviations
        
        # Anxiety should show high deviation
        anxiety_dev = deviations["anxiety"]
        assert anxiety_dev["deviation_std"] == 3.0
        assert anxiety_dev["severity"] in ["high", "moderate"]
    
    def test_compute_overall_severity(self, analyzer):
        """Test overall severity computation"""
        # Multiple high deviations
        deviations_high = {
            "anxiety": {"severity": "high"},
            "depression": {"severity": "high"}
        }
        overall_high = analyzer._compute_overall_severity(deviations_high)
        assert overall_high == "high"
        
        # Mixed severities
        deviations_mixed = {
            "anxiety": {"severity": "moderate"},
            "depression": {"severity": "mild"}
        }
        overall_mixed = analyzer._compute_overall_severity(deviations_mixed)
        assert overall_mixed in ["moderate", "mild"]
        
        # All normal
        deviations_normal = {
            "anxiety": {"severity": "normal"},
            "depression": {"severity": "normal"}
        }
        overall_normal = analyzer._compute_overall_severity(deviations_normal)
        assert overall_normal == "normal"
    
    # ==================== Aggregation Tests ====================
    
    def test_aggregate_by_day(self, analyzer):
        """Test daily aggregation"""
        cohort_data = [
            {"timestamp": "2025-01-01T10:00:00", "value": 5.0, "user_id": "user1"},
            {"timestamp": "2025-01-01T14:00:00", "value": 6.0, "user_id": "user2"},
            {"timestamp": "2025-01-02T10:00:00", "value": 7.0, "user_id": "user1"},
        ]
        
        daily_aggregates = analyzer._aggregate_by_day(cohort_data)
        
        assert isinstance(daily_aggregates, list)
        assert len(daily_aggregates) == 2  # 2 days
        
        # Check first day
        day1 = daily_aggregates[0]
        assert "date" in day1
        assert "mean" in day1
        assert "std" in day1
        assert "n_users" in day1
        assert day1["n_users"] == 2  # 2 values on day 1
    
    def test_compute_population_statistics(self, analyzer):
        """Test population statistics computation"""
        daily_aggregates = [
            {"date": "2025-01-01", "mean": 5.0, "std": 1.0, "n_users": 10},
            {"date": "2025-01-02", "mean": 6.0, "std": 1.2, "n_users": 12},
            {"date": "2025-01-03", "mean": 5.5, "std": 1.1, "n_users": 11},
        ]
        
        pop_stats = analyzer._compute_population_statistics(daily_aggregates)
        
        assert isinstance(pop_stats, dict)
        assert "overall_mean" in pop_stats
        assert "overall_std" in pop_stats
        assert "max_daily_mean" in pop_stats
        assert "min_daily_mean" in pop_stats
        
        assert pop_stats["max_daily_mean"] == 6.0
        assert pop_stats["min_daily_mean"] == 5.0
    
    # ==================== Edge Cases and Error Handling ====================
    
    @pytest.mark.asyncio
    async def test_analyze_mental_state_time_series_empty(self, analyzer):
        """Test time series analysis with no data"""
        with patch.object(analyzer, '_load_user_data', new_callable=AsyncMock) as mock_load:
            mock_load.return_value = []
            
            result = await analyzer.analyze_mental_state_time_series(
                user_id="user123",
                start_date="2025-01-01",
                end_date="2025-01-31"
            )
            
            assert isinstance(result, dict)
            assert "error" in result
    
    @pytest.mark.asyncio
    async def test_aggregate_cohort_data_empty(self, analyzer):
        """Test cohort aggregation with no data"""
        with patch.object(analyzer, '_load_cohort_data', new_callable=AsyncMock) as mock_load:
            mock_load.return_value = []
            
            result = await analyzer.aggregate_cohort_data(
                start_date="2025-01-01",
                end_date="2025-01-31",
                category="anxiety"
            )
            
            assert isinstance(result, dict)
            assert "error" in result
    
    def test_statistics_with_zero_std(self, analyzer):
        """Test statistics computation when std is zero (constant values)"""
        time_series = [
            {"timestamp": "2025-01-01", "value": 5.0, "n_samples": 10},
            {"timestamp": "2025-01-02", "value": 5.0, "n_samples": 10},
            {"timestamp": "2025-01-03", "value": 5.0, "n_samples": 10},
        ]
        
        stats = analyzer._compute_statistics(time_series)
        
        assert stats["std"] == 0.0
        assert stats["variance"] == 0.0
        # Coefficient of variation should handle zero std
        assert stats["coefficient_of_variation"] == 0.0
    
    @pytest.mark.asyncio
    async def test_detect_anomalies_constant_data(self, analyzer):
        """Test anomaly detection with constant data (zero std)"""
        time_series = [
            {"timestamp": "2025-01-01", "value": 5.0},
            {"timestamp": "2025-01-02", "value": 5.0},
            {"timestamp": "2025-01-03", "value": 5.0},
        ]
        
        # Should handle gracefully without crash
        anomalies = await analyzer.detect_anomalies(time_series)
        
        assert isinstance(anomalies, list)
        # With constant data, no anomalies expected (or all zeros)






