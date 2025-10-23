"""
Unit Tests for HuggingFace Model Search Service

Tests coverage:
- Model search with various queries
- Model info retrieval (valid/invalid)
- Popular models listing
- Trending models  
- Filter by task
- Filter by author
- Error handling and edge cases
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import httpx

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_search import ModelSearchService
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import (
    ModelSearchRequest, ModelTask, ModelFramework
)


class TestModelSearchService:
    """Test suite for ModelSearchService"""
    
    @pytest.fixture
    def service(self):
        """Create a ModelSearchService instance"""
        return ModelSearchService()
    
    @pytest.fixture
    def mock_model_response(self):
        """Mock HuggingFace API model response"""
        return {
            "id": "gpt2",
            "modelId": "gpt2",
            "author": "openai",
            "downloads": 1000000,
            "likes": 5000,
            "pipeline_tag": "text-generation",
            "tags": ["pytorch", "text-generation", "gpt2"],
            "library_name": "transformers",
            "created_at": "2020-01-01T00:00:00Z",
            "last_modified": "2024-01-01T00:00:00Z",
            "license": "mit",
            "language": "en",
            "cardData": {
                "description": "GPT-2 text generation model"
            },
            "config": {}
        }
    
    @pytest.mark.asyncio
    async def test_search_models_basic(self, service, mock_model_response):
        """Test basic model search"""
        request = ModelSearchRequest(
            query="gpt2",
            limit=10
        )
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response]
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.search_models(request)
            
            assert result.total_count == 1
            assert len(result.models) == 1
            assert result.models[0].model_id == "gpt2"
            assert result.query == "gpt2"
    
    @pytest.mark.asyncio
    async def test_search_models_with_task_filter(self, service, mock_model_response):
        """Test model search with task filter"""
        request = ModelSearchRequest(
            query="gpt",
            task=ModelTask.TEXT_GENERATION,
            limit=5
        )
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response]
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.search_models(request)
            
            assert result.total_count == 1
            assert result.filters_applied["task"] == "text-generation"
    
    @pytest.mark.asyncio
    async def test_search_models_with_framework_filter(self, service, mock_model_response):
        """Test model search with framework filter"""
        request = ModelSearchRequest(
            query="bert",
            framework=ModelFramework.PYTORCH,
            limit=10
        )
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response]
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.search_models(request)
            
            assert result.filters_applied["framework"] == "pytorch"
    
    @pytest.mark.asyncio
    async def test_search_models_with_language_filter(self, service, mock_model_response):
        """Test model search with language filter"""
        request = ModelSearchRequest(
            query="translation",
            language="en",
            limit=10
        )
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response]
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.search_models(request)
            
            assert result.filters_applied["language"] == "en"
    
    @pytest.mark.asyncio
    async def test_search_models_http_error(self, service):
        """Test model search with HTTP error"""
        request = ModelSearchRequest(query="test")
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "500 Server Error",
                request=MagicMock(),
                response=MagicMock(status_code=500)
            )
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            with pytest.raises(Exception, match="Failed to search models"):
                await service.search_models(request)
    
    @pytest.mark.asyncio
    async def test_get_model_info_success(self, service, mock_model_response):
        """Test successful model info retrieval"""
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_model_response
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_model_info("gpt2")
            
            assert result is not None
            assert result.model_id == "gpt2"
            assert result.author == "openai"
            assert result.downloads == 1000000
    
    @pytest.mark.asyncio
    async def test_get_model_info_not_found(self, service):
        """Test model info retrieval for non-existent model"""
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "404 Not Found",
                request=MagicMock(),
                response=MagicMock(status_code=404)
            )
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_model_info("nonexistent-model")
            
            assert result is None
    
    @pytest.mark.asyncio
    async def test_get_popular_models(self, service, mock_model_response):
        """Test popular models retrieval"""
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_model_response
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_popular_models("text_generation")
            
            assert result.category == "text_generation"
            assert result.total_count > 0
            assert len(result.models) > 0
    
    @pytest.mark.asyncio
    async def test_get_popular_models_invalid_category(self, service):
        """Test popular models with invalid category"""
        with pytest.raises(ValueError, match="Unknown category"):
            await service.get_popular_models("invalid_category")
    
    @pytest.mark.asyncio
    async def test_get_trending_models(self, service, mock_model_response):
        """Test trending models retrieval"""
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response] * 3
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_trending_models(limit=10)
            
            assert len(result) == 3
            assert all(model.model_id == "gpt2" for model in result)
    
    @pytest.mark.asyncio
    async def test_get_models_by_task(self, service, mock_model_response):
        """Test filtering models by task"""
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response]
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_models_by_task(ModelTask.TEXT_GENERATION, limit=5)
            
            assert len(result) == 1
            assert result[0].model_id == "gpt2"
    
    @pytest.mark.asyncio
    async def test_get_models_by_author(self, service, mock_model_response):
        """Test filtering models by author"""
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response]
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_models_by_author("openai", limit=10)
            
            assert len(result) == 1
            assert result[0].author == "openai"
    
    @pytest.mark.asyncio
    async def test_get_model_files(self, service):
        """Test model files retrieval"""
        mock_files_response = [
            {
                "type": "file",
                "path": "pytorch_model.bin",
                "size": 500000000,
                "download_url": "https://huggingface.co/..."
            },
            {
                "type": "file",
                "path": "config.json",
                "size": 1024,
                "download_url": "https://huggingface.co/..."
            }
        ]
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_files_response
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_model_files("gpt2")
            
            assert len(result) == 2
            assert result[0]["name"] == "pytorch_model.bin"
            assert result[1]["name"] == "config.json"
    
    @pytest.mark.asyncio
    async def test_get_model_config(self, service):
        """Test model config retrieval"""
        mock_config = {
            "model_type": "gpt2",
            "vocab_size": 50257,
            "n_positions": 1024
        }
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_config
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.get_model_config("gpt2")
            
            assert result["model_type"] == "gpt2"
            assert result["vocab_size"] == 50257
    
    @pytest.mark.asyncio
    async def test_parse_model_card(self, service, mock_model_response):
        """Test model card parsing"""
        model_card = service._parse_model_card(mock_model_response)
        
        assert model_card is not None
        assert model_card.model_id == "gpt2"
        assert model_card.author == "openai"
        assert model_card.downloads == 1000000
        assert model_card.likes == 5000
        assert model_card.task == ModelTask.TEXT_GENERATION
    
    def test_parse_model_card_invalid_data(self, service):
        """Test model card parsing with invalid data"""
        invalid_data = {"no_id_field": "test"}
        
        result = service._parse_model_card(invalid_data)
        
        assert result is None
    
    def test_parse_model_card_with_task_mapping(self, service):
        """Test model card parsing with task mapping"""
        data = {
            "id": "test-model",
            "modelId": "test-model",
            "pipeline_tag": "text2text-generation",  # Should map to TEXT_GENERATION
            "tags": [],
            "downloads": 100,
            "likes": 10
        }
        
        result = service._parse_model_card(data)
        
        assert result is not None
        assert result.task == ModelTask.TEXT_GENERATION
    
    @pytest.mark.asyncio
    async def test_search_models_empty_results(self, service):
        """Test model search with no results"""
        request = ModelSearchRequest(query="nonexistent-query")
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = []
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            result = await service.search_models(request)
            
            assert result.total_count == 0
            assert len(result.models) == 0
    
    @pytest.mark.asyncio
    async def test_concurrent_searches(self, service, mock_model_response):
        """Test concurrent model searches"""
        import asyncio
        
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = [mock_model_response]
            mock_response.raise_for_status = MagicMock()
            
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )
            
            requests = [
                ModelSearchRequest(query=f"model{i}")
                for i in range(5)
            ]
            
            results = await asyncio.gather(*[
                service.search_models(req) for req in requests
            ])
            
            assert len(results) == 5
            assert all(r.total_count == 1 for r in results)







