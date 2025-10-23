"""
KEC Universal Pipeline
----------------------

Pipeline utilitário para validar rapidamente a hipótese Entropia–Curvatura–Coerência (KEC)
em volumes micro‑CT. Carrega automaticamente diferentes formatos de arquivo, calcula
mapas de entropia volumétrica, gera malha superficial, estima curvaturas e produz uma
tabela com correlações básicas entre entropia e curvatura.

Uso:
    python kec_universal_pipeline.py /caminho/para/volume_or_zip

Saídas:
    - Arquivo CSV com valores por vértice (Entropy, Curvature, etc).
    - Métricas de correlação impressas no stdout.

Dependências (todas já listadas em requirements do projeto):
    numpy, pandas, SimpleITK, nibabel, imageio, h5py, nrrd, trimesh, scikit-image,
    scipy, tqdm, scikit-learn.
"""

from __future__ import annotations

import argparse
import io
import json
import zipfile
from pathlib import Path
from typing import Any, Iterable, Tuple
import tempfile

import numpy as np
import pandas as pd
import imageio.v3 as iio
import h5py
import nrrd
import nibabel as nib
import SimpleITK as sitk
import trimesh
from tqdm import tqdm
from skimage.filters.rank import entropy as sk_entropy
from skimage.morphology import ball
from skimage import measure
from scipy.stats import pearsonr, spearmanr
from sklearn.decomposition import PCA


# ---------------------------------------------------------------------------
# 1. DETECÇÃO E CARREGAMENTO UNIVERSAL
# ---------------------------------------------------------------------------

SUPPORTED_EXTENSIONS = {
    ".dcm",
    ".dicom",
    ".nii",
    ".nii.gz",
    ".tif",
    ".tiff",
    ".nrrd",
    ".h5",
    ".hdf5",
    ".stl",
    ".ply",
    ".obj",
    ".zip",
    ".png",
    ".jpg",
    ".jpeg",
    ".csv",
}


def load_any(path: Path) -> Any:
    """
    Carrega arquivos volumétricos ou malhas em um formato intermediário (numpy ou trimesh).
    """
    suffix = "".join(path.suffixes).lower() if path.suffix == ".gz" else path.suffix.lower()

    if suffix in {".dcm", ".dicom"}:
        series_reader = sitk.ImageSeriesReader()
        dicom_names = series_reader.GetGDCMSeriesFileNames(str(path.parent))
        if not dicom_names:
            raise ValueError(f"Não foram encontrados DICOMs em {path.parent}")
        series_reader.SetFileNames(dicom_names)
        img = series_reader.Execute()
        volume = sitk.GetArrayFromImage(img)
        return volume

    if suffix in {".nii", ".nii.gz"}:
        return nib.load(str(path)).get_fdata()

    if suffix in {".tif", ".tiff"}:
        return iio.imread(path)

    if suffix in {".nrrd"}:
        data, _ = nrrd.read(str(path))
        return data

    if suffix in {".h5", ".hdf5"}:
        with h5py.File(path, "r") as f:
            dataset = next(iter(f.values()))
            return dataset[()]

    if suffix in {".stl", ".ply", ".obj"}:
        return trimesh.load(str(path))

    if suffix == ".zip":
        with zipfile.ZipFile(path, "r") as zf:
            members = [
                (Path(info.filename), zf.read(info.filename))
                for info in zf.infolist()
                if not info.is_dir()
            ]
        volumes = []
        for member_path, binary in members:
            tmp_suffix = member_path.suffix.lower()
            if tmp_suffix not in SUPPORTED_EXTENSIONS:
                continue
            tmp_path = Path(tempfile.NamedTemporaryFile(suffix=tmp_suffix, delete=False).name)
            tmp_path.write_bytes(binary)
            loaded = load_any(tmp_path)
            volumes.append(loaded)
        if not volumes:
            raise ValueError("Nenhum arquivo suportado encontrado dentro do zip.")
        arrays = [v for v in volumes if isinstance(v, np.ndarray)]
        if arrays:
            return np.mean(arrays, axis=0)
        return volumes[0]

    if suffix in {".png", ".jpg", ".jpeg"}:
        return iio.imread(path)

    if suffix == ".csv":
        return pd.read_csv(path)

    raise ValueError(f"Formato não suportado: {suffix}")


# ---------------------------------------------------------------------------
# 2. ENTROPIA VOLUMÉTRICA
# ---------------------------------------------------------------------------

def normalize_volume(volume: np.ndarray) -> np.ndarray:
    v = volume.astype(np.float32)
    v -= v.mean()
    denom = v.std() + 1e-9
    v /= denom
    v -= v.min()
    vmax = v.max() + 1e-9
    v /= vmax
    return v


def entropy3d(volume: np.ndarray, win: int = 11, bins: int = 32) -> np.ndarray:
    volume = normalize_volume(volume)
    volume_uint = np.clip(volume * (bins - 1), 0, bins - 1).astype(np.uint8)
    ent_map = sk_entropy(volume_uint, ball(win))
    return ent_map.astype(np.float32)


