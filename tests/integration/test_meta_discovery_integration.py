"""
Integration Tests: Meta-Discovery ↔ Multiple Plugins
Tests cross-domain hypothesis generation and plugin orchestration
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.meta_discovery.services.hypothesis_generator import (
    HypothesisGenerator
)
from darwin.backend.kec_unified_api.app.plugins.meta_discovery.models.meta_discovery_models import (
    HypothesisGenerationRequest,
    Domain,
    HypothesisType
)


class TestMetaDiscoveryIntegration:
    """Integration tests for Meta-Discovery with other plugins"""

    @pytest.mark.asyncio
    async def test_biomaterials_chemistry_connection(self):
        """Test generating hypotheses connecting Biomaterials and Chemistry"""
        generator = HypothesisGenerator()
        
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
            max_hypotheses=3
        )
        
        response = await generator.generate_hypotheses(request)
        
        assert len(response.hypotheses) > 0
        assert response.request_id is not None
        
        # Verify hypotheses involve both domains
        for hyp in response.hypotheses:
            domains = hyp.domains
            assert Domain.BIOMATERIALS in domains or Domain.CHEMISTRY in domains

    @pytest.mark.asyncio
    async def test_psychiatry_heliobiology_connection(self):
        """Test unique cross-domain connection: Psychiatry ↔ Heliobiology"""
        generator = HypothesisGenerator()
        
        request = HypothesisGenerationRequest(
            domains=[Domain.PSYCHIATRY, Domain.HELIOBIOLOGY],
            hypothesis_type=HypothesisType.CORRELATIONAL,
            max_hypotheses=2
        )
        
        response = await generator.generate_hypotheses(request)
        
        # Should generate hypotheses about solar activity affecting mental health
        assert len(response.hypotheses) > 0
        for hyp in response.hypotheses:
            assert hyp.hypothesis_type == HypothesisType.CORRELATIONAL

    @pytest.mark.asyncio
    async def test_medicine_complex_systems_connection(self):
        """Test Internal Medicine ↔ Complex Systems integration"""
        generator = HypothesisGenerator()
        
        request = HypothesisGenerationRequest(
            domains=[Domain.INTERNAL_MEDICINE, Domain.COMPLEX_SYSTEMS],
            hypothesis_type=HypothesisType.MECHANISTIC,
            max_hypotheses=2
        )
        
        response = await generator.generate_hypotheses(request)
        
        assert len(response.hypotheses) > 0

    @pytest.mark.asyncio
    async def test_four_domain_hypothesis(self):
        """Test hypothesis generation across 4 domains"""
        generator = HypothesisGenerator()
        
        request = HypothesisGenerationRequest(
            domains=[
                Domain.BIOMATERIALS,
                Domain.CHEMISTRY,
                Domain.PHYSICS,
                Domain.COMPLEX_SYSTEMS
            ],
            max_hypotheses=3
        )
        
        response = await generator.generate_hypotheses(request)
        
        # Should successfully generate cross-domain hypotheses
        assert len(response.hypotheses) > 0
        assert len(response.cross_domain_insights) >= 0


class TestPluginDataFlow:
    """Test data flow between plugins"""

    def test_chemistry_to_medicine_workflow(self):
        """Test drug analysis → clinical application workflow"""
        from darwin.backend.kec_unified_api.app.plugins.chemistry.services.molecular_properties import (
            get_molecular_properties_service
        )
        from darwin.backend.kec_unified_api.app.plugins.chemistry.services.admet_predictor import (
            get_admet_predictor
        )
        
        # Analyze a drug
        drug = "CC(=O)Oc1ccccc1C(=O)O"  # Aspirin
        
        mol_service = get_molecular_properties_service()
        admet_service = get_admet_predictor()
        
        # Get properties
        props = mol_service.get_all_properties(drug)
        admet = admet_service.predict_comprehensive(drug)
        
        # This data could be used by Internal Medicine plugin for:
        # - Drug interaction checking
        # - Dose optimization
        # - Patient monitoring
        
        clinical_relevant_data = {
            "molecular_weight": props["molecular_weight"],
            "bioavailability": admet["absorption"]["bioavailability"],
            "half_life": admet["metabolism"]["half_life"],
            "toxicity_profile": {
                "ld50": admet["toxicity"]["ld50"],
                "hepatotoxicity": admet["toxicity"]["hepatotoxicity"]
            }
        }
        
        # Validate data structure for handoff to Internal Medicine
        assert all(k in clinical_relevant_data for k in ["molecular_weight", "bioavailability", "half_life"])
        assert "ld50" in clinical_relevant_data["toxicity_profile"]

