"""
Tests para Qdrant Hybrid Client - Darwin 2025

pytest tests/test_qdrant_hybrid.py -v
"""

import pytest
import numpy as np
from darwin_core.app.services.qdrant_hybrid_client import (
    get_qdrant_client,
    SearchMode,
    HybridSearchConfig,
    QdrantHybridClient
)


pytest_plugins = ("pytest_asyncio",)


@pytest.fixture
def client():
    """Fixture: Qdrant client (mock ou real)"""
    try:
        client = get_qdrant_client(host="localhost", port=6333)
        if client.initialize():
            return client
        else:
            pytest.skip("Qdrant not available")
    except Exception:
        pytest.skip("Qdrant not available")


@pytest.fixture
def test_collection_name():
    """Fixture: Test collection name"""
    return "test_darwin_collection"


class TestQdrantHybridBasic:
    """Basic Qdrant hybrid client tests"""
    
    def test_initialization(self, client):
        """Test client initialization"""
        assert client is not None
        assert client._initialized is True
    
    def test_create_collection(self, client, test_collection_name):
        """Test collection creation"""
        success = client.create_collection(
            collection_name=test_collection_name,
            vector_size=512,
            enable_sparse=True,
            enable_quantization=True,
            quantization_type="binary"
        )
        
        assert success is True
        
        # Cleanup
        try:
            client.client.delete_collection(test_collection_name)
        except:
            pass
    
    def test_upsert_points(self, client, test_collection_name):
        """Test point insertion"""
        # Create collection
        client.create_collection(
            collection_name=test_collection_name,
            vector_size=128,
            enable_sparse=False
        )
        
        # Insert points
        points = [
            {
                "id": i,
                "vector": np.random.rand(128).tolist(),
                "payload": {"text": f"Document {i}", "category": "test"}
            }
            for i in range(10)
        ]
        
        success = client.upsert_points(test_collection_name, points)
        assert success is True
        
        # Cleanup
        client.client.delete_collection(test_collection_name)


class TestQdrantHybridSearch:
    """Hybrid search tests"""
    
    @pytest.fixture
    def populated_collection(self, client, test_collection_name):
        """Fixture: Collection with data"""
        # Create collection
        client.create_collection(
            collection_name=test_collection_name,
            vector_size=256,
            enable_sparse=True,
            enable_quantization=False
        )
        
        # Insert points
        points = []
        for i in range(50):
            points.append({
                "id": i,
                "vector": {
                    "dense": np.random.rand(256).tolist(),
                    "sparse": np.random.rand(256).tolist()
                },
                "payload": {
                    "text": f"Test document {i}",
                    "score": float(i),
                    "category": "A" if i % 2 == 0 else "B"
                }
            })
        
        client.upsert_points(test_collection_name, points)
        
        yield test_collection_name
        
        # Cleanup
        try:
            client.client.delete_collection(test_collection_name)
        except:
            pass
    
    def test_dense_search(self, client, populated_collection):
        """Test dense-only search"""
        query = np.random.rand(256)
        
        results = client.hybrid_search(
            collection_name=populated_collection,
            query_vector=query,
            config=HybridSearchConfig(top_k=5)
        )
        
        assert len(results) <= 5
        assert all("id" in r for r in results)
        assert all("score" in r for r in results)
        assert all("payload" in r for r in results)
    
    def test_hybrid_search_rrf(self, client, populated_collection):
        """Test hybrid search with RRF"""
        query = {
            "dense": np.random.rand(256),
            "sparse": np.random.rand(256)
        }
        
        config = HybridSearchConfig(
            dense_weight=0.7,
            sparse_weight=0.3,
            use_rrf=True,
            top_k=10
        )
        
        results = client.hybrid_search(
            collection_name=populated_collection,
            query_vector=query,
            config=config
        )
        
        assert len(results) <= 10
        
        # Scores should be in descending order
        scores = [r["score"] for r in results]
        assert scores == sorted(scores, reverse=True)
    
    def test_hybrid_search_linear(self, client, populated_collection):
        """Test hybrid search with linear combination"""
        query = {
            "dense": np.random.rand(256),
            "sparse": np.random.rand(256)
        }
        
        config = HybridSearchConfig(
            dense_weight=0.6,
            sparse_weight=0.4,
            use_rrf=False,  # Linear combination
            top_k=10
        )
        
        results = client.hybrid_search(
            collection_name=populated_collection,
            query_vector=query,
            config=config
        )
        
        assert len(results) <= 10
    
    def test_search_with_filter(self, client, populated_collection):
        """Test search with metadata filter"""
        query = np.random.rand(256)
        
        # Filter: only category A
        filter_dict = {"category": "A"}
        
        results = client.hybrid_search(
            collection_name=populated_collection,
            query_vector=query,
            config=HybridSearchConfig(top_k=10),
            filter=filter_dict
        )
        
        # Verify filter worked
        for result in results:
            assert result["payload"]["category"] == "A"


