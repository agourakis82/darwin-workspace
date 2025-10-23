"""
Biomaterials Plugin - KEC Analysis Router
Computes kinetic-energy-related metrics from processed Micro-CT datasets.
"""

from __future__ import annotations

import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ..plugin import get_current_plugin

logger = logging.getLogger(__name__)

router = APIRouter()


class KECRequest(BaseModel):
    file_id: str
    resolution: Optional[float] = None
    roi: Optional[dict] = None


class KECResponse(BaseModel):
    file_id: str
    kec_coefficient: float
    kec_distribution: List[float]
    statistics: dict
    visualization_data: dict


def _require_analyzer():
    plugin = get_current_plugin()
    if not plugin or not plugin.kec_analyzer:
        raise HTTPException(status_code=503, detail="KEC analyzer unavailable")
    return plugin.kec_analyzer


@router.post("/analyze", response_model=KECResponse, summary="Calculate KEC")
async def analyze_kec(request: KECRequest):
    analyzer = _require_analyzer()
    logger.info("📊 Calculating KEC for file %s", request.file_id)

    try:
        result = await analyzer.analyze(
            request.file_id,
            resolution=request.resolution,
            roi=request.roi,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return KECResponse(
        file_id=result["file_id"],
        kec_coefficient=result["kec_coefficient"],
        kec_distribution=result["kec_distribution"],
        statistics=result["statistics"],
        visualization_data=result["visualization_data"],
    )


@router.get("/health")
async def kec_health():
    plugin = get_current_plugin()
    ready = bool(plugin and plugin.kec_analyzer)
    return {"status": "healthy" if ready else "unavailable", "service": "kec_analysis"}
