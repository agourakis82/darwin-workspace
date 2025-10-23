"""
Unit tests for BiologicalCorrelationsService

Tests cover:
1. Correlation calculation and statistical methods
2. Biological system analysis
3. Effect prediction
4. Health recommendations
5. Conformity with scientific literature
"""

import pytest
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List

from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.biological_correlations import (
    BiologicalCorrelationsService,
    BiologicalSystem,
    CorrelationStrength,
    BiologicalEffect,
    BiologicalCorrelation,
    BiologicalResponse
)


@pytest.fixture
def bio_service():
    """Fixture for BiologicalCorrelationsService"""
    return BiologicalCorrelationsService()


@pytest.fixture
def sample_solar_data():
    """Sample solar activity data"""
    return {
        "sunspot_number": [20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0],
        "geomagnetic_activity": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
        "solar_flux": [100.0, 110.0, 120.0, 130.0, 140.0, 150.0, 160.0, 170.0, 180.0, 190.0]
    }


@pytest.fixture
def sample_biological_data():
    """Sample biological data"""
    return {
        "circadian_rhythm": [10.0, 9.5, 9.0, 8.5, 8.0, 7.5, 7.0, 6.5, 6.0, 5.5],
        "cardiovascular": [60.0, 62.0, 64.0, 66.0, 68.0, 70.0, 72.0, 74.0, 76.0, 78.0],
        "neurological": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    }


