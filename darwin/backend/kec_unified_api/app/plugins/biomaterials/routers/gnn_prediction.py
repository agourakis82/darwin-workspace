"""
Biomaterials Plugin - GNN Prediction Router
Predição de scaffolds ótimos usando Graph Neural Networks
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..plugin import get_current_plugin
from ..services.gnn_predictor import GNNPredictor

logger = logging.getLogger(__name__)

router = APIRouter()


class GNNPredictionRequest(BaseModel):
    file_id: str
    target_porosity: Optional[float] = 0.7
    target_permeability: Optional[float] = None


class GNNPredictionResponse(BaseModel):
    file_id: str
    predicted_mesh_id: str
    permeability_score: float
    porosity: float
    surface_area: float
    metadata: dict


def _require_predictor() -> GNNPredictor:
    plugin = get_current_plugin()
    if not plugin or not plugin.gnn_predictor:
        raise HTTPException(status_code=503, detail="GNN predictor unavailable")
    return plugin.gnn_predictor


@router.post("/predict", response_model=GNNPredictionResponse)
async def predict_scaffold(request: GNNPredictionRequest):
    """
    Prediz estrutura ótima de scaffold usando GNN

    **Pipeline:**
    1. Convert Micro-CT voxels to graph
    2. GNN inference (GPU-accelerated)
    3. Generate optimized mesh
    4. Calculate metrics (permeability, porosity, surface area)
    """
    predictor = _require_predictor()
    logger.info("🧠 GNN prediction for %s", request.file_id)

    result = await predictor.predict(
        file_id=request.file_id,
        target_porosity=request.target_porosity,
        target_permeability=request.target_permeability,
    )

    return GNNPredictionResponse(
        file_id=result.file_id,
        predicted_mesh_id=result.predicted_mesh_id,
        permeability_score=result.permeability_score,
        porosity=result.porosity,
        surface_area=result.surface_area,
        metadata=result.metadata,
    )


@router.get("/health")
async def gnn_health():
    return {"status": "healthy", "service": "gnn_prediction"}
