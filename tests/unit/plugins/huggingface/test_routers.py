"""
Unit Tests for HuggingFace Plugin Routers

Tests coverage:
- All model search endpoints
- All inference endpoints
- Request validation
- Error handling
- Response models
"""

import pytest
from starlette.testclient import TestClient
from fastapi import FastAPI
from unittest.mock import AsyncMock, MagicMock, patch

from darwin.backend.kec_unified_api.app.plugins.huggingface.routers import models, inference
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import (
    ModelCard, ModelSearchResponse, ModelTask
)


class TestModelsRouter:
    """Test suite for Models Router"""
    
    @pytest.fixture
    def app(self):
        """Create FastAPI app with models router"""
        app = FastAPI()
        app.include_router(models.router, prefix="/models")
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def mock_search_service(self):
        """Mock ModelSearchService"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.routers.models.get_model_search_service") as mock_svc:
            service = MagicMock()
            mock_svc.return_value = service
            yield service
    
    def test_search_models_endpoint(self, client, mock_search_service):
        """Test /search endpoint"""
        # Setup mock response
        mock_model = ModelCard(
            model_id="gpt2",
            name="GPT-2",
            tags=["text-generation"],
            downloads=1000000,
            likes=500
        )
        mock_response = ModelSearchResponse(
            models=[mock_model],
            total_count=1,
            query="gpt2",
            filters_applied={}
        )
        mock_search_service.search_models = AsyncMock(return_value=mock_response)
        
        response = client.post("/models/search?query=gpt2&limit=10")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 1
        assert len(data["models"]) == 1
    
    def test_search_models_with_filters(self, client, mock_search_service):
        """Test /search endpoint with filters"""
        mock_response = ModelSearchResponse(
            models=[],
            total_count=0,
            query="test",
            filters_applied={"task": "text-generation", "language": "en"}
        )
        mock_search_service.search_models = AsyncMock(return_value=mock_response)
        
        response = client.post(
            "/models/search?query=test&task=text-generation&language=en"
        )
        
        assert response.status_code == 200
    
    def test_search_models_invalid_query(self, client):
        """Test /search endpoint with invalid query"""
        response = client.post("/models/search?query=&limit=10")
        
        # Should fail validation
        assert response.status_code == 422
    
    def test_get_model_info_endpoint(self, client, mock_search_service):
        """Test /info/{model_id} endpoint"""
        mock_model = ModelCard(
            model_id="gpt2",
            name="GPT-2",
            tags=["text-generation"],
            downloads=1000000,
            likes=500
        )
        mock_search_service.get_model_info = AsyncMock(return_value=mock_model)
        mock_search_service.get_model_files = AsyncMock(return_value=[])
        mock_search_service.get_model_config = AsyncMock(return_value={})
        mock_search_service.get_tokenizer_config = AsyncMock(return_value={})
        
        response = client.get("/models/info/gpt2")
        
        assert response.status_code == 200
        data = response.json()
        assert data["model"]["model_id"] == "gpt2"
    
    def test_get_model_info_not_found(self, client, mock_search_service):
        """Test /info/{model_id} for non-existent model"""
        mock_search_service.get_model_info = AsyncMock(return_value=None)
        
        response = client.get("/models/info/nonexistent-model")
        
        assert response.status_code == 404
    
    def test_get_popular_models_endpoint(self, client, mock_search_service):
        """Test /popular endpoint"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import PopularModelsResponse
        
        mock_response = PopularModelsResponse(
            category="text_generation",
            models=[],
            total_count=0
        )
        mock_search_service.get_popular_models = AsyncMock(return_value=mock_response)
        
        response = client.get("/models/popular?category=text_generation")
        
        assert response.status_code == 200
        data = response.json()
        assert data["category"] == "text_generation"
    
    def test_get_trending_models_endpoint(self, client, mock_search_service):
        """Test /trending endpoint"""
        mock_search_service.get_trending_models = AsyncMock(return_value=[])
        
        response = client.get("/models/trending?limit=10")
        
        assert response.status_code == 200
    
    def test_get_models_by_task_endpoint(self, client, mock_search_service):
        """Test /by-task/{task} endpoint"""
        mock_search_service.get_models_by_task = AsyncMock(return_value=[])
        
        response = client.get("/models/by-task/text-generation?limit=5")
        
        assert response.status_code == 200
    
    def test_get_models_by_author_endpoint(self, client, mock_search_service):
        """Test /by-author/{author} endpoint"""
        mock_search_service.get_models_by_author = AsyncMock(return_value=[])
        
        response = client.get("/models/by-author/openai?limit=10")
        
        assert response.status_code == 200


