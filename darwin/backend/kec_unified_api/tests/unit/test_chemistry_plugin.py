"""
Unit tests for Chemistry Plugin
Tests molecular properties, ADMET, retrosynthesis, and quantum calculations
"""

import os
import pytest

if not os.getenv("RUN_CHEMISTRY_TESTS"):
    pytest.skip(
        "Chemistry plugin tests require RDKit and full plugin setup. Set RUN_CHEMISTRY_TESTS=1 to enable.",
        allow_module_level=True,
    )
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock
import numpy as np

# Import plugin
from app.plugins.chemistry.plugin import ChemistryPlugin
from app.plugins.chemistry.services.molecular_properties import MolecularPropertiesService
from app.plugins.chemistry.services.admet_predictor import ADMETPredictorService
from app.plugins.chemistry.services.retrosynthesis import RetrosynthesisService


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def chemistry_plugin():
    """Create Chemistry Plugin instance"""
    return ChemistryPlugin()


@pytest.fixture
def molecular_service():
    """Create Molecular Properties Service instance"""
    return MolecularPropertiesService()


@pytest.fixture
def admet_service():
    """Create ADMET Predictor Service instance"""
    return ADMETPredictorService()


@pytest.fixture
def retrosynthesis_service():
    """Create Retrosynthesis Service instance"""
    return RetrosynthesisService()


# Test SMILES strings
@pytest.fixture
def test_smiles():
    """Common test SMILES strings"""
    return {
        "aspirin": "CC(=O)Oc1ccccc1C(=O)O",
        "caffeine": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
        "glucose": "C(C1C(C(C(C(O1)O)O)O)O)O",
        "ethanol": "CCO",
        "benzene": "c1ccccc1"
    }


# =============================================================================
# PLUGIN METADATA TESTS
# =============================================================================

def test_plugin_metadata(chemistry_plugin):
    """Test plugin basic metadata"""
    metadata = chemistry_plugin.get_metadata()

    assert metadata["id"] == "chemistry"
    assert metadata["name"] == "Chemistry & Drug Discovery"
    assert metadata["version"] == "1.0.0"
    assert metadata["author"] == "DARWIN Meta-Research Team"
    assert metadata["requires_gpu"] is True
    assert "rdkit" in metadata["dependencies"]


def test_plugin_endpoints_count(chemistry_plugin):
    """Test that plugin exposes correct number of endpoints"""
    endpoints = chemistry_plugin.get_endpoints()

    # Should have 7 endpoints
    assert len(endpoints) >= 7

    # Check key endpoints exist
    endpoint_names = [ep["name"] for ep in endpoints]
    assert "predict_molecular_properties" in endpoint_names
    assert "predict_admet" in endpoint_names
    assert "plan_retrosynthesis" in endpoint_names


# =============================================================================
# MOLECULAR PROPERTIES TESTS
# =============================================================================

