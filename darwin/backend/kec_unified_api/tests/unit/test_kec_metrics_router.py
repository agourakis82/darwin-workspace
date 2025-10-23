from datetime import datetime, timezone

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

from app.models.kec_models import (
    ContractExecutionRequest,
    ContractExecutionResponse,
    ExecutionStatus,
    KECAnalysisRequest,
    KECAnalysisResponse,
)
import app.routers.kec_metrics as kec_metrics_module
from app.routers.kec_metrics import router as kec_router


class StubKECService:
    def __init__(self) -> None:
        self.analyze_calls = 0
        self.execute_calls = 0

    async def analyze_scaffold(self, request: KECAnalysisRequest) -> KECAnalysisResponse:
        self.analyze_calls += 1
        return KECAnalysisResponse(
            analysis_id="analysis-123",
            status=ExecutionStatus.COMPLETED,
            metrics=None,
            graph_properties={"nodes": 42, "edges": 84, "density": 0.2},
            execution_time_ms=12.5,
            timestamp=datetime.now(timezone.utc),
        )

    async def execute_contract(self, request: ContractExecutionRequest) -> ContractExecutionResponse:
        self.execute_calls += 1
        status = ExecutionStatus.COMPLETED if request.contract_type == "ok" else ExecutionStatus.FAILED
        return ContractExecutionResponse(
            execution_id=f"exec-{self.execute_calls}",
            contract_type=request.contract_type,
            status=status,
            score=0.9 if status == ExecutionStatus.COMPLETED else None,
            timestamp=datetime.now(timezone.utc),
        )


@pytest.fixture()
def kec_client(monkeypatch):
    service = StubKECService()
    monkeypatch.setattr(kec_metrics_module, "get_kec_service", lambda: service)

    app = FastAPI()
    app.include_router(kec_router, prefix="/api/v1")
    return TestClient(app), service


def _minimal_request():
    return {
        "scaffold_data": {
            "nodes": [{"id": 1}],
            "edges": [],
        }
    }


def test_analyze_kec_metrics_sets_headers(kec_client):
    client, _ = kec_client

    response = client.post("/api/v1/kec-metrics/analyze", json=_minimal_request())

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["X-Analysis-ID"] == "analysis-123"
    assert response.headers["X-Analysis-Status"] == ExecutionStatus.COMPLETED.value
    assert response.json()["analysis_id"] == "analysis-123"


def test_analyze_scaffold_requires_payload(kec_client):
    client, _ = kec_client
    response = client.post("/api/v1/kec-metrics/scaffold/analyze", json={})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_batch_analyze_contracts_aggregates_counts(kec_client):
    client, service = kec_client

    payload = {
        "contracts": [
            {"contract_type": "ok", "data": {}},
            {"contract_type": "fail", "data": {}},
        ]
    }

    response = client.post("/api/v1/kec-metrics/batch-analyze", json=payload)

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["total_count"] == 2
    assert body["success_count"] == 1
    assert body["error_count"] == 1
    assert response.headers["X-Batch-Total"] == "2"
    assert response.headers["X-Batch-Success"] == "1"
    assert response.headers["X-Batch-Errors"] == "1"
    assert service.execute_calls == 2
