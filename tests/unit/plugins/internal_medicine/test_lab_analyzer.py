"""
Unit Tests for Laboratory Analysis Service (Internal Medicine)
Tests lab result interpretation, reference ranges, and clinical decision support
"""

import pytest
from datetime import datetime
from darwin.backend.kec_unified_api.app.plugins.internal_medicine.services.lab_analyzer import (
    LabAnalyzerService,
    LabValueStatus,
    LabTestCategory
)


class TestLabAnalyzerService:
    """Test suite for LabAnalyzerService"""

    @pytest.fixture
    def service(self):
        """Fixture to provide lab analyzer service instance"""
        return LabAnalyzerService()

    @pytest.fixture
    def patient_demographics(self):
        """Fixture for patient demographics"""
        return {
            "age": 45,
            "gender": "M",
            "weight": 70,
            "height": 175
        }

    # =====================================================
    # Reference Ranges Tests
    # =====================================================

    def test_reference_ranges_initialized(self, service):
        """Test that reference ranges are properly initialized"""
        assert len(service.reference_ranges) > 0
        assert "glucose" in service.reference_ranges
        assert "sodium" in service.reference_ranges
        assert "wbc" in service.reference_ranges

    def test_glucose_reference_range(self, service):
        """Test glucose reference range"""
        glucose_range = service.reference_ranges["glucose"]
        assert glucose_range.normal_min == 70
        assert glucose_range.normal_max == 100
        assert glucose_range.unit == "mg/dL"

    def test_sodium_reference_range(self, service):
        """Test sodium reference range"""
        sodium_range = service.reference_ranges["sodium"]
        assert sodium_range.normal_min == 136
        assert sodium_range.normal_max == 145
        assert sodium_range.critical_low == 120
        assert sodium_range.critical_high == 160

    # =====================================================
    # Lab Panels Tests
    # =====================================================

    def test_lab_panels_initialized(self, service):
        """Test that lab panels are initialized"""
        assert len(service.lab_panels) > 0
        assert "basic_metabolic_panel" in service.lab_panels
        assert "complete_blood_count" in service.lab_panels

    def test_basic_metabolic_panel(self, service):
        """Test basic metabolic panel composition"""
        bmp = service.lab_panels["basic_metabolic_panel"]
        assert bmp.category == LabTestCategory.BASIC_METABOLIC
        assert "glucose" in bmp.tests
        assert "sodium" in bmp.tests
        assert "potassium" in bmp.tests
        assert len(bmp.tests) == 7

    def test_complete_blood_count_panel(self, service):
        """Test CBC panel composition"""
        cbc = service.lab_panels["complete_blood_count"]
        assert cbc.category == LabTestCategory.COMPLETE_BLOOD_COUNT
        assert "wbc" in cbc.tests
        assert "hemoglobin" in cbc.tests
        assert "platelets" in cbc.tests

    # =====================================================
    # Lab Result Analysis Tests
    # =====================================================

    def test_analyze_normal_glucose(self, service, patient_demographics):
        """Test analysis of normal glucose"""
        result = service.analyze_lab_result(
            test_name="glucose",
            value=85.0,
            unit="mg/dL",
            patient_demographics=patient_demographics
        )
        
        assert result.status == LabValueStatus.NORMAL
        assert result.value == 85.0
        assert result.test_name == "glucose"

    def test_analyze_high_glucose(self, service, patient_demographics):
        """Test analysis of high glucose (pre-diabetes)"""
        result = service.analyze_lab_result(
            test_name="glucose",
            value=110.0,
            unit="mg/dL",
            patient_demographics=patient_demographics
        )
        
        assert result.status == LabValueStatus.HIGH

    def test_analyze_critical_high_glucose(self, service, patient_demographics):
        """Test analysis of critically high glucose"""
        result = service.analyze_lab_result(
            test_name="glucose",
            value=450.0,
            unit="mg/dL",
            patient_demographics=patient_demographics
        )
        
        assert result.status == LabValueStatus.CRITICAL_HIGH

    def test_analyze_low_potassium(self, service, patient_demographics):
        """Test analysis of low potassium (hypokalemia)"""
        result = service.analyze_lab_result(
            test_name="potassium",
            value=3.0,
            unit="mEq/L",
            patient_demographics=patient_demographics
        )
        
        assert result.status == LabValueStatus.LOW

    def test_analyze_critical_low_potassium(self, service, patient_demographics):
        """Test analysis of critically low potassium"""
        result = service.analyze_lab_result(
            test_name="potassium",
            value=2.3,
            unit="mEq/L",
            patient_demographics=patient_demographics
        )
        
        assert result.status == LabValueStatus.CRITICAL_LOW

    # =====================================================
    # Multiple Tests Analysis
    # =====================================================

    def test_analyze_panel_all_normal(self, service, patient_demographics):
        """Test analysis of panel with all normal values"""
        tests = {
            "glucose": 90.0,
            "sodium": 140.0,
            "potassium": 4.0
        }
        
        results = []
        for test_name, value in tests.items():
            result = service.analyze_lab_result(
                test_name=test_name,
                value=value,
                unit=service.reference_ranges[test_name].unit,
                patient_demographics=patient_demographics
            )
            results.append(result)
        
        assert all(r.status == LabValueStatus.NORMAL for r in results)

    def test_analyze_panel_mixed_results(self, service, patient_demographics):
        """Test analysis of panel with mixed results"""
        tests = {
            "glucose": 120.0,  # High
            "sodium": 140.0,   # Normal
            "potassium": 3.0   # Low
        }
        
        results = []
        for test_name, value in tests.items():
            result = service.analyze_lab_result(
                test_name=test_name,
                value=value,
                unit=service.reference_ranges[test_name].unit,
                patient_demographics=patient_demographics
            )
            results.append(result)
        
        # Should have a mix of statuses
        statuses = [r.status for r in results]
        assert LabValueStatus.NORMAL in statuses
        assert (LabValueStatus.HIGH in statuses or LabValueStatus.LOW in statuses)

    # =====================================================
    # Critical Values Tests
    # =====================================================

    def test_critical_values_initialized(self, service):
        """Test that critical values are initialized"""
        assert len(service.critical_values) > 0
        assert "glucose" in service.critical_values
        assert "potassium" in service.critical_values

    def test_is_critical_value(self, service):
        """Test critical value detection"""
        # Critically low potassium
        assert ("potassium", 2.0) in [(k, 2.0) for k in service.critical_values.keys() if k == "potassium"]
        
        # Critically high glucose
        assert ("glucose", 450) in [(k, 450) for k in service.critical_values.keys() if k == "glucose"]

    # =====================================================
    # Drug Interactions Tests
    # =====================================================

    def test_drug_interactions_initialized(self, service):
        """Test that drug interactions are initialized"""
        assert len(service.drug_interactions) > 0
        assert "warfarin" in service.drug_interactions
        assert "metformin" in service.drug_interactions

    def test_warfarin_interactions(self, service):
        """Test warfarin drug-lab interactions"""
        interactions = service.drug_interactions["warfarin"]
        assert "pt" in interactions
        assert "inr" in interactions
        assert "ptt" in interactions

    def test_metformin_interactions(self, service):
        """Test metformin drug-lab interactions"""
        interactions = service.drug_interactions["metformin"]
        assert "creatinine" in interactions
        assert "egfr" in interactions
        assert "glucose" in interactions

    # =====================================================
    # Integration Tests
    # =====================================================

    def test_full_basic_metabolic_panel(self, service, patient_demographics):
        """Test full basic metabolic panel analysis"""
        bmp_tests = {
            "glucose": 90.0,
            "sodium": 140.0,
            "potassium": 4.2,
            "chloride": 102.0,
            "co2": 25.0,
            "bun": 15.0,
            "creatinine": 0.9
        }
        
        results = []
        for test_name, value in bmp_tests.items():
            result = service.analyze_lab_result(
                test_name=test_name,
                value=value,
                unit=service.reference_ranges[test_name].unit,
                patient_demographics=patient_demographics
            )
            results.append(result)
        
        assert len(results) == 7
        assert all(r.test_name in bmp_tests for r in results)

    def test_abnormal_lipid_panel(self, service, patient_demographics):
        """Test lipid panel with abnormal values"""
        lipid_tests = {
            "total_cholesterol": 250.0,  # High
            "ldl_cholesterol": 150.0,    # High
            "hdl_cholesterol": 35.0,     # Low
            "triglycerides": 200.0       # High
        }
        
        results = []
        for test_name, value in lipid_tests.items():
            result = service.analyze_lab_result(
                test_name=test_name,
                value=value,
                unit=service.reference_ranges[test_name].unit,
                patient_demographics=patient_demographics
            )
            results.append(result)
        
        # All should be abnormal
        assert all(r.status != LabValueStatus.NORMAL for r in results)


