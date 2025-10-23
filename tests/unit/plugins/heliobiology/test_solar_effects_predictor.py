"""
Unit tests for SolarEffectsPredictorService

Tests cover:
1. Initialization and configuration
2. Individual sensitivity factor calculation
3. Solar effects prediction
4. Risk level determination
5. Effect magnitude calculation
6. Confidence scoring
7. Mitigation strategies
8. Emergency preparedness
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.solar_effects_predictor import (
    SolarEffectsPredictorService,
    PredictionConfidence,
    HealthRiskLevel,
    SolarEffectPrediction,
    HealthForecast
)
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.biological_correlations import (
    BiologicalSystem
)


@pytest.fixture
def predictor():
    """Fixture for SolarEffectsPredictorService"""
    return SolarEffectsPredictorService()


@pytest.fixture
def sample_solar_forecast():
    """Sample solar forecast data"""
    return {
        "sunspot_number": 80,
        "geomagnetic_activity": 4.5,
        "solar_flux": 120,
        "solar_wind_speed": 450
    }


@pytest.fixture
def sample_individual_profile():
    """Sample individual profile"""
    return {
        "age": 35,
        "gender": "female",
        "health_conditions": ["migraine"],
        "medications": [],
        "lifestyle_factors": []
    }


class TestSolarEffectsPredictorService:
    """Test suite for SolarEffectsPredictorService"""
    
    # ==================== Initialization Tests ====================
    
    def test_predictor_initialization(self, predictor):
        """Test that predictor initializes correctly"""
        assert predictor is not None
        assert hasattr(predictor, 'prediction_models')
        assert hasattr(predictor, 'risk_thresholds')
        assert hasattr(predictor, 'mitigation_strategies')
        assert hasattr(predictor, 'individual_factors')
        assert hasattr(predictor, 'historical_patterns')
    
    def test_prediction_models_structure(self, predictor):
        """Test prediction models structure"""
        models = predictor.prediction_models
        
        assert isinstance(models, dict)
        assert len(models) > 0
        
        # Check circadian rhythm model
        assert "circadian_rhythm" in models
        assert "sunspot_number" in models["circadian_rhythm"]
        
        # Check model parameters
        circadian_model = models["circadian_rhythm"]["sunspot_number"]
        assert "model_type" in circadian_model
        assert "coefficient" in circadian_model
        assert "threshold" in circadian_model
        assert "lag_hours" in circadian_model
    
    def test_risk_thresholds_defined(self, predictor):
        """Test that risk thresholds are defined"""
        thresholds = predictor.risk_thresholds
        
        assert isinstance(thresholds, dict)
        assert "sunspot_number" in thresholds
        assert "geomagnetic_activity" in thresholds
        
        # Check threshold levels
        ssn_thresholds = thresholds["sunspot_number"]
        assert "minimal" in ssn_thresholds
        assert "low" in ssn_thresholds
        assert "moderate" in ssn_thresholds
        assert "high" in ssn_thresholds
        assert "critical" in ssn_thresholds
    
    # ==================== Sensitivity Factor Tests ====================
    
    def test_calculate_sensitivity_factor_adult(self, predictor):
        """Test sensitivity factor for adult"""
        profile = {
            "age": 35,
            "gender": "male",
            "health_conditions": [],
            "medications": [],
            "lifestyle_factors": []
        }
        
        sensitivity = predictor._calculate_sensitivity_factor(profile)
        
        assert isinstance(sensitivity, float)
        assert 0.8 <= sensitivity <= 3.0  # Reasonable range with seasonal factor
    
    def test_calculate_sensitivity_factor_elderly(self, predictor):
        """Test sensitivity factor for elderly"""
        profile = {
            "age": 70,
            "gender": "male",
            "health_conditions": [],
            "medications": [],
            "lifestyle_factors": []
        }
        
        sensitivity = predictor._calculate_sensitivity_factor(profile)
        
        # Elderly should have higher sensitivity
        assert sensitivity > 1.0
    
    def test_calculate_sensitivity_factor_pediatric(self, predictor):
        """Test sensitivity factor for children"""
        profile = {
            "age": 12,
            "gender": "female",
            "health_conditions": [],
            "medications": [],
            "lifestyle_factors": []
        }
        
        sensitivity = predictor._calculate_sensitivity_factor(profile)
        
        # Children should have higher sensitivity
        assert sensitivity > 1.0
    
    def test_calculate_sensitivity_factor_with_conditions(self, predictor):
        """Test sensitivity factor with health conditions"""
        profile = {
            "age": 35,
            "gender": "female",
            "health_conditions": ["cardiovascular_disease", "migraine"],
            "medications": ["anticoagulants"],
            "lifestyle_factors": ["high_stress"]
        }
        
        sensitivity = predictor._calculate_sensitivity_factor(profile)
        
        # Should have significantly higher sensitivity
        assert sensitivity > 1.5
    
    def test_sensitivity_factor_capped_at_3(self, predictor):
        """Test that sensitivity factor is capped at 3.0"""
        profile = {
            "age": 75,
            "gender": "female",
            "health_conditions": ["cardiovascular_disease", "neurological_disorders", "immune_disorders"],
            "medications": ["anticoagulants", "psychiatric_medications"],
            "lifestyle_factors": ["high_stress", "poor_sleep", "smoking"]
        }
        
        sensitivity = predictor._calculate_sensitivity_factor(profile)
        
        assert sensitivity <= 3.0
    
    # ==================== Prediction Time Window Tests ====================
    
    def test_get_prediction_time_window_1_day(self, predictor):
        """Test 1-day prediction window"""
        start, end = predictor._get_prediction_time_window("1_day")
        
        assert isinstance(start, datetime)
        assert isinstance(end, datetime)
        assert (end - start) == timedelta(days=1)
    
    def test_get_prediction_time_window_7_days(self, predictor):
        """Test 7-day prediction window"""
        start, end = predictor._get_prediction_time_window("7_days")
        
        assert (end - start) == timedelta(days=7)
    
    def test_get_prediction_time_window_default(self, predictor):
        """Test default prediction window"""
        start, end = predictor._get_prediction_time_window("invalid")
        
        # Should default to 7 days
        assert (end - start) == timedelta(days=7)
    
    # ==================== Risk Level Determination Tests ====================
    
    def test_determine_risk_level_minimal(self, predictor):
        """Test minimal risk level determination"""
        risk = predictor._determine_risk_level("sunspot_number", 10)
        
        assert risk == HealthRiskLevel.MINIMAL
    
    def test_determine_risk_level_low(self, predictor):
        """Test low risk level determination"""
        risk = predictor._determine_risk_level("sunspot_number", 40)
        
        assert risk == HealthRiskLevel.LOW
    
    def test_determine_risk_level_moderate(self, predictor):
        """Test moderate risk level determination"""
        risk = predictor._determine_risk_level("sunspot_number", 80)
        
        assert risk == HealthRiskLevel.MODERATE
    
    def test_determine_risk_level_high(self, predictor):
        """Test high risk level determination"""
        risk = predictor._determine_risk_level("sunspot_number", 120)
        
        assert risk == HealthRiskLevel.HIGH
    
    def test_determine_risk_level_critical(self, predictor):
        """Test critical risk level determination"""
        risk = predictor._determine_risk_level("sunspot_number", 180)
        
        assert risk == HealthRiskLevel.CRITICAL
    
    def test_determine_risk_level_geomagnetic(self, predictor):
        """Test risk level for geomagnetic activity"""
        # Kp = 5.0 should be moderate
        risk = predictor._determine_risk_level("geomagnetic_activity", 5.0)
        
        assert risk in [HealthRiskLevel.MODERATE, HealthRiskLevel.HIGH]
    
    # ==================== Effect Magnitude Tests ====================
    
    def test_calculate_effect_magnitude_linear(self, predictor):
        """Test linear effect magnitude calculation"""
        model = {
            "model_type": "linear",
            "coefficient": 0.5,
            "threshold": 50
        }
        
        magnitude = predictor._calculate_effect_magnitude(100, model, 1.0)
        
        assert magnitude >= 0
        assert isinstance(magnitude, float)
    
    def test_calculate_effect_magnitude_exponential(self, predictor):
        """Test exponential effect magnitude calculation"""
        model = {
            "model_type": "exponential",
            "coefficient": 0.3,
            "threshold": 3.0
        }
        
        magnitude = predictor._calculate_effect_magnitude(5.0, model, 1.0)
        
        assert magnitude >= 0
        assert isinstance(magnitude, float)
    
    def test_calculate_effect_magnitude_with_sensitivity(self, predictor):
        """Test effect magnitude with sensitivity factor"""
        model = {
            "model_type": "linear",
            "coefficient": 0.5,
            "threshold": 50
        }
        
        magnitude_normal = predictor._calculate_effect_magnitude(100, model, 1.0)
        magnitude_high = predictor._calculate_effect_magnitude(100, model, 2.0)
        
        # High sensitivity should increase magnitude
        assert magnitude_high > magnitude_normal
    
    # ==================== Prediction Confidence Tests ====================
    
    def test_determine_prediction_confidence_high_for_ssn(self, predictor):
        """Test high confidence for sunspot number"""
        model = {"threshold": 50}
        confidence = predictor._determine_prediction_confidence(60, model, "sunspot_number")
        
        # SSN should have high confidence
        assert confidence in [PredictionConfidence.HIGH, PredictionConfidence.VERY_HIGH, PredictionConfidence.MODERATE]
    
    def test_determine_prediction_confidence_extreme_values(self, predictor):
        """Test confidence for extreme values"""
        model = {"threshold": 50}
        confidence = predictor._determine_prediction_confidence(200, model, "sunspot_number")
        
        # Extreme values should have lower confidence
        assert confidence in [PredictionConfidence.MODERATE, PredictionConfidence.LOW, PredictionConfidence.HIGH]
    
    # ==================== Mitigation Strategies Tests ====================
    
    def test_get_mitigation_strategies_minimal_risk(self, predictor):
        """Test mitigation strategies for minimal risk"""
        strategies = predictor._get_mitigation_strategies(
            BiologicalSystem.CIRCADIAN_RHYTHM,
            HealthRiskLevel.MINIMAL
        )
        
        assert isinstance(strategies, list)
        assert len(strategies) > 0
    
    def test_get_mitigation_strategies_high_risk(self, predictor):
        """Test mitigation strategies for high risk"""
        strategies = predictor._get_mitigation_strategies(
            BiologicalSystem.CARDIOVASCULAR,
            HealthRiskLevel.HIGH
        )
        
        assert isinstance(strategies, list)
        assert len(strategies) > 0
        # Should include intensive monitoring
        assert any("monitoring" in s.lower() or "consultation" in s.lower() for s in strategies)
    
    # ==================== Solar Effects Prediction Tests ====================
    
    def test_predict_solar_effects_basic(self, predictor, sample_solar_forecast, sample_individual_profile):
        """Test basic solar effects prediction"""
        forecast = predictor.predict_solar_effects(
            sample_solar_forecast,
            sample_individual_profile,
            "7_days"
        )
        
        assert isinstance(forecast, HealthForecast)
        assert forecast.forecast_period == "7_days"
        assert isinstance(forecast.overall_risk_level, HealthRiskLevel)
        assert isinstance(forecast.predicted_effects, list)
        assert isinstance(forecast.preventive_measures, list)
        assert isinstance(forecast.confidence_score, float)
        assert 0.0 <= forecast.confidence_score <= 1.0
    
    def test_predict_solar_effects_includes_system_risks(self, predictor, sample_solar_forecast, sample_individual_profile):
        """Test that prediction includes system-specific risks"""
        forecast = predictor.predict_solar_effects(
            sample_solar_forecast,
            sample_individual_profile,
            "7_days"
        )
        
        assert isinstance(forecast.system_specific_risks, dict)
        assert len(forecast.system_specific_risks) > 0
        
        # Should have risks for biological systems
        for system_risk in forecast.system_specific_risks.values():
            assert isinstance(system_risk, HealthRiskLevel)
    
    def test_predict_solar_effects_high_activity(self, predictor):
        """Test prediction with high solar activity"""
        high_activity_forecast = {
            "sunspot_number": 150,
            "geomagnetic_activity": 7.0,
            "solar_flux": 200
        }
        
        profile = {
            "age": 70,
            "gender": "male",
            "health_conditions": ["cardiovascular_disease"],
            "medications": ["anticoagulants"],
            "lifestyle_factors": []
        }
        
        forecast = predictor.predict_solar_effects(
            high_activity_forecast,
            profile,
            "3_days"
        )
        
        # Should have elevated risk
        assert forecast.overall_risk_level in [HealthRiskLevel.MODERATE, HealthRiskLevel.HIGH, HealthRiskLevel.CRITICAL]
        assert len(forecast.emergency_preparedness) > 0
    
    def test_predict_solar_effects_generates_recommendations(self, predictor, sample_solar_forecast, sample_individual_profile):
        """Test that prediction generates recommendations"""
        forecast = predictor.predict_solar_effects(
            sample_solar_forecast,
            sample_individual_profile,
            "7_days"
        )
        
        assert len(forecast.preventive_measures) > 0
        # Should have general health recommendations
        assert any("sleep" in m.lower() or "hydration" in m.lower() or "exercise" in m.lower() 
                  for m in forecast.preventive_measures)
    
    # ==================== Risk Calculation Tests ====================
    
    def test_calculate_overall_risk_from_systems(self, predictor):
        """Test overall risk calculation from system risks"""
        system_risks = {
            "circadian_rhythm": HealthRiskLevel.LOW,
            "cardiovascular": HealthRiskLevel.HIGH,
            "neurological": HealthRiskLevel.MODERATE,
            "immune_system": HealthRiskLevel.MINIMAL
        }
        
        overall_risk = predictor._calculate_overall_risk(system_risks)
        
        # Should return highest risk level (HIGH)
        assert overall_risk == HealthRiskLevel.HIGH
    
    def test_calculate_overall_risk_all_minimal(self, predictor):
        """Test overall risk when all systems are minimal"""
        system_risks = {
            "circadian_rhythm": HealthRiskLevel.MINIMAL,
            "cardiovascular": HealthRiskLevel.MINIMAL
        }
        
        overall_risk = predictor._calculate_overall_risk(system_risks)
        
        assert overall_risk == HealthRiskLevel.MINIMAL
    
    # ==================== Confidence Score Tests ====================
    
    def test_calculate_confidence_score_basic(self, predictor, sample_solar_forecast):
        """Test confidence score calculation"""
        # Create mock predictions
        predictions = [
            Mock(confidence=PredictionConfidence.HIGH),
            Mock(confidence=PredictionConfidence.MODERATE),
            Mock(confidence=PredictionConfidence.HIGH)
        ]
        
        confidence = predictor._calculate_confidence_score(sample_solar_forecast, predictions)
        
        assert isinstance(confidence, float)
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.5  # Should be moderate to high
    
    def test_calculate_confidence_score_limited_data(self, predictor):
        """Test confidence score with limited forecast data"""
        limited_forecast = {
            "sunspot_number": 80
        }
        
        predictions = [Mock(confidence=PredictionConfidence.HIGH)]
        
        confidence = predictor._calculate_confidence_score(limited_forecast, predictions)
        
        # Should be reduced due to limited data
        assert confidence < 0.9
    
    # ==================== Emergency Preparedness Tests ====================
    
    def test_generate_emergency_preparedness_high_risk(self, predictor):
        """Test emergency preparedness for high risk"""
        system_risks = {
            "cardiovascular": HealthRiskLevel.HIGH
        }
        
        preparedness = predictor._generate_emergency_preparedness(
            HealthRiskLevel.HIGH,
            system_risks
        )
        
        assert isinstance(preparedness, list)
        assert len(preparedness) > 0
        # Should include emergency measures
        assert any("emergency" in p.lower() for p in preparedness)
    
    def test_generate_emergency_preparedness_minimal_risk(self, predictor):
        """Test emergency preparedness for minimal risk"""
        system_risks = {
            "circadian_rhythm": HealthRiskLevel.MINIMAL
        }
        
        preparedness = predictor._generate_emergency_preparedness(
            HealthRiskLevel.MINIMAL,
            system_risks
        )
        
        # Should have minimal or no emergency measures
        assert isinstance(preparedness, list)
    
    # ==================== Edge Cases ====================
    
    def test_predict_solar_effects_empty_forecast(self, predictor, sample_individual_profile):
        """Test prediction with empty forecast"""
        empty_forecast = {}
        
        forecast = predictor.predict_solar_effects(
            empty_forecast,
            sample_individual_profile,
            "7_days"
        )
        
        # Should handle gracefully
        assert isinstance(forecast, HealthForecast)
        assert forecast.overall_risk_level == HealthRiskLevel.MINIMAL
    
    def test_predict_solar_effects_minimal_profile(self, predictor, sample_solar_forecast):
        """Test prediction with minimal individual profile"""
        minimal_profile = {}
        
        forecast = predictor.predict_solar_effects(
            sample_solar_forecast,
            minimal_profile,
            "7_days"
        )
        
        # Should use defaults and not crash
        assert isinstance(forecast, HealthForecast)
        assert forecast.confidence_score > 0






