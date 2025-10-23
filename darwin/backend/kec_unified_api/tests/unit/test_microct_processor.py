import asyncio
import json
import os
import sys
import time
import types
from pathlib import Path

import numpy as np
import pytest

from app.plugins.biomaterials.services import microct_processor
from app.plugins.biomaterials.services.microct_processor import (
    MicroCTProcessor,
    MicroCTRepository,
)


@pytest.mark.asyncio
async def test_microct_processor_ingest_and_process(monkeypatch, tmp_path):
    processor = MicroCTProcessor(storage_root=tmp_path, persist_masks=False, use_gpu=False)

    # Ensure analysis step is inexpensive and deterministic
    def fake_analyze(self, raw_path, processed_dir, metadata, resolution):  # pragma: no cover - invoked via to_thread
        processed_dir.mkdir(parents=True, exist_ok=True)
        preview = processed_dir / "preview.png"
        preview.write_bytes(b"preview")
        return {
            "porosity": 0.42,
            "mean_tortuosity": 1.1,
            "preview_path": str(preview),
            "summary": {"porosity": 0.42},
        }

    monkeypatch.setattr(microct_processor.MicroCTProcessor, "_analyze_volume", fake_analyze, raising=False)

    record = processor.ingest_file(
        file_id="sample",
        filename="sample.tif",
        suffix=".tif",
        content=b"fake-binary-data",
    )

    assert record.status == "uploaded"

    analysis = await processor.process_file("sample")
    assert analysis["porosity"] == pytest.approx(0.42)

    stored_metrics = processor.get_metrics("sample")
    assert stored_metrics["summary"]["porosity"] == pytest.approx(0.42)


def test_microct_repository_cleanup(tmp_path):
    processor = MicroCTProcessor(storage_root=tmp_path, persist_masks=True, use_gpu=False)
    # ensure cleanup returns 0 when no masks exist
    assert processor.cleanup_masks(older_than_days=1) == 0


def test_microct_analyze_volume_with_stubs(monkeypatch, tmp_path):
    import app.plugins.chemistry.services.pbpk.pbpk_datasets as pbpk_datasets

    cache_dir = tmp_path / "pbpk_cache"
    cache_dir.mkdir()
    manager = pbpk_datasets.PBPKDatasetManager(cache_dir=str(cache_dir))
    monkeypatch.setattr(pbpk_datasets, "_pbpk_dataset_manager", manager, raising=False)

    processor = MicroCTProcessor(storage_root=tmp_path, persist_masks=False, use_gpu=False)

    # Stub volume loader to avoid reading real files
    def fake_load(self, raw_path, override_resolution):  # pragma: no cover - invoked inside method
        volume = np.ones((4, 4, 4), dtype=np.float32)
        spacing = (1.0, 1.0, 1.0)
        return volume, spacing

    monkeypatch.setattr(MicroCTProcessor, "_load_volume", fake_load, raising=False)
    monkeypatch.setattr(MicroCTProcessor, "_persist_masks", lambda *args, **kwargs: None, raising=False)
    monkeypatch.setattr(MicroCTProcessor, "_write_preview", lambda *args, **kwargs: None, raising=False)

    fake_measure = type(
        "FakeMeasure",
        (),
        {
            "marching_cubes": staticmethod(lambda volume, *args, **kwargs: (
                np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]),
                np.array([[0, 1, 2]]),
                None,
                None,
            )),
            "mesh_surface_area": staticmethod(lambda *args, **kwargs: 2.5),
        },
    )

    class FakeExposure:
        @staticmethod
        def rescale_intensity(slice_data, in_range="image", out_range=(0, 255)):
            return np.zeros_like(slice_data)
        @staticmethod
        def histogram(values, nbins=256):
            return np.zeros(nbins), np.linspace(0, 1, nbins + 1)

    class FakeNDI:
        @staticmethod
        def distance_transform_edt(mask):
            return np.ones_like(mask, dtype=np.float32)

    class FakeEntropyResult:
        def __init__(self):
            self.stats = {"entropy": 0.5}
            self.dataframe = type("_DF", (), {"to_csv": staticmethod(lambda path, index=False: None)})()

    monkeypatch.setitem(sys.modules, "skimage.measure", fake_measure)
    monkeypatch.setitem(
        sys.modules,
        "skimage.measure._marching_cubes_lewiner",
        type(
            "_Lewiner",
            (),
            {
                "marching_cubes": fake_measure.marching_cubes,
                "mesh_surface_area": lambda *args, **kwargs: 2.5,
            },
        )(),
    )
    monkeypatch.setitem(sys.modules, "skimage.exposure", FakeExposure)
    monkeypatch.setitem(sys.modules, "scipy.ndimage", FakeNDI)
    monkeypatch.setitem(sys.modules, "imageio.v3", type("_Img", (), {"imwrite": staticmethod(lambda *a, **k: b"img")})())

    monkeypatch.setattr(
        microct_processor,
        "compute_entropy_curvature",
        lambda *args, **kwargs: FakeEntropyResult(),
        raising=False,
    )

    processed_dir = tmp_path / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    analysis = processor._analyze_volume(
        raw_path=str(tmp_path / "dummy.tif"),
        processed_dir=processed_dir,
        metadata={"preview_path": str((tmp_path / "preview.png").resolve())},
        override_resolution=1.0,
    )

    assert analysis["summary"]["surface_area"] == pytest.approx(2.5)
    assert analysis["entropy_curvature"]["entropy"] == pytest.approx(0.5)
    pbpk = analysis["pbpk_recommendations"]
    assert pbpk["permeability_scale"] >= 0
    assert "scaffold" in pbpk["partition_coefficients"]

    registry = json.loads((cache_dir / "scaffold_profiles.json").read_text())
    assert processed_dir.name in registry


