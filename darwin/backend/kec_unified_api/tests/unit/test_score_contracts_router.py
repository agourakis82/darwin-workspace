from datetime import datetime

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient

import app.routers.score_contracts as score_contracts_module
from app.models.contract_models import (
    BatchExecuteRequest,
    BatchExecuteResponse,
    ContractExecutionRequest,
    ContractExecutionResponse,
    ContractType,
    ContractValidationResult,
    ExecutionStatus,
)
from app.routers.score_contracts import router as score_router


class StubValidator:
    def __init__(self, valid=True):
        self.valid = valid

    def validate_contract_request(self, request: ContractExecutionRequest) -> ContractValidationResult:
        if self.valid:
            return ContractValidationResult(
                is_valid=True,
                contract_type=request.contract_type,
                errors=[],
                warnings=[],
                validation_metadata={"stub": True},
            )
        return ContractValidationResult(
            is_valid=False,
            contract_type=request.contract_type,
            errors=[],
            warnings=[],
            validation_metadata={"stub": True},
        )


class StubExecutor:
    def __init__(self):
        self.execute_calls = []

    async def execute_contract(self, request: ContractExecutionRequest, user_id: str | None):
        self.execute_calls.append((request, user_id))
        return ContractExecutionResponse(
            execution_id="exec-1",
            contract_type=request.contract_type,
            status=ExecutionStatus.COMPLETED,
            score=0.95,
            timestamp=datetime.utcnow(),
        )

    async def execute_batch(self, request: BatchExecuteRequest, user_id: str | None):
        results = []
        for idx, contract in enumerate(request.contracts, start=1):
            results.append(
                ContractExecutionResponse(
                    execution_id=f"exec-{idx}",
                    contract_type=contract.contract_type,
                    status=ExecutionStatus.COMPLETED,
                    score=0.8,
                    timestamp=datetime.utcnow(),
                )
            )
        return BatchExecuteResponse(
            batch_id="batch-1",
            results=results,
            total_count=len(results),
            success_count=len(results),
            error_count=0,
            timeout_count=0,
            total_execution_time_ms=25.0,
        )

    def get_available_contracts(self):
        return [
            {
                "type": ContractType.DELTA_KEC_V1.value,
                "name": "Delta KEC",
                "description": "desc",
                "schema": {},
            }
        ]


@pytest.fixture()
def score_client(monkeypatch):
    validator = StubValidator()
    executor = StubExecutor()

    monkeypatch.setattr(score_contracts_module, "get_contract_validator", lambda: validator)

    async def _get_executor():
        return executor

    monkeypatch.setattr(score_contracts_module, "get_contract_executor", _get_executor)

    app = FastAPI()
    app.include_router(score_router, prefix="/api/v1")
    return TestClient(app), validator, executor


def test_execute_contract_returns_headers(score_client):
    client, _, _ = score_client
    payload = {
        "contract_type": ContractType.DELTA_KEC_V1.value,
        "data": {"source_entropy": 1.0, "target_entropy": 0.5},
    }

    resp = client.post("/api/v1/contracts/execute", json=payload)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.headers["X-Contract-Type"] == ContractType.DELTA_KEC_V1.value
    assert resp.headers["X-Execution-Status"] == ExecutionStatus.COMPLETED.value
    assert resp.json()["execution_id"] == "exec-1"


def test_batch_execute_contracts_sets_batch_headers(score_client):
    client, _, executor = score_client
    payload = {
        "contracts": [
            {
                "contract_type": ContractType.DELTA_KEC_V1.value,
                "data": {"source_entropy": 1.0, "target_entropy": 0.5},
            }
        ]
    }

    resp = client.post("/api/v1/contracts/batch-execute", json=payload)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.headers["X-Batch-Total"] == "1"
    assert resp.headers["X-Batch-ID"] == "batch-1"
    body = resp.json()
    assert body["total_count"] == 1


def test_get_available_contracts(score_client):
    client, _, _ = score_client
    resp = client.get("/api/v1/contracts/available")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data[0]["type"] == ContractType.DELTA_KEC_V1.value
