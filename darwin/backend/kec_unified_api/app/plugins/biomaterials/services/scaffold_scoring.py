"""
High-level scaffold scoring that combines micro-CT metrics, percolation,
and GNN heuristic prediction to produce actionable insights.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from .microct_processor import MicroCTProcessor
from .percolation_analyzer import PercolationAnalyzer
from .gnn_predictor import GNNPredictor


@dataclass
class ScaffoldReport:
    file_id: str
    quality_score: float
    metrics: Dict[str, float]
    percolation: Dict[str, Dict[str, int | bool]]
    gnn: Dict[str, float | Dict[str, float]]


class ScaffoldScoringEngine:
    def __init__(
        self,
        processor: MicroCTProcessor,
        percolation: PercolationAnalyzer,
        gnn: GNNPredictor,
    ):
        self.processor = processor
        self.percolation = percolation
        self.gnn = gnn

    async def evaluate(self, file_id: str) -> ScaffoldReport:
        metrics = self.processor.get_metrics(file_id)
        summary = metrics["summary"]

        percolation_result = await self.percolation.compute(file_id, threshold=0.0)
        gnn_result = await self.gnn.predict(file_id)

        components: List[float] = [
            summary["porosity"],
            summary["surface_area_density"],
            gnn_result.permeability_score,
        ]
        percolation_score = float(
            sum(1 for axis in percolation_result.axis_percolation.values() if axis["percolates"]) / 3.0
        )
        components.append(percolation_score)

        quality_score = float(sum(components) / len(components))

        return ScaffoldReport(
            file_id=file_id,
            quality_score=quality_score,
            metrics={
                "porosity": summary["porosity"],
                "surface_area_density": summary["surface_area_density"],
                "permeability_index": summary["permeability_index"],
                "mean_tortuosity": summary["mean_tortuosity"],
            },
            percolation=percolation_result.axis_percolation,
            gnn={
                "permeability_score": gnn_result.permeability_score,
                "metadata": gnn_result.metadata,
            },
        )
