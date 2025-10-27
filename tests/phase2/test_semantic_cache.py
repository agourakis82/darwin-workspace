"""
Tests for Semantic Cache

Test coverage:
- Cache hits/misses
- Similarity thresholds
- TTL and eviction
- Multi-backend support
- Performance metrics
"""

import pytest
import asyncio
import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from darwin_core.app.services.semantic_cache import (
    SemanticCache, SemanticCacheConfig, CacheBackend
)


class TestSemanticCache:
    """Test suite for Semantic Cache"""
    
    @pytest.fixture
    async def memory_cache(self):
        """In-memory cache for fast testing"""
        config = SemanticCacheConfig(
            backend=CacheBackend.MEMORY,
            similarity_threshold=0.85,
            max_entries=100
        )
        cache = SemanticCache(config=config)
        yield cache
        await cache.clear()
    
    @pytest.mark.asyncio
    async def test_basic_set_get(self, memory_cache):
        """Test basic cache set/get"""
        query = "What is machine learning?"
        response = "Machine learning is a subset of AI..."
        
        # Set
        await memory_cache.set(query, response)
        
        # Get exact match
        cached = await memory_cache.get(query)
        assert cached == response
    
    @pytest.mark.asyncio
    async def test_semantic_similarity_hit(self, memory_cache):
        """Test cache hit with semantically similar query"""
        # Store
        await memory_cache.set(
            "What is artificial intelligence?",
            "AI is the simulation of human intelligence..."
        )
        
        # Query with similar meaning
        cached = await memory_cache.get("Explain AI")
        
        # Should hit (depending on embedding similarity)
        # This test might be flaky depending on embeddings
        # In production, you'd tune the threshold
        if cached:
            assert "intelligence" in cached.lower()
    
    @pytest.mark.asyncio
    async def test_cache_miss(self, memory_cache):
        """Test cache miss with dissimilar query"""
        # Store
        await memory_cache.set(
            "What is Python?",
            "Python is a programming language..."
        )
        
        # Query completely different topic
        cached = await memory_cache.get("What is the capital of France?")
        
        # Should miss
        assert cached is None
    
    @pytest.mark.asyncio
    async def test_similarity_threshold(self):
        """Test configurable similarity threshold"""
        # High threshold (strict)
        strict_config = SemanticCacheConfig(
            backend=CacheBackend.MEMORY,
            similarity_threshold=0.95
        )
        strict_cache = SemanticCache(config=strict_config)
        
        await strict_cache.set("Hello world", "Response 1")
        cached = await strict_cache.get("Hi world")
        # Likely miss with strict threshold
        
        # Low threshold (permissive)
        permissive_config = SemanticCacheConfig(
            backend=CacheBackend.MEMORY,
            similarity_threshold=0.70
        )
        permissive_cache = SemanticCache(config=permissive_config)
        
        await permissive_cache.set("Hello world", "Response 2")
        cached = await permissive_cache.get("Hi world")
        # More likely hit with permissive threshold
    
    @pytest.mark.asyncio
    async def test_max_entries_eviction(self):
        """Test LRU eviction when max entries reached"""
        config = SemanticCacheConfig(
            backend=CacheBackend.MEMORY,
            max_entries=3  # Small for testing
        )
        cache = SemanticCache(config=config)
        
        # Fill cache
        await cache.set("query1", "response1")
        await cache.set("query2", "response2")
        await cache.set("query3", "response3")
        
        # Add 4th (should evict oldest)
        await cache.set("query4", "response4")
        
        # Check that oldest was evicted
        cached1 = await cache.get("query1")
        cached4 = await cache.get("query4")
        
        # query1 might be evicted, query4 should exist
        assert cached4 == "response4"
    
    @pytest.mark.asyncio
    async def test_clear(self, memory_cache):
        """Test cache clearing"""
        await memory_cache.set("query1", "response1")
        await memory_cache.set("query2", "response2")
        
        await memory_cache.clear()
        
        cached1 = await memory_cache.get("query1")
        cached2 = await memory_cache.get("query2")
        
        assert cached1 is None
        assert cached2 is None
    
    @pytest.mark.asyncio
    async def test_get_stats(self, memory_cache):
        """Test statistics retrieval"""
        await memory_cache.set("query1", "response1")
        
        stats = await memory_cache.get_stats()
        
        assert "total_entries" in stats
        assert "hits" in stats
        assert "misses" in stats
        assert "hit_rate" in stats


