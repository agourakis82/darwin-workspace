import base64
import io
from pathlib import Path

import numpy as np
import pytest
import tifffile

from app.plugins.biomaterials.services import (
    KECAnalyzer,
    MicroCTProcessor,
    PercolationAnalyzer,
    GNNPredictor,
)


def _synthetic_volume(shape=(32, 32, 32), porosity=0.3):
    rng = np.random.default_rng(42)
    vols = rng.random(shape) > porosity
    return vols.astype(np.uint8) * 255


def _tiff_bytes(volume: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    tifffile.imwrite(buffer, volume, dtype=np.uint8)
    return buffer.getvalue()


@pytest.fixture
def processor(tmp_path):
    return MicroCTProcessor(storage_root=tmp_path)


@pytest.mark.asyncio
async def test_microct_processing_and_metrics(processor: MicroCTProcessor):
    volume = _synthetic_volume()
    content = _tiff_bytes(volume)

    record = processor.ingest_file(
        file_id="unit_microct",
        filename="unit_microct.tif",
        suffix=".tif",
        content=content,
    )

    assert record.status == "uploaded"
    assert record.size_mb > 0

    metrics = await processor.process_file(record.file_id)
    summary = metrics["summary"]

    assert 0.0 < summary["porosity"] < 1.0
    assert summary["surface_area_density"] > 0.0
    assert summary["mean_tortuosity"] > 0.0

    encoded, metadata = processor.get_preview(record.file_id, slice_index=0)
    base64.b64decode(encoded)  # Should not raise
    assert metadata["shape"][0] == volume.shape[0]

    analyzer = KECAnalyzer(processor)
    result = await analyzer.analyze(record.file_id)

    assert result["kec_coefficient"] > 0.0
    assert "permeability_index" in result["statistics"]

    processed_dir = Path(record.processed_dir)
    assert (processed_dir / "solid_mask.npz").exists()
    removed = processor.cleanup_masks(older_than_days=0)
    assert removed >= 1

    percolation = await PercolationAnalyzer(processor).compute(record.file_id)
    assert percolation.connected_clusters >= 1
    assert (processed_dir / "solid_mask.npz").exists()

    predictor = GNNPredictor(processor, PercolationAnalyzer(processor))
    suggestion = await predictor.predict(record.file_id, target_porosity=0.35)
    assert suggestion.permeability_score >= 0.0
    assert suggestion.metadata["porosity"] == pytest.approx(metrics["summary"]["porosity"], rel=1e-3)

    processor.delete_file(record.file_id)
    with pytest.raises(FileNotFoundError):
        processor.get_record(record.file_id)


@pytest.mark.asyncio
async def test_microct_processing_without_persisted_masks(tmp_path):
    processor = MicroCTProcessor(storage_root=tmp_path, persist_masks=False)

    volume = _synthetic_volume()
    content = _tiff_bytes(volume)

    record = processor.ingest_file(
        file_id="no_persist_microct",
        filename="no_persist_microct.tif",
        suffix=".tif",
        content=content,
    )

    await processor.process_file(record.file_id)
    processed_dir = Path(record.processed_dir)
    assert not (processed_dir / "solid_mask.npz").exists()

    percolation = await PercolationAnalyzer(processor).compute(record.file_id)
    assert percolation.connected_clusters >= 1
    assert not (processed_dir / "solid_mask.npz").exists()

    processor.delete_file(record.file_id)
    with pytest.raises(FileNotFoundError):
        processor.get_record(record.file_id)
