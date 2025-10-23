from datetime import datetime, timezone

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

import app.routers.scientific_discovery as discovery_module
from app.models.discovery_models import (
    DiscoveryRequest,
    DiscoveryResponse,
    DiscoveryResult,
    DiscoveryStatus,
)
from app.routers.scientific_discovery import router as discovery_router


class StubDiscoveryEngine:
    def __init__(self):
        self.run_calls = 0

    async def run_discovery_async(self, request: DiscoveryRequest) -> DiscoveryResult:
        self.run_calls += 1
        return DiscoveryResult(
            status=DiscoveryStatus.COMPLETED,
            run_id="run-1",
            domains_processed=[d for d in request.domains],
            feeds_processed=["feed1"],
            papers_discovered=5,
            papers_novel=2,
            insights_generated=1,
            processing_time_seconds=1.5,
            timestamp=datetime.now(timezone.utc),
            error_message=None,
        )

    def get_status(self):
        class _Status:
            stats = {"active": 0}

        return _Status()

    def stop_continuous_discovery(self):
        return True


@pytest.fixture()
def discovery_client(monkeypatch):
    engine = StubDiscoveryEngine()
    monkeypatch.setattr(discovery_module, "get_discovery_engine", lambda: engine)
    monkeypatch.setattr(discovery_module, "get_rss_monitor", lambda: object())
    monkeypatch.setattr(discovery_module, "get_novelty_detector", lambda: object())
    monkeypatch.setattr(discovery_module, "get_cross_domain_analyzer", lambda: object())

    app = FastAPI()
    app.include_router(discovery_router, prefix="/api/v1")
    return TestClient(app), engine


def test_run_discovery_returns_summary(discovery_client):
    client, engine = discovery_client
    payload = {"domains": ["biomaterials"], "max_papers": 10}
    resp = client.post("/api/v1/discovery/run", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["status"] == "completed"
    assert data["discovered"] == 2
    assert engine.run_calls == 1


def test_discovery_health_check(discovery_client):
    client, _ = discovery_client
    resp = client.get("/api/v1/discovery/health")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["status"] == "healthy"
