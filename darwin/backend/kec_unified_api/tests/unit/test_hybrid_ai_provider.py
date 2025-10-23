import pytest

from app.config.runtime_flags import gcp_enabled, vertex_ai_enabled, bigquery_enabled
from app.providers.hybrid_ai import HybridAIProvider, AIProviderStrategy


class _StubResponse:
    def __init__(self, content: str = "stub-response", status_code: int = 200, prompt_tokens: int = 1, completion_tokens: int = 2):
        self._content = content
        self.status_code = status_code
        self._prompt_tokens = prompt_tokens
        self._completion_tokens = completion_tokens

    def json(self):
        return {
            "message": {"content": self._content},
            "prompt_eval_count": self._prompt_tokens,
            "eval_count": self._completion_tokens,
        }

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"status {self.status_code}")


class _StubClient:
    def __init__(self, response: _StubResponse | None = None, health_status: int = 200):
        self._response = response or _StubResponse()
        self._health_status = health_status
        self.post_calls: list[tuple[str, dict]] = []
        self.get_calls: list[str] = []

    async def post(self, url: str, json: dict):
        self.post_calls.append((url, json))
        return self._response

    async def get(self, url: str):
        self.get_calls.append(url)
        return _StubResponse(content="", status_code=self._health_status)


@pytest.fixture(autouse=True)
def clear_runtime_flags(monkeypatch):
    for key in ("ENABLE_GCP_INTEGRATIONS", "ENABLE_VERTEX_AI", "VERTEX_AI_ENABLED", "ENABLE_BIGQUERY", "BIGQUERY_ENABLED", "AI_PROVIDER_STRATEGY"):
        monkeypatch.delenv(key, raising=False)
    gcp_enabled.cache_clear()
    vertex_ai_enabled.cache_clear()
    bigquery_enabled.cache_clear()
    yield
    gcp_enabled.cache_clear()
    vertex_ai_enabled.cache_clear()
    bigquery_enabled.cache_clear()


@pytest.mark.asyncio
async def test_generate_uses_ollama_when_vertex_disabled():
    provider = HybridAIProvider()
    await provider.http_client.aclose()
    stub_client = _StubClient()
    provider.http_client = stub_client

    result = await provider.generate("Explain scaffold porosity")

    assert result["provider"] == "ollama"
    assert stub_client.post_calls, "Ollama endpoint should have been called"
    assert provider.vertex_enabled is False


@pytest.mark.asyncio
async def test_vertex_only_strategy_downgrades_without_vertex(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER_STRATEGY", "vertex_only")
    provider = HybridAIProvider()
    await provider.http_client.aclose()
    provider.http_client = _StubClient()

    assert provider.strategy == AIProviderStrategy.OLLAMA_ONLY

    result = await provider.generate("quick prompt")
    assert result["provider"] == "ollama"


@pytest.mark.asyncio
async def test_status_reports_disabled_vertex_and_healthy_ollama():
    provider = HybridAIProvider()
    await provider.http_client.aclose()
    stub_client = _StubClient()
    provider.http_client = stub_client

    status = await provider.get_status()

    assert status["ollama"]["enabled"] is True
    assert status["vertex"]["enabled"] is False
    assert stub_client.get_calls  # health check executed