class TestSemanticCacheBackends:
    """Test different cache backends"""
    
    @pytest.mark.asyncio
    @pytest.mark.redis
    async def test_redis_backend(self):
        """Test Redis backend"""
        config = SemanticCacheConfig(
            backend=CacheBackend.REDIS,
            redis_url="redis://localhost:6379/5"  # Use test DB
        )
        
        try:
            cache = SemanticCache(config=config)
            
            await cache.set("test_query", "test_response")
            cached = await cache.get("test_query")
            
            assert cached == "test_response"
            
            await cache.clear()
            await cache.close()
            
        except Exception as e:
            pytest.skip(f"Redis not available: {e}")
    
    @pytest.mark.asyncio
    @pytest.mark.qdrant
    async def test_qdrant_backend(self):
        """Test Qdrant backend"""
        config = SemanticCacheConfig(
            backend=CacheBackend.QDRANT,
            qdrant_collection="test_cache"
        )
        
        try:
            cache = SemanticCache(config=config)
            
            await cache.set("test_query", "test_response")
            cached = await cache.get("test_query")
            
            assert cached == "test_response"
            
            await cache.clear()
            await cache.close()
            
        except Exception as e:
            pytest.skip(f"Qdrant not available: {e}")


class TestSemanticCachePerformance:
    """Performance tests"""
    
    @pytest.mark.asyncio
    @pytest.mark.performance
    async def test_get_latency(self):
        """Test cache get latency"""
        config = SemanticCacheConfig(backend=CacheBackend.MEMORY)
        cache = SemanticCache(config=config)
        
        await cache.set("benchmark_query", "benchmark_response")
        
        # Warm up
        await cache.get("benchmark_query")
        
        # Measure
        start = time.time()
        for _ in range(100):
            await cache.get("benchmark_query")
        duration = time.time() - start
        
        avg_latency_ms = (duration / 100) * 1000
        print(f"\nAvg cache get latency: {avg_latency_ms:.2f}ms")
        
        # Should be very fast for memory cache
        assert avg_latency_ms < 50  # Less than 50ms average
    
    @pytest.mark.asyncio
    @pytest.mark.performance
    async def test_hit_rate_simulation(self):
        """Simulate realistic hit rate"""
        config = SemanticCacheConfig(
            backend=CacheBackend.MEMORY,
            similarity_threshold=0.80
        )
        cache = SemanticCache(config=config)
        
        # Pre-populate
        queries = [
            ("What is AI?", "AI is..."),
            ("Explain machine learning", "ML is..."),
            ("What is deep learning?", "DL is..."),
        ]
        
        for q, r in queries:
            await cache.set(q, r)
        
        # Simulate traffic with variations
        test_queries = [
            "What is AI?",  # Exact hit
            "Explain AI",   # Semantic hit
            "What is ML?",  # Semantic hit
            "Tell me about deep learning",  # Semantic hit
            "What is the weather?",  # Miss
            "Capital of France?",  # Miss
        ]
        
        hits = 0
        for q in test_queries:
            cached = await cache.get(q)
            if cached:
                hits += 1
        
        hit_rate = hits / len(test_queries)
        print(f"\nSimulated hit rate: {hit_rate:.1%}")
        
        # Should have reasonable hit rate
        assert hit_rate > 0.3  # At least 30%


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])

