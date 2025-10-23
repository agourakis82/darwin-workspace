from datetime import datetime

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

import app.routers.knowledge_graph as kg_module
from app.models.knowledge_graph_models import (
    GraphNodeBase,
    NodeTypes,
    ScientificDomains,
)
from app.routers.knowledge_graph import router as kg_router


def _make_node(node_id: str, node_type: NodeTypes) -> GraphNodeBase:
    return GraphNodeBase(
        id=node_id,
        type=node_type,
        label=f"Node {node_id}",
        domain=ScientificDomains.BIOMATERIALS,
        properties={"rank": 1},
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )


class StubKGService:
    def __init__(self):
        self.nodes = {
            "n1": _make_node("n1", NodeTypes.PAPER),
            "n2": _make_node("n2", NodeTypes.CONCEPT),
            "n3": _make_node("n3", NodeTypes.PAPER),
        }

    def get_stats(self):
        return {"total_nodes": len(self.nodes), "total_edges": 0}

    def get_nodes_by_type(self, node_type):
        return [node for node in self.nodes.values() if node.type == node_type]

    def get_nodes_by_domain(self, domain):
        return list(self.nodes.values())

    def get_node(self, node_id):
        return self.nodes.get(node_id)

    def get_neighbors(self, node_id, edge_type):
        return [node for nid, node in self.nodes.items() if nid != node_id]


@pytest.fixture()
def kg_client(monkeypatch):
    service = StubKGService()
    app = FastAPI()
    app.include_router(kg_router, prefix="/api/v1")
    app.dependency_overrides[kg_module.get_knowledge_graph_service] = lambda: service
    return TestClient(app), service


def test_get_graph_stats(kg_client):
    client, _ = kg_client
    resp = client.get("/api/v1/knowledge-graph/stats")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["data"]["total_nodes"] == 3


def test_list_nodes_filtered_by_type(kg_client):
    client, service = kg_client
    resp = client.get("/api/v1/knowledge-graph/nodes", params={"node_type": NodeTypes.PAPER.value, "limit": 5})
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 2
    assert all(node["type"] == NodeTypes.PAPER.value for node in data)


def test_get_node_not_found(kg_client):
    client, _ = kg_client
    resp = client.get("/api/v1/knowledge-graph/nodes/unknown")
    assert resp.status_code == status.HTTP_404_NOT_FOUND