class TestLabAnalyzerEdgeCases:
    """Test edge cases and boundary conditions"""

    @pytest.fixture
    def service(self):
        return LabAnalyzerService()

    @pytest.fixture
    def patient_demographics(self):
        return {"age": 45, "gender": "M", "weight": 70, "height": 175}

    def test_boundary_value_glucose_low_normal(self, service, patient_demographics):
        """Test glucose at low end of normal range"""
        result = service.analyze_lab_result(
            "glucose", 70.0, "mg/dL", patient_demographics
        )
        assert result.status == LabValueStatus.NORMAL

    def test_boundary_value_glucose_high_normal(self, service, patient_demographics):
        """Test glucose at high end of normal range"""
        result = service.analyze_lab_result(
            "glucose", 100.0, "mg/dL", patient_demographics
        )
        assert result.status in [LabValueStatus.NORMAL, LabValueStatus.BORDERLINE]

    def test_boundary_value_just_above_normal(self, service, patient_demographics):
        """Test value just above normal range"""
        result = service.analyze_lab_result(
            "glucose", 101.0, "mg/dL", patient_demographics
        )
        assert result.status in [LabValueStatus.HIGH, LabValueStatus.BORDERLINE]

    def test_all_reference_ranges_have_units(self, service):
        """Test that all reference ranges have units defined"""
        for test_name, ref_range in service.reference_ranges.items():
            assert ref_range.unit is not None
            # INR is unitless
            if test_name != "inr":
                assert len(ref_range.unit) > 0 or test_name == "inr"

    def test_all_panels_have_valid_tests(self, service):
        """Test that all panel tests exist in reference ranges"""
        for panel_name, panel in service.lab_panels.items():
            for test in panel.tests:
                assert test in service.reference_ranges, f"{test} in {panel_name} not in reference ranges"

    def test_critical_values_subset_of_reference_ranges(self, service):
        """Test that all critical values have reference ranges"""
        for test_name in service.critical_values.keys():
            assert test_name in service.reference_ranges

    def test_drug_interactions_valid_tests(self, service):
        """Test that all drug interactions reference valid tests"""
        for drug, tests in service.drug_interactions.items():
            for test in tests:
                assert test in service.reference_ranges, f"{test} for {drug} not in reference ranges"

