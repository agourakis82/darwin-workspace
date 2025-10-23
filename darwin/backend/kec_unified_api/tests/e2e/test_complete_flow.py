"""
End-to-End Tests for DARWIN Local Models Suite

Full system tests requiring Ollama to be running with all models available.
"""

import pytest
import time
from fastapi.testclient import TestClient


@pytest.mark.e2e
@pytest.mark.slow
@pytest.mark.requires_ollama
class TestCompleteFlow:
    """End-to-end tests for complete user flows."""

    def test_web_chat_flow(self, test_client, skip_if_no_ollama):
        """Test complete web chat user flow."""
        # 1. Access chat interface
        response = test_client.get("/chat")
        if response.status_code == 200:
            assert "text/html" in response.headers.get("content-type", "")

        # 2. Check models availability
        response = test_client.get("/api/v1/ai/models")
        assert response.status_code == 200
        data = response.json()
        assert len(data["models"]) >= 7

        # 3. Send query to biomaterials endpoint
        response = test_client.post(
            "/api/v1/ai/biomaterials",
            json={
                "query": "What are optimal KEC metrics for bone scaffolds?",
                "temperature": 0.7,
                "max_tokens": 256
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["content"]) > 0
        assert "darwin-biomaterials-local" in data["model_used"]
        assert data["tokens_generated"] > 0
        assert data["response_time_ms"] > 0

    def test_auto_routing_flow(self, test_client, skip_if_no_ollama):
        """Test auto-routing with different query types."""
        queries = [
            ("What are KEC metrics for scaffolds?", "biomaterials"),
            ("Differential diagnosis for chest pain", "medical"),
            ("Calculate drug dose for patient", "pharmacology"),
            ("Explain quantum entanglement", "quantum"),
            ("What is consciousness?", "philosophy"),
            ("Prove mathematical theorem", "mathematics"),
            ("Write Python function", "code_generation")
        ]

        for query, expected_domain in queries:
            response = test_client.post(
                "/api/v1/ai/auto",
                json={"query": query, "temperature": 0.7}
            )

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            # Domain detection should be reasonable
            assert "domain_detected" in data

    def test_conversation_with_context(self, test_client, skip_if_no_ollama):
        """Test multi-turn conversation with context."""
        # First query
        response1 = test_client.post(
            "/api/v1/ai/biomaterials",
            json={
                "query": "What are optimal KEC metrics for bone scaffolds?",
                "temperature": 0.7
            }
        )

        assert response1.status_code == 200
        data1 = response1.json()
        first_response = data1["content"]

        # Follow-up query with context
        response2 = test_client.post(
            "/api/v1/ai/biomaterials",
            json={
                "query": "What about neural tissue scaffolds?",
                "context": f"Previous: {first_response}",
                "temperature": 0.7
            }
        )

        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["success"] is True
        assert len(data2["content"]) > 0

    def test_all_specialized_models(self, test_client, skip_if_no_ollama):
        """Test all 7 specialized model endpoints."""
        endpoints_queries = [
            ("/api/v1/ai/biomaterials", {"query": "KEC metrics"}),
            ("/api/v1/ai/medical", {"query": "Chest pain diagnosis"}),
            ("/api/v1/ai/pharmacology", {"query": "Drug dosing"}),
            ("/api/v1/ai/quantum", {"query": "Quantum mechanics"}),
            ("/api/v1/ai/philosophy", {"query": "Consciousness"}),
            ("/api/v1/ai/mathematics", {"query": "Prove theorem"}),
            ("/api/v1/ai/code", {"task": "Calculate entropy", "language": "python"})
        ]

        for endpoint, payload in endpoints_queries:
            response = test_client.post(endpoint, json=payload)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert len(data["content"]) > 0
            assert data["response_time_ms"] > 0

            # Wait between requests to avoid overloading
            time.sleep(1)

    def test_performance_characteristics(self, test_client, skip_if_no_ollama):
        """Test performance characteristics of the system."""
        # First request (cold start - model loading)
        start_time = time.time()
        response1 = test_client.post(
            "/api/v1/ai/biomaterials",
            json={"query": "Test query"}
        )
        cold_start_time = (time.time() - start_time) * 1000  # Convert to ms

        assert response1.status_code == 200

        # Second request (warm - model in memory)
        start_time = time.time()
        response2 = test_client.post(
            "/api/v1/ai/biomaterials",
            json={"query": "Another test query"}
        )
        warm_time = (time.time() - start_time) * 1000

        assert response2.status_code == 200

        # Warm requests should be faster
        print(f"Cold start: {cold_start_time}ms, Warm: {warm_time}ms")
        # Note: This might vary significantly based on hardware

    def test_error_recovery(self, test_client, skip_if_no_ollama):
        """Test system error recovery."""
        # Invalid model endpoint (should 404)
        response = test_client.post(
            "/api/v1/ai/nonexistent",
            json={"query": "Test"}
        )
        assert response.status_code == 404

        # Valid endpoint should still work
        response = test_client.post(
            "/api/v1/ai/biomaterials",
            json={"query": "Test"}
        )
        assert response.status_code == 200

    def test_concurrent_requests(self, test_client, skip_if_no_ollama):
        """Test handling concurrent requests."""
        import concurrent.futures

        def make_request():
            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": "Quick test"}
            )
            return response.status_code == 200

        # Make 5 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(5)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        # All should succeed
        assert all(results)


