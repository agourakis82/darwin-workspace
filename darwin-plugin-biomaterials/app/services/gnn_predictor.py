"""Heuristic GNN-like scaffold predictor leveraging computed metrics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import numpy as np

from .microct_processor import MicroCTProcessor
from .percolation_analyzer import PercolationAnalyzer


@dataclass
class GNNSuggestion:
    file_id: str
    predicted_mesh_id: str
    porosity: float
    surface_area: float
    permeability_score: float
    metadata: Dict[str, float]


class GNNPredictor:
    def __init__(
        self,
        processor: MicroCTProcessor,
        percolation_analyzer: PercolationAnalyzer,
    ):
        self.processor = processor
        self.percolation_analyzer = percolation_analyzer

    async def predict(
        self,
        file_id: str,
        target_porosity: Optional[float] = None,
        target_permeability: Optional[float] = None,
    ) -> GNNSuggestion:
        metrics = self.processor.get_metrics(file_id)
        summary = metrics["summary"]

        porosity = summary["porosity"]
        surface_area = summary.get("surface_area", summary["surface_area_density"] * summary["voxel_count"])
        permeability_index = summary["permeability_index"]

        percolation = await self.percolation_analyzer.compute(file_id, threshold=0.0)
        percolation_score = float(
            sum(1 for axis in percolation.axis_percolation.values() if axis["percolates"]) / 3.0
        )

        permeability_goal = target_permeability or permeability_index
        porosity_goal = target_porosity or porosity

        porosity_score = max(0.0, 1.0 - abs(porosity_goal - porosity) / max(porosity_goal, 1e-6))
        combined_score = float(np.clip(0.5 * porosity_score + 0.5 * percolation_score, 0.0, 1.0))

        metadata = {
            "porosity": porosity,
            "target_porosity": porosity_goal,
            "permeability_index": permeability_index,
            "target_permeability": permeability_goal,
            "percolation_score": percolation_score,
            "void_volume": summary.get("void_volume", 0),
            "solid_volume": summary.get("solid_volume", 0),
        }

        return GNNSuggestion(
            file_id=file_id,
            predicted_mesh_id=f"optimized_{file_id}",
            porosity=float(porosity_goal),
            surface_area=float(surface_area),
            permeability_score=combined_score,
            metadata=metadata,
        )
