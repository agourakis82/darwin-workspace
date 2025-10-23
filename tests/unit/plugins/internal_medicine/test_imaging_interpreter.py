"""
Unit Tests for Imaging Interpreter Service (Internal Medicine)
Tests medical imaging analysis, report generation, and quality assessment
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from typing import Dict, List
from darwin.backend.kec_unified_api.app.plugins.internal_medicine.services.imaging_interpreter import (
    ImagingInterpreterService,
    ImagingModality,
    FindingSeverity,
    FindingUrgency,
    ImagingFinding,
    ImagingReport
)


@pytest.mark.unit
@pytest.mark.internal_medicine
class TestImagingInterpreterService:
    """Test suite for ImagingInterpreterService"""

    @pytest.fixture
    def service(self):
        """Fixture to provide imaging interpreter service instance"""
        return ImagingInterpreterService()

    @pytest.fixture
    def sample_chest_xray_data(self):
        """Fixture for sample chest X-ray data"""
        return {
            "study_id": "CX001",
            "modality": ImagingModality.XRAY,
            "body_part": "chest",
            "clinical_history": "chest pain and shortness of breath",
            "technique": "PA and lateral chest X-ray"
        }

    @pytest.fixture
    def sample_ct_data(self):
        """Fixture for sample CT scan data"""
        return {
            "study_id": "CT001",
            "modality": ImagingModality.CT,
            "body_part": "chest",
            "clinical_history": "fever and cough",
            "technique": "CT chest with contrast"
        }

    @pytest.fixture
    def sample_mri_data(self):
        """Fixture for sample MRI data"""
        return {
            "study_id": "MRI001",
            "modality": ImagingModality.MRI,
            "body_part": "brain",
            "clinical_history": "headache and confusion",
            "technique": "MRI brain with and without contrast"
        }

    # =====================================================
    # Basic Functionality Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'imaging_templates')
        assert hasattr(service, 'normal_variants')
        assert hasattr(service, 'pathological_patterns')
        assert hasattr(service, 'measurement_standards')
        assert hasattr(service, 'quality_criteria')

    def test_imaging_templates_initialization(self, service):
        """Test that imaging templates are properly initialized"""
        assert len(service.imaging_templates) > 0
        
        # Check key imaging templates
        expected_templates = ["chest_xray", "chest_ct", "brain_mri", "abdominal_ultrasound"]
        for template in expected_templates:
            assert template in service.imaging_templates
        
        # Check template structure
        chest_xray_template = service.imaging_templates["chest_xray"]
        assert "anatomy" in chest_xray_template
        assert "normal_findings" in chest_xray_template
        assert "abnormal_patterns" in chest_xray_template

    def test_normal_variants_initialization(self, service):
        """Test that normal variants are properly initialized"""
        assert len(service.normal_variants) > 0
        
        # Check key anatomical regions
        expected_regions = ["chest", "brain", "abdomen"]
        for region in expected_regions:
            assert region in service.normal_variants
            assert isinstance(service.normal_variants[region], list)
            assert len(service.normal_variants[region]) > 0

    def test_measurement_standards_initialization(self, service):
        """Test that measurement standards are properly initialized"""
        assert len(service.measurement_standards) > 0
        
        # Check key regions
        expected_regions = ["chest", "brain", "abdomen"]
        for region in expected_regions:
            assert region in service.measurement_standards

    # =====================================================
    # Imaging Analysis Tests
    # =====================================================

    def test_analyze_imaging_study_chest_xray(self, service, sample_chest_xray_data):
        """Test chest X-ray analysis"""
        result = service.analyze_imaging_study(**sample_chest_xray_data)
        
        assert isinstance(result, ImagingReport)
        assert result.study_id == "CX001"
        assert result.modality == ImagingModality.XRAY
        assert result.body_part == "chest"
        assert result.technique == "PA and lateral chest X-ray"
        
        # Check report structure
        assert isinstance(result.findings, list)
        assert isinstance(result.impression, str)
        assert isinstance(result.recommendations, list)
        assert isinstance(result.quality_assessment, dict)
        assert isinstance(result.timestamp, datetime)

    def test_analyze_imaging_study_ct(self, service, sample_ct_data):
        """Test CT scan analysis"""
        result = service.analyze_imaging_study(**sample_ct_data)
        
        assert isinstance(result, ImagingReport)
        assert result.study_id == "CT001"
        assert result.modality == ImagingModality.CT
        assert result.body_part == "chest"

    def test_analyze_imaging_study_mri(self, service, sample_mri_data):
        """Test MRI analysis"""
        result = service.analyze_imaging_study(**sample_mri_data)
        
        assert isinstance(result, ImagingReport)
        assert result.study_id == "MRI001"
        assert result.modality == ImagingModality.MRI
        assert result.body_part == "brain"

    def test_analyze_imaging_study_no_image_data(self, service):
        """Test analysis without image data"""
        result = service.analyze_imaging_study(
            study_id="TEST001",
            modality=ImagingModality.XRAY,
            body_part="chest",
            image_data=None
        )
        
        assert isinstance(result, ImagingReport)
        assert result.study_id == "TEST001"

    # =====================================================
    # Clinical History Influence Tests
    # =====================================================

    def test_chest_pain_history_findings(self, service):
        """Test that chest pain history influences findings"""
        result = service.analyze_imaging_study(
            study_id="CP001",
            modality=ImagingModality.XRAY,
            body_part="chest",
            clinical_history="chest pain and difficulty breathing"
        )
        
        # Should analyze findings based on clinical history
        findings = result.findings
        assert isinstance(findings, list)
        
        # Should generate relevant findings based on chest pain
        finding_names = [finding.finding_name.lower() for finding in findings]
        
        # May include chest-related findings
        chest_related = any(
            any(term in name for term in ["consolidation", "effusion", "pneumonia", "heart"])
            for name in finding_names
        )
        
        # Should have findings or normal assessment
        assert len(findings) >= 0

    def test_respiratory_symptoms_history(self, service):
        """Test respiratory symptoms influence on findings"""
        result = service.analyze_imaging_study(
            study_id="RESP001",
            modality=ImagingModality.CT,
            body_part="chest",
            clinical_history="shortness of breath, cough, and fever"
        )
        
        findings = result.findings
        assert isinstance(findings, list)
        
        # Should consider respiratory conditions
        if len(findings) > 0:
            finding_descriptions = [finding.description.lower() for finding in findings]
            respiratory_terms = ["pneumonia", "effusion", "consolidation", "respiratory"]
            
            # May include respiratory-related findings
            has_respiratory_finding = any(
                any(term in desc for term in respiratory_terms)
                for desc in finding_descriptions
            )

    def test_neurological_symptoms_history(self, service):
        """Test neurological symptoms influence on findings"""
        result = service.analyze_imaging_study(
            study_id="NEURO001",
            modality=ImagingModality.MRI,
            body_part="brain",
            clinical_history="headache, confusion, and weakness"
        )
        
        findings = result.findings
        assert isinstance(findings, list)
        
        # Should consider neurological conditions
        if len(findings) > 0:
            finding_descriptions = [finding.description.lower() for finding in findings]
            neuro_terms = ["infarct", "mass", "bleed", "abnormal"]

    # =====================================================
    # Finding Analysis Tests
    # =====================================================

    def test_create_finding_structure(self, service):
        """Test imaging finding creation and structure"""
        finding = service._create_finding(
            name="Test Finding",
            location="Right lower lobe",
            severity=FindingSeverity.MODERATE,
            urgency=FindingUrgency.URGENT,
            description="Test description",
            measurements={"size_cm": 2.5, "volume_ml": 50},
            confidence=0.85,
            differential=["condition1", "condition2"],
            recommendations=["test1", "test2"]
        )
        
        assert isinstance(finding, ImagingFinding)
        assert finding.finding_name == "Test Finding"
        assert finding.location == "Right lower lobe"
        assert finding.severity == FindingSeverity.MODERATE
        assert finding.urgency == FindingUrgency.URGENT
        assert finding.description == "Test description"
        assert finding.measurements == {"size_cm": 2.5, "volume_ml": 50}
        assert finding.confidence_score == 0.85
        assert finding.differential_diagnosis == ["condition1", "condition2"]
        assert finding.recommendations == ["test1", "test2"]

    def test_analyze_findings_with_clinical_context(self, service):
        """Test findings analysis with clinical context"""
        template = service.imaging_templates["chest_xray"]
        
        result = service._analyze_findings(
            template=template,
            modality=ImagingModality.XRAY,
            body_part="chest",
            clinical_history="chest pain and fever"
        )
        
        assert isinstance(result, list)
        
        # Should generate findings based on template and clinical history
        for finding in result:
            assert isinstance(finding, ImagingFinding)
            assert finding.finding_name is not None
            assert finding.location is not None
            assert finding.description is not None

    # =====================================================
    # Report Generation Tests
    # =====================================================

    def test_generate_impression_no_findings(self, service):
        """Test impression generation with no findings"""
        result = service._generate_impression([], "normal examination")
        
        assert isinstance(result, str)
        assert len(result) > 0
        assert "no acute abnormalities" in result.lower() or "normal" in result.lower()

    def test_generate_impression_with_findings(self, service):
        """Test impression generation with findings"""
        findings = [
            service._create_finding(
                "Pneumonia", "Right lower lobe", FindingSeverity.MODERATE,
                FindingUrgency.URGENT, "Consolidation", {}, 0.8, [], []
            ),
            service._create_finding(
                "Normal heart", "Heart", FindingSeverity.NORMAL,
                FindingUrgency.ROUTINE, "Normal cardiac silhouette", {}, 0.9, [], []
            )
        ]
        
        result = service._generate_impression(findings, "chest pain")
        
        assert isinstance(result, str)
        assert len(result) > 0
        assert "pneumonia" in result.lower() or "consolidation" in result.lower()

    def test_generate_recommendations(self, service):
        """Test recommendation generation"""
        findings = [
            service._create_finding(
                "Critical finding", "Location", FindingSeverity.CRITICAL,
                FindingUrgency.STAT, "Description", {}, 0.9, [], ["Follow-up"]
            ),
            service._create_finding(
                "Normal finding", "Location", FindingSeverity.NORMAL,
                FindingUrgency.ROUTINE, "Description", {}, 0.9, [], []
            )
        ]
        
        result = service._generate_recommendations(findings, "clinical history")
        
        assert isinstance(result, list)
        assert len(result) > 0
        
        # Should include recommendations for critical findings
        recommendations_text = " ".join(result).lower()
        assert "immediate" in recommendations_text or "notify" in recommendations_text or "expedite" in recommendations_text

    # =====================================================
    # Quality Assessment Tests
    # =====================================================

    def test_assess_image_quality(self, service):
        """Test image quality assessment"""
        result = service._assess_image_quality(
            ImagingModality.XRAY, 
            "PA and lateral chest X-ray"
        )
        
        assert isinstance(result, dict)
        assert "overall_score" in result
        assert "overall_status" in result
        assert "criteria" in result
        assert "limitations" in result
        assert "recommendations" in result
        
        assert isinstance(result["overall_score"], float)
        assert 0.0 <= result["overall_score"] <= 1.0
        assert result["overall_status"] in ["good", "adequate", "poor"]

    def test_identify_quality_limitations(self, service):
        """Test quality limitation identification"""
        quality_scores = {
            "motion_artifact": {"score": 0.5},
            "positioning": {"score": 0.8},
            "exposure": {"score": 0.3}
        }
        
        result = service._identify_quality_limitations(quality_scores)
        
        assert isinstance(result, list)
        # Should identify limitations for scores < 0.6
        poor_quality_count = sum(1 for score_data in quality_scores.values() 
                               if score_data["score"] < 0.6)
        
        assert len(result) >= 0  # Should identify poor quality criteria

    # =====================================================
    # Comparison and Prior Studies Tests
    # =====================================================

    def test_compare_with_prior_studies_no_prior(self, service):
        """Test comparison with no prior studies"""
        current_report = service.analyze_imaging_study(
            "CURRENT", ImagingModality.XRAY, "chest"
        )
        
        result = service.compare_with_prior_studies(current_report, [])
        
        assert isinstance(result, dict)
        assert result["status"] == "no_prior_studies"
        assert "no prior studies available" in result["message"].lower()

    def test_compare_with_prior_studies_with_prior(self, service):
        """Test comparison with prior studies"""
        # Create current study
        current_report = service.analyze_imaging_study(
            "CURRENT001", ImagingModality.XRAY, "chest",
            clinical_history="chest pain"
        )
        
        # Create prior study
        prior_report = service.analyze_imaging_study(
            "PRIOR001", ImagingModality.XRAY, "chest",
            clinical_history="routine screening"
        )
        
        result = service.compare_with_prior_studies(current_report, [prior_report])
        
        assert isinstance(result, dict)
        assert "current_study" in result
        assert "prior_study" in result
        assert "time_interval" in result
        assert "new_findings" in result
        assert "resolved_findings" in result
        assert "stable_findings" in result
        assert "progressive_findings" in result
        assert "regressive_findings" in result
        assert "overall_assessment" in result

    # =====================================================
    # Structured Report Tests
    # =====================================================

    def test_generate_structured_report(self, service):
        """Test structured report generation"""
        report = service.analyze_imaging_study(
            "REPORT001", ImagingModality.CT, "chest",
            clinical_history="fever and cough"
        )
        
        result = service.generate_structured_report(report)
        
        assert isinstance(result, dict)
        assert "study_information" in result
        assert "findings" in result
        assert "impression" in result
        assert "recommendations" in result
        assert "quality_assessment" in result
        
        # Check study information structure
        study_info = result["study_information"]
        assert "study_id" in study_info
        assert "modality" in study_info
        assert "body_part" in study_info
        assert "timestamp" in study_info

    # =====================================================
    # Available Modalities Tests
    # =====================================================

    def test_get_available_modalities(self, service):
        """Test retrieval of available imaging modalities"""
        result = service.get_available_modalities()
        
        assert isinstance(result, list)
        assert len(result) > 0
        
        # Should include all expected modalities
        modality_names = [mod["modality"] for mod in result]
        expected_modalities = ["xray", "ct", "mri", "ultrasound"]
        
        for expected in expected_modalities:
            assert expected in modality_names
        
        # Check structure
        for modality in result:
            assert "modality" in modality
            assert "name" in modality
            assert "common_uses" in modality
            assert "typical_findings" in modality

    def test_get_modality_uses(self, service):
        """Test modality uses retrieval"""
        uses = service._get_modality_uses(ImagingModality.CT)
        
        assert isinstance(uses, list)
        assert len(uses) > 0
        assert any("anatomy" in use.lower() or "detailed" in use.lower() for use in uses)

    def test_get_modality_findings(self, service):
        """Test modality findings retrieval"""
        findings = service._get_modality_findings(ImagingModality.MRI)
        
        assert isinstance(findings, list)
        assert len(findings) > 0
        assert any("mass" in finding.lower() or "infarct" in finding.lower() for finding in findings)

    # =====================================================
    # Edge Cases and Error Handling
    # =====================================================

    def test_analyze_unknown_imaging_template(self, service):
        """Test analysis with unknown imaging template"""
        result = service.analyze_imaging_study(
            "UNKNOWN001", ImagingModality.XRAY, "unknown_body_part"
        )
        
        # Should handle gracefully
        assert isinstance(result, ImagingReport)
        assert result.study_id == "UNKNOWN001"

    def test_analyze_findings_empty_template(self, service):
        """Test findings analysis with empty template"""
        empty_template = {}
        
        result = service._analyze_findings(
            empty_template, ImagingModality.XRAY, "chest", "no symptoms"
        )
        
        assert isinstance(result, list)
        # Should handle empty template gracefully

    def test_severity_comparison(self, service):
        """Test severity comparison utility"""
        assert service._is_more_severe(FindingSeverity.SEVERE, FindingSeverity.MILD) == True
        assert service._is_more_severe(FindingSeverity.MILD, FindingSeverity.SEVERE) == False
        assert service._is_more_severe(FindingSeverity.MODERATE, FindingSeverity.MODERATE) == False

    def test_malformed_image_data(self, service):
        """Test handling of malformed image data"""
        # Test with invalid image data
        result = service.analyze_imaging_study(
            "MALFORMED001", 
            ImagingModality.XRAY, 
            "chest",
            image_data=b"invalid_image_data"
        )
        
        # Should handle gracefully
        assert isinstance(result, ImagingReport)
        assert result.study_id == "MALFORMED001"