class TestQdrantQuantization:
    """Quantization tests"""
    
    def test_binary_quantization(self, client):
        """Test binary quantization"""
        collection_name = "test_binary_quant"
        
        success = client.create_collection(
            collection_name=collection_name,
            vector_size=256,
            enable_quantization=True,
            quantization_type="binary"
        )
        
        assert success is True
        
        # Insert some vectors
        points = [
            {
                "id": i,
                "vector": np.random.rand(256).tolist(),
                "payload": {}
            }
            for i in range(10)
        ]
        client.upsert_points(collection_name, points)
        
        # Search should work
        query = np.random.rand(256)
        results = client.hybrid_search(
            collection_name=collection_name,
            query_vector=query,
            config=HybridSearchConfig(top_k=5)
        )
        
        assert len(results) <= 5
        
        # Cleanup
        client.client.delete_collection(collection_name)
    
    def test_scalar_quantization(self, client):
        """Test scalar quantization"""
        collection_name = "test_scalar_quant"
        
        success = client.create_collection(
            collection_name=collection_name,
            vector_size=256,
            enable_quantization=True,
            quantization_type="scalar"
        )
        
        assert success is True
        
        # Cleanup
        client.client.delete_collection(collection_name)


class TestQdrantCollectionInfo:
    """Collection info and stats tests"""
    
    def test_get_collection_info(self, client, test_collection_name):
        """Test getting collection info"""
        # Create collection
        client.create_collection(
            collection_name=test_collection_name,
            vector_size=128
        )
        
        # Get info
        info = client.get_collection_info(test_collection_name)
        
        assert "name" in info
        assert info["name"] == test_collection_name
        assert "vectors_count" in info or "points_count" in info
        
        # Cleanup
        client.client.delete_collection(test_collection_name)


class TestQdrantRRF:
    """Reciprocal Rank Fusion tests"""
    
    def test_rrf_calculation(self, client):
        """Test RRF score calculation"""
        from qdrant_client.models import ScoredPoint
        
        # Mock results
        dense_results = [
            ScoredPoint(id=1, score=0.9, payload={}, vector=None),
            ScoredPoint(id=2, score=0.8, payload={}, vector=None),
            ScoredPoint(id=3, score=0.7, payload={}, vector=None),
        ]
        
        sparse_results = [
            ScoredPoint(id=2, score=0.95, payload={}, vector=None),
            ScoredPoint(id=1, score=0.85, payload={}, vector=None),
            ScoredPoint(id=4, score=0.75, payload={}, vector=None),
        ]
        
        # Apply RRF
        fused = client._reciprocal_rank_fusion(
            dense_results,
            sparse_results,
            k=60,
            dense_weight=0.7,
            sparse_weight=0.3
        )
        
        # Check results
        assert len(fused) == 4  # Union of IDs: 1, 2, 3, 4
        
        # ID 2 should rank high (top in both lists)
        top_ids = [r.id for r in fused[:2]]
        assert 2 in top_ids


class TestQdrantEdgeCases:
    """Edge case tests"""
    
    def test_empty_query(self, client, test_collection_name):
        """Test empty/invalid query"""
        client.create_collection(
            collection_name=test_collection_name,
            vector_size=128
        )
        
        # Empty vector should handle gracefully
        results = client.hybrid_search(
            collection_name=test_collection_name,
            query_vector=np.zeros(128),
            config=HybridSearchConfig(top_k=5)
        )
        
        # Should return some results (or empty if no data)
        assert isinstance(results, list)
        
        # Cleanup
        client.client.delete_collection(test_collection_name)
    
    def test_large_batch_upsert(self, client, test_collection_name):
        """Test large batch insertion"""
        client.create_collection(
            collection_name=test_collection_name,
            vector_size=128
        )
        
        # Large batch
        points = [
            {
                "id": i,
                "vector": np.random.rand(128).tolist(),
                "payload": {"idx": i}
            }
            for i in range(1000)
        ]
        
        success = client.upsert_points(
            test_collection_name,
            points,
            batch_size=100
        )
        
        assert success is True
        
        # Cleanup
        client.client.delete_collection(test_collection_name)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

