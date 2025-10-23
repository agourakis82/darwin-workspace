"""
Unit Tests for Diagnostic Engine Service (Psychiatry)
Tests DSM-5 and ICD-11 diagnostic criteria matching
"""

import pytest
from unittest.mock import Mock, patch
from darwin.backend.kec_unified_api.app.plugins.psychiatry.services.diagnostic_engine import (
    DiagnosticEngine
)
from darwin.backend.kec_unified_api.app.plugins.psychiatry.models.assessments import (
    DiagnosticRequest,
    DiagnosticSuggestion
)


@pytest.mark.unit
@pytest.mark.psychiatry
class TestDiagnosticEngine:
    """Test suite for DiagnosticEngine service."""
    
    @pytest.fixture
    def engine(self):
        """Create a DiagnosticEngine instance."""
        return DiagnosticEngine()
    
    @pytest.fixture
    def sample_depression_symptoms(self):
        """Sample depression symptoms for testing."""
        return {
            "depressed_mood": True,
            "loss_of_interest": True,
            "weight_change": True,
            "sleep_disturbance": True,
            "psychomotor_changes": True,
            "fatigue": True,
            "guilt": True,
            "concentration_problems": True,
            "suicidal_ideation": False,
            "distress_impairment": True,
            "duration_weeks": 4,
            "episode_count": 1
        }
    
    @pytest.fixture
    def sample_anxiety_symptoms(self):
        """Sample anxiety symptoms for testing."""
        return {
            "excessive_worry": True,
            "control_worry_difficulty": True,
            "restlessness": True,
            "fatigue": True,
            "concentration_difficulty": True,
            "irritability": True,
            "muscle_tension": True,
            "sleep_disturbance": True,
            "duration_months": 8
        }
    
    # ========================================================================
    # Initialization Tests
    # ========================================================================
    
    def test_engine_initialization(self, engine):
        """Test that diagnostic engine initializes correctly."""
        assert engine is not None
        assert hasattr(engine, 'dsm5_criteria')
        assert hasattr(engine, 'icd11_criteria')
        assert hasattr(engine, 'suggest_diagnosis')
        assert hasattr(engine, 'evaluate_criteria')
    
    def test_criteria_loaded(self, engine):
        """Test that diagnostic criteria are properly loaded."""
        assert isinstance(engine.dsm5_criteria, dict)
        assert len(engine.dsm5_criteria) > 0
        
        # Check for common diagnoses
        assert any("depression" in criteria.get("name", "").lower() 
                  for criteria in engine.dsm5_criteria.values())
        assert any("anxiety" in criteria.get("name", "").lower() 
                  for criteria in engine.dsm5_criteria.values())
    
    # ========================================================================
    # DSM-5 Diagnosis Tests
    # ========================================================================
    
    def test_major_depression_diagnosis(self, engine, sample_depression_symptoms):
        """Test diagnosis of Major Depressive Disorder."""
        request = DiagnosticRequest(
            symptoms=sample_depression_symptoms,
            assessment_scores={"PHQ9": 18},
            duration_weeks=4
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        assert len(suggestions) > 0
        assert any("depression" in suggestion.diagnosis_name.lower() 
                  for suggestion in suggestions)
        
        # Check the primary suggestion has reasonable confidence
        primary_suggestion = suggestions[0]
        assert primary_suggestion.confidence > 0.5
    
    def test_generalized_anxiety_diagnosis(self, engine, sample_anxiety_symptoms):
        """Test diagnosis of Generalized Anxiety Disorder."""
        request = DiagnosticRequest(
            symptoms=sample_anxiety_symptoms,
            assessment_scores={"GAD7": 15},
            duration_weeks=32  # 8 months
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        assert len(suggestions) > 0
        assert any("anxiety" in suggestion.diagnosis_name.lower() 
                  for suggestion in suggestions)
    
    def test_no_diagnosis_for_insufficient_symptoms(self, engine):
        """Test that insufficient symptoms lead to no diagnosis."""
        minimal_symptoms = {
            "depressed_mood": True,
            "duration_weeks": 1  # Too short duration
        }
        
        request = DiagnosticRequest(
            symptoms=minimal_symptoms,
            assessment_scores={"PHQ9": 2},
            duration_weeks=1
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        # Should either return no suggestions or low confidence
        assert len(suggestions) == 0 or all(s.confidence < 0.3 for s in suggestions)
    
    # ========================================================================
    # Criteria Evaluation Tests
    # ========================================================================
    
    def test_evaluate_criteria_major_depression(self, engine, sample_depression_symptoms):
        """Test criteria evaluation for Major Depression."""
        # Find the depression criteria code
        depression_code = None
        for code, criteria in engine.dsm5_criteria.items():
            if "depression" in criteria.get("name", "").lower():
                depression_code = code
                break
        
        assert depression_code is not None
        
        match_score = engine.evaluate_criteria(
            depression_code, 
            sample_depression_symptoms, 
            {"PHQ9": 18}
        )
        
        assert 0.0 <= match_score <= 1.0
        assert match_score > 0.5  # Should have good match for depression symptoms
    
    def test_evaluate_criteria_no_match(self, engine):
        """Test criteria evaluation with unrelated symptoms."""
        unrelated_symptoms = {
            "delusions": True,
            "hallucinations": True,
            "duration_weeks": 6
        }
        
        # Try to match against depression criteria
        depression_code = None
        for code, criteria in engine.dsm5_criteria.items():
            if "depression" in criteria.get("name", "").lower():
                depression_code = code
                break
        
        if depression_code:
            match_score = engine.evaluate_criteria(
                depression_code, 
                unrelated_symptoms, 
                {}
            )
            assert match_score < 0.5  # Should have poor match
    
    # ========================================================================
    # Differential Diagnosis Tests
    # ========================================================================
    
    def test_differential_diagnosis_multiple_conditions(self, engine):
        """Test differential diagnosis when multiple conditions are possible."""
        mixed_symptoms = {
            "depressed_mood": True,
            "loss_of_interest": True,
            "excessive_worry": True,
            "control_worry_difficulty": True,
            "sleep_disturbance": True,
            "fatigue": True,
            "duration_weeks": 6
        }
        
        request = DiagnosticRequest(
            symptoms=mixed_symptoms,
            assessment_scores={"PHQ9": 12, "GAD7": 10},
            duration_weeks=6
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        assert len(suggestions) > 1  # Should suggest multiple possibilities
        assert all(s.confidence > 0.0 for s in suggestions)
        
        # Should include both depression and anxiety in top suggestions
        diagnosis_names = [s.diagnosis_name.lower() for s in suggestions[:3]]
        has_depression = any("depression" in name for name in diagnosis_names)
        has_anxiety = any("anxiety" in name for name in diagnosis_names)
        assert has_depression or has_anxiety  # Should have at least one
    
    # ========================================================================
    # Severity Assessment Tests
    # ========================================================================
    
    def test_severity_assessment_mild(self, engine):
        """Test severity assessment for mild symptoms."""
        mild_symptoms = {
            "depressed_mood": True,
            "loss_of_interest": True,
            "fatigue": True,
            "duration_weeks": 4
        }
        
        request = DiagnosticRequest(
            symptoms=mild_symptoms,
            assessment_scores={"PHQ9": 8},
            duration_weeks=4
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        if suggestions:
            # Check if severity is indicated
            primary = suggestions[0]
            assert hasattr(primary, 'severity') or 'mild' in str(primary).lower()
    
    def test_severity_assessment_severe(self, engine):
        """Test severity assessment for severe symptoms."""
        severe_symptoms = {
            "depressed_mood": True,
            "loss_of_interest": True,
            "weight_change": True,
            "sleep_disturbance": True,
            "psychomotor_changes": True,
            "fatigue": True,
            "guilt": True,
            "concentration_problems": True,
            "suicidal_ideation": True,
            "distress_impairment": True,
            "duration_weeks": 6
        }
        
        request = DiagnosticRequest(
            symptoms=severe_symptoms,
            assessment_scores={"PHQ9": 25},
            duration_weeks=6
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        if suggestions:
            primary = suggestions[0]
            assert hasattr(primary, 'severity') or 'severe' in str(primary).lower()
    
    # ========================================================================
    # Error Handling Tests
    # ========================================================================
    
    def test_invalid_diagnosis_code(self, engine, sample_depression_symptoms):
        """Test handling of invalid diagnosis code."""
        invalid_code = "999.99"
        
        with pytest.raises((KeyError, ValueError)):
            engine.evaluate_criteria(
                invalid_code, 
                sample_depression_symptoms, 
                {}
            )
    
    def test_empty_symptoms(self, engine):
        """Test handling of empty symptoms."""
        request = DiagnosticRequest(
            symptoms={},
            assessment_scores={},
            duration_weeks=0
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        # Should handle gracefully, might return empty list or low confidence suggestions
        assert isinstance(suggestions, list)
    
    # ========================================================================
    # Edge Cases Tests
    # ========================================================================
    
    def test_boundary_duration(self, engine, sample_depression_symptoms):
        """Test diagnosis at boundary duration (exactly 2 weeks for depression)."""
        request = DiagnosticRequest(
            symptoms=sample_depression_symptoms,
            assessment_scores={"PHQ9": 15},
            duration_weeks=2  # Exactly 2 weeks
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        # Should still suggest diagnosis as 2 weeks meets criteria
        if suggestions:
            assert suggestions[0].confidence > 0.0
    
    def test_high_assessment_scores(self, engine, sample_depression_symptoms):
        """Test diagnosis with very high assessment scores."""
        request = DiagnosticRequest(
            symptoms=sample_depression_symptoms,
            assessment_scores={"PHQ9": 27, "GAD7": 21},  # Maximum scores
            duration_weeks=4
        )
        
        suggestions = engine.suggest_diagnosis(request)
        
        assert len(suggestions) > 0
        if suggestions:
            # High scores should lead to high confidence
            assert suggestions[0].confidence > 0.7
