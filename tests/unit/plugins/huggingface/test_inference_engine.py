"""
Unit Tests for HuggingFace Inference Engine

Tests coverage:
- Model loading (CPU/GPU)
- Inference for different tasks
- Memory management
- Model caching
- Concurrent inference
- Model unloading
- GPU availability detection
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch, PropertyMock
import torch

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import (
    InferenceRequest, TextGenerationRequest, TextClassificationRequest,
    NamedEntityRecognitionRequest, QuestionAnsweringRequest, EmbeddingRequest,
    ModelTask
)


class TestInferenceEngine:
    """Test suite for InferenceEngine"""
    
    @pytest.fixture
    def mock_torch_cuda(self):
        """Mock torch.cuda"""
        with patch("torch.cuda.is_available") as mock_cuda:
            mock_cuda.return_value = False  # Default to CPU
            yield mock_cuda
    
    @pytest.fixture
    def engine(self, mock_torch_cuda):
        """Create an InferenceEngine instance"""
        return InferenceEngine()
    
    @pytest.fixture
    def mock_pipeline(self):
        """Mock transformers pipeline"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipe:
            pipe_instance = MagicMock()
            pipe_instance.return_value = [{"generated_text": "test output"}]
            mock_pipe.return_value = pipe_instance
            yield mock_pipe
    
    @pytest.mark.asyncio
    async def test_engine_initialization_cpu(self, mock_torch_cuda):
        """Test engine initialization with CPU"""
        mock_torch_cuda.return_value = False
        engine = InferenceEngine()
        
        assert engine.device == "cpu"
        assert len(engine.loaded_models) == 0
    
    @pytest.mark.asyncio
    async def test_engine_initialization_gpu(self):
        """Test engine initialization with GPU"""
        with patch("torch.cuda.is_available", return_value=True):
            engine = InferenceEngine()
            assert engine.device == "cuda"
    
    @pytest.mark.asyncio
    async def test_run_inference_basic(self, engine, mock_pipeline):
        """Test basic inference"""
        request = InferenceRequest(
            model_id="gpt2",
            inputs="Hello world",
            task=ModelTask.TEXT_GENERATION
        )
        
        result = await engine.run_inference(request)
        
        assert result.model_id == "gpt2"
        assert result.task == ModelTask.TEXT_GENERATION
        assert len(result.outputs) > 0
        assert result.inference_time > 0
    
    @pytest.mark.asyncio
    async def test_run_inference_with_parameters(self, engine, mock_pipeline):
        """Test inference with custom parameters"""
        request = InferenceRequest(
            model_id="gpt2",
            inputs="Hello",
            task=ModelTask.TEXT_GENERATION,
            parameters={"max_length": 50, "temperature": 0.8}
        )
        
        result = await engine.run_inference(request)
        
        assert result.parameters_used == request.parameters
    
    @pytest.mark.asyncio
    async def test_run_inference_batch_inputs(self, engine, mock_pipeline):
        """Test inference with batch inputs"""
        request = InferenceRequest(
            model_id="gpt2",
            inputs=["Hello", "World", "Test"],
            task=ModelTask.TEXT_GENERATION
        )
        
        mock_pipeline.return_value.return_value = [
            {"generated_text": "output1"},
            {"generated_text": "output2"},
            {"generated_text": "output3"}
        ]
        
        result = await engine.run_inference(request)
        
        assert len(result.outputs) == 3
    
    @pytest.mark.asyncio
    async def test_generate_text(self, engine, mock_pipeline):
        """Test text generation"""
        request = TextGenerationRequest(
            model_id="gpt2",
            prompt="Once upon a time",
            max_length=100,
            temperature=0.7
        )
        
        mock_pipeline.return_value.return_value = [{
            "generated_text": "Once upon a time there was a kingdom"
        }]
        
        result = await engine.generate_text(request)
        
        assert result.model_id == "gpt2"
        assert result.prompt == "Once upon a time"
        assert "there was a kingdom" in result.generated_text
        assert result.parameters["temperature"] == 0.7
    
    @pytest.mark.asyncio
    async def test_generate_text_removes_prompt(self, engine, mock_pipeline):
        """Test that generated text removes original prompt"""
        request = TextGenerationRequest(
            model_id="gpt2",
            prompt="Hello"
        )
        
        mock_pipeline.return_value.return_value = [{
            "generated_text": "Hello world! How are you?"
        }]
        
        result = await engine.generate_text(request)
        
        # Should remove "Hello" from the beginning
        assert not result.generated_text.startswith("Hello")
        assert "world" in result.generated_text
    
    @pytest.mark.asyncio
    async def test_classify_text(self, engine, mock_pipeline):
        """Test text classification"""
        request = TextClassificationRequest(
            model_id="distilbert-base-uncased-finetuned-sst-2-english",
            text="This movie is great!"
        )
        
        mock_pipeline.return_value.return_value = [[
            {"label": "POSITIVE", "score": 0.95},
            {"label": "NEGATIVE", "score": 0.05}
        ]]
        
        result = await engine.classify_text(request)
        
        assert result.predicted_label == "POSITIVE"
        assert result.confidence == 0.95
        assert len(result.labels) == 2
        assert len(result.scores) == 2
    
    @pytest.mark.asyncio
    async def test_classify_text_zero_shot(self, engine, mock_pipeline):
        """Test zero-shot classification"""
        request = TextClassificationRequest(
            model_id="facebook/bart-large-mnli",
            text="This is about politics",
            labels=["politics", "sports", "technology"]
        )
        
        mock_pipeline.return_value.return_value = [
            {"label": "politics", "score": 0.9},
            {"label": "technology", "score": 0.07},
            {"label": "sports", "score": 0.03}
        ]
        
        result = await engine.classify_text(request)
        
        assert result.predicted_label == "politics"
        assert result.confidence > 0.5
    
    @pytest.mark.asyncio
    async def test_extract_entities(self, engine, mock_pipeline):
        """Test named entity recognition"""
        request = NamedEntityRecognitionRequest(
            model_id="dslim/bert-base-NER",
            text="Apple Inc. was founded in California by Steve Jobs."
        )
        
        mock_pipeline.return_value.return_value = [
            {"word": "Apple Inc.", "entity": "ORG", "score": 0.99, "start": 0, "end": 10},
            {"word": "California", "entity": "LOC", "score": 0.98, "start": 28, "end": 38},
            {"word": "Steve Jobs", "entity": "PER", "score": 0.97, "start": 42, "end": 52}
        ]
        
        result = await engine.extract_entities(request)
        
        assert len(result.entities) == 3
        assert result.entities[0]["label"] == "ORG"
        assert result.entities[1]["label"] == "LOC"
        assert result.entities[2]["label"] == "PER"
    
    @pytest.mark.asyncio
    async def test_answer_question(self, engine, mock_pipeline):
        """Test question answering"""
        request = QuestionAnsweringRequest(
            model_id="distilbert-base-cased-distilled-squad",
            question="What is the capital of France?",
            context="Paris is the capital and largest city of France."
        )
        
        mock_pipeline.return_value.return_value = {
            "answer": "Paris",
            "score": 0.95,
            "start": 0,
            "end": 5
        }
        
        result = await engine.answer_question(request)
        
        assert result.answer == "Paris"
        assert result.confidence == 0.95
        assert result.start_position == 0
        assert result.end_position == 5
    
    @pytest.mark.asyncio
    async def test_generate_embeddings(self, engine, mock_pipeline):
        """Test embedding generation"""
        request = EmbeddingRequest(
            model_id="sentence-transformers/all-MiniLM-L6-v2",
            texts=["Hello world", "Test sentence"]
        )
        
        # Mock embeddings - flat lists
        mock_pipeline.return_value.return_value = [
            [0.1, 0.2, 0.3, 0.4],
            [0.5, 0.6, 0.7, 0.8]
        ]
        
        result = await engine.generate_embeddings(request)
        
        assert len(result.embeddings) == 2
        assert result.dimension == 4
        # normalize field reflects the request parameter
        assert isinstance(result.normalize, bool)
    
    @pytest.mark.asyncio
    async def test_generate_embeddings_normalized(self, engine, mock_pipeline):
        """Test normalized embedding generation"""
        request = EmbeddingRequest(
            model_id="sentence-transformers/all-MiniLM-L6-v2",
            texts=["Test"],
            normalize=True
        )
        
        mock_pipeline.return_value.return_value = [
            [[3.0, 4.0]]  # Will be normalized to [0.6, 0.8]
        ]
        
        result = await engine.generate_embeddings(request)
        
        assert result.normalize
        # Check if embedding is normalized (length = 1)
        embedding = result.embeddings[0]
        length = sum(x**2 for x in embedding)**0.5
        assert abs(length - 1.0) < 0.01  # Close to 1
    
    @pytest.mark.asyncio
    async def test_model_caching(self, engine, mock_pipeline):
        """Test that models are cached"""
        request1 = InferenceRequest(
            model_id="gpt2",
            inputs="Test 1",
            task=ModelTask.TEXT_GENERATION
        )
        
        request2 = InferenceRequest(
            model_id="gpt2",
            inputs="Test 2",
            task=ModelTask.TEXT_GENERATION
        )
        
        await engine.run_inference(request1)
        await engine.run_inference(request2)
        
        # Model should be loaded only once
        assert "gpt2_text-generation" in engine.loaded_models
        assert mock_pipeline.call_count == 1  # Called only once
    
    @pytest.mark.asyncio
    async def test_unload_model(self, engine, mock_pipeline):
        """Test model unloading"""
        # Load a model first
        request = InferenceRequest(
            model_id="gpt2",
            inputs="Test",
            task=ModelTask.TEXT_GENERATION
        )
        await engine.run_inference(request)
        
        assert len(engine.loaded_models) > 0
        
        # Unload the model
        result = await engine.unload_model("gpt2")
        
        assert result is True
        assert len(engine.loaded_models) == 0
    
    @pytest.mark.asyncio
    async def test_unload_model_clears_gpu_cache(self, engine, mock_pipeline):
        """Test that unloading model clears GPU cache"""
        with patch("torch.cuda.is_available", return_value=True):
            with patch("torch.cuda.empty_cache") as mock_empty_cache:
                engine_gpu = InferenceEngine()
                
                # Load a model
                request = InferenceRequest(
                    model_id="gpt2",
                    inputs="Test",
                    task=ModelTask.TEXT_GENERATION
                )
                await engine_gpu.run_inference(request)
                
                # Unload
                await engine_gpu.unload_model("gpt2")
                
                # Check GPU cache was cleared
                mock_empty_cache.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_loaded_models(self, engine, mock_pipeline):
        """Test getting list of loaded models"""
        # Initially empty
        models = await engine.get_loaded_models()
        assert len(models) == 0
        
        # Load a model
        request = InferenceRequest(
            model_id="gpt2",
            inputs="Test",
            task=ModelTask.TEXT_GENERATION
        )
        await engine.run_inference(request)
        
        # Check loaded models
        models = await engine.get_loaded_models()
        assert len(models) > 0
        assert any("gpt2" in model for model in models)
    
    @pytest.mark.asyncio
    async def test_get_model_status_loaded(self, engine, mock_pipeline):
        """Test getting status of a loaded model"""
        # Load a model
        request = InferenceRequest(
            model_id="gpt2",
            inputs="Test",
            task=ModelTask.TEXT_GENERATION
        )
        await engine.run_inference(request)
        
        status = await engine.get_model_status("gpt2")
        
        assert status["model_id"] == "gpt2"
        assert status["loaded"] is True
        assert "text-generation" in status["loaded_tasks"]
        assert status["device"] == "cpu"
    
    @pytest.mark.asyncio
    async def test_get_model_status_not_loaded(self, engine):
        """Test getting status of a model that's not loaded"""
        status = await engine.get_model_status("nonexistent-model")
        
        assert status["model_id"] == "nonexistent-model"
        assert status["loaded"] is False
    
    @pytest.mark.asyncio
    async def test_get_model_status_with_gpu_memory(self, engine, mock_pipeline):
        """Test model status includes GPU memory info"""
        with patch("torch.cuda.is_available", return_value=True):
            with patch("torch.cuda.memory_allocated", return_value=1000000):
                with patch("torch.cuda.memory_reserved", return_value=2000000):
                    engine_gpu = InferenceEngine()
                    
                    # Load a model
                    request = InferenceRequest(
                        model_id="gpt2",
                        inputs="Test",
                        task=ModelTask.TEXT_GENERATION
                    )
                    await engine_gpu.run_inference(request)
                    
                    status = await engine_gpu.get_model_status("gpt2")
                    
                    assert "gpu_memory" in status
                    assert status["gpu_memory"]["allocated"] == 1000000
                    assert status["gpu_memory"]["reserved"] == 2000000
    
    @pytest.mark.asyncio
    async def test_clear_cache(self, engine, mock_pipeline):
        """Test clearing all models from cache"""
        # Load multiple models
        for model_id in ["gpt2", "bert-base-uncased"]:
            request = InferenceRequest(
                model_id=model_id,
                inputs="Test",
                task=ModelTask.TEXT_GENERATION
            )
            await engine.run_inference(request)
        
        assert len(engine.loaded_models) > 0
        
        # Clear cache
        result = await engine.clear_cache()
        
        assert result is True
        assert len(engine.loaded_models) == 0
    
    @pytest.mark.asyncio
    async def test_clear_cache_gpu(self, engine, mock_pipeline):
        """Test that clearing cache also clears GPU memory"""
        with patch("torch.cuda.is_available", return_value=True):
            with patch("torch.cuda.empty_cache") as mock_empty_cache:
                engine_gpu = InferenceEngine()
                
                # Load a model
                request = InferenceRequest(
                    model_id="gpt2",
                    inputs="Test",
                    task=ModelTask.TEXT_GENERATION
                )
                await engine_gpu.run_inference(request)
                
                # Clear cache
                await engine_gpu.clear_cache()
                
                # Verify GPU cache was cleared
                mock_empty_cache.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_concurrent_inference(self, engine, mock_pipeline):
        """Test concurrent inference on same model"""
        import asyncio
        
        requests = [
            InferenceRequest(
                model_id="gpt2",
                inputs=f"Test {i}",
                task=ModelTask.TEXT_GENERATION
            )
            for i in range(5)
        ]
        
        results = await asyncio.gather(*[
            engine.run_inference(req) for req in requests
        ])
        
        assert len(results) == 5
        # Model should still be loaded only once
        assert mock_pipeline.call_count == 1
    
    @pytest.mark.asyncio
    async def test_inference_error_handling(self, engine):
        """Test error handling during inference"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipe:
            mock_pipe.side_effect = Exception("Model loading failed")
            
            request = InferenceRequest(
                model_id="invalid-model",
                inputs="Test",
                task=ModelTask.TEXT_GENERATION
            )
            
            with pytest.raises(Exception):
                await engine.run_inference(request)
    
    @pytest.mark.asyncio
    async def test_different_tasks_same_model(self, engine, mock_pipeline):
        """Test loading same model for different tasks"""
        request1 = InferenceRequest(
            model_id="bert-base-uncased",
            inputs="Test",
            task=ModelTask.TEXT_CLASSIFICATION
        )
        
        request2 = InferenceRequest(
            model_id="bert-base-uncased",
            inputs="Test",
            task=ModelTask.FEATURE_EXTRACTION
        )
        
        await engine.run_inference(request1)
        await engine.run_inference(request2)
        
        # Should load model twice (different tasks)
        assert mock_pipeline.call_count == 2
        assert "bert-base-uncased_text-classification" in engine.loaded_models
        assert "bert-base-uncased_feature-extraction" in engine.loaded_models

