"""
Micro-CT Processing Service
Handles ingestion, storage, processing, and preview generation for scaffold volumes.
"""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import os
import shutil
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .entropy_curvature import compute_entropy_curvature
from app.plugins.chemistry.services.pbpk.pbpk_microct_adapter import (
    compute_diffusion_clearance_scaling,
    derive_partition_coefficients,
    estimate_permeability,
)

logger = logging.getLogger(__name__)

# Optional heavy imports are wrapped in functions to avoid startup penalties.


def _default_storage_root() -> Path:
    return Path(__file__).resolve().parents[3] / "data" / "biomaterials"


@dataclass
class MicroCTRecord:
    file_id: str
    filename: str
    format: str
    size_mb: float
    uploaded_at: str
    status: str
    raw_path: str
    processed_dir: str
    metadata: Dict[str, Any]
    resolution: Optional[float]


class MicroCTRepository:
    """SQLite-backed storage for Micro-CT metadata and analyses."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._lock = Lock()
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._init_schema()

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS microct_files (
                    file_id TEXT PRIMARY KEY,
                    filename TEXT,
                    format TEXT,
                    size_mb REAL,
                    uploaded_at TEXT,
                    status TEXT,
                    raw_path TEXT,
                    processed_dir TEXT,
                    metadata_json TEXT,
                    resolution REAL
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS microct_metrics (
                    file_id TEXT PRIMARY KEY,
                    metrics_json TEXT,
                    updated_at TEXT,
                    FOREIGN KEY(file_id) REFERENCES microct_files(file_id) ON DELETE CASCADE
                )
                """
            )

    def insert_file(
        self,
        file_id: str,
        filename: str,
        fmt: str,
        size_mb: float,
        raw_path: Path,
        processed_dir: Path,
        metadata: Dict[str, Any],
        resolution: Optional[float],
    ) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO microct_files
                (file_id, filename, format, size_mb, uploaded_at, status,
                 raw_path, processed_dir, metadata_json, resolution)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    file_id,
                    filename,
                    fmt,
                    size_mb,
                    datetime.utcnow().isoformat(),
                    "uploaded",
                    str(raw_path),
                    str(processed_dir),
                    json.dumps(metadata),
                    resolution,
                ),
            )

    def update_status(self, file_id: str, status: str) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE microct_files SET status = ? WHERE file_id = ?",
                (status, file_id),
            )

    def update_metadata(self, file_id: str, metadata: Dict[str, Any]) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE microct_files SET metadata_json = ? WHERE file_id = ?",
                (json.dumps(metadata), file_id),
            )

    def update_resolution(self, file_id: str, resolution: Optional[float]) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE microct_files SET resolution = ? WHERE file_id = ?",
                (resolution, file_id),
            )

    def save_metrics(self, file_id: str, metrics: Dict[str, Any]) -> None:
        payload = json.dumps(metrics)
        timestamp = datetime.utcnow().isoformat()
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO microct_metrics (file_id, metrics_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(file_id)
                DO UPDATE SET metrics_json = excluded.metrics_json,
                              updated_at = excluded.updated_at
                """,
                (file_id, payload, timestamp),
            )

    def list_files(self, limit: int, status: Optional[str]) -> List[MicroCTRecord]:
        query = "SELECT * FROM microct_files"
        params: Tuple[Any, ...] = ()
        if status:
            query += " WHERE status = ?"
            params = (status,)
        query += " ORDER BY uploaded_at DESC LIMIT ?"
        params = params + (limit,)
        rows = self._conn.execute(query, params).fetchall()
        return [self._row_to_record(row) for row in rows]

    def get_file(self, file_id: str) -> Optional[MicroCTRecord]:
        row = self._conn.execute(
            "SELECT * FROM microct_files WHERE file_id = ?", (file_id,)
        ).fetchone()
        return self._row_to_record(row) if row else None

    def get_metrics(self, file_id: str) -> Optional[Dict[str, Any]]:
        row = self._conn.execute(
            "SELECT metrics_json FROM microct_metrics WHERE file_id = ?",
            (file_id,),
        ).fetchone()
        if not row:
            return None
        return json.loads(row[0])

    def delete_file(self, file_id: str) -> None:
        with self._conn:
            self._conn.execute("DELETE FROM microct_files WHERE file_id = ?", (file_id,))

    def _row_to_record(self, row: sqlite3.Row) -> MicroCTRecord:
        metadata_json = row["metadata_json"] or "{}"
        return MicroCTRecord(
            file_id=row["file_id"],
            filename=row["filename"],
            format=row["format"],
            size_mb=row["size_mb"],
            uploaded_at=row["uploaded_at"],
            status=row["status"],
            raw_path=row["raw_path"],
            processed_dir=row["processed_dir"],
            metadata=json.loads(metadata_json),
            resolution=row["resolution"],
        )

    def close(self) -> None:
        with self._lock:
            self._conn.close()


class MicroCTProcessor:
    """
    High-level orchestration for Micro-CT ingestion, processing, and analytics.
    """

    def __init__(
        self,
        storage_root: Optional[Path] = None,
        persist_masks: bool = True,
        mask_retention_days: Optional[int] = None,
        use_gpu: Optional[bool] = None,
    ):
        self.storage_root = storage_root or _default_storage_root()
        self.raw_dir = self.storage_root / "microct" / "raw"
        self.processed_root = self.storage_root / "microct" / "processed"
        self.preview_dir = self.storage_root / "microct" / "previews"
        self.db_path = self.storage_root / "microct" / "microct_index.db"

        for path in [
            self.storage_root,
            self.raw_dir,
            self.processed_root,
            self.preview_dir,
        ]:
            path.mkdir(parents=True, exist_ok=True)

        self.repo = MicroCTRepository(self.db_path)
        self.persist_masks = persist_masks
        if mask_retention_days is not None and mask_retention_days < 0:
            raise ValueError("mask_retention_days must be a non-negative integer")
        self.mask_retention_days = (
            int(mask_retention_days) if mask_retention_days is not None else None
        )
        self._cupy = None
        self._cupy_ndimage = None
        self._gpu_enabled = False
        self._configure_gpu(use_gpu)
        logger.info("📁 MicroCT storage root: %s", self.storage_root)
        if not self.persist_masks:
            logger.info("🧹 MicroCT masks will not be persisted to disk")
        elif self.mask_retention_days is not None:
            logger.info(
                "🧹 MicroCT masks retention enabled: %s day(s)",
                self.mask_retention_days,
            )

    def _configure_gpu(self, use_gpu: Optional[bool]) -> None:
        """Initialise optional GPU acceleration."""
        preference = os.getenv("MICROCT_USE_GPU", "auto").strip().lower()
        if use_gpu is None:
            if preference in {"0", "false", "no", "cpu"}:
                use_gpu = False
            elif preference in {"1", "true", "yes", "gpu"}:
                use_gpu = True
            else:
                use_gpu = True  # Auto-detect: attempt GPU if available

        if not use_gpu:
            logger.info("🔌 MicroCT GPU acceleration disabled (configuration)")
            return

        try:  # pragma: no cover
            import ctypes
            import cupy as cp
            from cupyx.scipy import ndimage as cndi

            # Ensure NVRTC shared library is discoverable (needed on some bare-metal deployments).
            try:
                import nvidia.cuda_nvrtc  # type: ignore

                nvrtc_lib_dir = (
                    Path(nvidia.cuda_nvrtc.__file__).resolve().parent / "lib"
                )
                candidate = nvrtc_lib_dir / "libnvrtc.so.12"
                if candidate.exists():
                    # Preload so cupy can resolve symbols even if LD_LIBRARY_PATH was missing.
                    ctypes.CDLL(str(candidate))
            except ImportError:
                pass
            except OSError as exc:
                logger.warning("NVRTC preload failed: %s", exc)

            device_count = cp.cuda.runtime.getDeviceCount()
            if device_count <= 0:
                raise RuntimeError("no CUDA devices detected")

            self._cupy = cp
            self._cupy_ndimage = cndi
            self._gpu_enabled = True
            logger.info(
                "🟢 MicroCT GPU acceleration enabled (CuPy %s, %s device(s))",
                cp.__version__,
                device_count,
            )
        except Exception as exc:
            self._cupy = None
            self._cupy_ndimage = None
            self._gpu_enabled = False
            logger.warning(
                "⚠️ MicroCT GPU acceleration unavailable (%s) - falling back to CPU",
                exc,
            )

    def ingest_file(
        self,
        file_id: str,
        filename: str,
        suffix: str,
        content: bytes,
        resolution: Optional[float] = None,
    ) -> MicroCTRecord:
        raw_path = self.raw_dir / f"{file_id}{suffix}"
        processed_dir = self.processed_root / file_id
        processed_dir.mkdir(parents=True, exist_ok=True)

        with open(raw_path, "wb") as fp:
            fp.write(content)

        size_mb = len(content) / (1024 * 1024)
        metadata = {
            "original_filename": filename,
            "preview_path": str((self.preview_dir / f"{file_id}.png").resolve()),
        }
        self.repo.insert_file(
            file_id=file_id,
            filename=filename,
            fmt=suffix,
            size_mb=round(size_mb, 3),
            raw_path=raw_path,
            processed_dir=processed_dir,
            metadata=metadata,
            resolution=resolution,
        )
        logger.info("📥 Stored Micro-CT file %s at %s", file_id, raw_path)
        return self.repo.get_file(file_id)

    def list_files(self, limit: int, status: Optional[str]) -> List[MicroCTRecord]:
        return self.repo.list_files(limit=limit, status=status)

    def get_record(self, file_id: str) -> MicroCTRecord:
        record = self.repo.get_file(file_id)
        if not record:
            raise FileNotFoundError(f"Micro-CT file {file_id} not found")
        return record

    async def process_file(
        self,
        file_id: str,
        resolution: Optional[float] = None,
    ) -> Dict[str, Any]:
        record = self.get_record(file_id)
        if record.status == "processing":
            raise RuntimeError("Processing already in progress")

        self.repo.update_status(file_id, "processing")
        if resolution is not None:
            self.repo.update_resolution(file_id, resolution)

        try:
            analysis = await asyncio.to_thread(
                self._analyze_volume,
                record.raw_path,
                Path(record.processed_dir),
                record.metadata,
                resolution,
            )
            self.repo.save_metrics(file_id, analysis)
            metadata = {**record.metadata, "preview_path": analysis.get("preview_path")}
            self.repo.update_metadata(file_id, metadata)
            self.repo.update_status(file_id, "ready")
            return analysis
        except Exception as exc:
            logger.exception("Micro-CT processing failed for %s", file_id)
            self.repo.update_status(file_id, "error")
            raise exc

    def _load_volume(
        self,
        raw_path: str,
        override_resolution: Optional[float],
    ) -> Tuple[np.ndarray, Tuple[float, float, float]]:
        import SimpleITK as sitk

        try:
            image = sitk.ReadImage(raw_path)
            spacing = image.GetSpacing()
            volume = sitk.GetArrayFromImage(image).astype(np.float32)
        except RuntimeError:
            import tifffile

            volume = tifffile.imread(raw_path).astype(np.float32)
            spacing = (override_resolution or 1.0,) * 3
        return volume, spacing

    def _segment_volume(
        self,
        volume: np.ndarray,
        return_gpu: bool = False,
    ) -> Tuple[np.ndarray, np.ndarray, Optional[Dict[str, Any]]]:
        if self._gpu_enabled:
            try:
                return self._segment_volume_gpu(volume, return_gpu=return_gpu)
            except Exception as exc:
                logger.warning(
                    "⚠️ GPU segmentation failed (%s) - retrying on CPU", exc
                )
        return self._segment_volume_cpu(volume)

    def _segment_volume_cpu(
        self, volume: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, Optional[Dict[str, Any]]]:
        from skimage import filters

        denoised = filters.gaussian(volume, sigma=1, preserve_range=True)
        threshold = filters.threshold_otsu(denoised)
        solid_mask = denoised >= threshold
        void_mask = np.logical_not(solid_mask)
        return solid_mask, void_mask, None

    def _segment_volume_gpu(  # pragma: no cover
        self,
        volume: np.ndarray,
        return_gpu: bool,
    ) -> Tuple[np.ndarray, np.ndarray, Optional[Dict[str, Any]]]:
        if not self._cupy or not self._cupy_ndimage:
            raise RuntimeError("CuPy modules not initialised")

        cp = self._cupy
        nd_cupy = self._cupy_ndimage

        volume_gpu = cp.asarray(volume, dtype=cp.float32)
        denoised_gpu = nd_cupy.gaussian_filter(volume_gpu, sigma=1)
        threshold = self._otsu_threshold_gpu(denoised_gpu)
        solid_gpu = denoised_gpu >= threshold
        void_gpu = cp.logical_not(solid_gpu)

        solid_mask = cp.asnumpy(solid_gpu)
        void_mask = cp.asnumpy(void_gpu)

        gpu_ctx = None
        if return_gpu:
            gpu_ctx = {
                "denoised_gpu": denoised_gpu,
                "solid_gpu": solid_gpu,
                "void_gpu": void_gpu,
                "threshold": threshold,
            }
        else:
            # Release intermediate GPU arrays promptly
            del denoised_gpu, solid_gpu, void_gpu
            cp.get_default_memory_pool().free_all_blocks()

        cp.cuda.get_current_stream().synchronize()
        return solid_mask, void_mask, gpu_ctx

    def _otsu_threshold_gpu(self, values_gpu):  # pragma: no cover
        cp = self._cupy
        hist, bin_edges = cp.histogram(values_gpu, bins=256)
        total = hist.sum()
        if total == 0:
            return float(cp.mean(values_gpu).get())

        hist = hist.astype(cp.float32)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        weight1 = cp.cumsum(hist)
        weight2 = total - weight1
        mean1 = cp.cumsum(hist * bin_centers)
        mean2 = mean1[-1] - mean1

        denom = weight1 * weight2
        denom = cp.where(denom <= 0, cp.nan, denom)

        between = ((mean1[-1] * weight1 - mean1) ** 2) / denom
        if cp.all(cp.isnan(between)):
            return float(cp.mean(values_gpu).get())

        idx = cp.nanargmax(between)
        threshold = float(bin_centers[idx].get())
        return threshold

    def _persist_masks(
        self,
        processed_dir: Path,
        solid_mask: np.ndarray,
        void_mask: np.ndarray,
    ) -> None:
        solid_path = processed_dir / "solid_mask.npz"
        void_path = processed_dir / "void_mask.npz"
        if self.persist_masks:
            np.savez_compressed(
                solid_path,
                solid=solid_mask.astype(np.uint8),
            )
            np.savez_compressed(
                void_path,
                void=void_mask.astype(np.uint8),
            )
            self._enforce_mask_retention()
        else:
            for path in (solid_path, void_path):
                if path.exists():
                    try:
                        path.unlink()
                    except OSError as exc:
                        logger.warning("Failed to remove transient mask %s: %s", path, exc)

    def _enforce_mask_retention(self) -> None:
        if self.mask_retention_days is None:
            return
        try:
            removed = self.cleanup_masks(self.mask_retention_days)
            if removed:
                logger.info("🧹 Removed %s outdated mask artefact(s)", removed)
        except Exception as exc:
            logger.warning("Failed to enforce mask retention: %s", exc)

    def _recompute_masks(self, record: MicroCTRecord) -> Tuple[np.ndarray, np.ndarray]:
        volume, _ = self._load_volume(record.raw_path, record.resolution)
        solid_mask, void_mask, _ = self._segment_volume(volume)
        if self.persist_masks:
            self._persist_masks(Path(record.processed_dir), solid_mask, void_mask)
        return solid_mask, void_mask

    def _analyze_volume(
        self,
        raw_path: str,
        processed_dir: Path,
        metadata: Dict[str, Any],
        override_resolution: Optional[float],
    ) -> Dict[str, Any]:
        from skimage import exposure, measure
        from scipy import ndimage as ndi

        volume, spacing = self._load_volume(raw_path, override_resolution)

        voxel_spacing = (
            override_resolution if override_resolution is not None else spacing[0]
        )

        logger.info("📊 Loaded volume %s with shape %s", raw_path, volume.shape)

        solid_mask, void_mask, gpu_ctx = self._segment_volume(
            volume, return_gpu=self._gpu_enabled
        )
        self._persist_masks(processed_dir, solid_mask, void_mask)

        porosity = float(void_mask.mean())
        solid_fraction = 1.0 - porosity

        verts, faces, _, _ = measure.marching_cubes(solid_mask.astype(float), level=0.5, spacing=(voxel_spacing,) * 3)
        surface_area = measure.mesh_surface_area(verts, faces)
        surface_area_density = float(surface_area / solid_mask.size)

        if gpu_ctx and self._cupy and self._cupy_ndimage:
            try:
                distance_gpu = self._cupy_ndimage.distance_transform_edt(
                    gpu_ctx["void_gpu"]
                )
                distance_field = self._cupy.asnumpy(distance_gpu)
            except Exception as exc:
                logger.warning(
                    "⚠️ GPU distance transform failed (%s) - falling back to CPU",
                    exc,
                )
                distance_field = ndi.distance_transform_edt(void_mask)
            finally:
                self._cupy.get_default_memory_pool().free_all_blocks()
            gpu_ctx = None
        else:
            distance_field = ndi.distance_transform_edt(void_mask)
        tortuosity = {}
        for axis_idx, axis_name in enumerate(["x", "y", "z"]):
            projection = distance_field.mean(axis=tuple(i for i in range(3) if i != axis_idx))
            tortuosity[axis_name] = float(1.0 + projection.mean() / (void_mask.shape[axis_idx] or 1))
        mean_tortuosity = float(np.mean(list(tortuosity.values())))

        hist, bin_edges = np.histogram(distance_field[void_mask], bins=20, range=(0, distance_field.max()))
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        psd = type("Distribution", (), {"bin_centers": bin_centers, "pdf": hist / hist.sum() if hist.sum() else hist})

        # Approximate chord lengths along axes by counting consecutive void voxels
        cld_counts = []
        for axis in range(3):
            reshaped = np.swapaxes(void_mask, 0, axis).reshape(void_mask.shape[axis], -1)
            lengths = []
            for line in reshaped:
                run = 0
                for value in line:
                    if value:
                        run += 1
                    elif run:
                        lengths.append(run)
                        run = 0
                if run:
                    lengths.append(run)
            if lengths:
                counts, edges = np.histogram(lengths, bins=20)
                cld_counts.append((counts, edges))
        if cld_counts:
            counts = sum(c for c, _ in cld_counts)
            edges = cld_counts[0][1]
        else:
            counts = np.zeros(20)
            edges = np.linspace(0, 1, 21)
        centers = (edges[:-1] + edges[1:]) / 2
        cld = type("Distribution", (), {"bin_centers": centers, "pdf": counts / counts.sum() if counts.sum() else counts})

        effective_diffusivity = {
            axis: float(porosity / (tortuosity[axis] + 1e-6))
            for axis in ["x", "y", "z"]
        }

        slice_porosity = (
            void_mask.mean(axis=(1, 2)).astype(np.float32).tolist()
        )

        preview_path = Path(metadata.get("preview_path", processed_dir / "preview.png"))
        self._write_preview(volume, preview_path)

        total_voxels = int(volume.size)
        analysis_path = processed_dir / "analysis.json"

        analysis = {
            "porosity": porosity,
            "solid_fraction": solid_fraction,
            "surface_area_density": surface_area_density,
            "tortuosity": tortuosity,
            "mean_tortuosity": mean_tortuosity,
            "effective_diffusivity": effective_diffusivity,
            "pore_size_distribution": {
                "bin_centers": psd.bin_centers.tolist(),
                "pdf": psd.pdf.tolist(),
            },
            "chord_length_distribution": {
                "bin_centers": cld.bin_centers.tolist(),
                "pdf": cld.pdf.tolist(),
            },
            "slice_porosity": slice_porosity,
            "voxel_spacing": spacing,
            "preview_path": str(preview_path),
            "summary": {
                "porosity": porosity,
                "surface_area_density": surface_area_density,
                "surface_area": float(surface_area),
                "mean_tortuosity": mean_tortuosity,
                "permeability_index": porosity / (mean_tortuosity + 1e-6),
                "voxel_count": total_voxels,
                "void_volume": int(void_mask.sum()),
                "solid_volume": int(solid_mask.sum()),
            },
        }

        pbpk_permeability = estimate_permeability(analysis, base_permeability=1.0)
        pbpk_partition = derive_partition_coefficients(analysis, base_partition={})
        pbpk_clearance = compute_diffusion_clearance_scaling(analysis)

        analysis["pbpk_recommendations"] = {
            "permeability_scale": pbpk_permeability,
            "partition_coefficients": pbpk_partition,
            "clearance_scaling": pbpk_clearance,
        }

        try:  # Persist recommendations in PBPK scaffold registry
            from app.plugins.chemistry.services.pbpk.pbpk_datasets import get_pbpk_dataset_manager

            manager = get_pbpk_dataset_manager()
            manager.register_scaffold_profile(
                scaffold_id=processed_dir.name,
                recommendations=analysis["pbpk_recommendations"],
                metadata={
                    "file_id": processed_dir.name,
                    "analysis_path": str(analysis_path),
                    "raw_path": raw_path,
                },
            )
        except Exception as exc:  # pragma: no cover - advisory only
            logger.debug("PBPK scaffold registry update skipped: %s", exc)

        try:
            entropy_result = compute_entropy_curvature(
                volume=volume,
                solid_mask=solid_mask,
                spacing=spacing,
            )
            csv_path = processed_dir / "entropy_curvature.csv"
            entropy_result.dataframe.to_csv(csv_path, index=False)
            analysis["entropy_curvature"] = {
                **entropy_result.stats,
                "csv_path": str(csv_path),
            }
        except Exception as exc:
            logger.warning("Entropy-curvature analysis skipped: %s", exc)

        with open(analysis_path, "w", encoding="utf-8") as fp:
            json.dump(analysis, fp, indent=2)

        if self._gpu_enabled and self._cupy:  # pragma: no cover
            try:
                self._cupy.cuda.get_current_stream().synchronize()
                self._cupy.get_default_memory_pool().free_all_blocks()
            except Exception as exc:
                logger.debug("GPU cleanup skipped: %s", exc)

        return analysis

    def delete_file(self, file_id: str) -> None:
        record = self.get_record(file_id)
        raw_path = Path(record.raw_path)
        if raw_path.exists():
            raw_path.unlink()

        processed_dir = Path(record.processed_dir)
        if processed_dir.exists():
            shutil.rmtree(processed_dir, ignore_errors=True)

        preview_path = Path(record.metadata.get("preview_path", ""))
        if preview_path.exists():
            preview_path.unlink()

        self.repo.delete_file(file_id)

    def _write_preview(self, volume: np.ndarray, path: Path) -> None:
        from skimage import exposure
        import imageio.v3 as iio

        path.parent.mkdir(parents=True, exist_ok=True)
        mid_slice = volume[volume.shape[0] // 2]
        normalized = exposure.rescale_intensity(
            mid_slice, in_range="image", out_range=(0, 255)
        ).astype(np.uint8)
        iio.imwrite(path, normalized, extension=".png")

    def get_preview(
        self,
        file_id: str,
        slice_index: int,
    ) -> Tuple[str, Dict[str, Any]]:
        import SimpleITK as sitk
        from skimage import exposure

        record = self.get_record(file_id)
        image = sitk.ReadImage(record.raw_path)
        volume = sitk.GetArrayFromImage(image)

        if slice_index < 0 or slice_index >= volume.shape[0]:
            slice_index = volume.shape[0] // 2

        slice_data = volume[slice_index]
        normalized = exposure.rescale_intensity(
            slice_data, in_range="image", out_range=(0, 255)
        ).astype(np.uint8)

        import imageio.v3 as iio

        png_bytes = iio.imwrite("<bytes>", normalized, extension=".png")
        encoded = base64.b64encode(png_bytes).decode("utf-8")

        metadata = {
            "slice_index": slice_index,
            "shape": list(volume.shape),
            "voxel_spacing": image.GetSpacing(),
        }
        return encoded, metadata

    def get_metrics(self, file_id: str) -> Dict[str, Any]:
        metrics = self.repo.get_metrics(file_id)
        if not metrics:
            raise FileNotFoundError("Metrics not available. Run processing first.")
        return metrics

    def get_masks(self, file_id: str) -> Tuple[np.ndarray, np.ndarray]:
        record = self.get_record(file_id)
        solid_path = Path(record.processed_dir) / "solid_mask.npz"
        void_path = Path(record.processed_dir) / "void_mask.npz"
        if solid_path.exists() and void_path.exists():
            solid = np.load(solid_path)["solid"].astype(bool)
            void = np.load(void_path)["void"].astype(bool)
            return solid, void

        logger.info("♻️ Masks missing for %s - recomputing from raw volume", file_id)
        return self._recompute_masks(record)

    def cleanup_masks(self, older_than_days: Optional[int] = None) -> int:
        retention_days = (
            older_than_days
            if older_than_days is not None
            else self.mask_retention_days
        )
        if retention_days is None:
            return 0

        if retention_days < 0:
            raise ValueError("older_than_days must be non-negative")

        cutoff = datetime.utcnow() - timedelta(days=retention_days)
        removed = 0

        if not self.processed_root.exists():
            return removed

        for dir_path in self.processed_root.iterdir():
            if not dir_path.is_dir():
                continue
            solid_path = dir_path / "solid_mask.npz"
            void_path = dir_path / "void_mask.npz"
            mask_paths = [p for p in (solid_path, void_path) if p.exists()]
            if not mask_paths:
                continue

            newest_mtime = max(p.stat().st_mtime for p in mask_paths)
            newest_dt = datetime.utcfromtimestamp(newest_mtime)
            if newest_dt <= cutoff:
                for path in mask_paths:
                    try:
                        path.unlink()
                        removed += 1
                    except OSError as exc:
                        logger.warning("Failed to remove mask artefact %s: %s", path, exc)
        return removed

    def shutdown(self) -> None:
        self.repo.close()
