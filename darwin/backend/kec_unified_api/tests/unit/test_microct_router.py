from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.plugins.biomaterials.routers import microct
from app.plugins.biomaterials.services.microct_processor import MicroCTRecord


class FakeMicroCTProcessor:
    def __init__(self):
        self.records: Dict[str, MicroCTRecord] = {}
        self.metrics: Dict[str, Dict] = {}

    def ingest_file(self, file_id: str, filename: str, suffix: str, content: bytes):
        record = MicroCTRecord(
            file_id=file_id,
            filename=filename,
            format=suffix,
            size_mb=0.1,
            uploaded_at=datetime.utcnow().isoformat(),
            status="uploaded",
            raw_path=str(Path("/tmp") / f"{file_id}{suffix}"),
            processed_dir=str(Path("/tmp") / file_id),
            metadata={"original_filename": filename},
            resolution=None,
        )
        self.records[file_id] = record
        return record

    def list_files(self, limit: int, status: Optional[str]):
        return list(self.records.values())[:limit]

    def get_record(self, file_id: str):
        return self.records[file_id]

    async def process_file(self, file_id: str, resolution: Optional[float] = None):
        record = self.records[file_id]
        self.records[file_id] = replace(record, status="ready", resolution=resolution)
        metrics = {
            "summary": {"porosity": 0.5},
            "pbpk_recommendations": {
                "permeability_scale": 0.12,
                "partition_coefficients": {"scaffold": 1.3},
                "clearance_scaling": {"hepatic": 0.4, "renal": 0.4},
            },
        }
        self.metrics[file_id] = metrics
        return metrics

    def get_metrics(self, file_id: str):
        return self.metrics[file_id]

    def update_status(self, file_id: str, status: str):
        record = self.records[file_id]
        self.records[file_id] = replace(record, status=status)

    def delete_file(self, file_id: str):
        self.records.pop(file_id, None)
        self.metrics.pop(file_id, None)


class FakePlugin:
    def __init__(self, processor):
        self.microct_processor = processor


@pytest.fixture
def client(monkeypatch):
    processor = FakeMicroCTProcessor()
    plugin = FakePlugin(processor)

    app = FastAPI()
    app.include_router(microct.router)

    monkeypatch.setattr(
        microct, "get_current_plugin", lambda: plugin, raising=False
    )

    processor.ingest_file("sample", "sample.tif", ".tif", b"data")

    return TestClient(app)


def test_process_response_includes_pbpk(client):
    response = client.post("/sample/process")
    assert response.status_code == 200
    payload = response.json()
    assert payload["pbpk_recommendations"]["permeability_scale"] == pytest.approx(
        0.12
    )


def test_list_includes_pbpk_summary(client):
    # ensure processing happened to populate metrics
    client.post("/sample/process")
    response = client.get("/list")
    assert response.status_code == 200
    data = response.json()
    entry = data["files"][0]
    assert entry["pbpk_recommendations"]["partition_coefficients"]["scaffold"] == pytest.approx(
        1.3
    )
