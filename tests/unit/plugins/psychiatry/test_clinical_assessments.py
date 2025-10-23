"""
Unit Tests for Clinical Assessment Service (Psychiatry)
Tests PHQ-9, GAD-7, and MADRS scoring algorithms
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.psychiatry.services.clinical_assessments import (
    ClinicalAssessmentService
)
from darwin.backend.kec_unified_api.app.plugins.psychiatry.models.assessments import (
    SeverityLevel
)


class TestClinicalAssessmentService:
    """Test suite for ClinicalAssessmentService"""

    @pytest.fixture
    def service(self):
        """Fixture to provide assessment service instance"""
        return ClinicalAssessmentService()

    # =====================================================
    # PHQ-9 (Depression) Tests
    # =====================================================

    def test_phq9_minimal_depression(self, service):
        """Test PHQ-9 scoring for minimal depression (0-4)"""
        # All zeros (no symptoms)
        responses = [{'score': 0} for _ in range(9)]
        
        result = service.score_phq9(responses)
        
        assert result.total_score == 0
        assert result.severity == SeverityLevel.MINIMAL
        assert "Minimal depression" in result.interpretation
        assert not result.functional_impairment
        assert not result.suicidal_ideation

    def test_phq9_mild_depression(self, service):
        """Test PHQ-9 scoring for mild depression (5-9)"""
        # Score of 7 (mild)
        responses = [
            {'score': 1}, {'score': 1}, {'score': 1},
            {'score': 1}, {'score': 1}, {'score': 1},
            {'score': 1}, {'score': 0}, {'score': 0}
        ]
        
        result = service.score_phq9(responses)
        
        assert result.total_score == 7
        assert result.severity == SeverityLevel.MILD
        assert "Mild depression" in result.interpretation
        assert not result.functional_impairment

    def test_phq9_moderate_depression(self, service):
        """Test PHQ-9 scoring for moderate depression (10-14)"""
        # Score of 12 (moderate)
        responses = [
            {'score': 1}, {'score': 2}, {'score': 1},
            {'score': 1}, {'score': 2}, {'score': 1},
            {'score': 2}, {'score': 1}, {'score': 1}
        ]
        
        result = service.score_phq9(responses)
        
        assert result.total_score == 12
        assert result.severity == SeverityLevel.MODERATE
        assert "Moderate depression" in result.interpretation
        assert result.functional_impairment  # Score >= 10

    def test_phq9_moderately_severe_depression(self, service):
        """Test PHQ-9 scoring for moderately severe depression (15-19)"""
        # Score of 17
        responses = [
            {'score': 2}, {'score': 2}, {'score': 2},
            {'score': 2}, {'score': 2}, {'score': 2},
            {'score': 2}, {'score': 2}, {'score': 1}
        ]
        
        result = service.score_phq9(responses)
        
        assert result.total_score == 17
        assert result.severity == SeverityLevel.MODERATELY_SEVERE
        assert result.functional_impairment

    def test_phq9_severe_depression(self, service):
        """Test PHQ-9 scoring for severe depression (20-27)"""
        # Score of 24 (severe)
        responses = [
            {'score': 3}, {'score': 3}, {'score': 3},
            {'score': 3}, {'score': 2}, {'score': 3},
            {'score': 2}, {'score': 3}, {'score': 2}
        ]
        
        result = service.score_phq9(responses)
        
        assert result.total_score == 24
        assert result.severity == SeverityLevel.SEVERE
        assert "Severe depression" in result.interpretation
        assert result.functional_impairment

    def test_phq9_suicidal_ideation_detection(self, service):
        """Test detection of suicidal ideation (question 9)"""
        # Low score but with suicidal ideation
        responses = [
            {'score': 0}, {'score': 0}, {'score': 0},
            {'score': 0}, {'score': 0}, {'score': 0},
            {'score': 0}, {'score': 0}, {'score': 2}  # Question 9: suicidal thoughts
        ]
        
        result = service.score_phq9(responses)
        
        assert result.suicidal_ideation is True
        assert any("URGENT" in rec for rec in result.recommendations)

    def test_phq9_maximum_score(self, service):
        """Test PHQ-9 maximum possible score"""
        # All 3s (most severe)
        responses = [{'score': 3} for _ in range(9)]
        
        result = service.score_phq9(responses)
        
        assert result.total_score == 27
        assert result.severity == SeverityLevel.SEVERE
        assert result.suicidal_ideation is True

    def test_phq9_invalid_response_count(self, service):
        """Test PHQ-9 with wrong number of responses"""
        # Only 8 responses
        responses = [{'score': 0} for _ in range(8)]
        
        with pytest.raises(ValueError, match="PHQ-9 requires exactly 9 responses"):
            service.score_phq9(responses)

    def test_phq9_invalid_score_range(self, service):
        """Test PHQ-9 with score out of range"""
        responses = [{'score': 0} for _ in range(8)]
        responses.append({'score': 5})  # Invalid score
        
        with pytest.raises(ValueError, match="PHQ-9 score must be 0-3"):
            service.score_phq9(responses)

    def test_phq9_negative_score(self, service):
        """Test PHQ-9 with negative score"""
        responses = [{'score': 0} for _ in range(8)]
        responses.append({'score': -1})
        
        with pytest.raises(ValueError, match="PHQ-9 score must be 0-3"):
            service.score_phq9(responses)

    # =====================================================
    # GAD-7 (Anxiety) Tests
    # =====================================================

    def test_gad7_minimal_anxiety(self, service):
        """Test GAD-7 scoring for minimal anxiety (0-4)"""
        responses = [{'score': 0} for _ in range(7)]
        
        result = service.score_gad7(responses)
        
        assert result.total_score == 0
        assert result.severity == SeverityLevel.MINIMAL
        assert "Minimal anxiety" in result.interpretation
        assert not result.functional_impairment

    def test_gad7_mild_anxiety(self, service):
        """Test GAD-7 scoring for mild anxiety (5-9)"""
        # Score of 6
        responses = [
            {'score': 1}, {'score': 1}, {'score': 1},
            {'score': 1}, {'score': 1}, {'score': 1},
            {'score': 0}
        ]
        
        result = service.score_gad7(responses)
        
        assert result.total_score == 6
        assert result.severity == SeverityLevel.MILD
        assert "Mild anxiety" in result.interpretation

    def test_gad7_moderate_anxiety(self, service):
        """Test GAD-7 scoring for moderate anxiety (10-14)"""
        # Score of 12
        responses = [
            {'score': 2}, {'score': 2}, {'score': 2},
            {'score': 2}, {'score': 1}, {'score': 2},
            {'score': 1}
        ]
        
        result = service.score_gad7(responses)
        
        assert result.total_score == 12
        assert result.severity == SeverityLevel.MODERATE
        assert result.functional_impairment  # Score >= 10

    def test_gad7_severe_anxiety(self, service):
        """Test GAD-7 scoring for severe anxiety (15+)"""
        # Score of 18
        responses = [
            {'score': 3}, {'score': 3}, {'score': 3},
            {'score': 2}, {'score': 2}, {'score': 3},
            {'score': 2}
        ]
        
        result = service.score_gad7(responses)
        
        assert result.total_score == 18
        assert result.severity == SeverityLevel.SEVERE
        assert "Severe anxiety" in result.interpretation

    def test_gad7_maximum_score(self, service):
        """Test GAD-7 maximum possible score"""
        responses = [{'score': 3} for _ in range(7)]
        
        result = service.score_gad7(responses)
        
        assert result.total_score == 21
        assert result.severity == SeverityLevel.SEVERE

    def test_gad7_invalid_response_count(self, service):
        """Test GAD-7 with wrong number of responses"""
        responses = [{'score': 0} for _ in range(6)]
        
        with pytest.raises(ValueError, match="GAD-7 requires exactly 7 responses"):
            service.score_gad7(responses)

    def test_gad7_invalid_score_range(self, service):
        """Test GAD-7 with score out of range"""
        responses = [{'score': 0} for _ in range(6)]
        responses.append({'score': 4})
        
        with pytest.raises(ValueError, match="GAD-7 score must be 0-3"):
            service.score_gad7(responses)

    # =====================================================
    # MADRS (Montgomery-Åsberg Depression Rating Scale) Tests
    # =====================================================

    def test_madrs_minimal_depression(self, service):
        """Test MADRS scoring for minimal depression"""
        responses = [{'score': 0} for _ in range(10)]
        
        result = service.score_madrs(responses)
        
        assert result.total_score == 0
        assert result.severity == SeverityLevel.MINIMAL

    def test_madrs_mild_depression(self, service):
        """Test MADRS scoring for mild depression (7-12)"""
        # Score of 10
        responses = [
            {'score': 1}, {'score': 1}, {'score': 1},
            {'score': 1}, {'score': 1}, {'score': 1},
            {'score': 1}, {'score': 1}, {'score': 1},
            {'score': 1}
        ]
        
        result = service.score_madrs(responses)
        
        assert result.total_score == 10
        assert result.severity == SeverityLevel.MILD

    def test_madrs_moderate_depression(self, service):
        """Test MADRS scoring for moderate depression (13-20)"""
        # Score of 16
        responses = [
            {'score': 2}, {'score': 1}, {'score': 2},
            {'score': 1}, {'score': 2}, {'score': 1},
            {'score': 2}, {'score': 2}, {'score': 2},
            {'score': 1}
        ]
        
        result = service.score_madrs(responses)
        
        assert result.total_score == 16
        assert result.severity == SeverityLevel.MODERATE

    def test_madrs_severe_depression(self, service):
        """Test MADRS scoring for severe depression (35+)"""
        # Score of 45
        responses = [
            {'score': 5}, {'score': 4}, {'score': 5},
            {'score': 4}, {'score': 5}, {'score': 4},
            {'score': 5}, {'score': 4}, {'score': 5},
            {'score': 4}
        ]
        
        result = service.score_madrs(responses)
        
        assert result.total_score == 45
        assert result.severity == SeverityLevel.SEVERE

    def test_madrs_maximum_score(self, service):
        """Test MADRS maximum possible score"""
        responses = [{'score': 6} for _ in range(10)]
        
        result = service.score_madrs(responses)
        
        assert result.total_score == 60
        assert result.severity == SeverityLevel.SEVERE

    def test_madrs_invalid_response_count(self, service):
        """Test MADRS with wrong number of responses"""
        responses = [{'score': 0} for _ in range(9)]
        
        with pytest.raises(ValueError, match="MADRS requires exactly 10 responses"):
            service.score_madrs(responses)

    def test_madrs_invalid_score_range(self, service):
        """Test MADRS with score out of range"""
        responses = [{'score': 0} for _ in range(9)]
        responses.append({'score': 7})  # MADRS scores are 0-6
        
        with pytest.raises(ValueError, match="MADRS score must be 0-6"):
            service.score_madrs(responses)

    # =====================================================
    # Integration Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes with all questions"""
        assert len(service.phq9_questions) == 9
        assert len(service.gad7_questions) == 7
        assert len(service.madrs_items) == 10

    def test_all_severity_levels_phq9(self, service):
        """Test that all severity levels can be achieved in PHQ-9"""
        test_cases = [
            (2, SeverityLevel.MINIMAL),
            (7, SeverityLevel.MILD),
            (12, SeverityLevel.MODERATE),
            (17, SeverityLevel.MODERATELY_SEVERE),
            (22, SeverityLevel.SEVERE)
        ]
        
        for total, expected_severity in test_cases:
            # Distribute score evenly
            base_score = total // 9
            remainder = total % 9
            responses = [{'score': base_score} for _ in range(9)]
            for i in range(remainder):
                responses[i]['score'] += 1
            
            result = service.score_phq9(responses)
            assert result.severity == expected_severity

    def test_all_severity_levels_gad7(self, service):
        """Test that all severity levels can be achieved in GAD-7"""
        test_cases = [
            (3, SeverityLevel.MINIMAL),
            (7, SeverityLevel.MILD),
            (12, SeverityLevel.MODERATE),
            (18, SeverityLevel.SEVERE)
        ]
        
        for total, expected_severity in test_cases:
            base_score = total // 7
            remainder = total % 7
            responses = [{'score': base_score} for _ in range(7)]
            for i in range(remainder):
                responses[i]['score'] += 1
            
            result = service.score_gad7(responses)
            assert result.severity == expected_severity

    def test_phq9_recommendations_present(self, service):
        """Test that PHQ-9 always provides recommendations"""
        for total_score in [0, 5, 10, 15, 20]:
            base_score = total_score // 9
            remainder = total_score % 9
            responses = [{'score': base_score} for _ in range(9)]
            for i in range(remainder):
                responses[i]['score'] += 1
            
            result = service.score_phq9(responses)
            assert len(result.recommendations) > 0

    def test_gad7_recommendations_present(self, service):
        """Test that GAD-7 always provides recommendations"""
        for total_score in [0, 5, 10, 15]:
            base_score = total_score // 7
            remainder = total_score % 7
            responses = [{'score': base_score} for _ in range(7)]
            for i in range(remainder):
                responses[i]['score'] += 1
            
            result = service.score_gad7(responses)
            assert len(result.recommendations) > 0

    def test_functional_impairment_threshold(self, service):
        """Test functional impairment threshold (score >= 10)"""
        # PHQ-9 score of 9 (no impairment)
        responses_9 = [{'score': 1} for _ in range(9)]
        result_9 = service.score_phq9(responses_9)
        assert not result_9.functional_impairment
        
        # PHQ-9 score of 10 (impairment)
        responses_10 = [{'score': 1} for _ in range(9)]
        responses_10[0]['score'] = 2
        result_10 = service.score_phq9(responses_10)
        assert result_10.functional_impairment


