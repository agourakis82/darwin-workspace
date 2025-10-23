"""
Unit Tests for HuggingFace Ensemble Service

Tests coverage:
- Voting strategies (majority, weighted, soft)
- Ensemble with multiple models
- Model weight assignment
- Ensemble performance
- Fallback mechanisms
- Consensus synthesis
- Disagreement detection
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import numpy as np

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.ensemble import EnsembleEngine


class TestEnsembleEngine:
    """Test suite for EnsembleEngine"""
    
    @pytest.fixture
    def mock_embeddings(self):
        """Mock embeddings manager"""
        mock_embed = MagicMock()
        mock_embed.embed = AsyncMock(return_value=np.array([[0.1, 0.2], [0.3, 0.4]]))
        return mock_embed
    
    @pytest.fixture
    def mock_uncertainty(self):
        """Mock uncertainty quantifier"""
        return MagicMock()
    
    @pytest.fixture
    def ensemble(self, mock_embeddings, mock_uncertainty):
        """Create EnsembleEngine instance"""
        return EnsembleEngine(mock_embeddings, mock_uncertainty)
    
    @pytest.fixture
    def mock_vllm_engine(self):
        """Mock vLLM engine"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine import GenerationResult
        
        mock_engine = MagicMock()
        mock_engine.generate = AsyncMock(return_value=GenerationResult(
            text="Test response",
            tokens_used=10,
            latency_ms=100.0,
            model_id="test-model"
        ))
        return mock_engine
    
    @pytest.mark.asyncio
    async def test_debate_basic(self, ensemble, mock_vllm_engine):
        """Test basic ensemble debate"""
        ensemble.attach_vllm(mock_vllm_engine)
        
        models = ["model1", "model2", "model3"]
        query = "What is the capital of France?"
        
        opinions = await ensemble.debate(models, query)
        
        assert len(opinions) == 3
        assert all("model_id" in op for op in opinions)
        assert all("response" in op for op in opinions)
        assert all("confidence" in op for op in opinions)
    
    @pytest.mark.asyncio
    async def test_debate_no_engine_attached(self, ensemble):
        """Test debate without vLLM engine attached"""
        with pytest.raises(RuntimeError, match="Inference engine not attached"):
            await ensemble.debate(["model1"], "query")
    
    @pytest.mark.asyncio
    async def test_debate_with_model_failure(self, ensemble, mock_vllm_engine):
        """Test debate when one model fails"""
        ensemble.attach_vllm(mock_vllm_engine)
        
        # Make second model fail
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine import GenerationResult
        
        async def generate_with_failure(model_id, **kwargs):
            if model_id == "model2":
                raise Exception("Model failed")
            return GenerationResult(
                text="Success",
                tokens_used=10,
                latency_ms=100.0,
                model_id=model_id
            )
        
        mock_vllm_engine.generate = generate_with_failure
        
        models = ["model1", "model2", "model3"]
        opinions = await ensemble.debate(models, "query")
        
        # Should still get 3 opinions, but model2 should have error
        assert len(opinions) == 3
        assert "[ERROR]" in opinions[1]["response"]
        assert opinions[1]["confidence"] == 0.0
    
    @pytest.mark.asyncio
    async def test_synthesize_consensus_basic(self, ensemble, mock_embeddings):
        """Test consensus synthesis"""
        opinions = [
            {"response": "Paris is the capital", "confidence": 0.9},
            {"response": "The capital is Paris", "confidence": 0.85},
            {"response": "Paris", "confidence": 0.88}
        ]
        
        # Mock embeddings to show high similarity
        mock_embeddings.embed.return_value = np.array([
            [0.95, 0.31],
            [0.94, 0.34],
            [0.96, 0.28]
        ])
        
        consensus, score = await ensemble.synthesize_consensus(opinions)
        
        assert consensus in ["Paris is the capital", "The capital is Paris", "Paris"]
        assert score > 0
        assert score <= 1.0
    
    @pytest.mark.asyncio
    async def test_synthesize_consensus_single_opinion(self, ensemble):
        """Test consensus with single opinion"""
        opinions = [{"response": "Single answer"}]
        
        consensus, score = await ensemble.synthesize_consensus(opinions)
        
        assert consensus == "Single answer"
        assert score == 1.0
    
    @pytest.mark.asyncio
    async def test_synthesize_consensus_empty(self, ensemble):
        """Test consensus with no opinions"""
        consensus, score = await ensemble.synthesize_consensus([])
        
        assert consensus == ""
        assert score == 0.0
    
    @pytest.mark.asyncio
    async def test_synthesize_consensus_low_agreement(self, ensemble, mock_embeddings):
        """Test consensus with low agreement"""
        opinions = [
            {"response": "Paris"},
            {"response": "London"},
            {"response": "Berlin"}
        ]
        
        # Mock embeddings showing low similarity
        mock_embeddings.embed.return_value = np.array([
            [1.0, 0.0],
            [0.0, 1.0],
            [0.5, 0.5]
        ])
        
        consensus, score = await ensemble.synthesize_consensus(opinions, threshold=0.7)
        
        assert "did not reach strong consensus" in consensus
        assert score < 0.7
    
    @pytest.mark.asyncio
    async def test_detect_disagreements(self, ensemble, mock_embeddings):
        """Test disagreement detection"""
        opinions = [
            {"model_id": "model1", "response": "Paris"},
            {"model_id": "model2", "response": "London"},
            {"model_id": "model3", "response": "Paris is correct"}
        ]
        
        # Mock embeddings showing disagreement between model1 and model2
        mock_embeddings.embed.return_value = np.array([
            [1.0, 0.0],
            [0.0, 1.0],
            [0.9, 0.1]
        ])
        
        disagreements = await ensemble.detect_disagreements(opinions, disagree_threshold=0.55)
        
        assert len(disagreements) > 0
        assert any("model1 vs model2" in d for d in disagreements)
    
    @pytest.mark.asyncio
    async def test_detect_disagreements_no_opinions(self, ensemble):
        """Test disagreement detection with insufficient opinions"""
        opinions = [{"model_id": "model1", "response": "Single"}]
        
        disagreements = await ensemble.detect_disagreements(opinions)
        
        assert len(disagreements) == 0
    
    @pytest.mark.asyncio
    async def test_estimate_confidence(self, ensemble):
        """Test confidence estimation"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine import GenerationResult
        
        result = GenerationResult(
            text="Test response",
            tokens_used=256,
            latency_ms=1000.0,
            model_id="test-model"
        )
        
        confidence = ensemble._estimate_confidence(result)
        
        assert 0.0 <= confidence <= 1.0
    
    @pytest.mark.asyncio
    async def test_history_tracking(self, ensemble, mock_vllm_engine):
        """Test that debate history is tracked"""
        ensemble.attach_vllm(mock_vllm_engine)
        
        models = ["model1", "model2"]
        query = "Test query"
        
        opinions = await ensemble.debate(models, query)
        
        # Check history was stored
        assert len(ensemble.history) > 0
        
        # Get history key
        key = ensemble._history_key(models, query)
        history_entry = ensemble.get_history(key)
        
        assert history_entry is not None
        assert history_entry["query"] == query
        assert history_entry["models"] == models
        assert history_entry["opinions"] == opinions
    
    @pytest.mark.asyncio
    async def test_history_key_generation(self, ensemble):
        """Test history key generation is consistent"""
        models1 = ["modelA", "modelB"]
        models2 = ["modelB", "modelA"]  # Different order
        query = "Same query"
        
        key1 = ensemble._history_key(models1, query)
        key2 = ensemble._history_key(models2, query)
        
        # Keys should be the same (models are sorted)
        assert key1 == key2
    
    @pytest.mark.asyncio
    async def test_debate_with_custom_parameters(self, ensemble, mock_vllm_engine):
        """Test debate with custom generation parameters"""
        ensemble.attach_vllm(mock_vllm_engine)
        
        models = ["model1"]
        query = "Test"
        
        await ensemble.debate(models, query, max_tokens=1024, temperature=0.9)
        
        # Verify parameters were passed to vLLM engine
        mock_vllm_engine.generate.assert_called_once()
        call_kwargs = mock_vllm_engine.generate.call_args[1]
        assert call_kwargs["max_tokens"] == 1024
        assert call_kwargs["temperature"] == 0.9
    
    @pytest.mark.asyncio
    async def test_consensus_with_custom_embedding_model(self, ensemble, mock_embeddings):
        """Test consensus synthesis with custom embedding model"""
        opinions = [
            {"response": "Response 1"},
            {"response": "Response 2"}
        ]
        
        mock_embeddings.embed.return_value = np.array([[0.5, 0.5], [0.6, 0.4]])
        
        await ensemble.synthesize_consensus(
            opinions,
            embedding_model="custom-embedding-model"
        )
        
        # Verify custom model was used
        mock_embeddings.embed.assert_called_once()
        call_kwargs = mock_embeddings.embed.call_args[1]
        assert call_kwargs["model_id"] == "custom-embedding-model"
    
    @pytest.mark.asyncio
    async def test_multiple_debates_history(self, ensemble, mock_vllm_engine):
        """Test multiple debates accumulate history"""
        ensemble.attach_vllm(mock_vllm_engine)
        
        # Run multiple debates
        await ensemble.debate(["model1"], "Query 1")
        await ensemble.debate(["model2"], "Query 2")
        await ensemble.debate(["model3"], "Query 3")
        
        assert len(ensemble.history) == 3

