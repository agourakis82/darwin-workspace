import pytest

from app.models.multi_ai_models import AIProvider
from app.services.multi_ai_comparison import MultiAIComparisonService


class _StubClient:
    def __init__(self, provider: AIProvider):
        self.provider = provider
        self.enabled = True
        self.calls = 0
        self.api_key = "stub"

    async def generate(self, prompt, model, temperature, max_tokens, system_prompt):
        self.calls += 1
        return {
            "content": f"{self.provider.value} -> {prompt}",
            "tokens": 100,
            "cost": 0.25,
            "latency_ms": 20.0,
            "model": model,
            "metadata": {},
        }


def _stub_service() -> MultiAIComparisonService:
    service = MultiAIComparisonService.__new__(MultiAIComparisonService)
    service.clients = {
        AIProvider.CLAUDE: _StubClient(AIProvider.CLAUDE),
        AIProvider.CHATGPT: _StubClient(AIProvider.CHATGPT),
        AIProvider.GEMINI: _StubClient(AIProvider.GEMINI),
    }
    service.total_requests = 0
    service.requests_by_provider = {}
    service.total_tokens = 0
    service.total_cost = 0.0
    service.debates_history = []
    service.history_path = None
    return service


@pytest.mark.asyncio
async def test_compare_updates_statistics():
    service = _stub_service()
    result = await MultiAIComparisonService.compare(
        service,
        prompt="Explain KEC",
        providers=[AIProvider.CLAUDE, AIProvider.CHATGPT],
        temperature=0.5,
        max_tokens=256,
        system_prompt=None,
    )

    assert result["comparison"]["num_providers"] == 2
    assert service.total_requests == 1
    assert service.requests_by_provider[AIProvider.CLAUDE.value] == 1
    assert service.requests_by_provider[AIProvider.CHATGPT.value] == 1
    assert service.total_tokens == 200
    assert pytest.approx(service.total_cost, 0.001) == 0.5


def test_get_stats_reflects_enabled_clients():
    service = _stub_service()
    stats = MultiAIComparisonService.get_stats(service)
    assert stats["total_requests"] == 0
    assert set(stats["available_providers"]) == {p.value for p in AIProvider}
