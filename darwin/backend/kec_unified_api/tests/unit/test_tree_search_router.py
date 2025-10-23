import asyncio
from datetime import datetime

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

import app.routers.tree_search as tree_search_module
from app.models.tree_search_models import (
    BackpropagationPolicy,
    ExpansionPolicy,
    SearchAlgorithm,
    SearchConfigRequest,
    SearchResult,
    SelectionPolicy,
    SimulationPolicy,
    TreeNode,
)
from app.routers.tree_search import router as tree_router


class StubTreeSearchEngine:
    def __init__(self):
        self.last_request = None

    async def search(self, *, request, initial_state, evaluator):
        self.last_request = (initial_state, request, evaluator)
        now = datetime.utcnow()
        root = TreeNode(
            node_id="root",
            state="start",
            action_taken=None,
            parent_id=None,
            depth=0,
            visits=1,
            total_value=1.0,
            prior_probability=1.0,
            status=tree_search_module.NodeStatus.EXPANDED,
            children_ids=[],
        )
        return SearchResult(
            search_id="test-search",
            algorithm=request.algorithm or SearchAlgorithm.PUCT,
            config=request,
            root_node=root,
            best_action_sequence=["a"],
            best_value=0.9,
            search_tree=[root],
            statistics={},
            convergence_info={},
            nodes_explored=10,
            max_depth_reached=2,
            total_iterations=5,
            start_time=now,
            end_time=now,
            total_time_seconds=0.05,
            converged=True,
            convergence_iteration=4,
            search_statistics={},
            success=True,
        )

    def get_engine_statistics(self):
        return {"active": 0}

    def get_active_searches(self):
        return []

    def cancel_search(self, search_id: str) -> bool:
        return True

    def cleanup(self):
        return None


@pytest.fixture()
def tree_client(monkeypatch):
    engine = StubTreeSearchEngine()
    monkeypatch.setattr(tree_search_module, "tree_search_engine", engine)
    app = FastAPI()
    app.include_router(tree_router, prefix="/api/v1")
    return TestClient(app), engine


def test_tree_search_returns_result(tree_client):
    client, engine = tree_client
    payload = {"initial_state": "start"}
    resp = client.post("/api/v1/tree-search/search", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    assert engine.last_request[0] == "start"
    data = resp.json()
    assert data["search_id"] == "test-search"
    assert data["best_value"] == 0.9


def test_cancel_search_endpoint(tree_client):
    client, _ = tree_client
    resp = client.delete("/api/v1/tree-search/search/foo")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["cancelled"] is True
