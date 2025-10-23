"""
Unit Tests for Biomarker Interpreter Service (Internal Medicine)
Tests biomarker interpretation, clinical correlations, and diagnostic insights
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime
from darwin.backend.kec_unified_api.app.plugins.internal_medicine.services.biomarker_interpreter import (
    BiomarkerInterpreter
)


@pytest.mark.unit
@pytest.mark.internal_medicine
class TestBiomarkerInterpreter:
    """Test suite for BiomarkerInterpreter service"""

    @pytest.fixture
    def service(self):
        """Fixture to provide biomarker interpreter service instance"""
        return BiomarkerInterpreter()

    @pytest.fixture
    def sample_lab_results(self):
        """Fixture for sample laboratory results"""
        return {
            "hba1c": {"value": 6.5, "unit": "%", "normal_range": "< 5.7"},
            "ldl": {"value": 130, "unit": "mg/dL", "normal_range": "< 100"},
            "glucose": {"value": 95, "unit": "mg/dL", "normal_range": "70-100"},
            "creatinine": {"value": 1.2, "unit": "mg/dL", "normal_range": "0.6-1.2"},
            "wbc": {"value": 8500, "unit": "cells/μL", "normal_range": "4,500-11,000"}
        }

    @pytest.fixture
    def diabetic_lab_results(self):
        """Fixture for diabetic patient lab results"""
        return {
            "hba1c": {"value": 8.2, "unit": "%", "normal_range": "< 5.7"},
            "glucose": {"value": 180, "unit": "mg/dL", "normal_range": "70-100"},
            "ldl": {"value": 160, "unit": "mg/dL", "normal_range": "< 100"},
            "hdl": {"value": 35, "unit": "mg/dL", "normal_range": "> 40"},
            "triglycerides": {"value": 250, "unit": "mg/dL", "normal_range": "< 150"}
        }

    @pytest.fixture
    def cardiovascular_risk_labs(self):
        """Fixture for cardiovascular risk assessment labs"""
        return {
            "total_cholesterol": {"value": 240, "unit": "mg/dL", "normal_range": "< 200"},
            "ldl": {"value": 150, "unit": "mg/dL", "normal_range": "< 100"},
            "hdl": {"value": 38, "unit": "mg/dL", "normal_range": "> 40"},
            "triglycerides": {"value": 180, "unit": "mg/dL", "normal_range": "< 150"},
            "crp": {"value": 4.2, "unit": "mg/L", "normal_range": "< 3.0"}
        }

    # =====================================================
    # Basic Functionality Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'interpret_labs')

    @pytest.mark.asyncio
    async def test_interpret_labs_basic(self, service, sample_lab_results):
        """Test basic lab interpretation functionality"""
        result = await service.interpret_labs(sample_lab_results)
        
        assert result is not None
        assert "results" in result
        assert "interpretation" in result
        assert "recommendations" in result
        assert isinstance(result["results"], dict)
        assert isinstance(result["interpretation"], dict)
        assert isinstance(result["recommendations"], list)

    @pytest.mark.asyncio
    async def test_interpret_labs_structure(self, service, sample_lab_results):
        """Test that interpret_labs returns proper structure"""
        result = await service.interpret_labs(sample_lab_results)
        
        # Check that interpretation contains expected biomarkers
        interpretation = result["interpretation"]
        assert "hba1c" in interpretation
        assert "ldl" in interpretation
        
        # Check interpretation structure
        hba1c_interpretation = interpretation["hba1c"]
        assert "value" in hba1c_interpretation
        assert "status" in hba1c_interpretation
        assert "reference" in hba1c_interpretation

    @pytest.mark.asyncio
    async def test_recommendations_generated(self, service, sample_lab_results):
        """Test that recommendations are generated"""
        result = await service.interpret_labs(sample_lab_results)
        
        recommendations = result["recommendations"]
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        
        # Check that recommendations contain expected content
        recommendation_text = " ".join(recommendations).lower()
        assert any(keyword in recommendation_text for keyword in 
                  ["lifestyle", "consider", "modification", "therapy"])

    # =====================================================
    # Diabetes Markers Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_hba1c_borderline_interpretation(self, service, sample_lab_results):
        """Test HbA1c borderline interpretation"""
        result = await service.interpret_labs(sample_lab_results)
        
        hba1c_interp = result["interpretation"]["hba1c"]
        assert hba1c_interp["value"] == 6.5
        assert hba1c_interp["status"] == "borderline"
        assert hba1c_interp["reference"] == "< 5.7"

    @pytest.mark.asyncio
    async def test_diabetic_lab_interpretation(self, service, diabetic_lab_results):
        """Test interpretation of diabetic patient labs"""
        result = await service.interpret_labs(diabetic_lab_results)
        
        interpretation = result["interpretation"]
        
        # Should identify diabetic markers
        assert "hba1c" in interpretation
        assert interpretation["hba1c"]["status"] in ["borderline", "elevated", "high"]
        
        # Should provide diabetes-related recommendations
        recommendations = result["recommendations"]
        recommendation_text = " ".join(recommendations).lower()
        diabetes_keywords = ["diabetes", "glucose", "hba1c", "metformin", "lifestyle"]
        assert any(keyword in recommendation_text for keyword in diabetes_keywords)

    # =====================================================
    # Cardiovascular Risk Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_ldl_interpretation(self, service, sample_lab_results):
        """Test LDL cholesterol interpretation"""
        result = await service.interpret_labs(sample_lab_results)
        
        ldl_interp = result["interpretation"]["ldl"]
        assert ldl_interp["value"] == 130
        assert ldl_interp["status"] == "elevated"
        assert ldl_interp["reference"] == "< 100"

    @pytest.mark.asyncio
    async def test_cardiovascular_risk_assessment(self, service, cardiovascular_risk_labs):
        """Test cardiovascular risk assessment"""
        result = await service.interpret_labs(cardiovascular_risk_labs)
        
        interpretation = result["interpretation"]
        recommendations = result["recommendations"]
        
        # Should identify cardiovascular risk factors
        cv_keywords = ["statin", "cholesterol", "ldl", "hdl", "cardiovascular", "therapy"]
        recommendation_text = " ".join(recommendations).lower()
        assert any(keyword in recommendation_text for keyword in cv_keywords)

    # =====================================================
    # Edge Cases and Error Handling
    # =====================================================

    @pytest.mark.asyncio
    async def test_empty_lab_results(self, service):
        """Test handling of empty lab results"""
        result = await service.interpret_labs({})
        
        assert result is not None
        assert "results" in result
        assert "interpretation" in result
        assert "recommendations" in result
        assert isinstance(result["results"], dict)
        assert len(result["results"]) == 0

    @pytest.mark.asyncio
    async def test_malformed_lab_results(self, service):
        """Test handling of malformed lab results"""
        malformed_results = {
            "hba1c": {"value": "invalid", "unit": "%"},
            "glucose": {"value": 95},  # Missing unit
            "ldl": {"unit": "mg/dL"}  # Missing value
        }
        
        # Should not raise exception
        result = await service.interpret_labs(malformed_results)
        assert result is not None

    @pytest.mark.asyncio
    async def test_unknown_biomarkers(self, service):
        """Test handling of unknown biomarkers"""
        unknown_labs = {
            "unknown_marker_1": {"value": 100, "unit": "unknown"},
            "rare_biomarker": {"value": 50, "unit": "units"}
        }
        
        result = await service.interpret_labs(unknown_labs)
        
        # Should return structure even with unknown markers
        assert result is not None
        assert "results" in result
        assert "interpretation" in result
        assert "recommendations" in result

    # =====================================================
    # Clinical Correlation Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_multiple_risk_factors(self, service):
        """Test interpretation with multiple risk factors"""
        multi_risk_labs = {
            "hba1c": {"value": 7.5, "unit": "%"},
            "ldl": {"value": 160, "unit": "mg/dL"},
            "systolic_bp": {"value": 150, "unit": "mmHg"},
            "triglycerides": {"value": 200, "unit": "mg/dL"}
        }
        
        result = await service.interpret_labs(multi_risk_labs)
        
        recommendations = result["recommendations"]
        recommendation_text = " ".join(recommendations).lower()
        
        # Should address multiple risk factors
        risk_management_keywords = [
            "lifestyle", "modification", "therapy", "monitoring", 
            "statin", "diabetes", "hypertension"
        ]
        found_keywords = sum(1 for keyword in risk_management_keywords 
                           if keyword in recommendation_text)
        assert found_keywords >= 3  # Should address multiple risk factors

    @pytest.mark.asyncio
    async def test_normal_results_interpretation(self, service):
        """Test interpretation of normal lab results"""
        normal_labs = {
            "hba1c": {"value": 5.2, "unit": "%"},
            "ldl": {"value": 85, "unit": "mg/dL"},
            "glucose": {"value": 88, "unit": "mg/dL"},
            "hdl": {"value": 55, "unit": "mg/dL"}
        }
        
        result = await service.interpret_labs(normal_labs)
        
        interpretation = result["interpretation"]
        recommendations = result["recommendations"]
        
        # Should provide general health recommendations for normal results
        assert isinstance(interpretation, dict)
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0

    @pytest.mark.asyncio
    async def test_critical_values_handling(self, service):
        """Test handling of critical lab values"""
        critical_labs = {
            "glucose": {"value": 500, "unit": "mg/dL"},  # Critical high
            "sodium": {"value": 115, "unit": "mEq/L"},   # Critical low
            "potassium": {"value": 7.5, "unit": "mEq/L"} # Critical high
        }
        
        result = await service.interpret_labs(critical_labs)
        
        # Should handle critical values without error
        assert result is not None
        assert "results" in result
        assert "interpretation" in result
        assert "recommendations" in result

    # =====================================================
    # Integration with Clinical Context
    # =====================================================

    @pytest.mark.asyncio
    async def test_clinical_context_influence(self, service):
        """Test that clinical context influences interpretation"""
        # Test with different lab patterns
        diabetes_pattern = {
            "hba1c": {"value": 8.0, "unit": "%"},
            "glucose": {"value": 160, "unit": "mg/dL"},
            "fructosamine": {"value": 320, "unit": "μmol/L"}
        }
        
        result = await service.interpret_labs(diabetes_pattern)
        
        # Should provide diabetes-focused recommendations
        recommendations = result["recommendations"]
        recommendation_text = " ".join(recommendations).lower()
        
        # Should mention diabetes-related terms
        diabetes_terms = ["diabetes", "glucose", "hba1c", "metformin", "insulin"]
        assert any(term in recommendation_text for term in diabetes_terms)

    @pytest.mark.asyncio
    async def test_comprehensive_metabolic_assessment(self, service):
        """Test comprehensive metabolic assessment"""
        comprehensive_labs = {
            "hba1c": {"value": 6.8, "unit": "%"},
            "glucose": {"value": 120, "unit": "mg/dL"},
            "ldl": {"value": 140, "unit": "mg/dL"},
            "hdl": {"value": 42, "unit": "mg/dL"},
            "triglycerides": {"value": 180, "unit": "mg/dL"},
            "creatinine": {"value": 1.1, "unit": "mg/dL"},
            "alt": {"value": 35, "unit": "U/L"},
            "ast": {"value": 28, "unit": "U/L"}
        }
        
        result = await service.interpret_labs(comprehensive_labs)
        
        # Should provide comprehensive assessment
        assert result is not None
        interpretation = result["interpretation"]
        recommendations = result["recommendations"]
        
        # Should address multiple metabolic aspects
        assert len(interpretation) > 0
        assert len(recommendations) > 0
        
        # Recommendations should be comprehensive
        recommendation_text = " ".join(recommendations).lower()
        comprehensive_terms = ["metabolic", "lifestyle", "monitoring", "risk", "management"]
        found_terms = sum(1 for term in comprehensive_terms if term in recommendation_text)
        assert found_terms >= 2  # Should address multiple aspects
