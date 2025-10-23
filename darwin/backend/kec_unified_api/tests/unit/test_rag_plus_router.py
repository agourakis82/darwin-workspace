import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.models.rag_models import QueryDomain, SearchMethod
import app.routers.rag_plus as rag_plus
from app.routers.rag_plus import router as rag_plus_router
from app.services.simple_rag_engine import SimpleRAGEngine


def create_test_app() -> TestClient:
    app = FastAPI()
    app.include_router(rag_plus_router)

    engine = SimpleRAGEngine()

    async def override_rag_service():
        return engine

    app.dependency_overrides[rag_plus.get_rag_service] = override_rag_service

    # Vertex AI endpoints are disabled in tests; ensure dependency doesn't run
    async def override_vertex_service():  # pragma: no cover - explicit override for clarity
        raise RuntimeError("Vertex AI should not be invoked in local mode")

    app.dependency_overrides[rag_plus.get_vertex_service] = override_vertex_service

    return TestClient(app)


def test_rag_plus_unified_endpoint_returns_simple_response():
    client = create_test_app()

    payload = {
        "query": "porosity in biomaterial scaffolds",
        "top_k": 3,
        "method": SearchMethod.SIMPLE.value,
        "include_sources": True,
        "cross_domain": False,
    }

    response = client.post("/rag-plus/unified", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["query"] == payload["query"]
    assert data["method"].lower() == SearchMethod.SIMPLE.value
    assert "answer" in data and data["answer"]
    assert data["sources"], "Expected sources from simple RAG fallback"


def test_rag_plus_health_reports_local_mode_flags(monkeypatch):
    client = create_test_app()

    # Ensure runtime flags remain disabled for the check
    for key in ("ENABLE_GCP_INTEGRATIONS", "ENABLE_VERTEX_AI", "VERTEX_AI_ENABLED"):
        monkeypatch.delenv(key, raising=False)

    response = client.get("/rag-plus/health")
    assert response.status_code == 200
    data = response.json()
    components = data["components"]
    # Vertex/scientific search should be reported healthy in local mode
    assert components["vertex_ai"] is True
    assert components["scientific_search"] is True


def test_rag_plus_status_and_metrics(monkeypatch):
    client = create_test_app()
    for key in ("ENABLE_GCP_INTEGRATIONS", "ENABLE_VERTEX_AI", "VERTEX_AI_ENABLED"):
        monkeypatch.delenv(key, raising=False)

    status_response = client.get("/rag-plus/status")
    assert status_response.status_code == 200
    payload = status_response.json()
    assert payload["configuration"]["mode"] == "simple"
    assert payload["components"]["rag_service"]["healthy"] is True

    metrics_response = client.get("/rag-plus/metrics")
    assert metrics_response.status_code == 200
    metrics = metrics_response.json()
    assert metrics["mode"] == "simple"
    assert metrics["vertex_ai_available"] is False


def test_rag_plus_query_and_iterative_routes():
    client = create_test_app()

    query_payload = {"query": "porosity control", "include_sources": True}
    resp = client.post("/rag-plus/query", json=query_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["method"] == SearchMethod.SIMPLE.value
    assert data["retrieved_docs"] >= 0

    iterative_payload = {"query": "multi-step reasoning about scaffolds", "include_sources": False, "max_iterations": 2}
    resp_iter = client.post("/rag-plus/iterative", json=iterative_payload)
    assert resp_iter.status_code == 200
    data_iter = resp_iter.json()
    assert data_iter["method"] == SearchMethod.ITERATIVE.value
    assert data_iter["total_steps"] == 0


def test_rag_plus_documents_and_search_endpoints():
    client = create_test_app()

    doc_payload = {
        "content": "Custom scaffold content with mechanical data",
        "source": "unit-test",
        "metadata": {"title": "Unit Test Scaffold"},
        "domain": QueryDomain.BIOMATERIALS.value,
    }
    add_resp = client.post("/rag-plus/documents", json=doc_payload)
    assert add_resp.status_code == 200
    doc_data = add_resp.json()
    assert doc_data["status"] == "added"
    assert doc_data["metadata_keys"]

    search_params = {"query": "scaffold", "top_k": 2}
    search_resp = client.get("/rag-plus/search", params=search_params)
    assert search_resp.status_code == 200
    search_data = search_resp.json()
    assert search_data["total_results"] == len(search_data["results"])

    rag_search_payload = {"q": "scaffold", "k": 2}
    rag_search_resp = client.post("/rag-plus/search", json=rag_search_payload)
    assert rag_search_resp.status_code == 200
    rag_data = rag_search_resp.json()
    assert rag_data["answer"]
    assert isinstance(rag_data["results"], list)


def test_rag_plus_knowledge_graph_returns_nodes():
    client = create_test_app()
    client.post(
        "/rag-plus/documents",
        json={
            "content": "Graph scaffold knowledge data",
            "metadata": {"title": "Graph Document"},
            "domain": QueryDomain.BIOMATERIALS.value,
        },
    )
    response = client.get("/rag-plus/knowledge-graph", params={"max_nodes": 3})
    assert response.status_code == 200
    graph = response.json()
    assert graph["nodes"]
    assert graph["metadata"]["total_nodes"] == len(graph["nodes"])
