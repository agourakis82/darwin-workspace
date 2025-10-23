from datetime import datetime, timezone

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

from app.models.multi_ai_models import AIProvider
from app.routers import multi_ai_comparison
from app.routers.multi_ai_comparison import router as multi_ai_router


class _StubClient:
    def __init__(self, provider: AIProvider, enabled: bool = True):
        self.provider = provider
        self.enabled = enabled
        self.calls = []

    async def generate(self, prompt: str, model: str, temperature: float, max_tokens: int, system_prompt):
        self.calls.append((prompt, model))
        return {
            "content": f"{self.provider.value} response",
            "tokens": 50,
            "cost": 0.12,
            "latency_ms": 10.0,
            "model": model,
            "metadata": {},
        }


class StubMultiAIService:
    def __init__(self, enabled=True):
        self.total_requests = 0
        self.total_tokens = 0
        self.total_cost = 0.0
        self.requests_by_provider = {}

        self.clients = {
            AIProvider.CLAUDE: _StubClient(AIProvider.CLAUDE, enabled=enabled),
            AIProvider.CHATGPT: _StubClient(AIProvider.CHATGPT, enabled=enabled),
            AIProvider.GEMINI: _StubClient(AIProvider.GEMINI, enabled=enabled),
        }

    async def compare(self, prompt, providers, temperature, max_tokens, system_prompt):
        providers = providers or [p for p in self.clients if self.clients[p].enabled]
        responses = []
        for provider in providers:
            data = await self.clients[provider].generate(prompt, "stub-model", temperature, max_tokens, system_prompt)
            responses.append({
                "provider": provider.value,
                "model": data["model"],
                "content": data["content"],
                "tokens": data["tokens"],
                "cost_usd": data["cost"],
                "latency_ms": data["latency_ms"],
                "metadata": data["metadata"],
            })

        return {
            "prompt": prompt,
            "responses": responses,
            "comparison": {
                "total_cost_usd": 0.12 * len(responses),
                "total_latency_ms": 10.0 * len(responses),
                "avg_latency_ms": 10.0 if responses else 0.0,
                "winner": responses[0]["provider"] if responses else None,
                "num_providers": len(responses),
            },
        }

    def get_stats(self):
        return {
            "total_requests": self.total_requests,
            "requests_by_provider": self.requests_by_provider,
            "total_tokens": self.total_tokens,
            "total_cost_usd": self.total_cost,
            "available_providers": [p.value for p, c in self.clients.items() if c.enabled],
            "providers_status": {
                provider.value: {"api_key_configured": client.enabled}
                for provider, client in self.clients.items()
            },
        }

    def _get_default_model(self, provider):
        return f"{provider.value}-model"


@pytest.fixture()
def multi_ai_client(monkeypatch):
    service = StubMultiAIService()

    async def _override_get_service():
        return service

    app = FastAPI()
    app.include_router(multi_ai_router, prefix="/api/v1")
    app.dependency_overrides[multi_ai_comparison.get_multi_ai_service] = _override_get_service
    return TestClient(app), service


def test_compare_providers_success(multi_ai_client):
    client, _ = multi_ai_client
    payload = {"prompt": "Explain KEC metrics for scaffolds"}
    resp = client.post("/api/v1/multi-ai/compare", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["status"] == "success"
    assert data["data"]["comparison"]["num_providers"] >= 1


def test_get_providers_status_reports_clients(multi_ai_client):
    client, service = multi_ai_client
    resp = client.get("/api/v1/multi-ai/providers/status")
    assert resp.status_code == status.HTTP_200_OK
    payload = resp.json()
    assert payload["status"] == "success"
    providers = {info["provider"]: info for info in payload["providers"]}
    assert providers[AIProvider.CLAUDE.value]["enabled"] is True


def test_chat_with_disabled_provider_returns_error(monkeypatch):
    service = StubMultiAIService(enabled=False)

    async def _override_service():
        return service

    app = FastAPI()
    app.include_router(multi_ai_router, prefix="/api/v1")
    app.dependency_overrides[multi_ai_comparison.get_multi_ai_service] = _override_service
    client = TestClient(app)

    resp = client.post(
        "/api/v1/multi-ai/chat",
        params={"prompt": "Tell me about biomaterials", "provider": AIProvider.CLAUDE.value},
    )

    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert "not configured" in resp.json()["detail"]