# ---------------------------------------------------------------------------
# 3. MALHA + CURVATURA
# ---------------------------------------------------------------------------

def volume_to_mesh(volume: np.ndarray, level: float = 0.5, spacing: Tuple[float, float, float] = (1, 1, 1)) -> trimesh.Trimesh:
    verts, faces, normals, _ = measure.marching_cubes(volume, level=level, spacing=spacing)
    mesh = trimesh.Trimesh(vertices=verts, faces=faces, vertex_normals=normals, process=True)
    return mesh


def estimate_curvature(mesh: trimesh.Trimesh, k_neighbors: int = 20) -> np.ndarray:
    if not hasattr(mesh, "kdtree") or mesh.kdtree is None:
        mesh.kdtree = trimesh.kdtree.KDTree(mesh.vertices)

    points = np.asarray(mesh.vertices)
    H = np.zeros(len(points), dtype=np.float32)
    tree = mesh.kdtree
    for idx, point in enumerate(tqdm(points, desc="Curvature", leave=False)):
        distances, indices = tree.query(point, k=k_neighbors)
        neigh = points[indices]
        pca = PCA(n_components=3).fit(neigh)
        H[idx] = pca.explained_variance_ratio_[2]

    denom = H.max() - H.min() + 1e-9
    H_norm = (H - H.min()) / denom
    return H_norm.astype(np.float32)


# ---------------------------------------------------------------------------
# 4. MAPEAMENTO ENTROPIA -> SUPERFÍCIE
# ---------------------------------------------------------------------------

def project_entropy_to_surface(entropy_map: np.ndarray, mesh: trimesh.Trimesh, spacing: Tuple[float, float, float] = (1, 1, 1)) -> np.ndarray:
    coords = np.asarray(mesh.vertices) / np.asarray(spacing)
    coords = np.round(coords).astype(int)
    for dim in range(3):
        coords[:, dim] = np.clip(coords[:, dim], 0, entropy_map.shape[dim] - 1)
    values = entropy_map[tuple(coords.T)]
    return values


# ---------------------------------------------------------------------------
# 5. CORRELAÇÕES E RELATÓRIOS
# ---------------------------------------------------------------------------

def analyze_relationship(entropy_map: np.ndarray, mesh: trimesh.Trimesh) -> Tuple[pd.DataFrame, dict]:
    H = estimate_curvature(mesh)
    E_surface = project_entropy_to_surface(entropy_map, mesh)

    df = pd.DataFrame({"Entropy": E_surface, "Curvature": H})
    pearson_r, pearson_p = pearsonr(df["Entropy"], df["Curvature"])
    spearman_r, spearman_p = spearmanr(df["Entropy"], df["Curvature"])

    stats = {
        "pearson_r": float(pearson_r),
        "pearson_p": float(pearson_p),
        "spearman_r": float(spearman_r),
        "spearman_p": float(spearman_p),
        "n_vertices": int(len(df)),
    }
    return df, stats


# ---------------------------------------------------------------------------
# 6. ORQUESTRAÇÃO
# ---------------------------------------------------------------------------

def process_path(input_path: Path, spacing: Tuple[float, float, float]) -> dict:
    data = load_any(input_path)
    if isinstance(data, trimesh.Trimesh):
        raise ValueError("Arquivo de malha fornecido sem volume correspondente. Forneça um volume para cálculo de entropia.")
    if isinstance(data, pd.DataFrame):
        raise ValueError("Arquivo CSV detectado; forneça um volume/malha.")
    if isinstance(data, list):
        arrays = [arr for arr in data if isinstance(arr, np.ndarray)]
        if not arrays:
            raise ValueError("Nenhum volume numérico encontrado na lista extraída.")
        volume = np.mean(arrays, axis=0)
    else:
        volume = np.asarray(data)

    if volume.ndim != 3:
        raise ValueError(f"Volume deve ser 3D; shape encontrado: {volume.shape}")

    entropy_map = entropy3d(volume)
    mesh = volume_to_mesh(volume, spacing=spacing)
    df, stats = analyze_relationship(entropy_map, mesh)

    output_dir = Path.cwd()
    df.to_csv(output_dir / "kec_results.csv", index=False)

    with open(output_dir / "kec_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    return stats


def parse_spacing(spacing_str: str) -> Tuple[float, float, float]:
    parts = spacing_str.split(",")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("Spacing deve ser fornecido como 'sx,sy,sz'.")
    return tuple(float(p) for p in parts)


def main():
    parser = argparse.ArgumentParser(description="Pipeline universal para validação KEC.")
    parser.add_argument("input_path", help="Caminho para o arquivo (volume/malha/zip).")
    parser.add_argument(
        "--spacing",
        default="1,1,1",
        type=parse_spacing,
        help="Espaçamento dos voxels (mm) no formato 'sx,sy,sz'. Default=1,1,1.",
    )
    args = parser.parse_args()

    stats = process_path(Path(args.input_path).resolve(), args.spacing)
    print("=== Correlações Entropia vs Curvatura ===")
    for key, value in stats.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
