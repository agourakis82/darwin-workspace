import pytest

from app.plugins import get_plugin_manager


@pytest.mark.asyncio
async def test_scaffold_analysis_integration(tmp_path):
    pm = get_plugin_manager()
    await pm.load_plugin("biomaterials")
    plugin = pm.plugins["biomaterials"]

    from app.plugins.biomaterials.services import (
        MicroCTProcessor,
        KECAnalyzer,
        PercolationAnalyzer,
        GNNPredictor,
        ScaffoldScoringEngine,
    )

    processor = MicroCTProcessor(storage_root=tmp_path)
    plugin.microct_processor = processor
    plugin.kec_analyzer = KECAnalyzer(processor)
    plugin.percolation_engine = PercolationAnalyzer(processor)
    plugin.gnn_predictor = GNNPredictor(processor, plugin.percolation_engine)
    plugin.scaffold_scoring = ScaffoldScoringEngine(
        processor, plugin.percolation_engine, plugin.gnn_predictor
    )

    import numpy as np
    import tifffile
    import io

    vol = (np.random.default_rng(1).random((32, 32, 32)) > 0.4).astype("uint8") * 255
    buffer = io.BytesIO()
    tifffile.imwrite(buffer, vol, dtype="uint8")
    content = buffer.getvalue()

    record = plugin.microct_processor.ingest_file(
        "analysis_demo", "analysis_demo.tif", ".tif", content
    )
    await plugin.microct_processor.process_file(record.file_id)

    from app.plugins.biomaterials.routers.scaffold_analysis import analyze_scaffold, ScaffoldMetrics

    payload = ScaffoldMetrics(
        sample_id="analysis_demo",
        porosity=0.6,
        pore_size_um=350,
        pore_size_std_um=50,
        connectivity=0.8,
        surface_area_mm2=160,
        material="PCL",
        application="bone_regeneration",
        compressive_modulus_mpa=25,
    )

    result = await analyze_scaffold(payload)
    assert result.percolation
    assert result.gnn_metadata
    assert 0 <= result.quality_score <= 1

    await plugin.on_unload()