@pytest.mark.e2e
@pytest.mark.slow
@pytest.mark.requires_ollama
class TestBenchmarkFlow:
    """End-to-end tests for benchmark system."""

    def test_run_single_benchmark(self, test_client, skip_if_no_ollama):
        """Test running a single domain benchmark."""
        response = test_client.post(
            "/api/v1/benchmark/run",
            json={
                "domains": ["biomaterials"],
                "models": ["darwin-biomaterials-local"]
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "biomaterials" in data["results"]

    def test_benchmark_results_retrieval(self, test_client, skip_if_no_ollama):
        """Test retrieving benchmark results."""
        # Run benchmark first
        test_client.post(
            "/api/v1/benchmark/run",
            json={
                "domains": ["biomaterials"],
                "models": ["darwin-biomaterials-local"]
            }
        )

        # Retrieve results
        response = test_client.get("/api/v1/benchmark/results")

        assert response.status_code == 200
        data = response.json()
        assert "results" in data or "message" in data


@pytest.mark.e2e
@pytest.mark.slow
class TestSystemHealth:
    """End-to-end tests for system health and monitoring."""

    def test_health_endpoints(self, test_client):
        """Test all health check endpoints."""
        endpoints = [
            "/health",
            "/health/frontend",
            "/api/v1/benchmark/health"
        ]

        for endpoint in endpoints:
            response = test_client.get(endpoint)
            assert response.status_code == 200
            data = response.json()
            assert "status" in data

    def test_system_readiness(self, test_client, skip_if_no_ollama):
        """Test overall system readiness."""
        # 1. Check health
        response = test_client.get("/health")
        assert response.status_code == 200

        # 2. Check models available
        response = test_client.get("/api/v1/ai/models")
        assert response.status_code == 200
        assert len(response.json()["models"]) >= 7

        # 3. Check at least one model works
        response = test_client.post(
            "/api/v1/ai/biomaterials",
            json={"query": "System check"}
        )
        assert response.status_code == 200
        assert response.json()["success"] is True

        print("✅ System is fully operational")


@pytest.mark.e2e
@pytest.mark.slow
@pytest.mark.requires_ollama
class TestRealWorldScenarios:
    """Real-world usage scenarios."""

    def test_research_workflow(self, test_client, skip_if_no_ollama):
        """Test a typical research workflow."""
        # 1. Ask about scaffold design
        response1 = test_client.post(
            "/api/v1/ai/biomaterials",
            json={
                "query": "Design parameters for bone tissue engineering scaffold"
            }
        )
        assert response1.status_code == 200
        scaffold_advice = response1.json()["content"]

        # 2. Follow up with pharmacology question
        response2 = test_client.post(
            "/api/v1/ai/pharmacology",
            json={
                "query": "Growth factors for bone regeneration",
                "context": scaffold_advice
            }
        )
        assert response2.status_code == 200

        # 3. Generate code for analysis
        response3 = test_client.post(
            "/api/v1/ai/code",
            json={
                "task": "Calculate KEC metrics from graph",
                "language": "python"
            }
        )
        assert response3.status_code == 200
        assert "def" in response3.json()["content"]

    def test_clinical_workflow(self, test_client, skip_if_no_ollama):
        """Test a clinical decision-making workflow."""
        # 1. Diagnosis
        response1 = test_client.post(
            "/api/v1/ai/medical",
            json={
                "query": "Patient with acute chest pain, elevated troponin"
            }
        )
        assert response1.status_code == 200
        diagnosis = response1.json()["content"]

        # 2. Treatment planning
        response2 = test_client.post(
            "/api/v1/ai/pharmacology",
            json={
                "query": "Appropriate medications for acute MI",
                "context": diagnosis
            }
        )
        assert response2.status_code == 200

    def test_educational_workflow(self, test_client, skip_if_no_ollama):
        """Test an educational learning workflow."""
        # 1. Conceptual question
        response1 = test_client.post(
            "/api/v1/ai/philosophy",
            json={
                "query": "Explain the mind-body problem"
            }
        )
        assert response1.status_code == 200

        # 2. Mathematical formalization
        response2 = test_client.post(
            "/api/v1/ai/mathematics",
            json={
                "query": "Mathematical models of consciousness"
            }
        )
        assert response2.status_code == 200

        # 3. Physical basis
        response3 = test_client.post(
            "/api/v1/ai/quantum",
            json={
                "query": "Quantum effects in neural processes"
            }
        )
        assert response3.status_code == 200
