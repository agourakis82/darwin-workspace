import pytest
from fastapi import FastAPI
from httpx import AsyncClient, ASGITransport

from app.routers.memory import router
from app.services.semantic_memory import SearchResult


class StubSemanticMemoryService:
    def __init__(self):
        self.saved_payload = None

    def initialize(self) -> bool:
        return True

    def save_conversation(self, conversation_id, content, metadata):
        self.saved_payload = {
            "conversation_id": conversation_id,
            "content": content,
            "metadata": metadata,
        }
        return True, "Saved"

    def search_conversations(self, query):
        return [
            SearchResult(
                conversation_id="mem_123",
                title="Stored memory",
                content="Important context",
                score=0.9,
                platform="chatgpt",
                domain="biomaterials",
                tags=["context"],
                created_at="2025-10-10T00:00:00Z",
            )
        ]


@pytest.mark.asyncio
async def test_save_memory(monkeypatch):
    stub_service = StubSemanticMemoryService()
    monkeypatch.setattr(
        "app.routers.memory.get_semantic_memory_service",
        lambda: stub_service,
    )

    app = FastAPI()
    app.include_router(router)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "content": "Context about biomaterials",
            "title": "Biomaterials note",
            "platform": "chatgpt",
            "domain": "biomaterials",
            "tags": ["kec", "scaffold"],
        }
        response = await client.post("/api/v1/memory/save", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["indexed"] is True
    assert stub_service.saved_payload is not None
    assert stub_service.saved_payload["content"] == "Context about biomaterials"


@pytest.mark.asyncio
async def test_save_memory_legacy_info_field(monkeypatch):
    stub_service = StubSemanticMemoryService()
    monkeypatch.setattr(
        "app.routers.memory.get_semantic_memory_service",
        lambda: stub_service,
    )

    app = FastAPI()
    app.include_router(router)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        payload = {
            "info": "Legacy payload text",
            "title": "Legacy memory",
            "platform": "chatgpt",
            "domain": "general",
        }
        response = await client.post("/api/v1/memory/save", json=payload)

    assert response.status_code == 200
    assert stub_service.saved_payload is not None
    assert stub_service.saved_payload["content"] == "Legacy payload text"


@pytest.mark.asyncio
async def test_search_memory(monkeypatch):
    stub_service = StubSemanticMemoryService()
    monkeypatch.setattr(
        "app.routers.memory.get_semantic_memory_service",
        lambda: stub_service,
    )

    app = FastAPI()
    app.include_router(router)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/memory/search",
            json={"query": "biomaterials context", "top_k": 3},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["total_results"] == 1
    assert body["results"][0]["conversation_id"] == "mem_123"
