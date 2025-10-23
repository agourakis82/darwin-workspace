"""
KEC Analyzer Service
Uses processed Micro-CT metrics to estimate kinetic-energy-related coefficients.
"""

from __future__ import annotations

import math
from typing import Dict, Optional

import numpy as np

from .microct_processor import MicroCTProcessor


class KECAnalyzer:
    """
    Estimate kinetic energy coefficients based on morphological descriptors.

    The approach leverages recent literature linking porosity, surface area density,
    and tortuosity to fluid transport and energy dissipation in scaffolds:
    - High porosity promotes flow (lower resistance).
    - Elevated surface area increases shear and energy exchange.
    - Tortuosity penalises effective transport.
    """

    def __init__(self, processor: MicroCTProcessor):
        self.processor = processor

    async def analyze(
        self,
        file_id: str,
        resolution: Optional[float] = None,
        roi: Optional[Dict[str, int]] = None,
    ) -> Dict[str, Any]:
        metrics = self.processor.get_metrics(file_id)

        porosity = metrics["porosity"]
        surface_area_density = metrics["surface_area_density"]
        tortuosity_dict = metrics["tortuosity"]
        mean_tortuosity = metrics["mean_tortuosity"]
        slice_porosity = metrics["slice_porosity"]
        effective_diffusivity = metrics["effective_diffusivity"]

        permeability_index = porosity / (mean_tortuosity + 1e-6)

        kinetic_energy_coefficient = (
            surface_area_density * permeability_index
        )

        slice_array = np.asarray(slice_porosity, dtype=np.float32)
        distribution = (slice_array * surface_area_density).tolist()

        visualization = {
            "slice_energy": distribution,
            "slice_porosity": slice_porosity,
            "pore_size_distribution": metrics["pore_size_distribution"],
            "chord_length_distribution": metrics["chord_length_distribution"],
        }

        stats = {
            "porosity": porosity,
            "surface_area_density": surface_area_density,
            "mean_tortuosity": mean_tortuosity,
            "permeability_index": permeability_index,
            "effective_diffusivity": effective_diffusivity,
        }

        return {
            "file_id": file_id,
            "kec_coefficient": float(kinetic_energy_coefficient),
            "kec_distribution": distribution,
            "statistics": stats,
            "visualization_data": visualization,
        }