class TestClinicalAssessmentEdgeCases:
    """Test edge cases and boundary conditions"""

    @pytest.fixture
    def service(self):
        return ClinicalAssessmentService()

    def test_phq9_boundary_scores(self, service):
        """Test PHQ-9 at severity boundaries"""
        # Boundary: 4 (minimal) vs 5 (mild)
        responses_4 = [{'score': 0} for _ in range(5)]
        responses_4.extend([{'score': 1} for _ in range(4)])
        result_4 = service.score_phq9(responses_4)
        assert result_4.severity == SeverityLevel.MINIMAL
        
        responses_5 = responses_4.copy()
        responses_5[0]['score'] = 1
        result_5 = service.score_phq9(responses_5)
        assert result_5.severity == SeverityLevel.MILD

    def test_gad7_boundary_scores(self, service):
        """Test GAD-7 at severity boundaries"""
        # Boundary: 14 (moderate) vs 15 (severe)
        responses_14 = [{'score': 2} for _ in range(7)]
        result_14 = service.score_gad7(responses_14)
        assert result_14.severity == SeverityLevel.MODERATE
        
        responses_15 = responses_14.copy()
        responses_15[0]['score'] = 3
        result_15 = service.score_gad7(responses_15)
        assert result_15.severity == SeverityLevel.SEVERE

    def test_madrs_boundary_scores(self, service):
        """Test MADRS at severity boundaries"""
        # Boundary: 12 (mild) vs 13 (moderate)
        responses_12 = [{'score': 1} for _ in range(10)]
        responses_12[0]['score'] = 2
        responses_12[1]['score'] = 2
        result_12 = service.score_madrs(responses_12)
        assert result_12.severity == SeverityLevel.MILD
        
        responses_13 = responses_12.copy()
        responses_13[2]['score'] = 2
        result_13 = service.score_madrs(responses_13)
        assert result_13.severity == SeverityLevel.MODERATE

