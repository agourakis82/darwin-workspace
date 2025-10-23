"""Heuristic GNN-like scaffold predictor leveraging computed metrics.

Enhanced with material-aware predictions using biomaterials catalog.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import numpy as np

from .microct_processor import MicroCTProcessor
from .percolation_analyzer import PercolationAnalyzer
from .biomaterials_catalog import get_biomaterials_catalog


@dataclass
class GNNSuggestion:
    file_id: str
    predicted_mesh_id: str
    porosity: float
    surface_area: float
    permeability_score: float
    metadata: Dict[str, float]
    # Material-aware additions
    material_id: Optional[str] = None
    predicted_youngs_modulus: Optional[float] = None
    predicted_tensile_strength: Optional[float] = None
    predicted_degradation_time: Optional[float] = None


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
        material_id: Optional[str] = None,
    ) -> GNNSuggestion:
        metrics = self.processor.get_metrics(file_id)
        summary = metrics["summary"]

        porosity = summary["porosity"]
        
        # Validate porosity - if too low or zero, return conservative prediction
        if target_porosity is not None and target_porosity < 0.05:
            return GNNSuggestion(
                file_id=file_id,
                predicted_mesh_id=f"optimized_{file_id}",
                porosity=0.0,
                surface_area=0.0,
                permeability_score=0.0,
                metadata={
                    "porosity": porosity,
                    "target_porosity": target_porosity,
                    "error": "Target porosity too low (<0.05) for reliable GNN prediction",
                    "permeability_index": 0.0,
                    "target_permeability": target_permeability or 0.0,
                    "percolation_score": 0.0,
                    "void_volume": 0,
                    "solid_volume": summary.get("solid_volume", summary["voxel_count"]),
                }
            )
        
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

        # ==================== MATERIAL-AWARE PREDICTIONS ====================
        predicted_youngs = None
        predicted_tensile = None
        predicted_degradation = None
        metadata = {}
        
        if material_id:
            catalog = get_biomaterials_catalog()
            material = catalog.get_material(material_id)
            
            if material and material.youngs_modulus:
                # Adjust mechanical properties based on porosity
                # Gibson-Ashby model: E_scaffold = E_solid * (1 - porosity)^2
                density_ratio = 1.0 - porosity
                predicted_youngs = material.youngs_modulus * (density_ratio ** 2)
                
                if material.tensile_strength:
                    # Strength scales similarly
                    predicted_tensile = material.tensile_strength * (density_ratio ** 1.5)
                
                # Degradation time (affected by surface area)
                if material.half_life_days:
                    # Higher surface area → faster degradation
                    # Normalized by typical surface area
                    sa_factor = surface_area / 1e6  # Normalize
                    predicted_degradation = material.half_life_days / (1 + 0.1 * sa_factor)
                
                metadata["material_id"] = material_id
                metadata["material_name"] = material.name
                metadata["base_youngs_modulus"] = material.youngs_modulus
                metadata["base_tensile_strength"] = material.tensile_strength or 0
                metadata["base_half_life_days"] = material.half_life_days or 0

        metadata.update({
            "porosity": porosity,
            "target_porosity": porosity_goal,
            "permeability_index": permeability_index,
            "target_permeability": permeability_goal,
            "percolation_score": percolation_score,
            "void_volume": summary.get("void_volume", 0),
            "solid_volume": summary.get("solid_volume", 0),
        })

        return GNNSuggestion(
            file_id=file_id,
            predicted_mesh_id=f"optimized_{file_id}",
            porosity=float(porosity_goal),
            surface_area=float(surface_area),
            permeability_score=combined_score,
            metadata=metadata,
            material_id=material_id,
            predicted_youngs_modulus=predicted_youngs,
            predicted_tensile_strength=predicted_tensile,
            predicted_degradation_time=predicted_degradation,
        )
