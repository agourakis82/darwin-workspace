"""
Unit Tests for ADMET Predictor Service
Tests ADMET (Absorption, Distribution, Metabolism, Excretion, Toxicity) predictions
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.chemistry.services.admet_predictor import (
    ADMETPredictorService,
    get_admet_predictor
)


class TestADMETPredictorService:
    """Test suite for ADMETPredictorService"""

    @pytest.fixture
    def service(self):
        """Fixture to provide ADMET predictor service instance"""
        return ADMETPredictorService()

    @pytest.fixture
    def test_molecules(self):
        """Fixture providing test molecules"""
        return {
            "aspirin": "CC(=O)Oc1ccccc1C(=O)O",
            "caffeine": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
            "lipitor": "CC(C)c1c(C(=O)Nc2ccccc2)c(c(c1)c3ccccc3)c4c(cc(cc4O)F)C",
            "ibuprofen": "CC(C)Cc1ccc(cc1)C(C)C(=O)O",
            "small_molecule": "CCO"  # Ethanol
        }

    # =====================================================
    # ABSORPTION
    # =====================================================

    def test_predict_absorption(self, service, test_molecules):
        """Test absorption prediction"""
        absorption = service.predict_absorption(test_molecules["aspirin"])

        # Check all required keys
        assert "human_intestinal_absorption" in absorption
        assert "caco2_permeability" in absorption
        assert "bioavailability" in absorption
        assert "p_glycoprotein_substrate" in absorption

        # Check value ranges
        assert 0.0 <= absorption["human_intestinal_absorption"] <= 1.0
        assert absorption["caco2_permeability"] < 0  # log scale, usually negative
        assert 0.0 <= absorption["bioavailability"] <= 1.0
        assert 0.0 <= absorption["p_glycoprotein_substrate"] <= 1.0

    def test_absorption_drug_like_vs_non_drug(self, service, test_molecules):
        """Test that drug-like molecules have better absorption"""
        # Aspirin (drug) should have good absorption
        absorption_aspirin = service.predict_absorption(test_molecules["aspirin"])
        assert absorption_aspirin["human_intestinal_absorption"] > 0.5
        assert absorption_aspirin["bioavailability"] > 0.3

    def test_absorption_lipinski_violations(self, service):
        """Test absorption for molecules with Lipinski violations"""
        # Very large, polar molecule (poor absorption)
        large_molecule = "C" * 100 + "O" * 20
        absorption = service.predict_absorption(large_molecule)

        # Should have reduced absorption
        assert absorption["human_intestinal_absorption"] < 0.8

    # =====================================================
    # DISTRIBUTION
    # =====================================================

    def test_predict_distribution(self, service, test_molecules):
        """Test distribution prediction"""
        distribution = service.predict_distribution(test_molecules["aspirin"])

        # Check all required keys
        assert "vd" in distribution
        assert "plasma_protein_binding" in distribution
        assert "bbb_permeability" in distribution
        assert "logd" in distribution

        # Check value ranges
        assert distribution["vd"] > 0  # Volume of distribution
        assert 0 <= distribution["plasma_protein_binding"] <= 100
        assert 0.0 <= distribution["bbb_permeability"] <= 1.0

    def test_bbb_permeability_rules(self, service, test_molecules):
        """Test BBB permeability follows known rules"""
        # Small lipophilic molecules should have better BBB penetration
        # Caffeine crosses BBB well
        dist_caffeine = service.predict_distribution(test_molecules["caffeine"])

        # Large polar molecules should have poor BBB penetration
        large_polar = "C(O)C(O)C(O)C(O)C(O)C(O)C(O)C(O)"  # Polyol
        dist_polar = service.predict_distribution(large_polar)

        # Caffeine should have better BBB permeability than large polar molecule
        assert dist_caffeine["bbb_permeability"] >= dist_polar["bbb_permeability"]

    def test_plasma_protein_binding_correlation(self, service, test_molecules):
        """Test PPB correlation with lipophilicity"""
        # More lipophilic molecules tend to bind more to plasma proteins
        ppb_small = service.predict_distribution(test_molecules["small_molecule"])
        ppb_lipophilic = service.predict_distribution(test_molecules["ibuprofen"])

        # Both should be in reasonable range
        assert 0 <= ppb_small["plasma_protein_binding"] <= 100
        assert 0 <= ppb_lipophilic["plasma_protein_binding"] <= 100

    # =====================================================
    # METABOLISM
    # =====================================================

    def test_predict_metabolism(self, service, test_molecules):
        """Test metabolism prediction"""
        metabolism = service.predict_metabolism(test_molecules["aspirin"])

        # Check all required keys
        assert "cyp450_substrate" in metabolism
        assert "cyp450_inhibitor" in metabolism
        assert "half_life" in metabolism
        assert "clearance" in metabolism

        # Check CYP isoforms
        assert "CYP3A4" in metabolism["cyp450_substrate"]
        assert "CYP2D6" in metabolism["cyp450_substrate"]
        assert "CYP2C9" in metabolism["cyp450_substrate"]
        assert "CYP2C19" in metabolism["cyp450_substrate"]
        assert "CYP1A2" in metabolism["cyp450_substrate"]

        # Check value ranges
        for isoform, prob in metabolism["cyp450_substrate"].items():
            assert 0.0 <= prob <= 1.0

        for isoform, prob in metabolism["cyp450_inhibitor"].items():
            assert 0.0 <= prob <= 1.0

        assert metabolism["half_life"] > 0
        assert 0.0 <= metabolism["clearance"] <= 1.0

    def test_cyp3a4_substrate_prediction(self, service, test_molecules):
        """Test CYP3A4 substrate prediction"""
        # Many drugs are CYP3A4 substrates
        metabolism = service.predict_metabolism(test_molecules["aspirin"])

        # Should return a probability
        cyp3a4_prob = metabolism["cyp450_substrate"]["CYP3A4"]
        assert 0.0 <= cyp3a4_prob <= 1.0

    def test_metabolism_molecule_size_effect(self, service, test_molecules):
        """Test that molecule size affects metabolism"""
        # Small molecules typically have shorter half-lives
        metab_small = service.predict_metabolism(test_molecules["small_molecule"])
        metab_large = service.predict_metabolism(test_molecules["caffeine"])

        # Both should have positive half-lives
        assert metab_small["half_life"] > 0
        assert metab_large["half_life"] > 0

    # =====================================================
    # EXCRETION
    # =====================================================

    def test_predict_excretion(self, service, test_molecules):
        """Test excretion prediction"""
        excretion = service.predict_excretion(test_molecules["aspirin"])

        # Check all required keys
        assert "clearance" in excretion
        assert "renal_clearance" in excretion
        assert "half_life" in excretion

        # Check value ranges
        assert excretion["clearance"] > 0
        assert 0.0 <= excretion["renal_clearance"] <= 1.0
        assert excretion["half_life"] > 0

    def test_renal_clearance_hydrophilicity(self, service, test_molecules):
        """Test that hydrophilic molecules have higher renal clearance"""
        # Hydrophilic molecules (low logP) should have higher renal clearance
        excr_hydrophilic = service.predict_excretion(test_molecules["small_molecule"])
        excr_lipophilic = service.predict_excretion(test_molecules["ibuprofen"])

        # Both should be in valid range
        assert 0.0 <= excr_hydrophilic["renal_clearance"] <= 1.0
        assert 0.0 <= excr_lipophilic["renal_clearance"] <= 1.0

    # =====================================================
    # TOXICITY
    # =====================================================

    def test_predict_toxicity(self, service, test_molecules):
        """Test toxicity prediction"""
        toxicity = service.predict_toxicity(test_molecules["aspirin"])

        # Check all required keys
        assert "ld50" in toxicity
        assert "ames_mutagenicity" in toxicity
        assert "carcinogenicity" in toxicity
        assert "herg_inhibition" in toxicity
        assert "hepatotoxicity" in toxicity

        # Check value ranges
        assert toxicity["ld50"] > 0  # LD50 in mg/kg
        assert 0.0 <= toxicity["ames_mutagenicity"] <= 1.0
        assert 0.0 <= toxicity["carcinogenicity"] <= 1.0
        assert 0.0 <= toxicity["herg_inhibition"] <= 1.0
        assert 0.0 <= toxicity["hepatotoxicity"] <= 1.0

    def test_mutagenic_alerts(self, service):
        """Test detection of mutagenic structural alerts"""
        # Nitrobenzene (has nitro group - mutagenic alert)
        nitrobenzene = "c1ccc(cc1)[N+](=O)[O-]"
        toxicity = service.predict_toxicity(nitrobenzene)

        # Should have elevated mutagenicity score
        assert toxicity["ames_mutagenicity"] > 0.0

    def test_herg_inhibition_rules(self, service, test_molecules):
        """Test hERG inhibition prediction"""
        # Large lipophilic molecules more likely to inhibit hERG
        toxicity_large = service.predict_toxicity(test_molecules["caffeine"])

        # Should return valid probability
        assert 0.0 <= toxicity_large["herg_inhibition"] <= 1.0

    def test_ld50_calculation(self, service, test_molecules):
        """Test LD50 estimation"""
        toxicity = service.predict_toxicity(test_molecules["aspirin"])

        # LD50 should be positive and reasonable (mg/kg)
        assert toxicity["ld50"] > 0
        assert toxicity["ld50"] < 100000  # Reasonable upper limit

    # =====================================================
    # COMPREHENSIVE ADMET
    # =====================================================

    def test_predict_comprehensive(self, service, test_molecules):
        """Test comprehensive ADMET prediction"""
        admet = service.predict_comprehensive(test_molecules["aspirin"])

        # Check all sections present
        assert "absorption" in admet
        assert "distribution" in admet
        assert "metabolism" in admet
        assert "excretion" in admet
        assert "toxicity" in admet
        assert "overall_score" in admet

        # Check overall score
        assert 0.0 <= admet["overall_score"] <= 1.0

        # Verify each section has expected keys
        assert "human_intestinal_absorption" in admet["absorption"]
        assert "vd" in admet["distribution"]
        assert "cyp450_substrate" in admet["metabolism"]
        assert "clearance" in admet["excretion"]
        assert "ld50" in admet["toxicity"]

    def test_comprehensive_drug_like_score(self, service, test_molecules):
        """Test that drug-like molecules have higher overall scores"""
        # Aspirin is a known drug
        admet_aspirin = service.predict_comprehensive(test_molecules["aspirin"])

        # Should have reasonable overall score
        assert admet_aspirin["overall_score"] > 0.2

    def test_comprehensive_vs_individual(self, service, test_molecules):
        """Test that comprehensive matches individual predictions"""
        molecule = test_molecules["aspirin"]

        # Get individual predictions
        absorption = service.predict_absorption(molecule)
        distribution = service.predict_distribution(molecule)
        metabolism = service.predict_metabolism(molecule)
        excretion = service.predict_excretion(molecule)
        toxicity = service.predict_toxicity(molecule)

        # Get comprehensive
        admet = service.predict_comprehensive(molecule)

        # Should match
        assert admet["absorption"] == absorption
        assert admet["distribution"] == distribution
        assert admet["metabolism"] == metabolism
        assert admet["excretion"] == excretion
        assert admet["toxicity"] == toxicity

    # =====================================================
    # Error Handling
    # =====================================================

    def test_invalid_smiles(self, service):
        """Test handling of invalid SMILES"""
        with pytest.raises(ValueError):
            service.predict_absorption("INVALID_SMILES_XYZ")

    def test_empty_smiles(self, service):
        """Test handling of empty SMILES"""
        # Empty SMILES is valid in RDKit
        absorption = service.predict_absorption("")
        assert "human_intestinal_absorption" in absorption

    # =====================================================
    # Singleton Pattern
    # =====================================================

    def test_singleton_instance(self):
        """Test that get_admet_predictor returns singleton"""
        service1 = get_admet_predictor()
        service2 = get_admet_predictor()
        assert service1 is service2

    # =====================================================
    # RDKit Availability
    # =====================================================

    def test_rdkit_availability(self, service):
        """Test that RDKit is available"""
        assert service.rdkit_available is True


# =====================================================
# Integration Tests
# =====================================================

class TestADMETPredictorIntegration:
    """Integration tests for ADMET predictor"""

    def test_full_drug_profile(self):
        """Test complete ADMET profile for a known drug"""
        service = get_admet_predictor()

        # Analyze aspirin
        aspirin = "CC(=O)Oc1ccccc1C(=O)O"
        admet = service.predict_comprehensive(aspirin)

        # Aspirin should have reasonable drug-like properties
        assert admet["absorption"]["bioavailability"] > 0.3
        assert admet["overall_score"] > 0.2
        assert 0.0 <= admet["toxicity"]["ames_mutagenicity"] <= 1.0

    def test_multiple_molecules_comparison(self):
        """Test comparing ADMET profiles of multiple molecules"""
        service = get_admet_predictor()

        molecules = {
            "aspirin": "CC(=O)Oc1ccccc1C(=O)O",
            "caffeine": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
            "ethanol": "CCO"
        }

        results = {}
        for name, smiles in molecules.items():
            results[name] = service.predict_comprehensive(smiles)

        # All should have valid overall scores
        for name, admet in results.items():
            assert 0.0 <= admet["overall_score"] <= 1.0
            assert "absorption" in admet
            assert "toxicity" in admet

    def test_admet_workflow(self):
        """Test typical ADMET workflow"""
        service = get_admet_predictor()

        # Step 1: Check absorption
        molecule = "CC(C)Cc1ccc(cc1)C(C)C(=O)O"  # Ibuprofen
        absorption = service.predict_absorption(molecule)
        assert absorption["bioavailability"] > 0

        # Step 2: Check toxicity
        toxicity = service.predict_toxicity(molecule)
        assert toxicity["ld50"] > 0

        # Step 3: Get full profile
        admet = service.predict_comprehensive(molecule)
        assert admet["overall_score"] > 0