def test_microct_repository_crud(tmp_path):
    db_path = tmp_path / "microct.sqlite"
    repo = MicroCTRepository(db_path)
    try:
        file_id = "file-123"
        metadata = {"original_filename": "specimen.tif"}
        repo.insert_file(
            file_id=file_id,
            filename="specimen.tif",
            fmt=".tif",
            size_mb=1.23,
            raw_path=tmp_path / "raw.tif",
            processed_dir=tmp_path / "processed",
            metadata=metadata,
            resolution=5.0,
        )

        record = repo.get_file(file_id)
        assert record is not None
        assert record.filename == "specimen.tif"

        repo.update_status(file_id, "processing")
        repo.update_metadata(file_id, {"updated": True})
        repo.update_resolution(file_id, 4.2)
        repo.save_metrics(file_id, {"porosity": 0.55})

        stored_metrics = repo.get_metrics(file_id)
        assert stored_metrics == {"porosity": 0.55}

        records = repo.list_files(limit=5, status="processing")
        assert [r.file_id for r in records] == [file_id]

        repo.delete_file(file_id)
        assert repo.get_file(file_id) is None
    finally:
        repo.close()


def test_microct_segment_volume_cpu(monkeypatch, tmp_path):
    processor = MicroCTProcessor(storage_root=tmp_path, persist_masks=False, use_gpu=False)

    fake_filters = types.SimpleNamespace(
        gaussian=lambda volume, sigma, preserve_range=True: np.ones_like(volume),
        threshold_otsu=lambda arr: 0.5,
    )
    fake_skimage = types.SimpleNamespace(filters=fake_filters)
    monkeypatch.setitem(sys.modules, "skimage", fake_skimage)
    monkeypatch.setitem(sys.modules, "skimage.filters", fake_filters)

    volume = np.zeros((2, 2, 2), dtype=np.float32)
    solid_mask, void_mask, gpu_ctx = processor._segment_volume(volume)

    assert gpu_ctx is None
    assert solid_mask.dtype == bool and void_mask.dtype == bool
    assert solid_mask.all()
    assert not void_mask.any()


def test_microct_persist_masks_with_retention(monkeypatch, tmp_path):
    processor = MicroCTProcessor(
        storage_root=tmp_path, persist_masks=True, mask_retention_days=2, use_gpu=False
    )
    processed_dir = tmp_path / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    solid = np.ones((2, 2), dtype=bool)
    void = np.zeros((2, 2), dtype=bool)

    captured = {}

    def fake_cleanup(days):
        captured["days"] = days
        return 0

    monkeypatch.setattr(processor, "cleanup_masks", fake_cleanup, raising=False)
    processor._persist_masks(processed_dir, solid, void)

    assert (processed_dir / "solid_mask.npz").exists()
    assert captured["days"] == 2


def test_microct_transient_masks_removed(tmp_path):
    processor = MicroCTProcessor(storage_root=tmp_path, persist_masks=False, use_gpu=False)
    processed_dir = tmp_path / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    solid_path = processed_dir / "solid_mask.npz"
    void_path = processed_dir / "void_mask.npz"
    np.savez_compressed(solid_path, solid=np.ones((2, 2), dtype=np.uint8))
    np.savez_compressed(void_path, void=np.zeros((2, 2), dtype=np.uint8))

    processor._persist_masks(processed_dir, np.ones((2, 2), dtype=bool), np.zeros((2, 2), dtype=bool))

    assert not solid_path.exists()
    assert not void_path.exists()


def test_microct_cleanup_masks_removes_old_files(tmp_path):
    processor = MicroCTProcessor(storage_root=tmp_path, persist_masks=True, use_gpu=False)
    processed_dir = processor.processed_root / "sample"
    processed_dir.mkdir(parents=True, exist_ok=True)

    solid_path = processed_dir / "solid_mask.npz"
    void_path = processed_dir / "void_mask.npz"
    np.savez_compressed(solid_path, solid=np.ones((2, 2), dtype=np.uint8))
    np.savez_compressed(void_path, void=np.ones((2, 2), dtype=np.uint8))

    old_time = time.time() - (3 * 24 * 3600)
    for path in (solid_path, void_path):
        os.utime(path, times=(old_time, old_time))

    removed = processor.cleanup_masks(older_than_days=1)
    assert removed == 2
    assert not solid_path.exists()
    assert not void_path.exists()
