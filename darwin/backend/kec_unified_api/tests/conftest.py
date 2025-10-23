"""
Pytest Configuration and Fixtures for DARWIN Local Models Suite

Global fixtures and configuration for all test suites.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import AsyncGenerator, Generator

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

# Add app to path
sys.path.insert(0, str(Path(__file__).parent.parent))

_DEFAULT_ENV = {
    "AUTH_SECRET_KEY": "test-secret-key",
    "AUTH_USERNAME": "test-user",
    "AUTH_PASSWORD": "test-password",
    "MCP_TOKEN": "test-mcp-token",
    "ADMIN_TOKEN": "test-admin-token",
}

for key, value in _DEFAULT_ENV.items():
    os.environ.setdefault(key, value)

# Import app modules only when needed (lazy import to avoid missing dependencies)
def get_app():
    """Lazy import of FastAPI app."""
    from app.main import app
    return app

def get_ollama_client():
    """Lazy import of OllamaClient."""
    from app.services.ollama_client import OllamaClient
    return OllamaClient

def get_ollama_model():
    """Lazy import of OllamaModel."""
    from app.services.ollama_client import OllamaModel
    return OllamaModel

def get_ai_orchestrator():
    """Lazy import of AIOrchestrator."""
    from app.services.ai_orchestrator import AIOrchestrator
    return AIOrchestrator


# ==================== EVENT LOOP ====================

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ==================== TEST CLIENT ====================

@pytest.fixture
def test_client() -> Generator[TestClient, None, None]:
    """FastAPI test client (synchronous)."""
    app = get_app()
    with TestClient(app) as client:
        yield client


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP client for API testing."""
    app = get_app()
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


# ==================== OLLAMA CLIENT ====================

@pytest.fixture
async def ollama_client():
    """Ollama client fixture."""
    OllamaClient = get_ollama_client()
    client = OllamaClient.get_instance()
    await client.initialize()
    yield client
    # Cleanup if needed
    if hasattr(client, 'http_client') and client.http_client:
        await client.http_client.aclose()


@pytest.fixture
def ollama_model():
    """Default Ollama model for testing."""
    OllamaModel = get_ollama_model()
    return OllamaModel.DARWIN_BIOMATERIALS_LOCAL


# ==================== AI ORCHESTRATOR ====================

@pytest.fixture
async def ai_orchestrator(ollama_client):
    """AI Orchestrator fixture."""
    AIOrchestrator = get_ai_orchestrator()
    orchestrator = AIOrchestrator(ollama_client=ollama_client)
    await orchestrator.initialize()
    return orchestrator


# ==================== TEST DATA ====================

@pytest.fixture
def sample_queries():
    """Sample queries for different domains."""
    return {
        "biomaterials": "What are optimal KEC metrics for bone scaffolds?",
        "medical": "Differential diagnosis for chest pain with elevated troponin",
        "pharmacology": "Calculate appropriate dose for 70kg patient",
        "quantum": "Explain quantum coherence in photosynthesis",
        "philosophy": "What is the hard problem of consciousness?",
        "mathematics": "Prove that sqrt(2) is irrational",
        "code": "Write a function to calculate spectral entropy"
    }


@pytest.fixture
def mock_ollama_response():
    """Mock Ollama API response."""
    return {
        "model": "darwin-biomaterials-local",
        "response": "For bone tissue engineering scaffolds, optimal KEC metrics are...",
        "done": True,
        "total_duration": 2500000000,
        "load_duration": 500000000,
        "prompt_eval_count": 50,
        "eval_count": 100
    }


@pytest.fixture
def benchmark_question():
    """Sample benchmark question."""
    from app.services.model_benchmark import BenchmarkQuestion, BenchmarkDomain

    return BenchmarkQuestion(
        id="test_001",
        domain=BenchmarkDomain.BIOMATERIALS,
        question="What are optimal KEC metrics for bone scaffolds?",
        expected_keywords=["H_spectral", "k_forman", "porosity", "mechanical"],
        expected_concepts=["KEC metrics", "bone tissue engineering"],
        difficulty="medium"
    )


# ==================== MARKERS ====================

def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "e2e: mark test as an end-to-end test"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "requires_ollama: mark test as requiring Ollama to be running"
    )


# ==================== SKIP CONDITIONS ====================

@pytest.fixture
def skip_if_no_ollama():
    """Skip test if Ollama is not available."""
    import httpx

    try:
        response = httpx.get("http://localhost:11434/api/tags", timeout=2.0)
        if response.status_code != 200:
            pytest.skip("Ollama not available")
    except Exception:
        pytest.skip("Ollama not available")


@pytest.fixture
def skip_if_no_gpu():
    """Skip test if GPU is not available."""
    try:
        import subprocess
        result = subprocess.run(
            ["nvidia-smi"],
            capture_output=True,
            timeout=2
        )
        if result.returncode != 0:
            pytest.skip("GPU not available")
    except Exception:
        pytest.skip("GPU not available")


# ==================== HELPERS ====================

@pytest.fixture
def wait_for_ollama():
    """Helper to wait for Ollama to be ready."""
    import time
    import httpx

    max_retries = 10
    for i in range(max_retries):
        try:
            response = httpx.get("http://localhost:11434/api/tags", timeout=2.0)
            if response.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(1)

    pytest.fail("Ollama did not become ready in time")


# ==================== CLEANUP ====================

@pytest.fixture(autouse=True)
async def cleanup_after_test():
    """Cleanup after each test."""
    yield
    # Add any cleanup logic here
    await asyncio.sleep(0.1)  # Allow pending tasks to complete
