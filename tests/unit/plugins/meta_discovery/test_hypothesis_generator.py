"""
Unit Tests for Hypothesis Generator Service (Meta-Discovery)
Tests cross-domain hypothesis generation and ranking
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.meta_discovery.services.hypothesis_generator import (
    HypothesisGenerator
)
from darwin.backend.kec_unified_api.app.plugins.meta_discovery.models.meta_discovery_models import (
    HypothesisGenerationRequest,
    HypothesisType,
    Domain,
    NoveltyLevel,
    FeasibilityLevel
)


class TestHypothesisGenerator:
    """Test suite for HypothesisGenerator"""

    @pytest.fixture
    def service(self):
        """Fixture to provide hypothesis generator instance"""
        return HypothesisGenerator()

    # =====================================================
    # Initialization Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes with plugin endpoints"""
        assert len(service.plugin_endpoints) > 0
        assert Domain.BIOMATERIALS in service.plugin_endpoints
        assert Domain.CHEMISTRY in service.plugin_endpoints

    def test_connection_templates_initialized(self, service):
        """Test that cross-domain connection templates are initialized"""
        assert len(service.connection_templates) > 0
        
        # Check specific domain pairs
        biomaterials_chemistry = (Domain.BIOMATERIALS, Domain.CHEMISTRY)
        assert biomaterials_chemistry in service.connection_templates
        
        templates = service.connection_templates[biomaterials_chemistry]
        assert len(templates) > 0
        assert isinstance(templates, list)

    def test_generation_prompts_initialized(self, service):
        """Test that hypothesis generation prompts are initialized"""
        assert len(service.generation_prompts) > 0
        
        # Check all hypothesis types have prompts
        for hyp_type in HypothesisType:
            assert hyp_type in service.generation_prompts

    # =====================================================
    # Hypothesis Generation Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_generate_hypotheses_basic(self, service):
        """Test basic hypothesis generation"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
            max_hypotheses=3
        )
        
        response = await service.generate_hypotheses(request)
        
        assert response is not None
        assert len(response.hypotheses) > 0
        assert len(response.hypotheses) <= 3
        assert response.request_id is not None

    @pytest.mark.asyncio
    async def test_generate_hypotheses_two_domains(self, service):
        """Test hypothesis generation with exactly two domains"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.PHYSICS],
            max_hypotheses=2
        )
        
        response = await service.generate_hypotheses(request)
        
        assert response is not None
        assert len(response.hypotheses) > 0

    @pytest.mark.asyncio
    async def test_generate_hypotheses_with_type(self, service):
        """Test hypothesis generation with specific type"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.PHYSICS],
            hypothesis_type=HypothesisType.MECHANISTIC,
            max_hypotheses=2
        )
        
        response = await service.generate_hypotheses(request)
        
        assert response is not None
        assert len(response.hypotheses) > 0
        
        # All hypotheses should be mechanistic
        for hypothesis in response.hypotheses:
            assert hypothesis.hypothesis_type == HypothesisType.MECHANISTIC

    @pytest.mark.asyncio
    async def test_generate_hypotheses_novelty_preference(self, service):
        """Test hypothesis generation with novelty preference"""
        request = HypothesisGenerationRequest(
            domains=[Domain.PSYCHIATRY, Domain.HELIOBIOLOGY],
            novelty_preference=NoveltyLevel.REVOLUTIONARY,
            max_hypotheses=2
        )
        
        response = await service.generate_hypotheses(request)
        
        assert response is not None
        assert len(response.hypotheses) > 0

    @pytest.mark.asyncio
    async def test_generate_hypotheses_multiple_domains(self, service):
        """Test hypothesis generation with multiple domains"""
        request = HypothesisGenerationRequest(
            domains=[
                Domain.BIOMATERIALS,
                Domain.CHEMISTRY,
                Domain.PHYSICS,
                Domain.COMPLEX_SYSTEMS
            ],
            max_hypotheses=5
        )
        
        response = await service.generate_hypotheses(request)
        
        assert response is not None
        assert len(response.hypotheses) > 0

    # =====================================================
    # Hypothesis Properties Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_generated_hypothesis_structure(self, service):
        """Test that generated hypotheses have required fields"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
            max_hypotheses=2
        )
        
        response = await service.generate_hypotheses(request)
        
        assert len(response.hypotheses) > 0
        hypothesis = response.hypotheses[0]
        
        # Check required fields
        assert hypothesis.hypothesis_id is not None
        assert hypothesis.title is not None
        assert hypothesis.description is not None
        assert hypothesis.domains is not None
        assert hypothesis.hypothesis_type is not None
        assert hypothesis.novelty_level is not None
        assert hypothesis.feasibility_level is not None
        assert hypothesis.confidence_score is not None
        assert 0.0 <= hypothesis.confidence_score <= 1.0
        assert hypothesis.evidence_strength is not None
        assert 0.0 <= hypothesis.evidence_strength <= 1.0

    @pytest.mark.asyncio
    async def test_hypothesis_domains_match_request(self, service):
        """Test that hypothesis domains match request domains"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
            max_hypotheses=2
        )
        
        response = await service.generate_hypotheses(request)
        
        for hypothesis in response.hypotheses:
            # Hypothesis domains should be subset of request domains
            for domain in hypothesis.domains:
                assert domain in request.domains

    # =====================================================
    # Response Metadata Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_response_metadata(self, service):
        """Test response metadata"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
            max_hypotheses=2
        )
        
        response = await service.generate_hypotheses(request)
        
        assert "domains_analyzed" in response.generation_metadata
        assert "hypotheses_generated" in response.generation_metadata
        assert response.total_generation_time > 0

    @pytest.mark.asyncio
    async def test_cross_domain_insights(self, service):
        """Test cross-domain insights generation"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
            max_hypotheses=2
        )
        
        response = await service.generate_hypotheses(request)
        
        assert response.cross_domain_insights is not None
        assert isinstance(response.cross_domain_insights, list)

    # =====================================================
    # Integration Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_all_hypothesis_types(self, service):
        """Test generation of all hypothesis types"""
        for hyp_type in HypothesisType:
            request = HypothesisGenerationRequest(
                domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
                hypothesis_type=hyp_type,
                max_hypotheses=1
            )
            
            response = await service.generate_hypotheses(request)
            assert len(response.hypotheses) > 0
            assert response.hypotheses[0].hypothesis_type == hyp_type

    @pytest.mark.asyncio
    async def test_max_hypotheses_respected(self, service):
        """Test that max_hypotheses parameter is respected"""
        for max_count in [1, 3, 5]:
            request = HypothesisGenerationRequest(
                domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
                max_hypotheses=max_count
            )
            
            response = await service.generate_hypotheses(request)
            assert len(response.hypotheses) <= max_count


class TestHypothesisGeneratorEdgeCases:
    """Test edge cases and error handling"""

    @pytest.fixture
    def service(self):
        return HypothesisGenerator()

    @pytest.mark.asyncio
    async def test_minimum_domains_validation(self, service):
        """Test that at least 2 domains are required"""
        # Pydantic validation should prevent < 2 domains
        with pytest.raises(Exception):  # ValidationError
            request = HypothesisGenerationRequest(
                domains=[Domain.BIOMATERIALS],
                max_hypotheses=2
            )

    @pytest.mark.asyncio
    async def test_minimum_hypotheses_validation(self, service):
        """Test that max_hypotheses must be >= 1"""
        # Pydantic validation should prevent 0 hypotheses
        with pytest.raises(Exception):  # ValidationError
            request = HypothesisGenerationRequest(
                domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
                max_hypotheses=0
            )

    @pytest.mark.asyncio
    async def test_large_max_hypotheses(self, service):
        """Test handling of maximum allowed hypotheses"""
        request = HypothesisGenerationRequest(
            domains=[Domain.BIOMATERIALS, Domain.CHEMISTRY],
            max_hypotheses=20  # Maximum allowed
        )
        
        response = await service.generate_hypotheses(request)
        
        # Should return some hypotheses (up to 20)
        assert len(response.hypotheses) > 0
        assert len(response.hypotheses) <= 20

