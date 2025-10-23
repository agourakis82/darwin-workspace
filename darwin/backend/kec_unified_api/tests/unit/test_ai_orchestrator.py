"""
Unit Tests for AI Orchestrator

Tests for intelligent query classification and model selection.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.ai_orchestrator import (
    AIOrchestrator,
    QueryClassification,
    ModelSelection,
    OrchestrationResult,
    QueryDomain
)
from app.services.ollama_client import OllamaModel


@pytest.mark.unit
class TestAIOrchestrator:
    """Unit tests for AIOrchestrator."""

    @pytest.mark.asyncio
    async def test_initialization(self, ollama_client):
        """Test orchestrator initialization."""
        orchestrator = AIOrchestrator(ollama_client=ollama_client)
        await orchestrator.initialize()

        assert orchestrator.ollama_client is not None
        assert orchestrator.initialized is True

    @pytest.mark.asyncio
    async def test_classify_biomaterials_query(self, ai_orchestrator):
        """Test classification of biomaterials query."""
        query = "What are optimal KEC metrics for bone tissue engineering scaffolds?"

        classification = ai_orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.BIOMATERIALS
        assert classification.confidence > 0.5
        assert classification.complexity in ["simple", "moderate", "complex"]

    @pytest.mark.asyncio
    async def test_classify_medical_query(self, ai_orchestrator):
        """Test classification of medical query."""
        query = "Differential diagnosis for chest pain with elevated troponin"

        classification = ai_orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.MEDICAL
        assert classification.confidence > 0.5

    @pytest.mark.asyncio
    async def test_classify_pharmacology_query(self, ai_orchestrator):
        """Test classification of pharmacology query."""
        query = "Calculate appropriate vancomycin dose for 70kg patient with CrCl 45"

        classification = ai_orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.PHARMACOLOGY
        assert classification.confidence > 0.5

    @pytest.mark.asyncio
    async def test_classify_quantum_query(self, ai_orchestrator):
        """Test classification of quantum physics query."""
        query = "Explain quantum coherence in photosynthetic light harvesting"

        classification = ai_orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.QUANTUM
        assert classification.confidence > 0.5

    @pytest.mark.asyncio
    async def test_classify_philosophy_query(self, ai_orchestrator):
        """Test classification of philosophy query."""
        query = "What is the hard problem of consciousness according to Chalmers?"

        classification = ai_orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.PHILOSOPHY
        assert classification.confidence > 0.5

    @pytest.mark.asyncio
    async def test_classify_mathematics_query(self, ai_orchestrator):
        """Test classification of mathematics query."""
        query = "Prove that the square root of 2 is irrational using contradiction"

        classification = ai_orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.MATHEMATICS
        assert classification.confidence > 0.5

    @pytest.mark.asyncio
    async def test_classify_code_query(self, ai_orchestrator):
        """Test classification of code generation query."""
        query = "Write a Python function to calculate spectral entropy of a graph"

        classification = ai_orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.CODE_GENERATION
        assert classification.confidence > 0.5

    @pytest.mark.asyncio
    async def test_keyword_fallback_classification(self, ollama_client):
        """Test keyword-based classification when embeddings unavailable."""
        # Create orchestrator without embeddings
        orchestrator = AIOrchestrator(ollama_client=ollama_client)
        orchestrator.embedding_model = None
        await orchestrator.initialize()

        query = "H_spectral and k_forman metrics for scaffolds"
        classification = orchestrator.classify_query(query)

        assert classification.domain == QueryDomain.BIOMATERIALS
        assert classification.confidence > 0.0

    @pytest.mark.asyncio
    async def test_complexity_assessment(self, ai_orchestrator):
        """Test query complexity assessment."""
        simple_query = "What is KEC?"
        complex_query = "Analyze the relationship between H_spectral entropy, k_forman curvature, and sigma small-world properties in neural tissue engineering scaffolds with varying porosity gradients and mechanical anisotropy"

        simple_classification = ai_orchestrator.classify_query(simple_query)
        complex_classification = ai_orchestrator.classify_query(complex_query)

        assert simple_classification.complexity in ["simple", "moderate"]
        assert complex_classification.complexity in ["moderate", "complex"]

    @pytest.mark.asyncio
    async def test_select_model_for_domain(self, ai_orchestrator):
        """Test model selection based on domain."""
        classification = QueryClassification(
            domain=QueryDomain.BIOMATERIALS,
            confidence=0.9,
            complexity="moderate",
            keywords=["scaffold", "KEC"],
            estimated_tokens=100
        )

        selection = ai_orchestrator.select_model(classification)

        assert selection.model == OllamaModel.DARWIN_BIOMATERIALS_LOCAL
        assert selection.confidence == classification.confidence
        assert len(selection.reasoning) > 0

    @pytest.mark.asyncio
    async def test_orchestrate_end_to_end(self, ai_orchestrator, ollama_client):
        """Test complete orchestration flow."""
        query = "What are optimal KEC metrics for bone scaffolds?"

        # Mock Ollama response
        with patch.object(
            ollama_client,
            'generate_text',
            return_value=AsyncMock(
                success=True,
                content="For bone scaffolds, optimal H_spectral is 7.0-8.5...",
                model_used="darwin-biomaterials-local",
                tokens_used=100,
                response_time_ms=2500
            )
        ):
            result = await ai_orchestrator.orchestrate(
                query=query,
                temperature=0.7,
                max_tokens=512
            )

            assert isinstance(result, OrchestrationResult)
            assert result.success is True
            assert result.content is not None
            assert result.classification.domain == QueryDomain.BIOMATERIALS
            assert result.model_selection.model == OllamaModel.DARWIN_BIOMATERIALS_LOCAL
            assert result.total_time_ms > 0

    @pytest.mark.asyncio
    async def test_orchestrate_with_context(self, ai_orchestrator, ollama_client):
        """Test orchestration with conversation context."""
        query = "What about neural tissue?"
        context = "Previous discussion about bone scaffolds and KEC metrics"

        with patch.object(
            ollama_client,
            'generate_text',
            return_value=AsyncMock(
                success=True,
                content="For neural tissue...",
                model_used="darwin-biomaterials-local",
                tokens_used=100,
                response_time_ms=2500
            )
        ):
            result = await ai_orchestrator.orchestrate(
                query=query,
                context=context,
                temperature=0.7
            )

            assert result.success is True
            # Should still detect biomaterials domain from context

    @pytest.mark.asyncio
    async def test_orchestrate_error_handling(self, ai_orchestrator, ollama_client):
        """Test error handling in orchestration."""
        with patch.object(
            ollama_client,
            'generate_text',
            return_value=AsyncMock(
                success=False,
                content="",
                error_message="Model not available",
                model_used="",
                tokens_used=0,
                response_time_ms=0
            )
        ):
            result = await ai_orchestrator.orchestrate(
                query="Test query"
            )

            assert result.success is False
            assert result.error_message is not None

    @pytest.mark.asyncio
    async def test_cost_estimation(self, ai_orchestrator):
        """Test cost estimation for queries."""
        classification = QueryClassification(
            domain=QueryDomain.BIOMATERIALS,
            confidence=0.9,
            complexity="complex",
            keywords=["scaffold"],
            estimated_tokens=500
        )

        selection = ai_orchestrator.select_model(classification)

        # Local models should have $0 cost
        assert selection.estimated_cost_usd == 0.0

    @pytest.mark.asyncio
    async def test_time_estimation(self, ai_orchestrator):
        """Test response time estimation."""
        classification = QueryClassification(
            domain=QueryDomain.BIOMATERIALS,
            confidence=0.9,
            complexity="simple",
            keywords=["KEC"],
            estimated_tokens=100
        )

        selection = ai_orchestrator.select_model(classification)

        assert selection.estimated_time_ms > 0
        # Should be within reasonable range (1-5 seconds)
        assert 1000 <= selection.estimated_time_ms <= 5000


@pytest.mark.unit
class TestQueryClassification:
    """Unit tests for QueryClassification model."""

    def test_classification_creation(self):
        """Test creating a query classification."""
        classification = QueryClassification(
            domain=QueryDomain.BIOMATERIALS,
            confidence=0.95,
            complexity="moderate",
            keywords=["scaffold", "KEC", "porosity"],
            estimated_tokens=250
        )

        assert classification.domain == QueryDomain.BIOMATERIALS
        assert classification.confidence == 0.95
        assert classification.complexity == "moderate"
        assert len(classification.keywords) == 3
        assert classification.estimated_tokens == 250

    def test_classification_validation(self):
        """Test classification field validation."""
        # Confidence should be 0-1
        classification = QueryClassification(
            domain=QueryDomain.MEDICAL,
            confidence=1.5,  # Invalid, will be clamped
            complexity="simple",
            keywords=["diagnosis"],
            estimated_tokens=100
        )

        # Should be clamped to valid range
        assert 0.0 <= classification.confidence <= 1.0


@pytest.mark.unit
class TestModelSelection:
    """Unit tests for ModelSelection model."""

    def test_model_selection_creation(self):
        """Test creating a model selection."""
        selection = ModelSelection(
            model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
            confidence=0.9,
            reasoning="Query contains biomaterials-specific keywords",
            estimated_cost_usd=0.0,
            estimated_time_ms=2500,
            model_name="darwin-biomaterials-local"
        )

        assert selection.model == OllamaModel.DARWIN_BIOMATERIALS_LOCAL
        assert selection.confidence == 0.9
        assert len(selection.reasoning) > 0
        assert selection.estimated_cost_usd == 0.0
        assert selection.estimated_time_ms == 2500

    def test_local_model_cost(self):
        """Test that local models have zero cost."""
        selection = ModelSelection(
            model=OllamaModel.DARWIN_MEDICAL_LOCAL,
            confidence=0.85,
            reasoning="Medical domain detected",
            estimated_cost_usd=0.0,
            estimated_time_ms=3000,
            model_name="darwin-medical-local"
        )

        assert selection.estimated_cost_usd == 0.0
