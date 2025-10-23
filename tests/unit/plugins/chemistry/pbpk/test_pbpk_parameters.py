"""
Unit Tests for PBPK Parameters and Data Classes
Tests validation and initialization of PBPK model parameters
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.chemistry.services.pbpk.pbpk_simulator import (
    DoseRegimen,
    PBPKParameters
)


class TestDoseRegimen:
    """Test suite for DoseRegimen dataclass"""

    def test_dose_regimen_creation_default(self):
        """Test creating dose regimen with defaults"""
        regimen = DoseRegimen(dose=100.0)
        
        assert regimen.dose == 100.0
        assert regimen.route == "oral"
        assert regimen.interval == 0.0
        assert regimen.n_doses == 1
        assert regimen.infusion_duration == 0.0
        assert regimen.bioavailability == 1.0
        assert regimen.absorption_rate == 1.0

    def test_dose_regimen_iv_bolus(self):
        """Test IV bolus dose regimen"""
        regimen = DoseRegimen(
            dose=50.0,
            route="iv",
            bioavailability=1.0
        )
        
        assert regimen.dose == 50.0
        assert regimen.route == "iv"
        assert regimen.infusion_duration == 0.0

    def test_dose_regimen_iv_infusion(self):
        """Test IV infusion dose regimen"""
        regimen = DoseRegimen(
            dose=200.0,
            route="iv",
            infusion_duration=2.0
        )
        
        assert regimen.dose == 200.0
        assert regimen.infusion_duration == 2.0

    def test_dose_regimen_oral(self):
        """Test oral dose regimen"""
        regimen = DoseRegimen(
            dose=100.0,
            route="oral",
            bioavailability=0.7,
            absorption_rate=0.5
        )
        
        assert regimen.route == "oral"
        assert regimen.bioavailability == 0.7
        assert regimen.absorption_rate == 0.5

    def test_dose_regimen_multiple_doses(self):
        """Test multiple dose regimen"""
        regimen = DoseRegimen(
            dose=50.0,
            interval=12.0,  # q12h
            n_doses=3
        )
        
        assert regimen.n_doses == 3
        assert regimen.interval == 12.0

    def test_dose_regimen_dermal(self):
        """Test dermal route"""
        regimen = DoseRegimen(
            dose=25.0,
            route="dermal",
            bioavailability=0.3
        )
        
        assert regimen.route == "dermal"

    def test_dose_regimen_inhalation(self):
        """Test inhalation route"""
        regimen = DoseRegimen(
            dose=10.0,
            route="inhalation",
            bioavailability=0.8
        )
        
        assert regimen.route == "inhalation"


class TestPBPKParameters:
    """Test suite for PBPKParameters dataclass"""

    def test_pbpk_parameters_minimal(self):
        """Test creating PBPK parameters with minimal required fields"""
        params = PBPKParameters(
            molecular_weight=250.0,
            logp=2.5
        )
        
        assert params.molecular_weight == 250.0
        assert params.logp == 2.5
        assert params.fu_plasma == 1.0  # Default
        assert params.blood_plasma_ratio == 1.0
        assert params.clearance_hepatic == 0.0
        assert params.clearance_renal == 0.0

    def test_pbpk_parameters_full(self):
        """Test creating PBPK parameters with all fields"""
        partition_coeffs = {
            "liver": 2.0,
            "kidney": 1.5,
            "muscle": 0.8,
            "fat": 5.0
        }
        
        params = PBPKParameters(
            molecular_weight=300.0,
            logp=3.0,
            fu_plasma=0.5,
            blood_plasma_ratio=1.2,
            clearance_hepatic=10.0,
            clearance_renal=2.0,
            partition_coefficients=partition_coeffs,
            permeability=0.8
        )
        
        assert params.molecular_weight == 300.0
        assert params.logp == 3.0
        assert params.fu_plasma == 0.5
        assert params.blood_plasma_ratio == 1.2
        assert params.clearance_hepatic == 10.0
        assert params.clearance_renal == 2.0
        assert params.partition_coefficients == partition_coeffs
        assert params.permeability == 0.8

    def test_pbpk_parameters_validation_molecular_weight_positive(self):
        """Test that molecular weight must be positive"""
        with pytest.raises(ValueError, match="molecular_weight must be positive"):
            PBPKParameters(molecular_weight=0.0, logp=2.0)
        
        with pytest.raises(ValueError, match="molecular_weight must be positive"):
            PBPKParameters(molecular_weight=-100.0, logp=2.0)

    def test_pbpk_parameters_validation_fu_plasma_range(self):
        """Test that fu_plasma must be between 0 and 1"""
        with pytest.raises(ValueError, match="fu_plasma must be between 0 and 1"):
            PBPKParameters(molecular_weight=250.0, logp=2.0, fu_plasma=1.5)
        
        with pytest.raises(ValueError, match="fu_plasma must be between 0 and 1"):
            PBPKParameters(molecular_weight=250.0, logp=2.0, fu_plasma=-0.1)

    def test_pbpk_parameters_validation_clearance_non_negative(self):
        """Test that clearances cannot be negative"""
        with pytest.raises(ValueError, match="clearance_hepatic cannot be negative"):
            PBPKParameters(
                molecular_weight=250.0,
                logp=2.0,
                clearance_hepatic=-5.0
            )
        
        with pytest.raises(ValueError, match="clearance_renal cannot be negative"):
            PBPKParameters(
                molecular_weight=250.0,
                logp=2.0,
                clearance_renal=-2.0
            )

    def test_pbpk_parameters_validation_permeability_non_negative(self):
        """Test that permeability cannot be negative"""
        with pytest.raises(ValueError, match="permeability cannot be negative"):
            PBPKParameters(
                molecular_weight=250.0,
                logp=2.0,
                permeability=-0.5
            )

    def test_pbpk_parameters_validation_partition_coefficients_positive(self):
        """Test that partition coefficients must be positive"""
        with pytest.raises(ValueError, match="Partition coefficient for liver must be positive"):
            PBPKParameters(
                molecular_weight=250.0,
                logp=2.0,
                partition_coefficients={"liver": 0.0}
            )
        
        with pytest.raises(ValueError, match="Partition coefficient for kidney must be positive"):
            PBPKParameters(
                molecular_weight=250.0,
                logp=2.0,
                partition_coefficients={"kidney": -1.0}
            )

    def test_pbpk_parameters_edge_cases_fu_plasma(self):
        """Test edge cases for fu_plasma (0 and 1)"""
        # fu_plasma = 0 (fully bound)
        params_bound = PBPKParameters(
            molecular_weight=250.0,
            logp=2.0,
            fu_plasma=0.0
        )
        assert params_bound.fu_plasma == 0.0
        
        # fu_plasma = 1 (fully unbound)
        params_unbound = PBPKParameters(
            molecular_weight=250.0,
            logp=2.0,
            fu_plasma=1.0
        )
        assert params_unbound.fu_plasma == 1.0

    def test_pbpk_parameters_realistic_drug_example(self):
        """Test realistic drug parameters (e.g., aspirin-like)"""
        # Aspirin-like drug
        params = PBPKParameters(
            molecular_weight=180.0,  # Similar to aspirin
            logp=1.2,
            fu_plasma=0.9,  # Relatively unbound
            clearance_hepatic=5.0,
            clearance_renal=1.0,
            partition_coefficients={
                "liver": 1.5,
                "kidney": 1.2,
                "muscle": 0.6,
                "fat": 0.3,
                "brain": 0.5
            }
        )
        
        assert params.molecular_weight == 180.0
        assert 0.0 <= params.fu_plasma <= 1.0
        assert params.clearance_hepatic > 0
        assert len(params.partition_coefficients) == 5

    def test_pbpk_parameters_lipophilic_drug(self):
        """Test parameters for lipophilic drug"""
        # Lipophilic drug (high logP, high fat partition)
        params = PBPKParameters(
            molecular_weight=400.0,
            logp=4.5,  # High lipophilicity
            fu_plasma=0.1,  # Highly bound
            partition_coefficients={
                "fat": 20.0,  # High fat partition
                "liver": 5.0,
                "kidney": 2.0,
                "muscle": 1.0
            }
        )
        
        assert params.logp > 3.0
        assert params.partition_coefficients["fat"] > params.partition_coefficients["liver"]

    def test_pbpk_parameters_hydrophilic_drug(self):
        """Test parameters for hydrophilic drug"""
        # Hydrophilic drug (low logP, renal clearance)
        params = PBPKParameters(
            molecular_weight=150.0,
            logp=-0.5,  # Hydrophilic
            fu_plasma=0.95,  # Minimally bound
            clearance_hepatic=1.0,
            clearance_renal=8.0,  # Primarily renal clearance
            partition_coefficients={
                "fat": 0.1,  # Low fat partition
                "kidney": 2.0,
                "liver": 1.2,
                "muscle": 0.8
            }
        )
        
        assert params.logp < 1.0
        assert params.clearance_renal > params.clearance_hepatic
        assert params.partition_coefficients["fat"] < 1.0


class TestPBPKParametersIntegration:
    """Integration tests for PBPK parameters"""

    def test_dose_regimen_and_parameters_compatibility(self):
        """Test that dose regimen and parameters work together"""
        # Create realistic scenario
        regimen = DoseRegimen(
            dose=500.0,  # 500 mg
            route="oral",
            bioavailability=0.8,
            absorption_rate=0.5
        )
        
        params = PBPKParameters(
            molecular_weight=250.0,
            logp=2.0,
            fu_plasma=0.7,
            clearance_hepatic=10.0,
            clearance_renal=2.0
        )
        
        # Both should be valid
        assert regimen.dose > 0
        assert params.molecular_weight > 0
        assert 0 <= regimen.bioavailability <= 1
        assert 0 <= params.fu_plasma <= 1

    def test_multiple_dose_scenarios(self):
        """Test various dosing scenarios"""
        scenarios = [
            # BID dosing (twice daily)
            DoseRegimen(dose=250.0, interval=12.0, n_doses=2),
            # TID dosing (three times daily)
            DoseRegimen(dose=150.0, interval=8.0, n_doses=3),
            # QD dosing (once daily)
            DoseRegimen(dose=500.0, interval=24.0, n_doses=1),
            # Continuous infusion
            DoseRegimen(dose=1000.0, route="iv", infusion_duration=24.0)
        ]
        
        for regimen in scenarios:
            assert regimen.dose > 0
            assert regimen.n_doses >= 1
            if regimen.n_doses > 1:
                assert regimen.interval > 0

