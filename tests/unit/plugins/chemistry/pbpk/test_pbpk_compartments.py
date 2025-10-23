"""
Unit Tests for PBPK Compartment Models
Tests tissue compartments and multi-compartment PBPK models
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.chemistry.services.pbpk.pbpk_compartments import (
    TissueCompartment,
    CompartmentModel
)


class TestTissueCompartment:
    """Test suite for TissueCompartment dataclass"""

    def test_tissue_compartment_creation(self):
        """Test creating a tissue compartment"""
        liver = TissueCompartment(
            name="liver",
            volume=1.8,  # L
            blood_flow=90.0,  # L/h
            partition_coefficient=2.0
        )
        
        assert liver.name == "liver"
        assert liver.volume == 1.8
        assert liver.blood_flow == 90.0
        assert liver.partition_coefficient == 2.0
        assert liver.permeability == 1.0  # Default

    def test_tissue_compartment_with_permeability(self):
        """Test creating compartment with custom permeability"""
        kidney = TissueCompartment(
            name="kidney",
            volume=0.3,
            blood_flow=60.0,
            partition_coefficient=1.2,
            permeability=0.9
        )
        
        assert kidney.permeability == 0.9

    def test_tissue_compartment_validation_positive_volume(self):
        """Test that volume must be positive"""
        with pytest.raises(ValueError, match="Volume must be positive"):
            TissueCompartment(
                name="test",
                volume=0.0,
                blood_flow=10.0,
                partition_coefficient=1.0
            )
        
        with pytest.raises(ValueError, match="Volume must be positive"):
            TissueCompartment(
                name="test",
                volume=-1.0,
                blood_flow=10.0,
                partition_coefficient=1.0
            )

    def test_tissue_compartment_validation_non_negative_blood_flow(self):
        """Test that blood flow cannot be negative"""
        with pytest.raises(ValueError, match="Blood flow cannot be negative"):
            TissueCompartment(
                name="test",
                volume=1.0,
                blood_flow=-5.0,
                partition_coefficient=1.0
            )

    def test_tissue_compartment_zero_blood_flow(self):
        """Test that zero blood flow is allowed (e.g., avascular tissue)"""
        avascular = TissueCompartment(
            name="avascular",
            volume=0.5,
            blood_flow=0.0,  # No blood flow
            partition_coefficient=1.0
        )
        
        assert avascular.blood_flow == 0.0


class TestCompartmentModelTwoCompartment:
    """Test suite for 2-compartment model"""

    def test_two_compartment_creation(self):
        """Test creating 2-compartment model"""
        model = CompartmentModel(model_type="two_compartment", body_weight=70.0)
        
        assert model.model_type == "two_compartment"
        assert model.body_weight == 70.0
        assert len(model.compartments) == 2

    def test_two_compartment_has_required_compartments(self):
        """Test that 2-compartment model has central and peripheral"""
        model = CompartmentModel(model_type="two_compartment")
        
        assert "central" in model.compartments
        assert "peripheral" in model.compartments

    def test_two_compartment_volumes(self):
        """Test 2-compartment volumes are correct"""
        model = CompartmentModel(model_type="two_compartment", body_weight=70.0)
        
        # Central compartment ~10% BW
        assert model.compartments["central"].volume == pytest.approx(7.0, rel=0.1)
        
        # Peripheral compartment ~30% BW
        assert model.compartments["peripheral"].volume == pytest.approx(21.0, rel=0.1)

    def test_two_compartment_different_body_weight(self):
        """Test 2-compartment model with different body weight"""
        model = CompartmentModel(model_type="two_compartment", body_weight=80.0)
        
        # Volumes should scale with body weight
        assert model.compartments["central"].volume == pytest.approx(8.0, rel=0.1)
        assert model.compartments["peripheral"].volume == pytest.approx(24.0, rel=0.1)


class TestCompartmentModelMinimalPBPK:
    """Test suite for minimal PBPK model"""

    def test_minimal_pbpk_creation(self):
        """Test creating minimal PBPK model"""
        model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
        
        assert model.model_type == "minimal_pbpk"
        assert len(model.compartments) == 5

    def test_minimal_pbpk_has_required_compartments(self):
        """Test that minimal PBPK has all required compartments"""
        model = CompartmentModel(model_type="minimal_pbpk")
        
        required = ["arterial_blood", "venous_blood", "liver", "kidney", "rest_of_body"]
        for comp_name in required:
            assert comp_name in model.compartments

    def test_minimal_pbpk_liver_compartment(self):
        """Test liver compartment properties"""
        model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
        liver = model.compartments["liver"]
        
        # Liver is ~2.6% BW
        expected_volume = 0.026 * 70.0
        assert liver.volume == pytest.approx(expected_volume, rel=0.01)
        
        # Liver receives ~25% of cardiac output
        assert liver.blood_flow > 0
        
        # Liver has high permeability
        assert liver.permeability > 0.5

    def test_minimal_pbpk_kidney_compartment(self):
        """Test kidney compartment properties"""
        model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
        kidney = model.compartments["kidney"]
        
        # Kidney is ~0.4% BW
        expected_volume = 0.004 * 70.0
        assert kidney.volume == pytest.approx(expected_volume, rel=0.01)
        
        # Kidney receives ~19% of cardiac output
        assert kidney.blood_flow > 0

    def test_minimal_pbpk_cardiac_output(self):
        """Test that cardiac output is physiologically realistic"""
        model = CompartmentModel(model_type="minimal_pbpk")
        
        # Cardiac output ~5 L/min = 300 L/h
        co = model.compartments["arterial_blood"].blood_flow
        assert 250 < co < 350  # Reasonable range


class TestCompartmentModelFullPBPK:
    """Test suite for full PBPK model"""

    def test_full_pbpk_creation(self):
        """Test creating full PBPK model"""
        model = CompartmentModel(model_type="full_pbpk", body_weight=70.0)
        
        assert model.model_type == "full_pbpk"
        assert len(model.compartments) == 14

    def test_full_pbpk_has_all_tissues(self):
        """Test that full PBPK has all major tissues"""
        model = CompartmentModel(model_type="full_pbpk")
        
        expected_tissues = [
            "arterial_blood", "venous_blood",
            "adipose", "bone", "brain", "gut",
            "heart", "kidney", "liver", "lung",
            "muscle", "skin", "spleen", "rest"
        ]
        
        for tissue in expected_tissues:
            assert tissue in model.compartments

    def test_full_pbpk_brain_compartment(self):
        """Test brain compartment properties"""
        model = CompartmentModel(model_type="full_pbpk", body_weight=70.0)
        brain = model.compartments["brain"]
        
        # Brain is ~2% BW (~1.4 L)
        expected_volume = 0.02 * 70.0
        assert brain.volume == pytest.approx(expected_volume, rel=0.01)
        
        # Brain receives ~12% of cardiac output
        assert brain.blood_flow > 0

    def test_full_pbpk_adipose_compartment(self):
        """Test adipose (fat) compartment properties"""
        model = CompartmentModel(model_type="full_pbpk", body_weight=70.0)
        adipose = model.compartments["adipose"]
        
        # Adipose is ~21.4% BW (largest tissue)
        expected_volume = 0.214 * 70.0
        assert adipose.volume == pytest.approx(expected_volume, rel=0.01)
        
        # Adipose has low blood flow (~5% of CO)
        assert adipose.blood_flow > 0

    def test_full_pbpk_muscle_compartment(self):
        """Test muscle compartment properties"""
        model = CompartmentModel(model_type="full_pbpk", body_weight=70.0)
        muscle = model.compartments["muscle"]
        
        # Muscle is ~40% BW (large compartment)
        expected_volume = 0.4 * 70.0
        assert muscle.volume == pytest.approx(expected_volume, rel=0.01)

    def test_full_pbpk_lung_compartment(self):
        """Test lung compartment (receives entire cardiac output)"""
        model = CompartmentModel(model_type="full_pbpk")
        lung = model.compartments["lung"]
        
        # Lung receives 100% of venous return
        co = model.compartments["arterial_blood"].blood_flow
        assert lung.blood_flow == pytest.approx(co, rel=0.01)


class TestCompartmentModelMethods:
    """Test suite for CompartmentModel methods"""

    def test_update_partition_coefficients(self):
        """Test updating partition coefficients"""
        model = CompartmentModel(model_type="minimal_pbpk")
        
        new_kp = {
            "liver": 3.5,
            "kidney": 1.8
        }
        
        model.update_partition_coefficients(new_kp)
        
        assert model.compartments["liver"].partition_coefficient == 3.5
        assert model.compartments["kidney"].partition_coefficient == 1.8

    def test_update_partition_coefficients_partial(self):
        """Test updating only some partition coefficients"""
        model = CompartmentModel(model_type="minimal_pbpk")
        
        original_kidney_kp = model.compartments["kidney"].partition_coefficient
        
        # Update only liver
        model.update_partition_coefficients({"liver": 4.0})
        
        assert model.compartments["liver"].partition_coefficient == 4.0
        # Kidney should remain unchanged
        assert model.compartments["kidney"].partition_coefficient == original_kidney_kp

    def test_get_compartment_names(self):
        """Test getting list of compartment names"""
        model = CompartmentModel(model_type="two_compartment")
        
        names = list(model.compartments.keys())
        
        assert "central" in names
        assert "peripheral" in names
        assert len(names) == 2

    def test_get_total_volume(self):
        """Test calculating total model volume"""
        model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
        
        total_volume = model.get_total_volume()
        
        # Total should be close to body weight (assuming density ~1 kg/L)
        assert 50 < total_volume < 80

    def test_invalid_model_type(self):
        """Test that invalid model type raises error"""
        with pytest.raises(ValueError, match="Unknown model type"):
            CompartmentModel(model_type="invalid_model")


class TestCompartmentModelPhysiologicalRealism:
    """Test physiological realism of compartment models"""

    def test_blood_volume_realistic(self):
        """Test that total blood volume is realistic (~8% BW)"""
        model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
        
        blood_volume = (
            model.compartments["arterial_blood"].volume +
            model.compartments["venous_blood"].volume
        )
        
        # Blood volume should be ~5-6 L for 70 kg adult
        assert 4.0 < blood_volume < 7.0

    def test_liver_kidney_relationship(self):
        """Test that liver volume > kidney volume (physiologically correct)"""
        model = CompartmentModel(model_type="full_pbpk")
        
        liver_vol = model.compartments["liver"].volume
        kidney_vol = model.compartments["kidney"].volume
        
        assert liver_vol > kidney_vol

    def test_muscle_largest_tissue(self):
        """Test that muscle is largest tissue compartment"""
        model = CompartmentModel(model_type="full_pbpk")
        
        muscle_vol = model.compartments["muscle"].volume
        
        # Muscle should be larger than other tissues (except possibly adipose)
        for name, comp in model.compartments.items():
            if name not in ["muscle", "adipose", "arterial_blood", "venous_blood", "rest"]:
                assert muscle_vol > comp.volume

    def test_brain_blood_flow_high(self):
        """Test that brain has high blood flow relative to volume"""
        model = CompartmentModel(model_type="full_pbpk")
        
        brain = model.compartments["brain"]
        adipose = model.compartments["adipose"]
        
        # Brain should have higher flow:volume ratio than adipose
        brain_ratio = brain.blood_flow / brain.volume
        adipose_ratio = adipose.blood_flow / adipose.volume
        
        assert brain_ratio > adipose_ratio

    def test_scaling_with_body_weight(self):
        """Test that volumes scale proportionally with body weight"""
        model_70 = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
        model_80 = CompartmentModel(model_type="minimal_pbpk", body_weight=80.0)
        
        # Liver volume should scale with body weight
        liver_70 = model_70.compartments["liver"].volume
        liver_80 = model_80.compartments["liver"].volume
        
        ratio = liver_80 / liver_70
        expected_ratio = 80.0 / 70.0
        
        assert ratio == pytest.approx(expected_ratio, rel=0.01)


class TestCompartmentModelIntegration:
    """Integration tests for compartment models"""

    def test_all_model_types_valid(self):
        """Test that all model types can be created"""
        model_types = ["two_compartment", "minimal_pbpk", "full_pbpk"]
        
        for model_type in model_types:
            model = CompartmentModel(model_type=model_type)
            assert len(model.compartments) > 0
            assert all(isinstance(comp, TissueCompartment) 
                      for comp in model.compartments.values())

    def test_pediatric_scaling(self):
        """Test model with pediatric body weight"""
        # 10 year old child (~30 kg)
        model_child = CompartmentModel(model_type="minimal_pbpk", body_weight=30.0)
        
        # Volumes should be proportionally smaller
        assert model_child.get_total_volume() < 50

    def test_obese_patient_scaling(self):
        """Test model with obese patient"""
        # Obese patient (120 kg)
        model_obese = CompartmentModel(model_type="full_pbpk", body_weight=120.0)
        
        # Adipose tissue should be large
        adipose_vol = model_obese.compartments["adipose"].volume
        assert adipose_vol > 20  # >20 L

