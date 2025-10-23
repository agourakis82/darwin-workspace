"""
Integration Tests for HuggingFace Plugin Workflows

Tests end-to-end workflows:
- Search → Load → Inference → Unload
- Ensemble workflow
- Embedding workflow
- Fine-tuning workflow (if available)
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_search import ModelSearchService
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import (
    ModelSearchRequest, InferenceRequest, ModelTask
)


@pytest.mark.integration
class TestCompleteWorkflows:
    """Integration tests for complete workflows"""
    
    @pytest.mark.asyncio
    async def test_search_load_inference_workflow(self):
        """Test complete workflow: search → load → inference → unload"""
        with patch("httpx.AsyncClient") as mock_client:
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipeline:
                # Mock search response
                mock_search_response = MagicMock()
                mock_search_response.json.return_value = [{
                    "id": "gpt2",
                    "modelId": "gpt2",
                    "author": "openai",
                    "downloads": 1000000,
                    "likes": 500,
                    "pipeline_tag": "text-generation",
                    "tags": ["pytorch"],
                    "library_name": "transformers"
                }]
                mock_search_response.raise_for_status = MagicMock()
                
                mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                    return_value=mock_search_response
                )
                
                # Mock inference
                mock_pipe = MagicMock()
                mock_pipe.return_value = [{"generated_text": "Test output"}]
                mock_pipeline.return_value = mock_pipe
                
                # Step 1: Search for model
                search_service = ModelSearchService()
                search_request = ModelSearchRequest(query="gpt2", limit=1)
                search_result = await search_service.search_models(search_request)
                
                assert len(search_result.models) > 0
                model_id = search_result.models[0].model_id
                
                # Step 2: Load model and run inference
                engine = InferenceEngine()
                inference_request = InferenceRequest(
                    model_id=model_id,
                    inputs="Hello world",
                    task=ModelTask.TEXT_GENERATION
                )
                inference_result = await engine.run_inference(inference_request)
                
                assert inference_result.model_id == model_id
                assert len(inference_result.outputs) > 0
                
                # Step 3: Verify model is loaded
                loaded_models = await engine.get_loaded_models()
                assert len(loaded_models) > 0
                
                # Step 4: Unload model
                unload_success = await engine.unload_model(model_id)
                assert unload_success is True
                
                # Step 5: Verify model is unloaded
                loaded_models_after = await engine.get_loaded_models()
                assert len(loaded_models_after) == 0
    
    @pytest.mark.asyncio
    async def test_embedding_workflow(self):
        """Test complete embedding workflow"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SENTENCE_TRANSFORMERS_AVAILABLE", True):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer") as mock_st:
                from darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings import EmbeddingsManager
                import numpy as np
                
                # Mock embedding model
                mock_model = MagicMock()
                mock_model.encode.return_value = np.array([
                    [0.1, 0.2, 0.3],
                    [0.4, 0.5, 0.6]
                ])
                mock_st.return_value = mock_model
                
                manager = EmbeddingsManager()
                
                # Step 1: Generate embeddings
                texts = ["First text", "Second text"]
                embeddings = await manager.embed(texts, normalize=True)
                
                assert embeddings.shape == (2, 3)
                
                # Step 2: Compute similarity
                similarity = await manager.similarity("First text", "Second text")
                
                assert 0.0 <= similarity <= 1.0
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_ensemble_workflow(self):
        """Test ensemble workflow with multiple models"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SENTENCE_TRANSFORMERS_AVAILABLE", True):
            with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings.SentenceTransformer"):
                from darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings import EmbeddingsManager
                from darwin.backend.kec_unified_api.app.plugins.huggingface.services.uncertainty import UncertaintyQuantifier
                from darwin.backend.kec_unified_api.app.plugins.huggingface.services.ensemble import EnsembleEngine
                from darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine import GenerationResult
                import numpy as np
                
                # Setup services
                embeddings = EmbeddingsManager()
                uncertainty = UncertaintyQuantifier()
                ensemble = EnsembleEngine(embeddings, uncertainty)
                
                # Mock vLLM engine to return varying opinions
                response_count = [0]
                async def mock_generate(**kwargs):
                    responses = [
                        ("Paris is the capital of France", 0.95),
                        ("The capital of France is Paris", 0.92),
                        ("Paris", 0.88)
                    ]
                    text, conf = responses[response_count[0] % 3]
                    response_count[0] += 1
                    return GenerationResult(
                        text=text,
                        tokens_used=10,
                        latency_ms=100.0,
                        model_id=f"model{response_count[0]}"
                    )
                
                mock_vllm = MagicMock()
                mock_vllm.generate = mock_generate
                ensemble.attach_vllm(mock_vllm)
                
                # Mock embeddings for consensus (3 opinions after filtering)
                embeddings.embed = AsyncMock(return_value=np.array([
                    [0.95, 0.31],
                    [0.94, 0.34],
                    [0.96, 0.28]
                ]))
                
                # Step 1: Run debate
                models = ["model1", "model2", "model3"]
                query = "What is the capital of France?"
                opinions = await ensemble.debate(models, query)
                
                assert len(opinions) == 3
                
                # Step 2: Synthesize consensus
                consensus, score = await ensemble.synthesize_consensus(opinions)
                
                assert consensus != ""
                assert 0.0 <= score <= 1.0
                
                # Step 3: Detect disagreements
                disagreements = await ensemble.detect_disagreements(opinions)
                
                assert isinstance(disagreements, list)
    
    @pytest.mark.asyncio
    async def test_model_lifecycle(self):
        """Test complete model lifecycle"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipeline:
            # Mock pipeline
            mock_pipe = MagicMock()
            mock_pipe.return_value = [{"generated_text": "output"}]
            mock_pipeline.return_value = mock_pipe
            
            engine = InferenceEngine()
            model_id = "gpt2"
            
            # Step 1: Check model not loaded
            status_before = await engine.get_model_status(model_id)
            assert status_before["loaded"] is False
            
            # Step 2: Load model via inference
            request = InferenceRequest(
                model_id=model_id,
                inputs="test",
                task=ModelTask.TEXT_GENERATION
            )
            await engine.run_inference(request)
            
            # Step 3: Check model is loaded
            status_after = await engine.get_model_status(model_id)
            assert status_after["loaded"] is True
            
            # Step 4: Run multiple inferences (should use cached model)
            for i in range(3):
                await engine.run_inference(request)
            
            # Pipeline should be called only once (caching works)
            assert mock_pipeline.call_count == 1
            
            # Step 5: Unload model
            await engine.unload_model(model_id)
            
            # Step 6: Verify unloaded
            status_final = await engine.get_model_status(model_id)
            assert status_final["loaded"] is False
    
    @pytest.mark.asyncio
    async def test_multi_task_workflow(self):
        """Test using same model for multiple tasks"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine.pipeline") as mock_pipeline:
            mock_pipe = MagicMock()
            mock_pipe.return_value = [{"generated_text": "output"}]
            mock_pipeline.return_value = mock_pipe
            
            engine = InferenceEngine()
            model_id = "bert-base-uncased"
            
            # Task 1: Text classification
            request1 = InferenceRequest(
                model_id=model_id,
                inputs="test text",
                task=ModelTask.TEXT_CLASSIFICATION
            )
            await engine.run_inference(request1)
            
            # Task 2: Feature extraction
            request2 = InferenceRequest(
                model_id=model_id,
                inputs="test text",
                task=ModelTask.FEATURE_EXTRACTION
            )
            await engine.run_inference(request2)
            
            # Should load model separately for each task
            assert mock_pipeline.call_count == 2
            loaded_models = await engine.get_loaded_models()
            assert len(loaded_models) == 2