class TestMolecularProperties:
    """Test suite for molecular property prediction"""

    def test_calculate_molecular_weight(self, molecular_service, test_smiles):
        """Test molecular weight calculation"""
        # Aspirin molecular weight should be ~180 g/mol
        mw = molecular_service.calculate_molecular_weight(test_smiles["aspirin"])
        assert 175 < mw < 185

        # Ethanol should be ~46 g/mol
        mw = molecular_service.calculate_molecular_weight(test_smiles["ethanol"])
        assert 44 < mw < 48

    def test_calculate_logp(self, molecular_service, test_smiles):
        """Test logP (lipophilicity) calculation"""
        # Aspirin should have positive logP (lipophilic)
        logp = molecular_service.calculate_logp(test_smiles["aspirin"])
        assert logp > 0

        # Ethanol should have moderate logP
        logp = molecular_service.calculate_logp(test_smiles["ethanol"])
        assert -1 < logp < 1

    def test_calculate_tpsa(self, molecular_service, test_smiles):
        """Test TPSA (Topological Polar Surface Area) calculation"""
        # Aspirin has polar groups
        tpsa = molecular_service.calculate_tpsa(test_smiles["aspirin"])
        assert tpsa > 0

        # Benzene has no polar surface
        tpsa = molecular_service.calculate_tpsa(test_smiles["benzene"])
        assert tpsa == 0

    def test_lipinski_rule_of_5(self, molecular_service, test_smiles):
        """Test Lipinski's Rule of Five for drug-likeness"""
        # Aspirin should pass Lipinski's rule
        is_drug_like = molecular_service.check_lipinski(test_smiles["aspirin"])
        assert is_drug_like is True

        violations = molecular_service.count_lipinski_violations(test_smiles["aspirin"])
        assert violations <= 1  # 0 or 1 violations is acceptable

    def test_invalid_smiles(self, molecular_service):
        """Test handling of invalid SMILES"""
        with pytest.raises(ValueError):
            molecular_service.calculate_molecular_weight("INVALID_SMILES!!!")

    @pytest.mark.parametrize("smiles,expected_range", [
        ("CCO", (2, 3)),  # Ethanol: 2 rotatable bonds
        ("c1ccccc1", (0, 0)),  # Benzene: 0 rotatable bonds
        ("CCCCCCCC", (5, 7))  # Octane: ~6 rotatable bonds
    ])
    def test_rotatable_bonds(self, molecular_service, smiles, expected_range):
        """Test rotatable bond calculation"""
        n_rotatable = molecular_service.count_rotatable_bonds(smiles)
        assert expected_range[0] <= n_rotatable <= expected_range[1]


# =============================================================================
# ADMET PREDICTION TESTS
# =============================================================================

class TestADMET:
    """Test suite for ADMET prediction"""

    def test_predict_absorption(self, admet_service, test_smiles):
        """Test absorption prediction"""
        absorption = admet_service.predict_absorption(test_smiles["aspirin"])

        assert "human_intestinal_absorption" in absorption
        assert "caco2_permeability" in absorption
        assert "bioavailability" in absorption

        # Values should be between 0 and 1 (probabilities)
        assert 0 <= absorption["bioavailability"] <= 1

    def test_predict_distribution(self, admet_service, test_smiles):
        """Test distribution prediction"""
        distribution = admet_service.predict_distribution(test_smiles["caffeine"])

        assert "vd" in distribution  # Volume of distribution
        assert "plasma_protein_binding" in distribution
        assert "bbb_permeability" in distribution  # Blood-brain barrier

    def test_predict_metabolism(self, admet_service, test_smiles):
        """Test metabolism prediction"""
        metabolism = admet_service.predict_metabolism(test_smiles["aspirin"])

        assert "cyp450_substrate" in metabolism
        assert "cyp450_inhibitor" in metabolism
        assert "half_life" in metabolism

    def test_predict_excretion(self, admet_service, test_smiles):
        """Test excretion prediction"""
        excretion = admet_service.predict_excretion(test_smiles["ethanol"])

        assert "clearance" in excretion
        assert "renal_clearance" in excretion

    def test_predict_toxicity(self, admet_service, test_smiles):
        """Test toxicity prediction"""
        toxicity = admet_service.predict_toxicity(test_smiles["benzene"])

        assert "ld50" in toxicity
        assert "ames_mutagenicity" in toxicity
        assert "carcinogenicity" in toxicity
        assert "herg_inhibition" in toxicity

    def test_comprehensive_admet(self, admet_service, test_smiles):
        """Test comprehensive ADMET analysis"""
        admet = admet_service.predict_comprehensive(test_smiles["aspirin"])

        # Should contain all ADMET components
        assert "absorption" in admet
        assert "distribution" in admet
        assert "metabolism" in admet
        assert "excretion" in admet
        assert "toxicity" in admet

        # Should have overall drug-likeness score
        assert "overall_score" in admet
        assert 0 <= admet["overall_score"] <= 1


# =============================================================================
# RETROSYNTHESIS TESTS
# =============================================================================