class TestBiologicalCorrelationsService:
    """Test suite for BiologicalCorrelationsService"""
    
    # ==================== Initialization Tests ====================
    
    def test_service_initialization(self, bio_service):
        """Test that service initializes correctly"""
        assert bio_service is not None
        assert hasattr(bio_service, 'correlation_database')
        assert hasattr(bio_service, 'biological_mechanisms')
        assert hasattr(bio_service, 'health_implications')
        assert hasattr(bio_service, 'statistical_methods')
    
    def test_correlation_database_structure(self, bio_service):
        """Test that correlation database has expected structure"""
        db = bio_service.correlation_database
        
        # Check major biological systems
        assert "circadian_rhythm" in db
        assert "cardiovascular" in db
        assert "neurological" in db
        assert "immune_system" in db
        
        # Check data structure for circadian rhythm
        cr = db["circadian_rhythm"]
        assert "sunspot_number" in cr
        assert "geomagnetic_activity" in cr
        
        # Validate correlation data format
        ssn_data = cr["sunspot_number"]
        assert "correlation_coefficient" in ssn_data
        assert "p_value" in ssn_data
        assert "effect_type" in ssn_data
        assert "mechanism" in ssn_data
        assert "clinical_significance" in ssn_data
    
    def test_biological_systems_enum(self):
        """Test BiologicalSystem enum has all expected systems"""
        systems = [s.value for s in BiologicalSystem]
        
        assert "circadian_rhythm" in systems
        assert "melatonin_production" in systems
        assert "cardiovascular" in systems
        assert "neurological" in systems
        assert "immune_system" in systems
        assert "endocrine" in systems
        assert "reproductive" in systems
        assert "metabolic" in systems
    
    def test_correlation_strength_enum(self):
        """Test CorrelationStrength enum has all levels"""
        strengths = [s.value for s in CorrelationStrength]
        
        assert "none" in strengths
        assert "weak" in strengths
        assert "moderate" in strengths
        assert "strong" in strengths
        assert "very_strong" in strengths
    
    # ==================== Correlation Analysis Tests ====================
    
    def test_analyze_biological_correlations(self, bio_service, sample_solar_data, sample_biological_data):
        """Test basic correlation analysis"""
        correlations = bio_service.analyze_biological_correlations(
            solar_data=sample_solar_data,
            biological_data=sample_biological_data,
            time_period="30_days"
        )
        
        assert isinstance(correlations, list)
        assert len(correlations) > 0
        
        # Check first correlation structure
        corr = correlations[0]
        assert isinstance(corr, BiologicalCorrelation)
        assert hasattr(corr, 'system')
        assert hasattr(corr, 'solar_parameter')
        assert hasattr(corr, 'correlation_coefficient')
        assert hasattr(corr, 'p_value')
        assert hasattr(corr, 'confidence_interval')
    
    def test_correlation_sorted_by_strength(self, bio_service, sample_solar_data, sample_biological_data):
        """Test that correlations are sorted by absolute strength"""
        correlations = bio_service.analyze_biological_correlations(
            solar_data=sample_solar_data,
            biological_data=sample_biological_data
        )
        
        if len(correlations) > 1:
            for i in range(len(correlations) - 1):
                abs_corr_current = abs(correlations[i].correlation_coefficient)
                abs_corr_next = abs(correlations[i + 1].correlation_coefficient)
                assert abs_corr_current >= abs_corr_next
    
    def test_correlation_coefficient_range(self, bio_service, sample_solar_data, sample_biological_data):
        """Test that correlation coefficients are in valid range [-1, 1]"""
        correlations = bio_service.analyze_biological_correlations(
            solar_data=sample_solar_data,
            biological_data=sample_biological_data
        )
        
        for corr in correlations:
            assert -1.0 <= corr.correlation_coefficient <= 1.0
    
    def test_p_value_range(self, bio_service, sample_solar_data, sample_biological_data):
        """Test that p-values are in valid range [0, 1]"""
        correlations = bio_service.analyze_biological_correlations(
            solar_data=sample_solar_data,
            biological_data=sample_biological_data
        )
        
        for corr in correlations:
            assert 0.0 <= corr.p_value <= 1.0
    
    def test_confidence_interval_validity(self, bio_service, sample_solar_data, sample_biological_data):
        """Test that confidence intervals are valid"""
        correlations = bio_service.analyze_biological_correlations(
            solar_data=sample_solar_data,
            biological_data=sample_biological_data
        )
        
        for corr in correlations:
            ci_lower, ci_upper = corr.confidence_interval
            
            # CI should be in valid range
            assert -1.0 <= ci_lower <= 1.0
            assert -1.0 <= ci_upper <= 1.0
            
            # Lower bound should be less than upper bound
            assert ci_lower < ci_upper
            
            # Correlation should be within CI
            assert ci_lower <= corr.correlation_coefficient <= ci_upper
    
    # ==================== Statistical Methods Tests ====================
    
    def test_determine_correlation_strength(self, bio_service):
        """Test correlation strength classification"""
        # Very strong
        assert bio_service._determine_correlation_strength(0.85) == CorrelationStrength.VERY_STRONG
        assert bio_service._determine_correlation_strength(0.95) == CorrelationStrength.VERY_STRONG
        
        # Strong
        assert bio_service._determine_correlation_strength(0.65) == CorrelationStrength.STRONG
        assert bio_service._determine_correlation_strength(0.75) == CorrelationStrength.STRONG
        
        # Moderate
        assert bio_service._determine_correlation_strength(0.45) == CorrelationStrength.MODERATE
        assert bio_service._determine_correlation_strength(0.55) == CorrelationStrength.MODERATE
        
        # Weak
        assert bio_service._determine_correlation_strength(0.25) == CorrelationStrength.WEAK
        assert bio_service._determine_correlation_strength(0.35) == CorrelationStrength.WEAK
        
        # None
        assert bio_service._determine_correlation_strength(0.05) == CorrelationStrength.NONE
        assert bio_service._determine_correlation_strength(0.15) == CorrelationStrength.NONE
    
    def test_calculate_p_value(self, bio_service):
        """Test p-value calculation"""
        # Strong correlation (large n) should give small p-value
        p_value_strong = bio_service._calculate_p_value(0.8, 100)
        assert p_value_strong < 0.05
        
        # Weak correlation should give large p-value
        p_value_weak = bio_service._calculate_p_value(0.1, 20)
        assert p_value_weak > 0.05
        
        # Very strong correlation should give very small p-value
        p_value_very_strong = bio_service._calculate_p_value(0.9, 100)
        assert p_value_very_strong <= 0.001
    
    def test_calculate_confidence_interval(self, bio_service):
        """Test confidence interval calculation using Fisher's z-transform"""
        # Test with moderate correlation
        ci = bio_service._calculate_confidence_interval(0.5, 30)
        assert isinstance(ci, tuple)
        assert len(ci) == 2
        
        # Check bounds
        ci_lower, ci_upper = ci
        assert ci_lower < 0.5 < ci_upper
        
        # Larger sample size should give narrower CI
        ci_large = bio_service._calculate_confidence_interval(0.5, 100)
        ci_small = bio_service._calculate_confidence_interval(0.5, 20)
        
        width_large = ci_large[1] - ci_large[0]
        width_small = ci_small[1] - ci_small[0]
        
        assert width_large < width_small
    
    def test_determine_effect_type(self, bio_service):
        """Test biological effect type classification"""
        # Positive effect
        assert bio_service._determine_effect_type(0.5) == BiologicalEffect.POSITIVE
        assert bio_service._determine_effect_type(0.2) == BiologicalEffect.POSITIVE
        
        # Negative effect
        assert bio_service._determine_effect_type(-0.5) == BiologicalEffect.NEGATIVE
        assert bio_service._determine_effect_type(-0.2) == BiologicalEffect.NEGATIVE
        
        # Neutral effect
        assert bio_service._determine_effect_type(0.05) == BiologicalEffect.NEUTRAL
        assert bio_service._determine_effect_type(-0.05) == BiologicalEffect.NEUTRAL
    
    # ==================== Biological Effect Prediction Tests ====================
    
    def test_predict_biological_effects(self, bio_service):
        """Test biological effect prediction"""
        solar_forecast = {
            "sunspot_number": 100,
            "geomagnetic_activity": 5.0
        }
        
        responses = bio_service.predict_biological_effects(
            solar_forecast=solar_forecast,
            biological_system=BiologicalSystem.CARDIOVASCULAR,
            sensitivity_level="moderate"
        )
        
        assert isinstance(responses, list)
        assert len(responses) > 0
        
        # Check response structure
        response = responses[0]
        assert isinstance(response, BiologicalResponse)
        assert hasattr(response, 'system')
        assert hasattr(response, 'magnitude')
        assert hasattr(response, 'time_delay')
        assert hasattr(response, 'duration')
        assert hasattr(response, 'threshold')
    
    def test_sensitivity_multipliers(self, bio_service):
        """Test sensitivity level multipliers"""
        assert bio_service._get_sensitivity_multiplier("low") == 0.5
        assert bio_service._get_sensitivity_multiplier("moderate") == 1.0
        assert bio_service._get_sensitivity_multiplier("high") == 1.5
        assert bio_service._get_sensitivity_multiplier("very_high") == 2.0
        assert bio_service._get_sensitivity_multiplier("unknown") == 1.0  # Default
    
    def test_time_delays_realistic(self, bio_service):
        """Test that time delays are scientifically realistic"""
        # Circadian rhythm: should be rapid (hours)
        delay_circadian = bio_service._get_time_delay(BiologicalSystem.CIRCADIAN_RHYTHM, "geomagnetic_activity")
        assert 0 < delay_circadian <= 6
        
        # Cardiovascular: intermediate delay
        delay_cardio = bio_service._get_time_delay(BiologicalSystem.CARDIOVASCULAR, "sunspot_number")
        assert 3 <= delay_cardio <= 24
        
        # Immune system: longer delay
        delay_immune = bio_service._get_time_delay(BiologicalSystem.IMMUNE_SYSTEM, "sunspot_number")
        assert 6 <= delay_immune <= 72
    
    def test_duration_realistic(self, bio_service):
        """Test that effect durations are scientifically realistic"""
        # Neurological effects: typically short-lived
        duration_neuro = bio_service._get_duration(BiologicalSystem.NEUROLOGICAL, "geomagnetic_activity")
        assert 1 <= duration_neuro <= 24
        
        # Cardiovascular effects: intermediate duration
        duration_cardio = bio_service._get_duration(BiologicalSystem.CARDIOVASCULAR, "sunspot_number")
        assert 12 <= duration_cardio <= 72
        
        # Immune effects: longer duration
        duration_immune = bio_service._get_duration(BiologicalSystem.IMMUNE_SYSTEM, "sunspot_number")
        assert 24 <= duration_immune <= 168
    
    # ==================== Literature Validation Tests ====================
    
    def test_circadian_rhythm_correlation_signs(self, bio_service):
        """Test that circadian rhythm correlations match literature (negative)"""
        db = bio_service.correlation_database["circadian_rhythm"]
        
        # Solar activity disrupts circadian rhythm (negative correlation)
        assert db["sunspot_number"]["correlation_coefficient"] < 0
        assert db["geomagnetic_activity"]["correlation_coefficient"] < 0
        assert db["solar_flux"]["correlation_coefficient"] < 0
    
    def test_cardiovascular_correlation_signs(self, bio_service):
        """Test that cardiovascular correlations match literature (positive)"""
        db = bio_service.correlation_database["cardiovascular"]
        
        # Solar activity increases cardiovascular stress (positive correlation)
        assert db["sunspot_number"]["correlation_coefficient"] > 0
        assert db["geomagnetic_activity"]["correlation_coefficient"] > 0
        assert db["solar_wind_speed"]["correlation_coefficient"] > 0
    
    def test_melatonin_suppression_correlation(self, bio_service):
        """Test melatonin suppression correlations match literature"""
        db = bio_service.correlation_database["melatonin_production"]
        
        # Solar activity suppresses melatonin (negative correlation)
        assert db["sunspot_number"]["correlation_coefficient"] < 0
        assert db["geomagnetic_activity"]["correlation_coefficient"] < 0
        
        # Should be significant (p < 0.05)
        assert db["sunspot_number"]["p_value"] < 0.05
        assert db["geomagnetic_activity"]["p_value"] < 0.05
    
    def test_neurological_correlation_signs(self, bio_service):
        """Test neurological correlations match literature (positive)"""
        db = bio_service.correlation_database["neurological"]
        
        # Solar activity increases neurological symptoms (positive correlation)
        assert db["geomagnetic_activity"]["correlation_coefficient"] > 0
        assert db["solar_flares"]["correlation_coefficient"] > 0
    
    def test_correlation_coefficients_realistic(self, bio_service):
        """Test that correlation coefficients are in realistic range"""
        for system, params in bio_service.correlation_database.items():
            for param, data in params.items():
                coeff = data["correlation_coefficient"]
                
                # Should be weak to moderate (typical in heliobiology)
                assert -0.5 <= coeff <= 0.5, f"{system}.{param} correlation too strong: {coeff}"
    
    def test_p_values_significant(self, bio_service):
        """Test that documented correlations have significant p-values"""
        for system, params in bio_service.correlation_database.items():
            for param, data in params.items():
                p_value = data["p_value"]
                
                # Most documented correlations should be significant
                assert p_value <= 0.05, f"{system}.{param} p-value not significant: {p_value}"
    
    # ==================== Health Recommendations Tests ====================
    
    def test_get_health_recommendations(self, bio_service, sample_solar_data):
        """Test health recommendation generation"""
        # Create strong correlations (negative effect for cardiovascular = protective)
        correlations = [
            BiologicalCorrelation(
                system=BiologicalSystem.CARDIOVASCULAR,
                solar_parameter="geomagnetic_activity",
                correlation_coefficient=0.4,
                correlation_strength=CorrelationStrength.MODERATE,
                p_value=0.01,
                confidence_interval=(0.2, 0.6),
                effect_type=BiologicalEffect.NEGATIVE,  # Changed to negative for protective recommendations
                biological_mechanism="Test mechanism",
                clinical_significance="Test significance",
                references=[]
            )
        ]
        
        # High solar activity to trigger general recommendations
        current_solar_activity = {
            "geomagnetic_activity": 6.0,
            "kp_index": 6.0,
            "sunspot_number": 120
        }
        individual_profile = {"age": 45, "conditions": ["hypertension"]}
        
        recommendations = bio_service.get_health_recommendations(
            correlations=correlations,
            current_solar_activity=current_solar_activity,
            individual_profile=individual_profile
        )
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        
        # Check recommendation structure
        rec = recommendations[0]
        assert isinstance(rec, dict)
        assert "type" in rec
        assert "priority" in rec
        assert "recommendation" in rec
        assert "rationale" in rec
        assert "implementation" in rec
    
    def test_protective_recommendations_for_negative_effects(self, bio_service):
        """Test protective recommendations for negative correlations"""
        correlation = BiologicalCorrelation(
            system=BiologicalSystem.CIRCADIAN_RHYTHM,
            solar_parameter="geomagnetic_activity",
            correlation_coefficient=-0.4,
            correlation_strength=CorrelationStrength.MODERATE,
            p_value=0.01,
            confidence_interval=(-0.6, -0.2),
            effect_type=BiologicalEffect.NEGATIVE,
            biological_mechanism="Circadian disruption",
            clinical_significance="Sleep disturbances",
            references=[]
        )
        
        recommendations = bio_service._generate_protective_recommendations(
            correlation=correlation,
            current_value=5.0,
            individual_profile={}
        )
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        
        # Should have sleep hygiene recommendations
        rec_types = [r["type"] for r in recommendations]
        assert "sleep_hygiene" in rec_types
    
    def test_general_recommendations_high_activity(self, bio_service):
        """Test general recommendations during high solar activity"""
        current_solar_activity = {
            "sunspot_number": 150,
            "kp_index": 7.0
        }
        
        recommendations = bio_service._generate_general_recommendations(current_solar_activity)
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        
        # Should have high priority general protection
        assert any(r["priority"] == "high" for r in recommendations)
    
    # ==================== Edge Cases and Error Handling ====================
    
    def test_empty_data_handling(self, bio_service):
        """Test handling of empty data"""
        correlations = bio_service.analyze_biological_correlations(
            solar_data={},
            biological_data={},
            time_period="30_days"
        )
        
        assert isinstance(correlations, list)
        assert len(correlations) == 0
    
    def test_mismatched_data_lengths(self, bio_service):
        """Test handling of mismatched data lengths"""
        solar_data = {"sunspot_number": [1, 2, 3]}
        biological_data = {"cardiovascular": [1, 2, 3, 4, 5]}  # Different length
        
        # Should handle gracefully (no crash)
        correlations = bio_service.analyze_biological_correlations(
            solar_data=solar_data,
            biological_data=biological_data
        )
        
        # Result should be empty or filtered
        assert isinstance(correlations, list)
    
    def test_insufficient_data_points(self, bio_service):
        """Test handling of insufficient data points (n < 3)"""
        solar_data = {"sunspot_number": [1.0, 2.0]}
        biological_data = {"cardiovascular": [60.0, 62.0]}
        
        correlations = bio_service.analyze_biological_correlations(
            solar_data=solar_data,
            biological_data=biological_data
        )
        
        # Should return empty or None
        assert isinstance(correlations, list)
    
    def test_nan_values_handling(self, bio_service):
        """Test handling of NaN values in data"""
        solar_values = [1.0, 2.0, np.nan, 4.0, 5.0]
        biological_values = [60.0, 62.0, 64.0, np.nan, 68.0]
        
        # Should handle NaN gracefully
        result = bio_service._calculate_correlation(
            solar_values=solar_values,
            biological_values=biological_values,
            solar_param="sunspot_number",
            biological_system="cardiovascular"
        )
        
        # Should return None or handle gracefully
        assert result is None or isinstance(result, BiologicalCorrelation)
    
    def test_unknown_biological_system(self, bio_service):
        """Test handling of unknown biological system"""
        solar_data = {"sunspot_number": [1, 2, 3, 4, 5]}
        biological_data = {"unknown_system": [1, 2, 3, 4, 5]}
        
        # Should handle gracefully without crash
        correlations = bio_service.analyze_biological_correlations(
            solar_data=solar_data,
            biological_data=biological_data
        )
        
        assert isinstance(correlations, list)
    
    # ==================== References and Documentation Tests ====================
    
    def test_references_included(self, bio_service):
        """Test that references are included for correlations"""
        references = bio_service._get_references("cardiovascular", "sunspot_number")
        
        assert isinstance(references, list)
        assert len(references) > 0
        
        # Should have standard references
        ref_text = " ".join(references)
        assert "Breus" in ref_text or "Stoupel" in ref_text or "Cornélissen" in ref_text
    
    def test_biological_mechanisms_documented(self, bio_service):
        """Test that biological mechanisms are documented"""
        mechanisms = bio_service.biological_mechanisms
        
        assert isinstance(mechanisms, dict)
        assert len(mechanisms) > 0
        
        # Key mechanisms should be present
        assert "pineal_gland" in mechanisms
        assert "magnetic_reception" in mechanisms
        assert "geomagnetic_storms" in mechanisms
    
    def test_health_implications_documented(self, bio_service):
        """Test that health implications are documented"""
        implications = bio_service.health_implications
        
        assert isinstance(implications, dict)
        assert len(implications) > 0
        
        # Key systems should have implications
        assert "circadian_rhythm" in implications
        assert "cardiovascular" in implications
        assert "neurological" in implications
        
        # Should have multiple implications per system
        for system, impl_list in implications.items():
            assert isinstance(impl_list, list)
            assert len(impl_list) > 0

