import asyncio

from pathlib import Path

import pytest

from app.plugins.chemistry.plugin import ChemistryPlugin
import app.plugins.chemistry.services.pbpk.pbpk_datasets as pbpk_datasets
from app.plugins.chemistry.services.pbpk.pbpk_datasets import PBPKDatasetManager
from app.plugins.chemistry.services.pbpk.pbpk_microct_adapter import apply_scaffold_recommendations
from tools.pbpk_scaffolds import list_scaffolds


def test_chemistry_plugin_lists_scaffold_profiles(monkeypatch, tmp_path):
    cache_dir = tmp_path / "cache"
    manager = PBPKDatasetManager(cache_dir=str(cache_dir))
    manager.register_scaffold_profile(
        "scaffold-xyz",
        {
            "permeability_scale": 1.5,
            "partition_coefficients": {"scaffold": 2.1},
            "clearance_scaling": {"hepatic": 0.7, "renal": 0.6},
        },
        {"notes": "unit-test"},
    )

    monkeypatch.setattr(pbpk_datasets, "_pbpk_dataset_manager", manager, raising=False)

    plugin = ChemistryPlugin()
    router = plugin.get_router()
    list_route = next(route for route in router.routes if route.path == "/pbpk/scaffolds")

    result = asyncio.run(list_route.endpoint())
    assert result
    profile = result[0]
    assert profile.scaffold_id == "scaffold-xyz"
    assert profile.recommendations["permeability_scale"] == pytest.approx(1.5)


def test_pbpk_scaffold_cli(monkeypatch, tmp_path, capsys):
    cache_dir = tmp_path / "cache"
    manager = PBPKDatasetManager(cache_dir=str(cache_dir))
    manager.register_scaffold_profile(
        "cli-scaffold",
        {"permeability_scale": 1.1},
        {"origin": "test"},
    )
    monkeypatch.setattr(pbpk_datasets, "_pbpk_dataset_manager", manager, raising=False)

    list_scaffolds(output="json")
    captured = capsys.readouterr()
    assert "cli-scaffold" in captured.out