class TestRetrosynthesis:
    """Test suite for retrosynthesis planning"""

    def test_plan_single_step(self, retrosynthesis_service, test_smiles):
        """Test single-step retrosynthesis"""
        routes = retrosynthesis_service.plan_retrosynthesis(
            target=test_smiles["aspirin"],
            max_steps=1
        )

        assert len(routes) > 0
        assert "reactions" in routes[0]
        assert "starting_materials" in routes[0]
        assert "score" in routes[0]

    def test_plan_multi_step(self, retrosynthesis_service, test_smiles):
        """Test multi-step retrosynthesis"""
        routes = retrosynthesis_service.plan_retrosynthesis(
            target=test_smiles["caffeine"],
            max_steps=3
        )

        assert len(routes) > 0

        # Check route structure
        for route in routes[:3]:  # Check top 3 routes
            assert "reactions" in route
            assert "starting_materials" in route
            assert "num_steps" in route
            assert route["num_steps"] <= 3

    def test_route_scoring(self, retrosynthesis_service):
        """Test retrosynthesis route scoring"""
        # Create mock route
        route = {
            "reactions": [{"type": "esterification"}],
            "starting_materials": ["acetic acid", "salicylic acid"],
            "num_steps": 1
        }

        score = retrosynthesis_service.score_route(route)

        assert 0 <= score <= 1
        assert isinstance(score, (int, float))


# =============================================================================
# QUANTUM CHEMISTRY TESTS
# =============================================================================

class TestQuantumChemistry:
    """Test suite for quantum chemistry calculations"""

    @pytest.mark.slow
    def test_dft_optimization(self, molecular_service, test_smiles):
        """Test DFT geometry optimization (slow test)"""
        result = molecular_service.optimize_dft(
            smiles=test_smiles["ethanol"],
            basis="sto-3g",  # Small basis set for speed
            method="hf"  # Hartree-Fock for speed
        )

        assert "energy" in result
        assert "optimized_geometry" in result
        assert result["energy"] < 0  # Energy should be negative

    def test_conformer_generation(self, molecular_service, test_smiles):
        """Test conformer generation"""
        conformers = molecular_service.generate_conformers(
            smiles=test_smiles["glucose"],
            num_conformers=10
        )

        assert len(conformers) <= 10
        assert all("energy" in conf for conf in conformers)
        assert all("geometry" in conf for conf in conformers)


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

class TestChemistryIntegration:
    """Integration tests for Chemistry plugin endpoints"""

    @pytest.mark.asyncio
    async def test_full_molecular_analysis_pipeline(self, chemistry_plugin, test_smiles):
        """Test complete analysis pipeline"""
        smiles = test_smiles["aspirin"]

        # 1. Calculate properties
        props = await chemistry_plugin.predict_molecular_properties(smiles)
        assert "molecular_weight" in props

        # 2. Predict ADMET
        admet = await chemistry_plugin.predict_admet(smiles)
        assert "absorption" in admet

        # 3. Check drug-likeness
        drug_likeness = await chemistry_plugin.assess_drug_likeness(smiles)
        assert "lipinski_violations" in drug_likeness

        # 4. All should succeed for valid molecule
        assert props is not None
        assert admet is not None
        assert drug_likeness is not None


# =============================================================================
# PERFORMANCE TESTS
# =============================================================================

class TestPerformance:
    """Performance benchmarks for Chemistry plugin"""

    @pytest.mark.benchmark
    def test_molecular_weight_performance(self, benchmark, molecular_service, test_smiles):
        """Benchmark molecular weight calculation"""
        result = benchmark(
            molecular_service.calculate_molecular_weight,
            test_smiles["aspirin"]
        )
        assert result > 0

    @pytest.mark.benchmark
    def test_lipinski_performance(self, benchmark, molecular_service, test_smiles):
        """Benchmark Lipinski rule checking"""
        result = benchmark(
            molecular_service.check_lipinski,
            test_smiles["caffeine"]
        )
        assert isinstance(result, bool)
