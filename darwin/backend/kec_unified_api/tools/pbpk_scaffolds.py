#!/usr/bin/env python3
"""Utility CLI to inspect MicroCT-derived scaffold PBPK recommendations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.plugins.chemistry.services.pbpk.pbpk_datasets import get_pbpk_dataset_manager


def list_scaffolds(cache_dir: str | None = None, output: str | None = None) -> None:
    manager = get_pbpk_dataset_manager() if cache_dir is None else get_pbpk_dataset_manager_with_cache(cache_dir)
    profiles = manager.list_scaffold_profiles()
    if output == "json":
        print(json.dumps(profiles, indent=2))
        return

    if not profiles:
        print("No scaffold profiles registered yet.")
        return

    for scaffold_id, payload in profiles.items():
        rec = payload.get("recommendations", {})
        meta = payload.get("metadata", {})
        print(f"Scaffold: {scaffold_id}")
        print(f"  Permeability scale: {rec.get('permeability_scale', 'n/a')}")
        if rec.get("partition_coefficients"):
            print("  Partition coefficients:")
            for name, value in rec["partition_coefficients"].items():
                print(f"    {name}: {value}")
        if rec.get("clearance_scaling"):
            print("  Clearance scaling:")
            for name, value in rec["clearance_scaling"].items():
                print(f"    {name}: {value}")
        if meta:
            print(f"  Metadata: {meta}")
        print("")


def get_pbpk_dataset_manager_with_cache(cache_dir: str):
    from app.plugins.chemistry.services.pbpk.pbpk_datasets import PBPKDatasetManager

    path = Path(cache_dir)
    path.mkdir(parents=True, exist_ok=True)
    return PBPKDatasetManager(cache_dir=str(path))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", help="Override PBPK cache directory")
    parser.add_argument("--output", choices=["table", "json"], default="table")
    args = parser.parse_args()
    list_scaffolds(cache_dir=args.cache_dir, output=args.output)


if __name__ == "__main__":
    main()
