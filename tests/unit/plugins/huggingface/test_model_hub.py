"""
Unit Tests for HuggingFace Model Hub Service

Tests coverage:
- Model search
- Model card retrieval
- Model download
- Local model listing
- Model deletion
- Cache management
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_hub import ModelHub, LocalModelInfo


class TestModelHub:
    """Test suite for ModelHub"""
    
    @pytest.fixture
    def hub(self, tmp_path):
        """Create ModelHub instance with temp directory"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_hub.HfApi"):
            hub = ModelHub(models_dir=str(tmp_path / "models"))
            return hub
    
    @pytest.mark.asyncio
    async def test_hub_initialization(self, tmp_path):
        """Test ModelHub initialization"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_hub.HfApi"):
            hub = ModelHub(models_dir=str(tmp_path / "models"))
            
            assert hub.cache_dir.exists()
            assert hub.hf_cache_dir.exists()
            assert hub.api is not None
    
    @pytest.mark.asyncio
    async def test_search_models(self, hub):
        """Test model search"""
        mock_model = MagicMock()
        mock_model.modelId = "gpt2"
        mock_model.author = "openai"
        mock_model.downloads = 1000000
        mock_model.likes = 500
        mock_model.pipeline_tag = "text-generation"
        mock_model.lastModified = "2024-01-01T00:00:00Z"
        mock_model.tags = ["pytorch", "text-generation"]
        mock_model.private = False
        
        hub.api.list_models.return_value = [mock_model]
        
        results = await hub.search("gpt2", limit=10)
        
        assert len(results) == 1
        assert results[0]["modelId"] == "gpt2"
        assert results[0]["author"] == "openai"
    
    @pytest.mark.asyncio
    async def test_search_with_task_filter(self, hub):
        """Test model search with task filter"""
        mock_model = MagicMock()
        mock_model.modelId = "bert-base"
        mock_model.author = "google"
        mock_model.downloads = 500000
        mock_model.likes = 200
        mock_model.pipeline_tag = "text-classification"
        mock_model.lastModified = "2024-01-01"
        mock_model.tags = []
        mock_model.private = False
        
        hub.api.list_models.return_value = [mock_model]
        
        results = await hub.search("bert", task="text-classification")
        
        assert len(results) == 1
        assert results[0]["task"] == "text-classification"
    
    @pytest.mark.asyncio
    async def test_get_model_card(self, hub):
        """Test retrieving model card"""
        mock_card = MagicMock()
        hub.api.model_card.return_value = mock_card
        
        result = await hub.get_model_card("gpt2")
        
        assert result == mock_card
    
    @pytest.mark.asyncio
    async def test_get_model_card_not_found(self, hub):
        """Test retrieving model card for non-existent model"""
        from huggingface_hub.utils import HfHubHTTPError
        
        hub.api.model_card.side_effect = HfHubHTTPError("404")
        
        result = await hub.get_model_card("nonexistent-model")
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_download_model(self, hub, tmp_path):
        """Test downloading a model"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_hub.snapshot_download") as mock_download:
            download_path = tmp_path / "downloaded_model"
            download_path.mkdir()
            (download_path / "config.json").write_text("{}")
            
            mock_download.return_value = str(download_path)
            
            result = await hub.download("gpt2")
            
            assert result["model_id"] == "gpt2"
            assert "local_path" in result
            assert "size_bytes" in result
    
    @pytest.mark.asyncio
    async def test_download_with_quantization(self, hub, tmp_path):
        """Test downloading model with quantization"""
        with patch("darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_hub.snapshot_download") as mock_download:
            download_path = tmp_path / "downloaded_model"
            download_path.mkdir()
            
            mock_download.return_value = str(download_path)
            
            result = await hub.download("gpt2", quantization="4bit")
            
            assert result["quantization"] == "4bit"
            # Verify allow_patterns was passed
            call_kwargs = mock_download.call_args[1]
            assert call_kwargs.get("allow_patterns") is not None
    
    @pytest.mark.asyncio
    async def test_list_local_models_empty(self, hub):
        """Test listing local models when none exist"""
        result = await hub.list_local()
        
        assert len(result) == 0
    
    @pytest.mark.asyncio
    async def test_list_local_models(self, hub, tmp_path):
        """Test listing local models"""
        # Create fake model directories
        model_dir = hub.cache_dir / "gpt2__main"
        model_dir.mkdir(parents=True)
        (model_dir / "config.json").write_text("{}")
        (model_dir / "pytorch_model.bin").write_bytes(b"fake model")
        
        result = await hub.list_local()
        
        assert len(result) > 0
        assert result[0]["model_id"] == "gpt2/main"
        assert "size_bytes" in result[0]
        assert "files" in result[0]
    
    @pytest.mark.asyncio
    async def test_delete_model(self, hub, tmp_path):
        """Test deleting a local model"""
        # Create fake model directory
        model_dir = hub.cache_dir / "test-model__main"
        model_dir.mkdir(parents=True)
        (model_dir / "file.txt").write_text("test")
        
        result = await hub.delete("test-model/main")
        
        assert result["deleted"] is True
        assert result["model_id"] == "test-model/main"
        assert "freed_space_bytes" in result
        assert not model_dir.exists()
    
    @pytest.mark.asyncio
    async def test_delete_model_not_found(self, hub):
        """Test deleting non-existent model"""
        from huggingface_hub.utils import LocalEntryNotFoundError
        
        with pytest.raises(LocalEntryNotFoundError):
            await hub.delete("nonexistent-model")
    
    @pytest.mark.asyncio
    async def test_directory_size_calculation(self, hub, tmp_path):
        """Test directory size calculation"""
        test_dir = tmp_path / "test_size"
        test_dir.mkdir()
        (test_dir / "file1.txt").write_bytes(b"a" * 1000)
        (test_dir / "file2.txt").write_bytes(b"b" * 2000)
        
        size = hub._directory_size(test_dir)
        
        assert size == 3000
    
    @pytest.mark.asyncio
    async def test_search_error_handling(self, hub):
        """Test error handling during search"""
        from huggingface_hub.utils import HfHubHTTPError
        
        hub.api.list_models.side_effect = HfHubHTTPError("Server error")
        
        with pytest.raises(HfHubHTTPError):
            await hub.search("test")







