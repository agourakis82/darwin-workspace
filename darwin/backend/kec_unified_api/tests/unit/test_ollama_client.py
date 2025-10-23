import asyncio

import pytest

from app.services.ollama_client import OllamaClient, OllamaModel


class _StubResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text

    def json(self):
        return self._payload


class _StubHTTP:
    def __init__(self, response):
        self._response = response
        self.posts = []

    async def post(self, path, json):
        self.posts.append((path, json))
        return self._response


@pytest.mark.asyncio
async def test_generate_text_success(monkeypatch):
    client = OllamaClient()
    client.is_initialized = True
    payload = {
        "response": "Synthetic answer",
        "eval_count": 32,
        "prompt_eval_count": 16,
        "total_duration": 10,
        "load_duration": 1,
    }
    client.http_client = _StubHTTP(_StubResponse(200, payload))

    result = await client.generate_text("Hello", model=OllamaModel.LLAMA3_1_8B)

    assert result.success is True
    assert result.content == "Synthetic answer"
    assert result.tokens_used == 32
    assert result.model_used == OllamaModel.LLAMA3_1_8B.value


@pytest.mark.asyncio
async def test_generate_text_handles_error(monkeypatch):
    client = OllamaClient()
    client.is_initialized = True
    client.http_client = _StubHTTP(_StubResponse(404, text="missing"))

    result = await client.generate_text("Hello", model=OllamaModel.LLAMA3_1_8B)

    assert result.success is False
    assert "404" in result.error_message
    assert result.content == ""