class TestInferenceRouter:
    """Test suite for Inference Router"""
    
    @pytest.fixture
    def app(self):
        """Create FastAPI app with inference router"""
        app = FastAPI()
        app.include_router(inference.router, prefix="/inference")
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def mock_inference_engine(self):
        """Mock InferenceEngine"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.routers.inference.get_inference_engine") as mock_eng:
            engine = MagicMock()
            mock_eng.return_value = engine
            yield engine
    
    def test_text_generation_endpoint(self, client, mock_inference_engine):
        """Test /text-generation endpoint"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import TextGenerationResponse
        
        mock_response = TextGenerationResponse(
            model_id="gpt2",
            generated_text="Hello world!",
            prompt="Hello",
            parameters={"temperature": 0.7},
            inference_time=0.5
        )
        mock_inference_engine.generate_text = AsyncMock(return_value=mock_response)
        
        response = client.post(
            "/inference/text-generation?model_id=gpt2&prompt=Hello&temperature=0.7"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["generated_text"] == "Hello world!"
    
    def test_text_classification_endpoint(self, client, mock_inference_engine):
        """Test /text-classification endpoint"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import TextClassificationResponse
        
        mock_response = TextClassificationResponse(
            model_id="distilbert",
            text="Great movie!",
            labels=["POSITIVE", "NEGATIVE"],
            scores=[0.95, 0.05],
            predicted_label="POSITIVE",
            confidence=0.95,
            inference_time=0.2
        )
        mock_inference_engine.classify_text = AsyncMock(return_value=mock_response)
        
        response = client.post(
            "/inference/text-classification?model_id=distilbert&text=Great%20movie!"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["predicted_label"] == "POSITIVE"
        assert data["confidence"] == 0.95
    
    def test_ner_endpoint(self, client, mock_inference_engine):
        """Test /named-entity-recognition endpoint"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import NamedEntityRecognitionResponse
        
        mock_response = NamedEntityRecognitionResponse(
            model_id="dslim/bert-base-NER",
            text="Apple Inc. is in California",
            entities=[
                {"text": "Apple Inc.", "label": "ORG", "score": 0.99, "start": 0, "end": 10}
            ],
            inference_time=0.3
        )
        mock_inference_engine.extract_entities = AsyncMock(return_value=mock_response)
        
        response = client.post(
            "/inference/named-entity-recognition?model_id=dslim/bert-base-NER&text=Apple%20Inc.%20is%20in%20California"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["entities"]) == 1
    
    def test_question_answering_endpoint(self, client, mock_inference_engine):
        """Test /question-answering endpoint"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import QuestionAnsweringResponse
        
        mock_response = QuestionAnsweringResponse(
            model_id="distilbert-squad",
            question="What is the capital?",
            context="Paris is the capital of France",
            answer="Paris",
            confidence=0.95,
            start_position=0,
            end_position=5,
            inference_time=0.25
        )
        mock_inference_engine.answer_question = AsyncMock(return_value=mock_response)
        
        response = client.post(
            "/inference/question-answering",
            params={
                "model_id": "distilbert-squad",
                "question": "What is the capital?",
                "context": "Paris is the capital of France"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["answer"] == "Paris"
    
    def test_embeddings_endpoint(self, client, mock_inference_engine):
        """Test /embeddings endpoint"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import EmbeddingResponse
        
        mock_response = EmbeddingResponse(
            model_id="all-MiniLM-L6-v2",
            embeddings=[[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]],
            dimension=3,
            normalize=True,
            inference_time=0.15
        )
        mock_inference_engine.generate_embeddings = AsyncMock(return_value=mock_response)
        
        response = client.post(
            "/inference/embeddings",
            json={
                "model_id": "all-MiniLM-L6-v2",
                "texts": ["Hello", "World"],
                "normalize": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["embeddings"]) == 2
        assert data["dimension"] == 3
    
    def test_get_loaded_models_endpoint(self, client, mock_inference_engine):
        """Test /loaded-models endpoint"""
        mock_inference_engine.get_loaded_models = AsyncMock(
            return_value=["gpt2_text-generation", "bert-base_text-classification"]
        )
        
        response = client.get("/inference/loaded-models")
        
        assert response.status_code == 200
        data = response.json()
        assert "loaded_models" in data
        assert len(data["loaded_models"]) == 2
    
    def test_get_model_status_endpoint(self, client, mock_inference_engine):
        """Test /model-status/{model_id} endpoint"""
        mock_status = {
            "model_id": "gpt2",
            "loaded": True,
            "loaded_tasks": ["text-generation"],
            "device": "cpu"
        }
        mock_inference_engine.get_model_status = AsyncMock(return_value=mock_status)
        
        response = client.get("/inference/model-status/gpt2")
        
        assert response.status_code == 200
        data = response.json()
        assert data["loaded"] is True
    
    def test_unload_model_endpoint(self, client, mock_inference_engine):
        """Test /unload-model/{model_id} endpoint"""
        mock_inference_engine.unload_model = AsyncMock(return_value=True)
        
        response = client.post("/inference/unload-model/gpt2")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
    
    def test_clear_cache_endpoint(self, client, mock_inference_engine):
        """Test /clear-cache endpoint"""
        mock_inference_engine.clear_cache = AsyncMock(return_value=True)
        
        response = client.post("/inference/clear-cache")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
    
    def test_error_handling(self, client, mock_inference_engine):
        """Test error handling in routers"""
        mock_inference_engine.generate_text = AsyncMock(
            side_effect=Exception("Model loading failed")
        )
        
        response = client.post(
            "/inference/text-generation?model_id=invalid&prompt=test"
        )
        
        assert response.status_code == 500
        assert "error" in response.json()["detail"].lower()
    
    def test_validation_errors(self, client):
        """Test request validation"""
        # Empty prompt should fail
        response = client.post(
            "/inference/text-generation?model_id=gpt2&prompt="
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_parameter_validation(self, client, mock_inference_engine):
        """Test parameter validation"""
        from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import TextGenerationResponse
        
        mock_response = TextGenerationResponse(
            model_id="gpt2",
            generated_text="test",
            prompt="test",
            parameters={},
            inference_time=0.1
        )
        mock_inference_engine.generate_text = AsyncMock(return_value=mock_response)
        
        # Temperature out of range should fail validation
        response = client.post(
            "/inference/text-generation?model_id=gpt2&prompt=test&temperature=3.0"
        )
        
        assert response.status_code == 422
    
    def test_limit_validation(self, client):
        """Test limit parameter validation"""
        # Limit too high should fail
        response = client.post("/models/search?query=test&limit=1000")
        
        assert response.status_code == 422


class TestRouterIntegration:
    """Test router integration with services"""
    
    @pytest.fixture
    def app(self):
        """Create full FastAPI app with all routers"""
        app = FastAPI()
        app.include_router(models.router, prefix="/models")
        app.include_router(inference.router, prefix="/inference")
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client"""
        return TestClient(app)
    
    def test_cors_headers(self, client):
        """Test CORS headers are present"""
        response = client.options("/models/search")
        
        # FastAPI doesn't automatically handle OPTIONS without CORS middleware
        # Just verify the route exists
        assert response.status_code in [200, 405]
    
    def test_openapi_schema(self, client):
        """Test OpenAPI schema generation"""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        schema = response.json()
        assert "paths" in schema
        assert "/models/search" in schema["paths"]
        assert "/inference/text-generation" in schema["paths"]

