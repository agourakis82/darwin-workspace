import pytest

from app.monitoring.darwin_monitoring import DarwinMonitoring
from app.config.runtime_flags import gcp_enabled, vertex_ai_enabled, bigquery_enabled


@pytest.fixture(autouse=True)
def clear_flags(monkeypatch):
    for key in [
        "ENABLE_GCP_INTEGRATIONS",
        "ENABLE_VERTEX_AI",
        "VERTEX_AI_ENABLED",
        "ENABLE_BIGQUERY",
        "BIGQUERY_ENABLED",
    ]:
        monkeypatch.delenv(key, raising=False)
    gcp_enabled.cache_clear()
    vertex_ai_enabled.cache_clear()
    bigquery_enabled.cache_clear()
    yield
    gcp_enabled.cache_clear()
    vertex_ai_enabled.cache_clear()
    bigquery_enabled.cache_clear()


@pytest.mark.asyncio
async def test_dashboard_data_features_default_local(monkeypatch):
    monitoring = DarwinMonitoring()
    data = await monitoring.get_dashboard_data()

    assert data["features"]["vertex_ai_enabled"] is False
    assert data["features"]["bigquery_enabled"] is False


@pytest.mark.asyncio
async def test_dashboard_data_features_gcp_enabled(monkeypatch):
    monkeypatch.setenv("ENABLE_GCP_INTEGRATIONS", "true")
    monkeypatch.setenv("ENABLE_VERTEX_AI", "true")
    monkeypatch.setenv("ENABLE_BIGQUERY", "true")
    gcp_enabled.cache_clear()
    vertex_ai_enabled.cache_clear()
    bigquery_enabled.cache_clear()

    monitoring = DarwinMonitoring()
    data = await monitoring.get_dashboard_data()

    assert data["features"]["vertex_ai_enabled"] is True
    assert data["features"]["bigquery_enabled"] is True


@pytest.mark.asyncio
async def test_monitoring_summary_includes_rag_metrics(monkeypatch):
    async def fake_collect(self):
        return {"queries": 5, "retrieval_score_avg": 0.75}

    monkeypatch.setattr(DarwinMonitoring, "_collect_rag_metrics", fake_collect, raising=True)

    monitoring = DarwinMonitoring()
    data = await monitoring.get_dashboard_data()
    assert data["rag"]["queries"] == 5
