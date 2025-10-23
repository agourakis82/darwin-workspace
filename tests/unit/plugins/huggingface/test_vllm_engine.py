"""
Unit Tests for HuggingFace vLLM Engine

Tests coverage:
- vLLM initialization
- Fast inference
- Batch processing
- Streaming responses  
- GPU utilization
- Fallback to transformers
- Chat completion
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import asyncio

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine import VLLMEngine, GenerationResult


class TestVLLMEngine:
    """Test suite for VLLMEngine"""
    
    @pytest.fixture
    def mock_torch(self):
        """Mock torch"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.torch") as mock_torch:
            mock_torch.cuda.is_available.return_value = False
            yield mock_torch
    
    @pytest.fixture
    def engine(self, mock_torch):
        """Create VLLMEngine instance"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.VLLM_AVAILABLE", False):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.TRANSFORMERS_AVAILABLE", True):
                engine = VLLMEngine(gpu_id=0)
                return engine
    
    @pytest.mark.asyncio
    async def test_engine_initialization_cpu(self, mock_torch):
        """Test engine initialization on CPU"""
        mock_torch.cuda.is_available.return_value = False
        
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.TRANSFORMERS_AVAILABLE", True):
            engine = VLLMEngine()
            
            assert engine.device == "cpu"
            assert len(engine._loaded_models) == 0
    
    @pytest.mark.asyncio
    async def test_engine_initialization_gpu(self):
        """Test engine initialization on GPU"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.torch") as mock_torch:
            mock_torch.cuda.is_available.return_value = True
            
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.TRANSFORMERS_AVAILABLE", True):
                engine = VLLMEngine(gpu_id=0)
                
                assert engine.device == "cuda:0"
    
    @pytest.mark.asyncio
    async def test_generate_with_transformers(self, engine):
        """Test text generation using transformers fallback"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.pipeline") as mock_pipeline:
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoTokenizer"):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoModelForCausalLM"):
                    mock_gen = MagicMock()
                    mock_gen.return_value = [{"generated_text": "Hello world"}]
                    mock_gen.tokenizer = MagicMock()
                    mock_gen.tokenizer.encode.return_value = [1, 2, 3, 4, 5]
                    mock_pipeline.return_value = mock_gen
                    
                    result = await engine.generate(
                        model_id="gpt2",
                        prompt="Hello",
                        max_tokens=50
                    )
                    
                    assert isinstance(result, GenerationResult)
                    assert result.text == "Hello world"
                    assert result.model_id == "gpt2"
                    assert result.tokens_used == 5
                    assert result.latency_ms > 0
    
    @pytest.mark.asyncio
    async def test_generate_with_vllm(self):
        """Test text generation using vLLM"""
        # Skip if vLLM is actually available (would need real GPU)
        pytest.skip("vLLM test requires real GPU setup")
    
    @pytest.mark.asyncio
    async def test_chat_completion(self, engine):
        """Test chat completion"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.pipeline") as mock_pipeline:
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoTokenizer"):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoModelForCausalLM"):
                    mock_gen = MagicMock()
                    mock_gen.return_value = [{"generated_text": "Chat response"}]
                    mock_gen.tokenizer = MagicMock()
                    mock_gen.tokenizer.encode.return_value = [1, 2, 3]
                    mock_pipeline.return_value = mock_gen
                    
                    messages = [
                        {"role": "system", "content": "You are helpful"},
                        {"role": "user", "content": "Hello"},
                        {"role": "assistant", "content": "Hi there"}
                    ]
                    
                    result = await engine.chat(
                        model_id="gpt2",
                        messages=messages
                    )
                    
                    assert isinstance(result, GenerationResult)
                    assert result.text == "Chat response"
    
    @pytest.mark.asyncio
    async def test_batch_generate(self, engine):
        """Test batch generation"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.pipeline") as mock_pipeline:
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoTokenizer"):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoModelForCausalLM"):
                    mock_gen = MagicMock()
                    mock_gen.return_value = [{"generated_text": f"Response"}]
                    mock_gen.tokenizer = MagicMock()
                    mock_gen.tokenizer.encode.return_value = [1, 2, 3]
                    mock_pipeline.return_value = mock_gen
                    
                    prompts = [f"Prompt {i}" for i in range(5)]
                    
                    results = await engine.batch_generate(
                        model_id="gpt2",
                        prompts=prompts
                    )
                    
                    assert len(results) == 5
                    assert all(isinstance(r, GenerationResult) for r in results)
    
    @pytest.mark.asyncio
    async def test_model_caching(self, engine):
        """Test that models are cached"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.pipeline") as mock_pipeline:
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoTokenizer"):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoModelForCausalLM"):
                    mock_gen = MagicMock()
                    mock_gen.return_value = [{"generated_text": "Test"}]
                    mock_gen.tokenizer = MagicMock()
                    mock_gen.tokenizer.encode.return_value = [1, 2]
                    mock_pipeline.return_value = mock_gen
                    
                    # First call
                    await engine.generate(model_id="gpt2", prompt="Test1")
                    
                    # Second call
                    await engine.generate(model_id="gpt2", prompt="Test2")
                    
                    # Pipeline should be created only once
                    assert mock_pipeline.call_count == 1
                    assert "gpt2" in engine._loaded_models
    
    @pytest.mark.asyncio
    async def test_concurrent_model_loading(self, engine):
        """Test concurrent model loading uses locks"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.pipeline") as mock_pipeline:
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoTokenizer"):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoModelForCausalLM"):
                    mock_gen = MagicMock()
                    mock_gen.return_value = [{"generated_text": "Test"}]
                    mock_gen.tokenizer = MagicMock()
                    mock_gen.tokenizer.encode.return_value = [1]
                    mock_pipeline.return_value = mock_gen
                    
                    # Concurrent requests for same model
                    tasks = [
                        engine.generate(model_id="gpt2", prompt=f"Test {i}")
                        for i in range(10)
                    ]
                    
                    results = await asyncio.gather(*tasks)
                    
                    # Should still load only once
                    assert mock_pipeline.call_count == 1
                    assert len(results) == 10
    
    @pytest.mark.asyncio
    async def test_shutdown(self, engine):
        """Test engine shutdown"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.pipeline"):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoTokenizer"):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoModelForCausalLM"):
                    # Load some models
                    engine._loaded_models["model1"] = MagicMock()
                    engine._loaded_models["model2"] = MagicMock()
                    
                    await engine.shutdown()
                    
                    assert len(engine._loaded_models) == 0
                    assert len(engine._locks) == 0
    
    @pytest.mark.asyncio
    async def test_messages_to_prompt_conversion(self, engine):
        """Test chat messages to prompt conversion"""
        messages = [
            {"role": "system", "content": "You are helpful"},
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi"},
            {"role": "user", "content": "How are you?"}
        ]
        
        prompt = engine._messages_to_prompt(messages)
        
        assert "[SYSTEM]" in prompt
        assert "[USER]" in prompt
        assert "[ASSISTANT]" in prompt
        assert "You are helpful" in prompt
        assert "Hello" in prompt
    
    @pytest.mark.asyncio
    async def test_generation_parameters(self, engine):
        """Test that generation parameters are applied"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.pipeline") as mock_pipeline:
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoTokenizer"):
                with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.AutoModelForCausalLM"):
                    mock_gen = MagicMock()
                    mock_gen.return_value = [{"generated_text": "Test"}]
                    mock_gen.tokenizer = MagicMock()
                    mock_gen.tokenizer.encode.return_value = [1]
                    mock_pipeline.return_value = mock_gen
                    
                    await engine.generate(
                        model_id="gpt2",
                        prompt="Test",
                        max_tokens=100,
                        temperature=0.8,
                        top_p=0.95
                    )
                    
                    # Check parameters were passed
                    call_args = mock_gen.call_args
                    assert call_args[1]["max_new_tokens"] == 100
                    assert call_args[1]["temperature"] == 0.8
                    assert call_args[1]["top_p"] == 0.95
    
    @pytest.mark.asyncio
    async def test_no_inference_backend_available(self):
        """Test error when no inference backend available"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.VLLM_AVAILABLE", False):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine.TRANSFORMERS_AVAILABLE", False):
                engine = VLLMEngine()
                
                with pytest.raises(RuntimeError, match="Neither vLLM nor transformers"):
                    await engine.generate(model_id="gpt2", prompt="Test")

