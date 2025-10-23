"""
API Integration Tests: Memory Endpoints
Tests /api/v1/memory endpoints (save and search) against live backend
"""

import pytest
import httpx

BASE_URL = "http://localhost:8090"


class TestMemoryEndpoints:
    """Test Memory API endpoints"""

    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = httpx.get(f"{BASE_URL}/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "components" in data

    def test_save_memory_endpoint(self):
        """Test saving a memory"""
        memory_data = {
            "title": "Test Memory API",
            "content": "This is a test memory for API testing",
            "domain": "general",
            "platform": "other",
            "tags": ["test", "api"]
        }
        
        response = httpx.post(f"{BASE_URL}/api/v1/memory/save", json=memory_data, timeout=10.0)
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["saved", "success"]  # Backend may return either
        assert "conversation_id" in data

    def test_search_memory_endpoint(self):
        """Test searching memories"""
        search_data = {
            "query": "test",
            "top_k": 3
        }
        
        response = httpx.post(f"{BASE_URL}/api/v1/memory/search", json=search_data, timeout=10.0)
        
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "total_results" in data
        assert isinstance(data["results"], list)

    def test_search_with_domain_filter(self):
        """Test searching with domain filter"""
        search_data = {
            "query": "chemistry",
            "top_k": 5,
            "domain": "chemistry"
        }
        
        response = httpx.post(f"{BASE_URL}/api/v1/memory/search", json=search_data, timeout=10.0)
        
        assert response.status_code == 200
        data = response.json()
        assert "results" in data

    def test_save_invalid_domain(self):
        """Test saving with invalid domain"""
        memory_data = {
            "title": "Invalid Domain",
            "content": "Test",
            "domain": "invalid_domain_xyz",
            "platform": "other"
        }
        
        response = httpx.post(f"{BASE_URL}/api/v1/memory/save", json=memory_data, timeout=10.0)
        
        # Should return validation error
        assert response.status_code == 422

    def test_search_empty_query(self):
        """Test searching with empty query"""
        search_data = {
            "query": "",
            "top_k": 3
        }
        
        response = httpx.post(f"{BASE_URL}/api/v1/memory/search", json=search_data, timeout=10.0)
        
        # Should handle gracefully
        assert response.status_code in [200, 400]


class TestLegacyMemoryAliases:
    """Test legacy alias endpoints for Custom GPT compatibility"""

    def test_darwin_save_memory_alias(self):
        """Test /darwinSaveMemory alias"""
        memory_data = {
            "title": "Legacy Test",
            "content": "Testing legacy alias",
            "domain": "general",
            "platform": "other"
        }
        
        response = httpx.post(f"{BASE_URL}/darwinSaveMemory", json=memory_data, timeout=10.0)
        
        # Should work (or 404 if not configured)
        assert response.status_code in [200, 404]

    def test_darwin_search_memory_alias(self):
        """Test /darwinSearchMemory alias"""
        search_data = {
            "query": "test",
            "top_k": 3
        }
        
        response = httpx.post(f"{BASE_URL}/darwinSearchMemory", json=search_data, timeout=10.0)
        
        # Should work (or 404 if not configured)
        assert response.status_code in [200, 404]

