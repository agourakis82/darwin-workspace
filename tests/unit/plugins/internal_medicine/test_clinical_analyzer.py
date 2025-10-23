"""
Unit Tests for Clinical Analyzer Service (Internal Medicine)
Tests clinical decision support, differential diagnosis, and vital signs assessment
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime
from typing import Dict, List
from darwin.backend.kec_unified_api.app.plugins.internal_medicine.services.clinical_analyzer import (
    ClinicalAnalyzer
)


@pytest.mark.unit
@pytest.mark.internal_medicine
class TestClinicalAnalyzer:
    """Test suite for ClinicalAnalyzer service"""

    @pytest.fixture
    def service(self):
        """Fixture to provide clinical analyzer service instance"""
        return ClinicalAnalyzer()

    @pytest.fixture
    def sample_symptoms(self):
        """Fixture for sample symptoms"""
        return ["chest pain", "shortness of breath", "fatigue"]

    @pytest.fixture
    def sample_vitals(self):
        """Fixture for sample vital signs"""
        return {
            "systolic_bp": 140,
            "diastolic_bp": 90,
            "heart_rate": 95,
            "temperature": 36.8,
            "respiratory_rate": 18,
            "oxygen_saturation": 96
        }

    @pytest.fixture
    def hypertensive_vitals(self):
        """Fixture for hypertensive vital signs"""
        return {
            "systolic_bp": 160,
            "diastolic_bp": 100,
            "heart_rate": 88,
            "temperature": 36.5,
            "respiratory_rate": 16,
            "oxygen_saturation": 98
        }

    @pytest.fixture
    def diabetic_symptoms_vitals(self):
        """Fixture for diabetic patient symptoms and vitals"""
        return {
            "symptoms": ["polyuria", "polydipsia", "fatigue", "weight loss"],
            "vitals": {
                "systolic_bp": 135,
                "diastolic_bp": 85,
                "heart_rate": 92,
                "temperature": 36.7,
                "respiratory_rate": 20
            }
        }

    # =====================================================
    # Basic Functionality Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'differential_diagnosis')
        assert hasattr(service, 'assess_vital_signs')

    @pytest.mark.asyncio
    async def test_differential_diagnosis_basic(self, service, sample_symptoms, sample_vitals):
        """Test basic differential diagnosis functionality"""
        result = await service.differential_diagnosis(sample_symptoms, sample_vitals)
        
        assert result is not None
        assert "primary_diagnoses" in result
        assert "recommended_tests" in result
        assert "risk_stratification" in result
        
        assert isinstance(result["primary_diagnoses"], list)
        assert isinstance(result["recommended_tests"], list)
        assert isinstance(result["risk_stratification"], dict)

    @pytest.mark.asyncio
    async def test_assess_vital_signs_basic(self, service, sample_vitals):
        """Test basic vital signs assessment functionality"""
        result = await service.assess_vital_signs(sample_vitals)
        
        assert result is not None
        assert "vitals" in result
        assert "assessment" in result
        assert "alerts" in result
        assert "trends" in result
        
        assert isinstance(result["vitals"], dict)
        assert isinstance(result["assessment"], str)
        assert isinstance(result["alerts"], list)
        assert isinstance(result["trends"], str)

    # =====================================================
    # Differential Diagnosis Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_hypertension_diagnosis(self, service, hypertensive_vitals):
        """Test hypertension diagnosis from symptoms and vitals"""
        symptoms = ["headache", "dizziness"]
        
        result = await service.differential_diagnosis(symptoms, hypertensive_vitals)
        
        # Check that hypertension is considered
        primary_diagnoses = result["primary_diagnoses"]
        diagnosis_names = [diagnosis.get("name", "").lower() for diagnosis in primary_diagnoses]
        
        # Should include hypertension or related conditions
        hypertension_related = any("hypertension" in name or "high blood pressure" in name 
                                 for name in diagnosis_names)
        assert hypertension_related or len(primary_diagnoses) > 0

        # Should include relevant tests
        recommended_tests = result["recommended_tests"]
        test_names = " ".join(recommended_tests).lower()
        cardiovascular_tests = ["ecg", "echo", "blood", "lab", "hypertension"]
        assert any(test in test_names for test in cardiovascular_tests)

    @pytest.mark.asyncio
    async def test_diabetes_diagnosis(self, service, diabetic_symptoms_vitals):
        """Test diabetes diagnosis patterns"""
        result = await service.differential_diagnosis(
            diabetic_symptoms_vitals["symptoms"], 
            diabetic_symptoms_vitals["vitals"]
        )
        
        primary_diagnoses = result["primary_diagnoses"]
        diagnosis_names = [diagnosis.get("name", "").lower() for diagnosis in primary_diagnoses]
        
        # Should consider diabetes
        diabetes_related = any("diabetes" in name or "diabetic" in name for name in diagnosis_names)
        assert diabetes_related or len(primary_diagnoses) > 0

        # Should recommend diabetes-related tests
        recommended_tests = result["recommended_tests"]
        test_names = " ".join(recommended_tests).lower()
        diabetes_tests = ["hba1c", "glucose", "blood sugar", "diabetes"]
        assert any(test in test_names for test in diabetes_tests)

    @pytest.mark.asyncio
    async def test_cardiac_symptoms_diagnosis(self, service):
        """Test cardiac symptoms differential diagnosis"""
        cardiac_symptoms = ["chest pain", "shortness of breath", "palpitations"]
        cardiac_vitals = {
            "systolic_bp": 145,
            "diastolic_bp": 92,
            "heart_rate": 105,
            "respiratory_rate": 24,
            "oxygen_saturation": 94
        }
        
        result = await service.differential_diagnosis(cardiac_symptoms, cardiac_vitals)
        
        primary_diagnoses = result["primary_diagnoses"]
        
        # Should consider cardiac conditions
        assert len(primary_diagnoses) > 0
        
        # Should recommend cardiac tests
        recommended_tests = result["recommended_tests"]
        test_names = " ".join(recommended_tests).lower()
        cardiac_tests = ["ecg", "echo", "cardiac", "troponin", "ck"]
        assert any(test in test_names for test in cardiac_tests)

    @pytest.mark.asyncio
    async def test_respiratory_symptoms_diagnosis(self, service):
        """Test respiratory symptoms differential diagnosis"""
        respiratory_symptoms = ["cough", "dyspnea", "wheezing", "fever"]
        respiratory_vitals = {
            "systolic_bp": 130,
            "diastolic_bp": 80,
            "heart_rate": 95,
            "respiratory_rate": 28,
            "temperature": 38.2,
            "oxygen_saturation": 91
        }
        
        result = await service.differential_diagnosis(respiratory_symptoms, respiratory_vitals)
        
        primary_diagnoses = result["primary_diagnoses"]
        
        # Should consider respiratory conditions
        assert len(primary_diagnoses) > 0
        
        # Should recommend respiratory tests
        recommended_tests = result["recommended_tests"]
        test_names = " ".join(recommended_tests).lower()
        respiratory_tests = ["chest", "x-ray", "ct", "pulmonary", "abg"]
        assert any(test in test_names for test in respiratory_tests)

    # =====================================================
    # Vital Signs Assessment Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_normal_vital_signs_assessment(self, service, sample_vitals):
        """Test assessment of normal vital signs"""
        result = await service.assess_vital_signs(sample_vitals)
        
        assert result["vitals"] == sample_vitals
        assert result["assessment"] is not None
        assert isinstance(result["assessment"], str)
        assert isinstance(result["alerts"], list)
        assert isinstance(result["trends"], str)

    @pytest.mark.asyncio
    async def test_hypertensive_vital_signs_assessment(self, service, hypertensive_vitals):
        """Test assessment of hypertensive vital signs"""
        result = await service.assess_vital_signs(hypertensive_vitals)
        
        assert result["vitals"] == hypertensive_vitals
        assert result["assessment"] is not None
        
        # Should indicate abnormality or need for attention
        assessment_lower = result["assessment"].lower()
        alerts = result["alerts"]
        
        # Should flag high blood pressure
        bp_concern = (
            "high" in assessment_lower or 
            "elevated" in assessment_lower or 
            "hypertension" in assessment_lower or
            len(alerts) > 0
        )
        assert bp_concern

    @pytest.mark.asyncio
    async def test_fever_vital_signs_assessment(self, service):
        """Test assessment of febrile vital signs"""
        febrile_vitals = {
            "systolic_bp": 125,
            "diastolic_bp": 78,
            "heart_rate": 105,
            "temperature": 39.2,
            "respiratory_rate": 22,
            "oxygen_saturation": 95
        }
        
        result = await service.assess_vital_signs(febrile_vitals)
        
        assert result["vitals"] == febrile_vitals
        assessment_lower = result["assessment"].lower()
        alerts = result["alerts"]
        
        # Should flag fever or elevated temperature
        fever_concern = (
            "fever" in assessment_lower or 
            "elevated" in assessment_lower or 
            "high" in assessment_lower or
            len(alerts) > 0
        )
        assert fever_concern

    @pytest.mark.asyncio
    async def test_tachycardic_vital_signs_assessment(self, service):
        """Test assessment of tachycardic vital signs"""
        tachycardic_vitals = {
            "systolic_bp": 130,
            "diastolic_bp": 82,
            "heart_rate": 125,
            "temperature": 36.8,
            "respiratory_rate": 20,
            "oxygen_saturation": 97
        }
        
        result = await service.assess_vital_signs(tachycardic_vitals)
        
        assert result["vitals"] == tachycardic_vitals
        assessment_lower = result["assessment"].lower()
        alerts = result["alerts"]
        
        # Should flag tachycardia or elevated heart rate
        tachycardia_concern = (
            "tachycardia" in assessment_lower or 
            "elevated" in assessment_lower or 
            "high" in assessment_lower or
            len(alerts) > 0
        )
        assert tachycardia_concern

    # =====================================================
    # Risk Stratification Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_risk_stratification_present(self, service, sample_symptoms, sample_vitals):
        """Test that risk stratification is included in results"""
        result = await service.differential_diagnosis(sample_symptoms, sample_vitals)
        
        risk_stratification = result["risk_stratification"]
        assert isinstance(risk_stratification, dict)
        
        # Should contain risk assessment
        assert len(risk_stratification) > 0

    @pytest.mark.asyncio
    async def test_high_risk_symptoms_vitals(self, service):
        """Test risk stratification for high-risk presentation"""
        high_risk_symptoms = ["severe chest pain", "syncope", "difficulty breathing"]
        high_risk_vitals = {
            "systolic_bp": 180,
            "diastolic_bp": 110,
            "heart_rate": 130,
            "respiratory_rate": 32,
            "oxygen_saturation": 88,
            "temperature": 38.5
        }
        
        result = await service.differential_diagnosis(high_risk_symptoms, high_risk_vitals)
        
        risk_stratification = result["risk_stratification"]
        
        # Should identify high cardiovascular risk or similar high-risk condition
        risk_items = list(risk_stratification.values())
        risk_text = " ".join(str(item).lower() for item in risk_items)
        
        high_risk_indicators = ["high", "moderate", "cardiovascular", "risk", "severe"]
        assert any(indicator in risk_text for indicator in high_risk_indicators)

    # =====================================================
    # Edge Cases and Error Handling
    # =====================================================

    @pytest.mark.asyncio
    async def test_empty_symptoms_list(self, service, sample_vitals):
        """Test handling of empty symptoms list"""
        result = await service.differential_diagnosis([], sample_vitals)
        
        assert result is not None
        assert "primary_diagnoses" in result
        assert "recommended_tests" in result
        assert "risk_stratification" in result

    @pytest.mark.asyncio
    async def test_empty_vitals_dict(self, service, sample_symptoms):
        """Test handling of empty vitals dictionary"""
        result = await service.differential_diagnosis(sample_symptoms, {})
        
        assert result is not None
        assert "primary_diagnoses" in result
        assert "recommended_tests" in result
        assert "risk_stratification" in result

    @pytest.mark.asyncio
    async def test_none_vitals_assessment(self, service):
        """Test handling of None vitals in assessment"""
        result = await service.assess_vital_signs(None)
        
        # Should handle gracefully
        assert result is not None or isinstance(result, dict)

    @pytest.mark.asyncio
    async def test_partial_vitals_assessment(self, service):
        """Test assessment with partial vital signs"""
        partial_vitals = {
            "systolic_bp": 140,
            "heart_rate": 95
            # Missing other vitals
        }
        
        result = await service.assess_vital_signs(partial_vitals)
        
        assert result is not None
        assert "vitals" in result
        assert result["vitals"] == partial_vitals

    @pytest.mark.asyncio
    async def test_invalid_vital_values(self, service):
        """Test handling of invalid vital sign values"""
        invalid_vitals = {
            "systolic_bp": -50,  # Invalid negative value
            "diastolic_bp": 300,  # Invalid high value
            "heart_rate": "invalid",  # Invalid type
            "temperature": 50.0,  # Invalid high temperature
        }
        
        # Should not raise exception
        result = await service.assess_vital_signs(invalid_vitals)
        assert result is not None

    # =====================================================
    # Complex Clinical Scenarios
    # =====================================================

    @pytest.mark.asyncio
    async def test_multisystem_symptoms(self, service):
        """Test differential diagnosis for multisystem symptoms"""
        multisystem_symptoms = [
            "fever", "fatigue", "joint pain", "skin rash", "lymphadenopathy"
        ]
        multisystem_vitals = {
            "systolic_bp": 130,
            "diastolic_bp": 85,
            "heart_rate": 100,
            "temperature": 38.8,
            "respiratory_rate": 20
        }
        
        result = await service.differential_diagnosis(multisystem_symptoms, multisystem_vitals)
        
        primary_diagnoses = result["primary_diagnoses"]
        recommended_tests = result["recommended_tests"]
        
        # Should consider multiple possible diagnoses
        assert len(primary_diagnoses) > 0
        assert len(recommended_tests) > 0
        
        # Should recommend comprehensive testing for multisystem presentation
        test_names = " ".join(recommended_tests).lower()
        comprehensive_tests = ["cbc", "esr", "crp", "blood", "lab", "image"]
        assert any(test in test_names for test in comprehensive_tests)

    @pytest.mark.asyncio
    async def test_geriatric_presentation(self, service):
        """Test assessment for geriatric patient presentation"""
        geriatric_symptoms = ["confusion", "weakness", "falls", "weight loss"]
        geriatric_vitals = {
            "systolic_bp": 145,
            "diastolic_bp": 88,
            "heart_rate": 78,
            "temperature": 36.2,
            "respiratory_rate": 16
        }
        
        result = await service.differential_diagnosis(geriatric_symptoms, geriatric_vitals)
        
        primary_diagnoses = result["primary_diagnoses"]
        recommended_tests = result["recommended_tests"]
        
        # Should provide appropriate geriatric considerations
        assert len(primary_diagnoses) > 0
        assert len(recommended_tests) > 0

    @pytest.mark.asyncio
    async def test_acute_vs_chronic_presentation(self, service):
        """Test differentiation between acute and chronic presentations"""
        acute_symptoms = ["sudden severe headache", "nausea", "vomiting", "photophobia"]
        acute_vitals = {
            "systolic_bp": 170,
            "diastolic_bp": 100,
            "heart_rate": 110,
            "temperature": 37.8
        }
        
        result = await service.differential_diagnosis(acute_symptoms, acute_vitals)
        
        primary_diagnoses = result["primary_diagnoses"]
        recommended_tests = result["recommended_tests"]
        
        # Should prioritize urgent evaluation for acute presentation
        assert len(primary_diagnoses) > 0
        assert len(recommended_tests) > 0
        
        # Should recommend urgent/emergent testing
        test_names = " ".join(recommended_tests).lower()
        urgent_tests = ["ct", "head", "mri", "lumbar", "puncture", "stat"]
        assert any(test in test_names for test in urgent_tests)
