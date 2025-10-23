"""
Unit Tests for HuggingFace Embeddings Service

Tests coverage:
- Embedding generation
- Batch embedding
- Different embedding models
- Pooling strategies
- Normalization
- Similarity computation
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import numpy as np

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings import EmbeddingsManager


class TestEmbeddingsManager:
    """Test suite for EmbeddingsManager"""
    
    @pytest.fixture
    def manager(self):
        """Create EmbeddingsManager instance"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SENTENCE_TRANSFORMERS_AVAILABLE", True):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer"):
                manager = EmbeddingsManager()
                return manager
    
    @pytest.mark.asyncio
    async def test_embed_basic(self, manager):
        """Test basic embedding generation"""
        texts = ["Hello world", "Test sentence"]
        
        mock_model = MagicMock()
        mock_model.encode.return_value = np.array([[0.1, 0.2], [0.3, 0.4]])
        manager._loaded_models["test-model"] = mock_model
        
        result = await manager.embed(texts, model_id="test-model")
        
        assert result.shape == (2, 2)
        assert isinstance(result, np.ndarray)
    
    @pytest.mark.asyncio
    async def test_embed_normalized(self, manager):
        """Test embedding with normalization"""
        texts = ["Test"]
        
        mock_model = MagicMock()
        # Embedding is already normalized by sentence-transformers when normalize=True
        mock_model.encode.return_value = np.array([[0.6, 0.8]])  # Already normalized
        manager._loaded_models["test-model"] = mock_model
        
        result = await manager.embed(texts, model_id="test-model", normalize=True)
        
        # Check normalization
        norm = np.linalg.norm(result[0])
        assert abs(norm - 1.0) < 0.01
    
    @pytest.mark.asyncio
    async def test_embed_empty_texts(self, manager):
        """Test embedding with empty text list"""
        with pytest.raises(ValueError, match="texts list cannot be empty"):
            await manager.embed([], model_id="test-model")
    
    @pytest.mark.asyncio
    async def test_similarity(self, manager):
        """Test similarity computation"""
        mock_model = MagicMock()
        # Perpendicular vectors: [1, 0] and [0, 1] -> similarity = 0
        mock_model.encode.return_value = np.array([[1.0, 0.0], [0.0, 1.0]])
        manager._loaded_models["test-model"] = mock_model
        
        similarity = await manager.similarity("text1", "text2", model_id="test-model")
        
        assert abs(similarity) < 0.01  # Should be close to 0
    
    @pytest.mark.asyncio
    async def test_similarity_identical(self, manager):
        """Test similarity of identical texts"""
        mock_model = MagicMock()
        mock_model.encode.return_value = np.array([[1.0, 0.0], [1.0, 0.0]])
        manager._loaded_models["test-model"] = mock_model
        
        similarity = await manager.similarity("same", "same", model_id="test-model")
        
        assert abs(similarity - 1.0) < 0.01  # Should be close to 1
    
    @pytest.mark.asyncio
    async def test_list_models(self, manager):
        """Test listing available models"""
        mock_api = MagicMock()
        mock_model_info = MagicMock()
        mock_model_info.modelId = "sentence-transformers/all-MiniLM-L6-v2"
        mock_model_info.author = "sentence-transformers"
        mock_model_info.downloads = 1000000
        mock_model_info.likes = 500
        mock_model_info.pipeline_tag = "sentence-similarity"
        
        mock_api.list_models.return_value = [mock_model_info]
        manager._api = mock_api
        
        result = await manager.list_models(limit=10)
        
        assert len(result) == 1
        assert result[0]["model_id"] == "sentence-transformers/all-MiniLM-L6-v2"
    
    @pytest.mark.asyncio
    async def test_list_models_no_api(self, manager):
        """Test listing models when API is not available"""
        manager._api = None
        
        result = await manager.list_models()
        
        assert result == []
    
    @pytest.mark.asyncio
    async def test_ensure_model_caching(self, manager):
        """Test that models are cached"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer") as mock_st:
            mock_model = MagicMock()
            mock_model.encode.return_value = np.array([[0.1, 0.2]])
            mock_st.return_value = mock_model
            
            # First call
            await manager.embed(["test"], model_id="new-model")
            
            # Second call
            await manager.embed(["test2"], model_id="new-model")
            
            # Model should be loaded only once
            assert mock_st.call_count == 1
            assert "new-model" in manager._loaded_models
    
    @pytest.mark.asyncio
    async def test_concurrent_model_loading(self, manager):
        """Test concurrent model loading uses locks"""
        import asyncio
        
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer") as mock_st:
            mock_model = MagicMock()
            mock_model.encode.return_value = np.array([[0.1, 0.2]])
            mock_st.return_value = mock_model
            
            # Simulate concurrent requests
            tasks = [
                manager.embed(["test"], model_id="concurrent-model")
                for _ in range(5)
            ]
            
            await asyncio.gather(*tasks)
            
            # Model should still be loaded only once due to locks
            assert mock_st.call_count == 1
    
    @pytest.mark.asyncio
    async def test_embed_batch(self, manager):
        """Test batch embedding"""
        texts = [f"Text {i}" for i in range(100)]
        
        mock_model = MagicMock()
        mock_model.encode.return_value = np.random.rand(100, 384)
        manager._loaded_models["test-model"] = mock_model
        
        result = await manager.embed(texts, model_id="test-model")
        
        assert result.shape == (100, 384)
    
    @pytest.mark.asyncio
    async def test_different_embedding_models(self, manager):
        """Test using different embedding models"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer") as mock_st:
            mock_model1 = MagicMock()
            mock_model1.encode.return_value = np.array([[0.1, 0.2]])
            
            mock_model2 = MagicMock()
            mock_model2.encode.return_value = np.array([[0.3, 0.4, 0.5]])
            
            mock_st.side_effect = [mock_model1, mock_model2]
            
            # Use first model
            result1 = await manager.embed(["test"], model_id="model1")
            assert result1.shape[1] == 2
            
            # Use second model
            result2 = await manager.embed(["test"], model_id="model2")
            assert result2.shape[1] == 3
    
    @pytest.mark.asyncio
    async def test_gpu_device_selection(self):
        """Test GPU device selection when available"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SENTENCE_TRANSFORMERS_AVAILABLE", True):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.TORCH_AVAILABLE", True):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.torch") as mock_torch:
                    mock_torch.cuda.is_available.return_value = True
                    
                    with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer"):
                        manager = EmbeddingsManager()
                        
                        assert manager.device == "cuda"
    
    @pytest.mark.asyncio
    async def test_cpu_fallback(self):
        """Test fallback to CPU when CUDA not available"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SENTENCE_TRANSFORMERS_AVAILABLE", True):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.TORCH_AVAILABLE", True):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.torch") as mock_torch:
                    mock_torch.cuda.is_available.return_value = False
                    
                    with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer"):
                        manager = EmbeddingsManager()
                        
                        assert manager.device == "cpu"

