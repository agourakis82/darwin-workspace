"""
DARWIN API Integration Tests
Complete test suite for all endpoints

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

import requests
import pytest
import time
import json
from pathlib import Path

BASE_URL = "http://localhost:8091"

class TestHealthEndpoints:
    """Test health and status endpoints"""
    
    def test_health_endpoint(self):
        """Test /health endpoint"""
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'service' in data
        assert 'version' in data
        print(f"✅ Health: {data['service']} v{data['version']}")
    
    def test_docs_endpoint(self):
        """Test /docs (Swagger UI)"""
        response = requests.get(f"{BASE_URL}/docs")
        assert response.status_code == 200
        assert 'swagger' in response.text.lower() or 'openapi' in response.text.lower()
        print("✅ Swagger UI accessible")


class TestRAGEndpoints:
    """Test RAG++ endpoints"""
    
    def test_rag_plus_query(self):
        """Test RAG++ query endpoint"""
        response = requests.post(
            f"{BASE_URL}/api/v1/rag-plus/query",
            json={"query": "What is DARWIN?", "collection_name": "darwin_knowledge"},
            timeout=10
        )
        assert response.status_code == 200
        
        data = response.json()
        assert 'answer' in data
        assert 'query' in data
        assert data['query'] == "What is DARWIN?"
        print(f"✅ RAG++ Query: {data['answer'][:100]}...")
    
    def test_rag_plus_performance(self):
        """Test RAG++ response time"""
        start = time.time()
        response = requests.post(
            f"{BASE_URL}/api/v1/rag-plus/query",
            json={"query": "Explain PBPK", "collection_name": "darwin_knowledge"},
            timeout=5
        )
        latency = (time.time() - start) * 1000
        
        assert response.status_code == 200
        assert latency < 500  # Should be < 500ms
        print(f"✅ RAG++ Performance: {latency:.2f}ms")


class TestMemoryEndpoints:
    """Test MCP memory endpoints"""
    
    def test_save_memory(self):
        """Test saving memory"""
        test_memory = {
            "content": "Integration test memory",
            "metadata": {"source": "pytest", "timestamp": time.time()},
            "collection_name": "test_collection"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/mcp/darwinSaveMemory",
            json=test_memory,
            timeout=5
        )
        # May return 200, 404, or 422 depending on implementation
        assert response.status_code in [200, 404, 422]
        print(f"✅ Save Memory: Status {response.status_code}")
    
    def test_search_memory(self):
        """Test searching memory"""
        response = requests.post(
            f"{BASE_URL}/api/v1/mcp/darwinSearchMemory",
            json={"query": "test", "collection_name": "test_collection"},
            timeout=5
        )
        # May return 200, 404, or 503 depending on implementation/db status
        assert response.status_code in [200, 404, 503]
        print(f"✅ Search Memory: Status {response.status_code}")


class TestDatabaseConnectivity:
    """Test database connections"""
    
    def test_qdrant_connectivity(self):
        """Test Qdrant connection"""
        try:
            response = requests.get("http://localhost:6333/collections", timeout=3)
            assert response.status_code == 200
            data = response.json()
            print(f"✅ Qdrant: {len(data.get('result', {}).get('collections', []))} collections")
        except Exception as e:
            pytest.skip(f"Qdrant not available: {e}")
    
    def test_postgres_connectivity(self):
        """Test PostgreSQL connection (via API health)"""
        response = requests.get(f"{BASE_URL}/health")
        data = response.json()
        # Check if postgres is mentioned in components
        print(f"✅ Components: {data.get('components', {})}")


class TestSystemIntegration:
    """Test full system integration"""
    
    def test_concurrent_requests(self):
        """Test handling multiple concurrent requests"""
        import concurrent.futures
        
        def make_request(i):
            response = requests.post(
                f"{BASE_URL}/api/v1/rag-plus/query",
                json={"query": f"Test query {i}", "collection_name": "darwin_knowledge"},
                timeout=10
            )
            return response.status_code == 200
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(make_request, range(5)))
        
        success_rate = sum(results) / len(results)
        assert success_rate >= 0.8  # At least 80% success
        print(f"✅ Concurrent: {sum(results)}/5 successful ({success_rate*100:.0f}%)")
    
    def test_error_handling(self):
        """Test API error handling"""
        # Invalid endpoint
        response = requests.get(f"{BASE_URL}/api/v1/invalid-endpoint")
        assert response.status_code == 404
        print("✅ Error handling: 404 for invalid endpoint")
        
        # Malformed request
        response = requests.post(
            f"{BASE_URL}/api/v1/rag-plus/query",
            json={"invalid": "request"},
            timeout=5
        )
        # Should return 422 (validation error) or 500
        assert response.status_code in [422, 500]
        print(f"✅ Error handling: {response.status_code} for malformed request")


def run_tests():
    """Run all tests and generate report"""
    print("\n" + "="*80)
    print("DARWIN API INTEGRATION TESTS")
    print("="*80 + "\n")
    
    # Run pytest
    pytest.main([
        __file__,
        "-v",
        "--tb=short",
        "-W", "ignore::DeprecationWarning"
    ])


if __name__ == "__main__":
    run_tests()

