"""Percolation analysis utilities for Micro-CT volumes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import numpy as np
from scipy import ndimage as ndi

from .microct_processor import MicroCTProcessor


@dataclass
class PercolationResult:
    file_id: str
    threshold: float
    connected_clusters: int
    axis_percolation: Dict[str, Dict[str, int | bool]]
    cluster_sizes: Dict[int, int]


class PercolationAnalyzer:
    def __init__(self, processor: MicroCTProcessor):
        self.processor = processor

    async def compute(
        self,
        file_id: str,
        threshold: float = 0.0,
        phase: str = "void",
    ) -> PercolationResult:
        solid_mask, void_mask = self.processor.get_masks(file_id)
        mask = void_mask if phase == "void" else solid_mask

        if threshold > 0.0:
            distance = ndi.distance_transform_edt(mask)
            mask = distance >= threshold

        structure = np.ones((3, 3, 3), dtype=int)
        labels, num = ndi.label(mask, structure=structure)

        axis_info: Dict[str, Dict[str, int | bool]] = {}
        axes = {0: "x", 1: "y", 2: "z"}
        for axis, name in axes.items():
            start = labels.take(indices=0, axis=axis)
            end = labels.take(indices=-1, axis=axis)
            start_labels = set(start[start > 0].ravel())
            end_labels = set(end[end > 0].ravel())
            percolating = start_labels & end_labels
            axis_info[name] = {
                "percolates": bool(percolating),
                "clusters": len(percolating),
            }

        cluster_sizes = {}
        if num > 0:
            unique, counts = np.unique(labels[labels > 0], return_counts=True)
            cluster_sizes = {int(label): int(count) for label, count in zip(unique, counts)}

        return PercolationResult(
            file_id=file_id,
            threshold=threshold,
            connected_clusters=int(num),
            axis_percolation=axis_info,
            cluster_sizes=cluster_sizes,
        )
