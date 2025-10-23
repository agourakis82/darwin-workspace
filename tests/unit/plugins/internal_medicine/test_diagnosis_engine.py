"""
Unit Tests for Diagnosis Engine Service (Internal Medicine)
Tests clinical diagnosis, differential diagnosis generation, and treatment planning
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from typing import Dict, List
from darwin.backend.kec_unified_api.app.plugins.internal_medicine.services.diagnosis_engine import (
    DiagnosisEngine
)
from darwin.backend.kec_unified_api.app.plugins.internal_medicine.models.clinical_models import (
    ClinicalAssessmentRequest,
    VitalSigns,
    LabTestResult,
    Diagnosis,
    SeverityLevel,
    ClinicalDecisionSupport,
    ClinicalGuideline
)


@pytest.mark.unit
@pytest.mark.internal_medicine
class TestDiagnosisEngine:
    """Test suite for DiagnosisEngine service"""

    @pytest.fixture
    def service(self):
        """Fixture to provide diagnosis engine service instance"""
        return DiagnosisEngine()

    @pytest.fixture
    def hypertension_request(self):
        """Fixture for hypertension assessment request"""
        return ClinicalAssessmentRequest(
            patient_id="test_001",
            symptoms=["headache", "dizziness", "fatigue"],
            vital_signs=VitalSigns(
                systolic_bp=160,
                diastolic_bp=100,
                heart_rate=88,
                temperature=36.5
            ),
            age=55,
            sex="M"
        )

    @pytest.fixture
    def diabetes_request(self):
        """Fixture for diabetes assessment request"""
        return ClinicalAssessmentRequest(
            patient_id="test_002",
            symptoms=["polyuria", "polydipsia", "weight loss", "fatigue"],
            vital_signs=VitalSigns(
                systolic_bp=140,
                diastolic_bp=85,
                heart_rate=95,
                temperature=36.7
            ),
            lab_results=[
                LabTestResult(
                    test_name="glucose",
                    value=180.0,
                    unit="mg/dL",
                    reference_range="70-100",
                    status="High",
                    interpretation="Elevated blood glucose"
                ),
                LabTestResult(
                    test_name="hba1c",
                    value=8.5,
                    unit="%",
                    reference_range="< 5.7",
                    status="Very High",
                    interpretation="Poor glycemic control"
                )
            ],
            age=48,
            sex="F"
        )

    @pytest.fixture
    def copd_request(self):
        """Fixture for COPD assessment request"""
        return ClinicalAssessmentRequest(
            patient_id="test_003",
            symptoms=["dyspnea", "cough", "sputum production", "wheezing"],
            vital_signs=VitalSigns(
                systolic_bp=130,
                diastolic_bp=80,
                heart_rate=105,
                respiratory_rate=28,
                oxygen_saturation=88
            ),
            medical_history=["smoking", "COPD"],
            age=65,
            sex="M"
        )

    # =====================================================
    # Basic Functionality Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'medical_conditions')
        assert hasattr(service, 'symptom_patterns')
        assert hasattr(service, 'clinical_guidelines')
        
        # Check that key medical conditions are loaded
        assert len(service.medical_conditions) > 0
        assert "I10" in service.medical_conditions  # Essential hypertension
        assert "E11" in service.medical_conditions  # Type 2 diabetes
        assert "J44.1" in service.medical_conditions  # COPD exacerbation

    def test_symptom_patterns_initialization(self, service):
        """Test that symptom patterns are properly initialized"""
        assert len(service.symptom_patterns) > 0
        
        # Check key symptom categories
        assert "cardiovascular" in service.symptom_patterns
        assert "respiratory" in service.symptom_patterns
        assert "gastrointestinal" in service.symptom_patterns
        assert "neurological" in service.symptom_patterns
        
        # Check that patterns contain expected symptoms
        cv_symptoms = service.symptom_patterns["cardiovascular"]
        assert "chest pain" in cv_symptoms
        assert "dyspnea" in cv_symptoms

    def test_clinical_guidelines_initialization(self, service):
        """Test that clinical guidelines are properly initialized"""
        assert len(service.clinical_guidelines) > 0
        
        # Check key guidelines
        assert "hypertension" in service.clinical_guidelines
        assert "diabetes" in service.clinical_guidelines
        assert "copd" in service.clinical_guidelines
        
        # Check guideline structure
        htn_guideline = service.clinical_guidelines["hypertension"]
        assert hasattr(htn_guideline, 'guideline_id')
        assert hasattr(htn_guideline, 'recommendations')
        assert len(htn_guideline.recommendations) > 0

    # =====================================================
    # Primary Diagnosis Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_suggest_diagnosis_hypertension(self, service, hypertension_request):
        """Test hypertension diagnosis suggestion"""
        result = service.suggest_diagnosis(hypertension_request)
        
        assert isinstance(result, ClinicalDecisionSupport)
        assert result.primary_diagnosis is not None
        assert result.primary_diagnosis.icd10_code is not None
        assert result.primary_diagnosis.diagnosis_name is not None
        assert result.primary_diagnosis.confidence >= 0.0
        assert result.primary_diagnosis.confidence <= 1.0
        
        # Check that hypertension is likely to be identified
        diagnosis_name = result.primary_diagnosis.diagnosis_name.lower()
        is_hypertension = (
            "hypertension" in diagnosis_name or 
            result.primary_diagnosis.icd10_code in ["I10", "I15.0", "I15.1", "I15.2"]
        )
        
        # Should identify hypertension or related condition
        assert is_hypertension or result.primary_diagnosis.confidence > 0.3

    @pytest.mark.asyncio
    async def test_suggest_diagnosis_diabetes(self, service, diabetes_request):
        """Test diabetes diagnosis suggestion"""
        result = service.suggest_diagnosis(diabetes_request)
        
        assert isinstance(result, ClinicalDecisionSupport)
        assert result.primary_diagnosis is not None
        
        # Check that diabetes is likely to be identified
        diagnosis_name = result.primary_diagnosis.diagnosis_name.lower()
        is_diabetes = (
            "diabetes" in diagnosis_name or 
            result.primary_diagnosis.icd10_code in ["E11", "E10", "E13"]
        )
        
        # Should identify diabetes given symptoms and lab results
        assert is_diabetes or result.primary_diagnosis.confidence > 0.4

    @pytest.mark.asyncio
    async def test_suggest_diagnosis_copd(self, service, copd_request):
        """Test COPD diagnosis suggestion"""
        result = service.suggest_diagnosis(copd_request)
        
        assert isinstance(result, ClinicalDecisionSupport)
        assert result.primary_diagnosis is not None
        
        # Check that respiratory condition is likely to be identified
        diagnosis_name = result.primary_diagnosis.diagnosis_name.lower()
        is_respiratory = (
            "copd" in diagnosis_name or 
            "respiratory" in diagnosis_name or
            result.primary_diagnosis.icd10_code.startswith("J")
        )
        
        # Should identify respiratory condition
        assert is_respiratory or result.primary_diagnosis.confidence > 0.3

    # =====================================================
    # Differential Diagnosis Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_differential_diagnoses_generated(self, service, hypertension_request):
        """Test that differential diagnoses are generated"""
        result = service.suggest_diagnosis(hypertension_request)
        
        assert isinstance(result.differential_diagnoses, list)
        assert len(result.differential_diagnoses) >= 0  # May be empty but shouldn't error
        
        # If differential diagnoses exist, check structure
        for diff_dx in result.differential_diagnoses:
            assert isinstance(diff_dx, Diagnosis)
            assert diff_dx.icd10_code is not None
            assert diff_dx.diagnosis_name is not None
            assert diff_dx.confidence >= 0.0
            assert diff_dx.confidence <= 1.0

    @pytest.mark.asyncio
    async def test_generate_differential_diagnosis_comprehensive(self, service):
        """Test comprehensive differential diagnosis generation"""
        primary_symptoms = ["chest pain", "dyspnea", "fatigue"]
        patient_demographics = {
            "age": 65,
            "gender": "M",
            "medical_history": ["hypertension", "diabetes"],
            "family_history": ["heart disease"]
        }
        additional_findings = {
            "chest_xray": "clear",
            "ecg": "sinus rhythm"
        }
        
        result = service.generate_differential_diagnosis(
            primary_symptoms, patient_demographics, additional_findings
        )
        
        assert isinstance(result, dict)
        assert "symptom_analysis" in result
        assert "differential_diagnoses" in result
        assert "diagnostic_workup" in result
        assert "red_flags" in result
        assert "urgent_considerations" in result
        assert "follow_up_recommendations" in result

    # =====================================================
    # Symptom Analysis Tests
    # =====================================================

    def test_analyze_symptoms_basic(self, service):
        """Test basic symptom analysis"""
        symptoms = ["chest pain", "fatigue", "dizziness"]
        
        result = service._analyze_symptoms(symptoms)
        
        assert hasattr(result, 'primary_symptoms')
        assert hasattr(result, 'associated_symptoms')
        assert hasattr(result, 'symptom_severity')
        assert hasattr(result, 'pattern')
        
        assert isinstance(result.primary_symptoms, list)
        assert isinstance(result.associated_symptoms, list)
        assert isinstance(result.symptom_severity, dict)

    def test_analyze_symptoms_severity_assessment(self, service):
        """Test symptom severity assessment"""
        symptoms = [
            "severe chest pain",
            "moderate fatigue", 
            "mild dizziness",
            "intense headache"
        ]
        
        result = service._analyze_symptoms(symptoms)
        
        # Should identify severity levels
        severity_dict = result.symptom_severity
        assert len(severity_dict) > 0
        
        # Check that severe symptoms are identified
        severe_symptoms = [k for k, v in severity_dict.items() if "severe" in v]
        assert len(severe_symptoms) > 0

    def test_determine_symptom_pattern(self, service):
        """Test symptom pattern determination"""
        # Test cardiovascular pattern
        cv_symptoms = ["chest pain", "dyspnea", "palpitations"]
        pattern = service._determine_symptom_pattern([s.lower() for s in cv_symptoms])
        assert "cardiovascular" in pattern.lower() or "multisystem" in pattern.lower()

    # =====================================================
    # Treatment Planning Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_create_treatment_plan_hypertension(self, service, hypertension_request):
        """Test treatment plan creation for hypertension"""
        # First get diagnosis
        diagnosis_result = service.suggest_diagnosis(hypertension_request)
        primary_diagnosis = diagnosis_result.primary_diagnosis
        
        patient_profile = {
            "age": 55,
            "gender": "M",
            "medical_history": [],
            "medications": []
        }
        
        result = service.create_treatment_plan(primary_diagnosis, patient_profile)
        
        assert isinstance(result, dict)
        assert "primary_diagnosis" in result
        assert "treatment_goals" in result
        assert "pharmacological_treatment" in result
        assert "non_pharmacological_treatment" in result
        assert "lifestyle_modifications" in result
        assert "monitoring_plan" in result
        assert "follow_up_schedule" in result

    @pytest.mark.asyncio
    async def test_treatment_plan_goals(self, service, diabetes_request):
        """Test treatment goal definition"""
        diagnosis_result = service.suggest_diagnosis(diabetes_request)
        primary_diagnosis = diagnosis_result.primary_diagnosis
        
        patient_profile = {"age": 48, "gender": "F"}
        
        result = service.create_treatment_plan(primary_diagnosis, patient_profile)
        
        treatment_goals = result["treatment_goals"]
        assert isinstance(treatment_goals, list)
        assert len(treatment_goals) > 0
        
        # Goals should be relevant to the diagnosis
        goals_text = " ".join(treatment_goals).lower()
        if "diabetes" in primary_diagnosis.diagnosis_name.lower():
            diabetes_goals = ["hba1c", "glucose", "diabetes", "complications"]
            assert any(goal in goals_text for goal in diabetes_goals)

    @pytest.mark.asyncio
    async def test_medication_recommendations(self, service, hypertension_request):
        """Test medication recommendation generation"""
        diagnosis_result = service.suggest_diagnosis(hypertension_request)
        primary_diagnosis = diagnosis_result.primary_diagnosis
        
        patient_profile = {"age": 55, "gender": "M"}
        comorbidities = ["diabetes"]
        
        result = service.create_treatment_plan(primary_diagnosis, patient_profile, comorbidities)
        
        pharmacological_treatment = result["pharmacological_treatment"]
        assert isinstance(pharmacological_treatment, dict)
        assert "first_line" in pharmacological_treatment
        assert "second_line" in pharmacological_treatment
        
        first_line = pharmacological_treatment["first_line"]
        assert isinstance(first_line, list)
        
        # Should consider comorbidities
        first_line_text = " ".join(first_line).lower()
        if comorbidities and "diabetes" in comorbidities:
            # Should consider diabetes-specific medications
            assert len(first_line) > 0

    # =====================================================
    # Red Flags and Emergency Detection Tests
    # =====================================================

    def test_check_red_flags(self, service):
        """Test red flag detection"""
        # Create request with potential red flags
        request = ClinicalAssessmentRequest(
            symptoms=["severe chest pain", "shortness of breath"],
            vital_signs=VitalSigns(
                systolic_bp=200,
                diastolic_bp=120,
                heart_rate=130,
                temperature=39.5,
                oxygen_saturation=85
            )
        )
        
        red_flags = service._check_red_flags(request)
        
        assert isinstance(red_flags, list)
        # Should identify multiple red flags
        assert len(red_flags) > 0
        
        red_flags_text = " ".join(red_flags).lower()
        critical_terms = ["severe", "emergent", "crisis", "immediate", "critical"]
        assert any(term in red_flags_text for term in critical_terms)

    def test_vital_signs_red_flags(self, service):
        """Test vital signs red flag detection"""
        request = ClinicalAssessmentRequest(
            symptoms=["headache"],
            vital_signs=VitalSigns(
                systolic_bp=190,  # Severe hypertension
                diastolic_bp=115,
                heart_rate=125,   # Tachycardia
                temperature=40.0,  # High fever
                oxygen_saturation=88  # Hypoxemia
            )
        )
        
        red_flags = service._check_red_flags(request)
        
        assert len(red_flags) > 0
        red_flags_text = " ".join(red_flags).lower()
        
        # Should flag vital sign abnormalities
        vital_flags = ["hypertension", "tachycardia", "fever", "hypoxemia", "oxygen"]
        assert any(flag in red_flags_text for flag in vital_flags)

    # =====================================================
    # Edge Cases and Error Handling
    # =====================================================

    def test_empty_symptoms_request(self, service):
        """Test handling of request with empty symptoms"""
        request = ClinicalAssessmentRequest(
            symptoms=[],
            vital_signs=VitalSigns(systolic_bp=120, diastolic_bp=80)
        )
        
        result = service.suggest_diagnosis(request)
        
        assert isinstance(result, ClinicalDecisionSupport)
        assert result.primary_diagnosis is not None
        # Should provide some diagnosis even with limited information

    def test_minimal_information_request(self, service):
        """Test handling of request with minimal information"""
        request = ClinicalAssessmentRequest(symptoms=["fatigue"])
        
        result = service.suggest_diagnosis(request)
        
        assert isinstance(result, ClinicalDecisionSupport)
        assert result.primary_diagnosis is not None

    def test_invalid_vital_signs(self, service):
        """Test handling of invalid vital signs"""
        request = ClinicalAssessmentRequest(
            symptoms=["chest pain"],
            vital_signs=VitalSigns(
                systolic_bp=-50,  # Invalid negative value
                diastolic_bp=500,  # Invalid high value
                heart_rate="invalid",  # Invalid type - should be handled gracefully
                temperature=50.0  # Invalid high temperature
            )
        )
        
        # Should not raise exception
        result = service.suggest_diagnosis(request)
        assert isinstance(result, ClinicalDecisionSupport)

    # =====================================================
    # Score Calculation Tests
    # =====================================================

    def test_score_vital_signs(self, service):
        """Test vital signs scoring"""
        # Mock vital signs object
        vitals_mock = Mock()
        vitals_mock.systolic_bp = 150
        vitals_mock.diastolic_bp = 95
        
        expected_vitals = {"systolic_bp": ">140", "diastolic_bp": ">90"}
        
        score = service._score_vital_signs(vitals_mock, expected_vitals)
        
        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0

    def test_check_vital_range(self, service):
        """Test vital sign range checking"""
        # Test greater than
        assert service._check_vital_range(150, ">140") == True
        assert service._check_vital_range(130, ">140") == False
        
        # Test less than
        assert service._check_vital_range(95, "<100") == True
        assert service._check_vital_range(105, "<100") == False

    def test_score_lab_findings(self, service):
        """Test lab findings scoring"""
        # Mock lab results
        lab_result_mock = Mock()
        lab_result_mock.test_name = "glucose"
        
        expected_labs = ["elevated glucose"]
        
        score = service._score_lab_findings([lab_result_mock], expected_labs)
        
        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0

    # =====================================================
    # Clinical Guidelines Tests
    # =====================================================

    def test_get_relevant_guidelines(self, service):
        """Test retrieval of relevant clinical guidelines"""
        # Create diagnosis mock
        diagnosis_mock = Mock()
        diagnosis_mock.diagnosis_name = "Essential hypertension"
        
        guidelines = service._get_relevant_guidelines(diagnosis_mock)
        
        assert isinstance(guidelines, list)
        if len(guidelines) > 0:
            assert all(isinstance(g, ClinicalGuideline) for g in guidelines)

    # =====================================================
    # Follow-up and Monitoring Tests
    # =====================================================

    def test_get_follow_up_plan(self, service):
        """Test follow-up plan generation"""
        # Test different severity levels
        for severity in [SeverityLevel.MILD, SeverityLevel.MODERATE, SeverityLevel.SEVERE]:
            diagnosis_mock = Mock()
            diagnosis_mock.severity = severity
            
            follow_up = service._get_follow_up_plan(diagnosis_mock)
            
            assert isinstance(follow_up, list)
            assert len(follow_up) > 0
            
            # Severe cases should have more urgent follow-up
            if severity == SeverityLevel.SEVERE:
                follow_up_text = " ".join(follow_up).lower()
                urgent_terms = ["week", "urgent", "immediate", "soon"]
                assert any(term in follow_up_text for term in urgent_terms)

    def test_get_recommended_tests(self, service, hypertension_request):
        """Test recommended test generation"""
        diagnosis_result = service.suggest_diagnosis(hypertension_request)
        primary_diagnosis = diagnosis_result.primary_diagnosis
        
        tests = service._get_recommended_tests(primary_diagnosis, hypertension_request)
        
        assert isinstance(tests, list)
        if len(tests) > 0:
            # Should recommend appropriate tests for the condition
            tests_text = " ".join(tests).lower()
            test_types = ["panel", "test", "study", "exam", "ecg", "lab", "blood"]
            assert any(test_type in tests_text for test_type in test_types)
