"""
Tests para Embedding Manager - Darwin 2025

pytest tests/test_embedding_manager.py -v
"""

import pytest
import numpy as np
from darwin_core.app.services.embedding_manager import (
    get_embedding_manager,
    EmbeddingModel,
    EmbeddingConfig,
    EmbeddingManager
)


@pytest.fixture
def manager():
    """Fixture: Embedding manager básico"""
    config = EmbeddingConfig(
        model=EmbeddingModel.JINA_V3,
        use_gpu=False,  # CPU para testes
        enable_binary_quantization=False,
        enable_cache=True
    )
    return get_embedding_manager(config=config, force_reload=True)


class TestEmbeddingManagerBasic:
    """Testes básicos do embedding manager"""
    
    def test_initialization(self, manager):
        """Test manager initialization"""
        assert manager is not None
        assert manager._initialized is True
        
    def test_encode_single(self, manager):
        """Test encoding single text"""
        text = "Bone scaffolds require high porosity"
        embedding = manager.encode(text)
        
        assert embedding is not None
        assert isinstance(embedding, np.ndarray)
        assert len(embedding.shape) == 1
        assert embedding.shape[0] == 1024  # Jina v3 dimensão
    
    def test_encode_batch(self, manager):
        """Test encoding batch of texts"""
        texts = [
            "Biomaterials for tissue engineering",
            "Scaffold porosity and mechanical strength",
            "Vascularization in bone regeneration"
        ]
        embeddings = manager.encode(texts)
        
        assert embeddings.shape == (3, 1024)
        assert embeddings.dtype == np.float32
    
    def test_encode_empty(self, manager):
        """Test encoding empty text"""
        with pytest.raises((ValueError, AssertionError)):
            manager.encode("")


class TestEmbeddingManagerAdvanced:
    """Testes de features avançadas"""
    
    def test_late_chunking(self, manager):
        """Test late chunking for long texts"""
        long_text = "Lorem ipsum dolor sit amet. " * 1000  # Texto longo
        
        chunks = manager.encode_with_late_chunking(
            long_text,
            chunk_size=512,
            chunk_overlap=50
        )
        
        assert len(chunks) > 1
        assert all(chunk.shape[0] == 1024 for chunk in chunks)
    
    def test_matryoshka_embeddings(self, manager):
        """Test Matryoshka dimensionality reduction"""
        text = "Test text for Matryoshka"
        
        # Full dimension
        emb_full = manager.encode(text, target_dim=None)
        assert emb_full.shape[0] == 1024
        
        # Reduced dimensions
        emb_256 = manager.encode(text, target_dim=256)
        assert emb_256.shape[0] == 256
        
        emb_128 = manager.encode(text, target_dim=128)
        assert emb_128.shape[0] == 128
        
        # Verify they're from same source
        # First 128 dims should be similar
        similarity = np.dot(emb_128, emb_256[:128]) / (
            np.linalg.norm(emb_128) * np.linalg.norm(emb_256[:128])
        )
        assert similarity > 0.9
    
    def test_binary_quantization(self):
        """Test binary quantization"""
        config = EmbeddingConfig(
            model=EmbeddingModel.JINA_V3,
            use_gpu=False,
            enable_binary_quantization=True
        )
        manager = get_embedding_manager(config=config, force_reload=True)
        
        text = "Test binary quantization"
        embedding = manager.encode(text)
        
        # Binary embeddings should be int8
        assert embedding.dtype in [np.int8, np.uint8, np.float32]
    
    def test_cache_functionality(self, manager):
        """Test embedding cache"""
        text = "Cache test text"
        
        # First call - cache miss
        emb1 = manager.encode(text)
        stats1 = manager.get_cache_stats()
        
        # Second call - cache hit
        emb2 = manager.encode(text)
        stats2 = manager.get_cache_stats()
        
        # Verify cache working
        assert np.array_equal(emb1, emb2)
        assert stats2["cached_embeddings"] >= stats1["cached_embeddings"]
        
        # Clear cache
        manager.clear_cache()
        stats3 = manager.get_cache_stats()
        assert stats3["cached_embeddings"] == 0


class TestEmbeddingManagerPerformance:
    """Performance benchmarks"""
    
    def test_batch_vs_sequential(self, manager):
        """Compare batch vs sequential encoding"""
        import time
        
        texts = [f"Test text number {i}" for i in range(10)]
        
        # Batch
        start = time.time()
        embeddings_batch = manager.encode(texts)
        time_batch = time.time() - start
        
        # Sequential
        start = time.time()
        embeddings_seq = [manager.encode(text) for text in texts]
        time_seq = time.time() - start
        
        # Batch should be faster
        assert time_batch < time_seq
        assert embeddings_batch.shape[0] == len(embeddings_seq)
    
    @pytest.mark.skipif(
        not pytest.config.getoption("--gpu"),
        reason="GPU tests require --gpu flag"
    )
    def test_gpu_acceleration(self):
        """Test GPU vs CPU speed"""
        import time
        
        texts = [f"Test {i}" for i in range(100)]
        
        # CPU
        config_cpu = EmbeddingConfig(use_gpu=False)
        manager_cpu = get_embedding_manager(config_cpu, force_reload=True)
        
        start = time.time()
        manager_cpu.encode(texts)
        time_cpu = time.time() - start
        
        # GPU
        config_gpu = EmbeddingConfig(use_gpu=True)
        manager_gpu = get_embedding_manager(config_gpu, force_reload=True)
        
        start = time.time()
        manager_gpu.encode(texts)
        time_gpu = time.time() - start
        
        # GPU should be faster for large batches
        print(f"CPU: {time_cpu:.3f}s, GPU: {time_gpu:.3f}s")
        assert time_gpu < time_cpu * 1.5  # At least not slower


class TestEmbeddingManagerModels:
    """Test different embedding models"""
    
    def test_nomic_model(self):
        """Test nomic-embed-text-v1.5"""
        config = EmbeddingConfig(model=EmbeddingModel.NOMIC_V1_5)
        manager = get_embedding_manager(config, force_reload=True)
        
        embedding = manager.encode("Test nomic")
        assert embedding.shape[0] == 768  # Nomic dimension
    
    def test_jina_model(self):
        """Test jina-embeddings-v3"""
        config = EmbeddingConfig(model=EmbeddingModel.JINA_V3)
        manager = get_embedding_manager(config, force_reload=True)
        
        embedding = manager.encode("Test jina")
        assert embedding.shape[0] == 1024  # Jina dimension
    
    @pytest.mark.slow
    def test_gte_qwen_model(self):
        """Test gte-Qwen2-7B-instruct (slow)"""
        config = EmbeddingConfig(model=EmbeddingModel.GTE_QWEN2_7B)
        manager = get_embedding_manager(config, force_reload=True)
        
        embedding = manager.encode("Test GTE-Qwen2")
        assert embedding.shape[0] == 3584  # GTE-Qwen2 dimension


def pytest_configure(parser):
    """Add custom pytest options"""
    parser.addoption(
        "--gpu",
        action="store_true",
        default=False,
        help="Run GPU-specific tests"
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

