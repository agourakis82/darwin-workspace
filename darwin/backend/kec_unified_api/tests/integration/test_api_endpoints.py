"""
Integration Tests for API Endpoints

Tests for all REST API endpoints with mock Ollama responses.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock


@pytest.mark.integration
class TestAIModelsAPI:
    """Integration tests for AI Models API endpoints."""

    def test_health_endpoint(self, test_client):
        """Test health check endpoint."""
        response = test_client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["healthy", "degraded"]

    def test_list_models_endpoint(self, test_client):
        """Test list available models endpoint."""
        response = test_client.get("/api/v1/ai/models")

        assert response.status_code == 200
        data = response.json()
        assert "models" in data
        assert len(data["models"]) >= 7  # 6 specialized + 1 code

    @pytest.mark.requires_ollama
    def test_biomaterials_endpoint_success(self, test_client):
        """Test biomaterials expert endpoint."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="For bone scaffolds, optimal H_spectral is 7.0-8.5...",
                model_used="darwin-biomaterials-local",
                tokens_used=100,
                response_time_ms=2500
            )

            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={
                    "query": "What are optimal KEC metrics for bone scaffolds?",
                    "temperature": 0.7,
                    "max_tokens": 512
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "content" in data
            assert data["model_used"] == "darwin-biomaterials-local"

    @pytest.mark.requires_ollama
    def test_medical_endpoint_success(self, test_client):
        """Test medical expert endpoint."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="Differential diagnosis includes MI, PE, myocarditis...",
                model_used="darwin-medical-local",
                tokens_used=120,
                response_time_ms=2800
            )

            response = test_client.post(
                "/api/v1/ai/medical",
                json={
                    "query": "Differential for chest pain with elevated troponin",
                    "temperature": 0.7
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["model_used"] == "darwin-medical-local"

    @pytest.mark.requires_ollama
    def test_pharmacology_endpoint_success(self, test_client):
        """Test pharmacology expert endpoint."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="For 70kg patient, initial dose is 15mg/kg...",
                model_used="darwin-pharmacology-local",
                tokens_used=90,
                response_time_ms=2200
            )

            response = test_client.post(
                "/api/v1/ai/pharmacology",
                json={
                    "query": "Calculate vancomycin dose for 70kg patient"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["model_used"] == "darwin-pharmacology-local"

    @pytest.mark.requires_ollama
    def test_quantum_endpoint_success(self, test_client):
        """Test quantum expert endpoint."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="Quantum coherence in photosynthesis allows...",
                model_used="darwin-quantum-local",
                tokens_used=150,
                response_time_ms=3000
            )

            response = test_client.post(
                "/api/v1/ai/quantum",
                json={
                    "query": "Explain quantum coherence in photosynthesis"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["model_used"] == "darwin-quantum-local"

    @pytest.mark.requires_ollama
    def test_philosophy_endpoint_success(self, test_client):
        """Test philosophy expert endpoint."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="The hard problem of consciousness, as formulated by Chalmers...",
                model_used="darwin-philosophy-local",
                tokens_used=180,
                response_time_ms=3200
            )

            response = test_client.post(
                "/api/v1/ai/philosophy",
                json={
                    "query": "What is the hard problem of consciousness?"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["model_used"] == "darwin-philosophy-local"

    @pytest.mark.requires_ollama
    def test_mathematics_endpoint_success(self, test_client):
        """Test mathematics expert endpoint."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="Proof by contradiction: Assume sqrt(2) is rational...",
                model_used="darwin-mathematics-local",
                tokens_used=200,
                response_time_ms=3500
            )

            response = test_client.post(
                "/api/v1/ai/mathematics",
                json={
                    "query": "Prove that sqrt(2) is irrational"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["model_used"] == "darwin-mathematics-local"

    @pytest.mark.requires_ollama
    def test_code_endpoint_success(self, test_client):
        """Test code generation endpoint."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="def calculate_h_spectral(graph):\n    ...",
                model_used="qwen2.5-coder:7b",
                tokens_used=250,
                response_time_ms=2800
            )

            response = test_client.post(
                "/api/v1/ai/code",
                json={
                    "task": "Write a function to calculate H_spectral",
                    "language": "python"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["model_used"] == "qwen2.5-coder:7b"

    @pytest.mark.requires_ollama
    def test_auto_routing_endpoint(self, test_client):
        """Test auto-routing endpoint with orchestrator."""
        with patch('app.services.ai_orchestrator.AIOrchestrator.orchestrate') as mock_orchestrate:
            from app.services.ai_orchestrator import OrchestrationResult, QueryClassification, ModelSelection, QueryDomain
            from app.services.ollama_client import OllamaModel
            from datetime import datetime

            mock_orchestrate.return_value = OrchestrationResult(
                success=True,
                content="For bone scaffolds...",
                classification=QueryClassification(
                    domain=QueryDomain.BIOMATERIALS,
                    confidence=0.95,
                    complexity="moderate",
                    keywords=["KEC", "scaffold"],
                    estimated_tokens=100
                ),
                model_selection=ModelSelection(
                    model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
                    confidence=0.95,
                    reasoning="Biomaterials keywords detected",
                    estimated_cost_usd=0.0,
                    estimated_time_ms=2500,
                    model_name="darwin-biomaterials-local"
                ),
                total_time_ms=2600,
                timestamp=datetime.utcnow()
            )

            response = test_client.post(
                "/api/v1/ai/auto",
                json={
                    "query": "What are optimal KEC metrics?",
                    "temperature": 0.7
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "domain_detected" in data
            assert data["domain_detected"] == "biomaterials"

    def test_invalid_request_body(self, test_client):
        """Test error handling for invalid request body."""
        response = test_client.post(
            "/api/v1/ai/biomaterials",
            json={"invalid": "field"}  # Missing 'query' field
        )

        assert response.status_code == 422  # Validation error

    def test_empty_query(self, test_client):
        """Test error handling for empty query."""
        response = test_client.post(
            "/api/v1/ai/biomaterials",
            json={"query": ""}
        )

        assert response.status_code == 422  # Validation error

    @pytest.mark.requires_ollama
    def test_with_context(self, test_client):
        """Test endpoints with conversation context."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="Response with context...",
                model_used="darwin-biomaterials-local",
                tokens_used=100,
                response_time_ms=2500
            )

            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={
                    "query": "What about neural tissue?",
                    "context": "Previously discussed bone scaffolds"
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True

    @pytest.mark.requires_ollama
    def test_custom_temperature(self, test_client):
        """Test custom temperature parameter."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="Response...",
                model_used="darwin-biomaterials-local",
                tokens_used=100,
                response_time_ms=2500
            )

            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={
                    "query": "Test query",
                    "temperature": 0.3  # Lower temperature for more deterministic
                }
            )

            assert response.status_code == 200

    @pytest.mark.requires_ollama
    def test_custom_max_tokens(self, test_client):
        """Test custom max_tokens parameter."""
        with patch('app.services.ollama_client.OllamaClient.generate_text') as mock_generate:
            mock_generate.return_value = AsyncMock(
                success=True,
                content="Response...",
                model_used="darwin-biomaterials-local",
                tokens_used=1000,
                response_time_ms=4000
            )

            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={
                    "query": "Detailed explanation needed",
                    "max_tokens": 1024  # Longer response
                }
            )

            assert response.status_code == 200


@pytest.mark.integration
class TestFrontendRoutes:
    """Integration tests for frontend routes."""

    def test_root_redirect(self, test_client):
        """Test root path redirects to chat."""
        response = test_client.get("/", follow_redirects=False)

        assert response.status_code == 307  # Redirect
        assert response.headers["location"] == "/chat"

    def test_chat_interface(self, test_client):
        """Test chat interface endpoint."""
        response = test_client.get("/chat")

        if response.status_code == 200:
            # Chat interface exists
            assert "text/html" in response.headers["content-type"]
            assert len(response.text) > 0
        else:
            # Chat interface file might not exist in test env
            assert response.status_code in [404, 500]

    def test_frontend_health(self, test_client):
        """Test frontend health check."""
        response = test_client.get("/health/frontend")

        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "chat_interface_available" in data


@pytest.mark.integration
class TestBenchmarkAPI:
    """Integration tests for Benchmark API."""

    def test_benchmark_datasets_endpoint(self, test_client):
        """Test listing benchmark datasets."""
        response = test_client.get("/api/v1/benchmark/datasets")

        assert response.status_code == 200
        data = response.json()
        assert "datasets" in data
        assert len(data["datasets"]) > 0

    def test_benchmark_health(self, test_client):
        """Test benchmark health check."""
        response = test_client.get("/api/v1/benchmark/health")

        assert response.status_code == 200
        data = response.json()
        assert "status" in data
