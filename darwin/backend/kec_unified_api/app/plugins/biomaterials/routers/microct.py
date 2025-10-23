"""
Biomaterials Plugin - Micro-CT Router
Production-ready endpoints for scaffold volume ingestion, processing, and preview.
"""

from __future__ import annotations

import logging
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import (
    APIRouter,
    BackgroundTasks,
    File,
    HTTPException,
    Query,
    UploadFile,
)
from pydantic import BaseModel

from ..plugin import get_current_plugin

logger = logging.getLogger(__name__)

router = APIRouter()

SUPPORTED_FORMATS = [".tif", ".tiff", ".dcm", ".nii", ".nii.gz", ".raw"]


class MicroCTFile(BaseModel):
    file_id: str
    filename: str
    format: str
    size_mb: float
    uploaded_at: str
    status: str
    metadata: Optional[dict] = None
    metrics_summary: Optional[dict] = None
    pbpk_recommendations: Optional[dict] = None


class MicroCTUploadResponse(BaseModel):
    status: str
    file_id: str
    message: str
    file_info: MicroCTFile


class MicroCTPreviewResponse(BaseModel):
    file_id: str
    slice_index: int
    total_slices: int
    image_base64: str
    metadata: dict


class MicroCTProcessResponse(BaseModel):
    status: str
    file_id: str
    message: str
    metrics: dict
    pbpk_recommendations: Optional[dict] = None


class MicroCTDeleteResponse(BaseModel):
    status: str
    file_id: str
    message: str


def _require_processor():
    plugin = get_current_plugin()
    if not plugin or not plugin.microct_processor:
        raise HTTPException(status_code=503, detail="Micro-CT processor unavailable")
    return plugin.microct_processor


@router.post(
    "/upload", response_model=MicroCTUploadResponse, summary="Upload Micro-CT Image"
)
async def upload_microct(
    file: UploadFile = File(...),
    auto_process: bool = Query(default=False),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    processor = _require_processor()
    filename = file.filename
    suffixes = ''.join(Path(filename).suffixes).lower()
    if suffixes.endswith('.nii.gz'):
        suffix = '.nii.gz'
    else:
        suffix = Path(filename).suffix.lower()

    if suffix not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format {suffix}. Supported: {SUPPORTED_FORMATS}",
        )

    content = await file.read()
    file_id = uuid.uuid4().hex[:12]
    record = processor.ingest_file(file_id, filename, suffix, content)

    file_info = MicroCTFile(
        file_id=record.file_id,
        filename=record.filename,
        format=record.format,
        size_mb=record.size_mb,
        uploaded_at=record.uploaded_at,
        status=record.status,
        metadata=record.metadata,
        metrics_summary=None,
    )

    if auto_process:
        background_tasks.add_task(
            processor.process_file, record.file_id, record.resolution
        )

    return MicroCTUploadResponse(
        status="success",
        file_id=file_info.file_id,
        message="File uploaded successfully",
        file_info=file_info,
    )


@router.get("/list", summary="List Uploaded Files")
async def list_uploads(
    limit: int = Query(default=20, ge=1, le=100),
    status: Optional[str] = Query(default=None),
):
    processor = _require_processor()
    records = processor.list_files(limit=limit, status=status)

    files: List[MicroCTFile] = []
    for record in records:
        metrics = None
        pbpk = None
        if record.status == "ready":
            try:
                metrics_data = processor.get_metrics(record.file_id)
                metrics = metrics_data.get("summary")
                pbpk = metrics_data.get("pbpk_recommendations")
            except FileNotFoundError:
                metrics = None

        files.append(
            MicroCTFile(
                file_id=record.file_id,
                filename=record.filename,
                format=record.format,
                size_mb=record.size_mb,
                uploaded_at=record.uploaded_at,
                status=record.status,
                metadata=record.metadata,
                metrics_summary=metrics,
                pbpk_recommendations=pbpk,
            )
        )

    return {"files": files, "total": len(files)}


@router.get(
    "/{file_id}/preview",
    response_model=MicroCTPreviewResponse,
    summary="Get 2D Preview Slice",
)
async def get_preview(file_id: str, slice_index: int = Query(default=0, ge=0)):
    processor = _require_processor()
    try:
        encoded, metadata = processor.get_preview(file_id, slice_index)
        total_slices = metadata.get("shape", [1])[0]
        return MicroCTPreviewResponse(
            file_id=file_id,
            slice_index=metadata.get("slice_index", slice_index),
            total_slices=total_slices,
            image_base64=encoded,
            metadata=metadata,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post(
    "/{file_id}/process", response_model=MicroCTProcessResponse, summary="Process Micro-CT"
)
async def process_microct(
    file_id: str,
    resolution: Optional[float] = Query(
        default=None, description="Voxel resolution in µm"
    ),
):
    processor = _require_processor()
    try:
        metrics = await processor.process_file(file_id, resolution=resolution)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    pbpk = metrics.get("pbpk_recommendations")
    return MicroCTProcessResponse(
        status="ready",
        file_id=file_id,
        message="Processing completed successfully",
        metrics=metrics,
        pbpk_recommendations=pbpk,
    )


@router.delete("/{file_id}", response_model=MicroCTDeleteResponse, summary="Delete Micro-CT")
async def delete_upload(file_id: str):
    processor = _require_processor()
    try:
        processor.delete_file(file_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return MicroCTDeleteResponse(
        status="success",
        file_id=file_id,
        message="File deleted successfully",
    )


@router.get("/health", summary="Micro-CT Service Health")
async def microct_health():
    processor = get_current_plugin().microct_processor if get_current_plugin() else None
    ready = processor is not None
    return {
        "status": "healthy" if ready else "unavailable",
        "service": "microct",
        "features": [
            "upload_tiff",
            "upload_dicom",
            "upload_nifti",
            "processing_analysis",
            "preview_slice",
            "metrics_storage",
        ],
        "implementation_status": {
            "upload": bool(ready),
            "list": bool(ready),
            "preview": bool(ready),
            "process": bool(ready),
            "delete": bool(ready),
        },
    }
