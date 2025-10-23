"""
Biomaterials Plugin - Percolation Theory Router
Simulação e análise de percolação em scaffolds
"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict

from ..plugin import get_current_plugin
from ..services.percolation_analyzer import PercolationAnalyzer

logger = logging.getLogger(__name__)

router = APIRouter()


class PercolationRequest(BaseModel):
    file_id: str
    threshold: float = 0.5


class PercolationResponse(BaseModel):
    file_id: str
    percolation_threshold: float
    connected_clusters: int
    percolation_map: Dict[str, Dict[str, int | bool]]
    cluster_sizes: Dict[int, int]


def _require_analyzer() -> PercolationAnalyzer:
    plugin = get_current_plugin()
    if not plugin or not plugin.percolation_engine:
        raise HTTPException(status_code=503, detail="Percolation analyzer unavailable")
    return plugin.percolation_engine


@router.post("/compute", response_model=PercolationResponse)
async def compute_percolation(request: PercolationRequest):
    """Calcula mapa de percolação"""
    analyzer = _require_analyzer()
    logger.info("🌊 Computing percolation for %s", request.file_id)

    result = await analyzer.compute(
        file_id=request.file_id,
        threshold=request.threshold,
    )

    return PercolationResponse(
        file_id=result.file_id,
        percolation_threshold=result.threshold,
        connected_clusters=result.connected_clusters,
        percolation_map={axis: {"percolates": info["percolates"], "clusters": info["clusters"]}
                         for axis, info in result.axis_percolation.items()},
        cluster_sizes=result.cluster_sizes,
    )


@router.get("/health")
async def percolation_health():
    return {"status": "healthy", "service": "percolation"}
