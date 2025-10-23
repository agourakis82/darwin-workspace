"""
Entropy–Curvature analysis utilities for Micro-CT volumes.

This module computes a voxel-wise entropy map, extracts a surface mesh from the
binary scaffold mask, estimates curvature on the surface, and correlates the
entropy values projected onto the surface with the curvature metrics.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from skimage.filters.rank import entropy as sk_entropy
from skimage.morphology import ball
from skimage import measure
from tqdm import tqdm

try:  # Optional heavy dependencies
    import trimesh
except ImportError:  # pragma: no cover - handled at runtime
    trimesh = None  # type: ignore

try:
    from sklearn.decomposition import PCA
except ImportError:  # pragma: no cover - handled at runtime
    PCA = None  # type: ignore


@dataclass
class EntropyCurvatureResult:
    dataframe: pd.DataFrame
    stats: Dict[str, float]


def _normalize_volume(volume: np.ndarray) -> np.ndarray:
    vol = volume.astype(np.float32)
    vol -= vol.mean()
    std = vol.std() + 1e-9
    vol /= std
    vol -= vol.min()
    rng = vol.max() + 1e-9
    vol /= rng
    return vol


def _entropy3d(volume: np.ndarray, window: int, bins: int) -> np.ndarray:
    volume_norm = _normalize_volume(volume)
    scaled = np.clip(volume_norm * (bins - 1), 0, bins - 1).astype(np.uint8)
    return sk_entropy(scaled, ball(window)).astype(np.float32)


def _mask_to_mesh(mask: np.ndarray, spacing: Tuple[float, float, float]) -> trimesh.Trimesh:
    if trimesh is None:
        raise ImportError("trimesh é necessário para gerar a malha da superfície")
    verts, faces, normals, _ = measure.marching_cubes(mask.astype(np.float32), level=0.5, spacing=spacing)
    mesh = trimesh.Trimesh(vertices=verts, faces=faces, vertex_normals=normals, process=True)
    return mesh


def _estimate_curvature(mesh: trimesh.Trimesh, k_neighbors: int) -> np.ndarray:
    if PCA is None:
        raise ImportError("scikit-learn é necessário para estimar curvaturas")
    if not hasattr(mesh, "kdtree") or mesh.kdtree is None:
        mesh.kdtree = trimesh.kdtree.KDTree(mesh.vertices)

    points = np.asarray(mesh.vertices)
    curvature = np.zeros(len(points), dtype=np.float32)
    tree = mesh.kdtree

    for idx, point in enumerate(tqdm(points, desc="Entropy/Curvature: curvature", leave=False)):
        _, indices = tree.query(point, k=k_neighbors)
        neighbourhood = points[indices]
        pca = PCA(n_components=3).fit(neighbourhood)
        curvature[idx] = pca.explained_variance_ratio_[2]

    min_v = curvature.min()
    max_v = curvature.max()
    denom = max_v - min_v + 1e-9
    curvature = (curvature - min_v) / denom
    return curvature.astype(np.float32)


def _project_entropy(entropy_map: np.ndarray, mesh: trimesh.Trimesh, spacing: Tuple[float, float, float]) -> np.ndarray:
    coords = np.asarray(mesh.vertices) / np.asarray(spacing)
    coords = np.round(coords).astype(int)
    for axis in range(3):
        coords[:, axis] = np.clip(coords[:, axis], 0, entropy_map.shape[axis] - 1)
    return entropy_map[tuple(coords.T)]


def compute_entropy_curvature(
    volume: np.ndarray,
    solid_mask: np.ndarray,
    spacing: Tuple[float, float, float],
    entropy_window: int = 11,
    entropy_bins: int = 32,
    curvature_neighbors: int = 20,
) -> EntropyCurvatureResult:
    """
    Compute entropy/curvature relationship for a volume and corresponding scaffold mask.
    """
    if volume.ndim != 3 or solid_mask.ndim != 3:
        raise ValueError("Volume e máscara devem ser tensores 3D.")

    masked_volume = np.where(solid_mask, volume, volume.min())
    entropy_map = _entropy3d(masked_volume, window=entropy_window, bins=entropy_bins)

    mesh = _mask_to_mesh(solid_mask, spacing=spacing)
    if mesh.vertices.size == 0:
        raise ValueError("Malha vazia gerada a partir da máscara; não há dados para análise.")

    curvature = _estimate_curvature(mesh, k_neighbors=curvature_neighbors)
    entropy_surface = _project_entropy(entropy_map, mesh, spacing=spacing)

    df = pd.DataFrame(
        {
            "entropy": entropy_surface.astype(np.float32),
            "curvature": curvature,
            "abs_curvature": np.abs(curvature),
        }
    )

    stats = {}
    if df["curvature"].nunique() > 1 and df["entropy"].nunique() > 1:
        pearson_r, pearson_p = pearsonr(df["entropy"], df["curvature"])
        pearson_abs_r, pearson_abs_p = pearsonr(df["entropy"], df["abs_curvature"])
        spearman_r, spearman_p = spearmanr(df["entropy"], df["curvature"])
        stats.update(
            {
                "pearson_r": float(pearson_r),
                "pearson_p": float(pearson_p),
                "pearson_abs_r": float(pearson_abs_r),
                "pearson_abs_p": float(pearson_abs_p),
                "spearman_r": float(spearman_r),
                "spearman_p": float(spearman_p),
                "n_vertices": int(len(df)),
            }
        )
    else:
        stats.update(
            {
                "pearson_r": float("nan"),
                "pearson_p": float("nan"),
                "pearson_abs_r": float("nan"),
                "pearson_abs_p": float("nan"),
                "spearman_r": float("nan"),
                "spearman_p": float("nan"),
                "n_vertices": int(len(df)),
            }
        )

    return EntropyCurvatureResult(dataframe=df, stats=stats)
