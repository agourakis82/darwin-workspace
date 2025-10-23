"""
Integration Tests for HuggingFace Memory Management

Tests:
- Loading multiple models
- Memory limits
- Automatic cleanup
- GPU memory tracking
- OOM handling
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
import asyncio

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import (
    InferenceRequest, ModelTask
)


@pytest.mark.integration
class TestMemoryManagement:
    """Test suite for memory management"""
    
    @pytest.mark.asyncio
    async def test_multiple_models_loading(self):
        """Test loading multiple models simultaneously"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipeline:
            mock_pipe = MagicMock()
            mock_pipe.return_value = [{"generated_text": "output"}]
            mock_pipeline.return_value = mock_pipe
            
            engine = InferenceEngine()
            
            model_ids = ["gpt2", "bert-base-uncased", "distilgpt2"]
            
            # Load all models
            for model_id in model_ids:
                request = InferenceRequest(
                    model_id=model_id,
                    inputs="test",
                    task=ModelTask.TEXT_GENERATION
                )
                await engine.run_inference(request)
            
            # All models should be loaded
            loaded = await engine.get_loaded_models()
            assert len(loaded) >= len(model_ids)
    
    @pytest.mark.asyncio
    async def test_concurrent_model_loading(self):
        """Test concurrent loading of different models"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipeline:
            mock_pipe = MagicMock()
            mock_pipe.return_value = [{"generated_text": "output"}]
            mock_pipeline.return_value = mock_pipe
            
            engine = InferenceEngine()
            
            # Concurrent requests for different models
            model_ids = [f"model{i}" for i in range(5)]
            tasks = [
                engine.run_inference(InferenceRequest(
                    model_id=model_id,
                    inputs="test",
                    task=ModelTask.TEXT_GENERATION
                ))
                for model_id in model_ids
            ]
            
            results = await asyncio.gather(*tasks)
            
            assert len(results) == 5
            # All models should be cached
            assert len(engine.loaded_models) == 5
    
    @pytest.mark.asyncio
    async def test_memory_cleanup_on_unload(self):
        """Test that memory is properly cleaned when unloading models"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline"):
            with patch("torch.cuda.is_available", return_value=True):
                with patch("torch.cuda.empty_cache") as mock_empty_cache:
                    engine = InferenceEngine()
                    
                    # Load model
                    engine.loaded_models["gpt2_text-generation"] = MagicMock()
                    
                    # Unload
                    await engine.unload_model("gpt2")
                    
                    # Verify GPU cache was cleared
                    mock_empty_cache.assert_called_once()
                    assert len(engine.loaded_models) == 0
    
    @pytest.mark.asyncio
    async def test_clear_all_cache(self):
        """Test clearing all models from cache"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline"):
            with patch("torch.cuda.is_available", return_value=True):
                with patch("torch.cuda.empty_cache") as mock_empty_cache:
                    engine = InferenceEngine()
                    
                    # Load multiple models
                    for i in range(5):
                        engine.loaded_models[f"model{i}"] = MagicMock()
                    
                    assert len(engine.loaded_models) == 5
                    
                    # Clear all
                    result = await engine.clear_cache()
                    
                    assert result is True
                    assert len(engine.loaded_models) == 0
                    mock_empty_cache.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_gpu_memory_tracking(self):
        """Test GPU memory tracking"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline"):
            with patch("torch.cuda.is_available", return_value=True):
                with patch("torch.cuda.memory_allocated", return_value=500000000):
                    with patch("torch.cuda.memory_reserved", return_value=1000000000):
                        engine = InferenceEngine()
                        
                        # Load a model
                        engine.loaded_models["gpt2_text-generation"] = MagicMock()
                        
                        # Check status includes GPU memory
                        status = await engine.get_model_status("gpt2")
                        
                        assert "gpu_memory" in status
                        assert status["gpu_memory"]["allocated"] == 500000000
                        assert status["gpu_memory"]["reserved"] == 1000000000
    
    @pytest.mark.asyncio
    async def test_model_reloading(self):
        """Test unloading and reloading a model"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipeline:
            mock_pipe = MagicMock()
            mock_pipe.return_value = [{"generated_text": "output"}]
            mock_pipeline.return_value = mock_pipe
            
            engine = InferenceEngine()
            model_id = "gpt2"
            
            # Load model
            request = InferenceRequest(
                model_id=model_id,
                inputs="test1",
                task=ModelTask.TEXT_GENERATION
            )
            await engine.run_inference(request)
            
            first_load_count = mock_pipeline.call_count
            
            # Unload
            await engine.unload_model(model_id)
            
            # Reload
            await engine.run_inference(request)
            
            # Should be loaded again
            assert mock_pipeline.call_count == first_load_count + 1
    
    @pytest.mark.asyncio
    async def test_selective_unload(self):
        """Test unloading specific models while keeping others"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline"):
            engine = InferenceEngine()
            
            # Load multiple models
            engine.loaded_models["model1_text-generation"] = MagicMock()
            engine.loaded_models["model2_text-generation"] = MagicMock()
            engine.loaded_models["model3_text-classification"] = MagicMock()
            
            # Unload only model1
            await engine.unload_model("model1")
            
            # model1 should be gone, others remain
            loaded = await engine.get_loaded_models()
            assert not any("model1" in m for m in loaded)
            assert any("model2" in m for m in loaded)
            assert any("model3" in m for m in loaded)







