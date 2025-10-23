from datetime import datetime, timezone

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

from app.routers import ai_models_router
from app.routers.ai_models_router import router as ai_router
from app.services.ollama_client import OllamaModel, OllamaResponse


def _response(
    *,
    success: bool = True,
    content: str = "analysis",
    model: OllamaModel = OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
    tokens: int = 42,
    error: str | None = None,
) -> OllamaResponse:
    return OllamaResponse(
        success=success,
        content=content,
        model_used=model.value,
        tokens_used=tokens,
        response_time_ms=12.5,
        timestamp=datetime.now(timezone.utc),
        error_message=error,
    )


class DummyOllamaClient:
    def __init__(self) -> None:
        self.is_initialized = True
        self.available_models = {
            "darwin-biomaterials-local": {"type": "custom", "size_gb": 4.0, "available": True},
            "llama3.1:8b-instruct-q4_0": {"type": "base", "size_gb": 8.0, "available": True},
        }
        self._response = _response()
        self.last_model = None
        self.last_prompt = None

    async def generate_text(self, *, prompt: str, model: OllamaModel, **_kwargs):
        self.last_prompt = prompt
        self.last_model = model
        return self._response

    async def generate_code(self, *, prompt: str, **_kwargs):
        self.last_prompt = prompt
        self.last_model = OllamaModel.QWEN_CODER
        return self._response

    async def get_available_models(self):
        return {
            "available_models": self.available_models,
            "total_models": len(self.available_models),
            "base_models": 1,
            "custom_darwin_models": 1,
        }


@pytest.fixture
def api_client():
    dummy = DummyOllamaClient()

    async def _override_get_client():
        return dummy

    async def _override_get_orchestrator():
        class _StubOrchestrator:
            async def initialize(self):
                return None

            async def orchestrate(self, query: str, context=None, temperature=None, max_tokens=None):
                return type(
                    "StubResult",
                    (),
                    {
                        "success": True,
                        "content": "Orchestrated response",
                        "classification": type(
                            "StubClassification",
                            (),
                            {
                                "domain": type("_D", (), {"value": "biomaterials"})(),
                                "confidence": 0.9,
                                "complexity": "moderate",
                            },
                        )(),
                        "model_selection": type(
                            "StubModel",
                            (),
                            {
                                "model_name": "darwin-biomaterials-local",
                                "reasoning": "stub",
                            },
                        )(),
                        "total_time_ms": 12.3,
                        "timestamp": datetime.now(timezone.utc),
                    },
                )

        return _StubOrchestrator()

    app = FastAPI()
    app.include_router(ai_router)
    app.dependency_overrides[ai_models_router.get_client] = _override_get_client
    app.dependency_overrides[ai_models_router.get_ai_orchestrator] = _override_get_orchestrator
    return TestClient(app), dummy


def test_biomaterials_expert_returns_payload(api_client):
    client, stub_client = api_client
    stub_client._response = _response(content="KEC metrics ready")

    resp = client.post("/api/v1/ai/biomaterials", json={"query": "Explain KEC metrics"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["content"] == "KEC metrics ready"
    assert data["model_used"] == OllamaModel.DARWIN_BIOMATERIALS_LOCAL.value
    assert data["domain_detected"] == "biomaterials"


def test_specialized_endpoint_handles_generation_error(api_client):
    client, stub_client = api_client
    stub_client._response = _response(success=False, content="", error="offline")

    resp = client.post("/api/v1/ai/medical", json={"query": "Differential diagnosis"})
    assert resp.status_code == 503
    assert resp.json()["detail"] == "offline"


def test_list_models_formats_metadata(api_client):
    client, stub_client = api_client
    resp = client.get("/api/v1/ai/models")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["total_models"] == 2
    assert data["specialized_models"] == 1
    names = {model["name"]: model for model in data["models"]}
    assert names["darwin-biomaterials-local"]["specialization"] == "Biomaterials & Tissue Engineering"
    assert names["darwin-biomaterials-local"]["available"] is True


def test_auto_select_sets_domain_and_model(api_client):
    client, stub_client = api_client
    stub_client._response = _response(model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL)

    resp = client.post(
        "/api/v1/ai/auto",
        json={"query": "How do scaffolds influence porosity?", "temperature": 0.5},
    )

    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["domain_detected"] == "biomaterials"
    assert stub_client.last_model == OllamaModel.DARWIN_BIOMATERIALS_LOCAL


def test_code_generation_uses_specialized_model(api_client):
    client, stub_client = api_client
    stub_client._response = _response(model=OllamaModel.QWEN_CODER, content="print('ok')")

    resp = client.post(
        "/api/v1/ai/code",
        json={"task": "Print hello", "language": "python"},
    )

    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["content"] == "print('ok')"
    assert data["domain_detected"] == "code"
    assert stub_client.last_model == OllamaModel.QWEN_CODER
