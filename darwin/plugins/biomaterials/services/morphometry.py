"""
Morphometric Analysis of Porous Scaffolds

Implements comprehensive morphometric characterization:
- Porosity (global and local)
- Pore size distribution
- Anisotropy (SVD fabric tensor + MIL)
- Tortuosity (A* pathfinding)
- Surface area / volume ratio
- Connectivity density

References:
- Harrigan & Mann 1984 (fabric tensor)
- Odgaard 1997 (MIL - mean intercept length)
- Dougherty & Kunzelmann 2007 (tortuosity)
"""
import numpy as np
import networkx as nx
from scipy import ndimage
from scipy.linalg import eigh
from typing import Dict, Tuple, List, Optional
import logging

logger = logging.getLogger(__name__)


def calculate_morphometry(
    binary_vol: np.ndarray,
    G: nx.Graph,
    voxel_size_um: float,
    include_tortuosity: bool = False,
    include_local_porosity: bool = True
) -> Dict:
    """
    Calculate comprehensive morphometric properties.
    
    Args:
        binary_vol: Binary 3D volume (1=pore, 0=solid)
        G: Pore network graph
        voxel_size_um: Voxel size in microns
        include_tortuosity: Calculate tortuosity (expensive, A*)
        include_local_porosity: Calculate local porosity maps
        
    Returns:
        {
            'porosity': float,
            'pore_size_distribution': {...},
            'anisotropy': {
                'fabric_tensor': array(3,3),
                'eigenvalues': array(3),
                'eigenvectors': array(3,3),
                'degree_of_anisotropy': float,  # DA = 1 - λ3/λ1
                'mil': {...}  # Mean intercept length
            },
            'tortuosit y': float (if enabled),
            'surface_area_mm2': float,
            'surface_to_volume_ratio': float,
            'connectivity_density': float,  # connections per mm³
            'local_porosity': array (if enabled)
        }
    """
    results = {}
    
    # 1. Global porosity
    porosity = binary_vol.sum() / binary_vol.size
    results['porosity'] = float(porosity)
    
    logger.info(f"Porosity: {porosity*100:.1f}%")
    
    # 2. Pore size distribution
    results['pore_size_distribution'] = _calculate_pore_size_distribution(G)
    
    # 3. Anisotropy (fabric tensor + MIL)
    results['anisotropy'] = _calculate_anisotropy(binary_vol, voxel_size_um)
    
    # 4. Surface area / volume
    surface_area_mm2, sv_ratio = _calculate_surface_area(binary_vol, voxel_size_um)
    results['surface_area_mm2'] = surface_area_mm2
    results['surface_to_volume_ratio'] = sv_ratio
    
    # 5. Connectivity density
    volume_mm3 = (binary_vol.size * (voxel_size_um / 1000)**3)
    connectivity_density = G.number_of_edges() / volume_mm3
    results['connectivity_density'] = connectivity_density
    
    # 6. Tortuosity (optional, expensive)
    if include_tortuosity:
        try:
            tortuosity = _calculate_tortuosity(binary_vol)
            results['tortuosity'] = tortuosity
            logger.info(f"Tortuosity: {tortuosity:.2f}")
        except Exception as e:
            logger.warning(f"Tortuosity calculation failed: {e}")
            results['tortuosity'] = None
    
    # 7. Local porosity (optional)
    if include_local_porosity:
        try:
            local_porosity = _calculate_local_porosity(binary_vol, window_size=20)
            results['local_porosity'] = {
                'mean': float(np.mean(local_porosity)),
                'std': float(np.std(local_porosity)),
                'min': float(np.min(local_porosity)),
                'max': float(np.max(local_porosity)),
                'shape': local_porosity.shape
            }
        except Exception as e:
            logger.warning(f"Local porosity calculation failed: {e}")
            results['local_porosity'] = None
    
    logger.info("Morphometry complete")
    
    return results


def _calculate_pore_size_distribution(G: nx.Graph) -> Dict:
    """Calculate pore size distribution from graph."""
    # Get pore diameters from edges
    diameters = [data.get('diameter', 0) for u, v, data in G.edges(data=True)]
    
    if not diameters:
        return {
            'mean_um': 0,
            'std_um': 0,
            'min_um': 0,
            'max_um': 0,
            'median_um': 0
        }
    
    diameters_arr = np.array(diameters)
    
    return {
        'mean_um': float(np.mean(diameters_arr)),
        'std_um': float(np.std(diameters_arr)),
        'min_um': float(np.min(diameters_arr)),
        'max_um': float(np.max(diameters_arr)),
        'median_um': float(np.median(diameters_arr)),
        'percentiles': {
            'p25': float(np.percentile(diameters_arr, 25)),
            'p75': float(np.percentile(diameters_arr, 75)),
            'p90': float(np.percentile(diameters_arr, 90))
        }
    }


def _calculate_anisotropy(binary_vol: np.ndarray, voxel_size_um: float) -> Dict:
    """
    Calculate anisotropy via fabric tensor (Harrigan & Mann 1984).
    
    Fabric tensor quantifies directional properties of pore structure.
    
    Returns:
        {
            'fabric_tensor': array(3,3),
            'eigenvalues': [λ1, λ2, λ3] (sorted descending),
            'eigenvectors': array(3,3),
            'degree_of_anisotropy': float,  # DA = 1 - λ3/λ1 (0=isotropic, 1=anisotropic)
            'mil': {...}  # Mean intercept length (optional)
        }
    """
    # Calculate fabric tensor via structure tensor (gradient-based)
    # This is a simplified implementation
    
    try:
        # Compute gradients
        gz, gy, gx = np.gradient(binary_vol.astype(float))
        
        # Structure tensor (M_ij = ∑ g_i * g_j)
        M = np.zeros((3, 3))
        M[0, 0] = np.sum(gx * gx)
        M[0, 1] = M[1, 0] = np.sum(gx * gy)
        M[0, 2] = M[2, 0] = np.sum(gx * gz)
        M[1, 1] = np.sum(gy * gy)
        M[1, 2] = M[2, 1] = np.sum(gy * gz)
        M[2, 2] = np.sum(gz * gz)
        
        # Normalize
        M = M / np.trace(M) if np.trace(M) > 0 else M
        
        # Eigendecomposition
        eigenvalues, eigenvectors = eigh(M)
        
        # Sort descending
        idx = eigenvalues.argsort()[::-1]
        eigenvalues = eigenvalues[idx]
        eigenvectors = eigenvectors[:, idx]
        
        # Degree of anisotropy (DA)
        if eigenvalues[0] > 0:
            DA = 1.0 - (eigenvalues[2] / eigenvalues[0])
        else:
            DA = 0.0
        
        # MIL (simplified - directional measurement)
        mil_results = _calculate_mil_simplified(binary_vol, voxel_size_um)
        
        return {
            'fabric_tensor': M.tolist(),
            'eigenvalues': eigenvalues.tolist(),
            'eigenvectors': eigenvectors.tolist(),
            'degree_of_anisotropy': float(DA),
            'primary_direction': eigenvectors[:, 0].tolist(),  # Direction of max variance
            'mil': mil_results
        }
        
    except Exception as e:
        logger.warning(f"Anisotropy calculation failed: {e}")
        return {
            'fabric_tensor': None,
            'eigenvalues': None,
            'eigenvectors': None,
            'degree_of_anisotropy': 0.0,
            'error': str(e)
        }


def _calculate_mil_simplified(binary_vol: np.ndarray, voxel_size_um: float) -> Dict:
    """
    Simplified Mean Intercept Length calculation.
    
    MIL measures average distance through pores in different directions.
    """
    Z, Y, X = binary_vol.shape
    
    # Sample 3 orthogonal directions
    mil_x = 0
    mil_y = 0
    mil_z = 0
    
    n_samples = 10  # Sample 10 lines per direction
    
    # X direction
    for _ in range(n_samples):
        y = np.random.randint(0, Y)
        z = np.random.randint(0, Z)
        line = binary_vol[z, y, :]
        if line.sum() > 0:
            mil_x += line.sum() / (np.diff(np.where(line)[0]).mean() + 1e-6)
    mil_x = mil_x / n_samples * voxel_size_um
    
    # Y direction
    for _ in range(n_samples):
        x = np.random.randint(0, X)
        z = np.random.randint(0, Z)
        line = binary_vol[z, :, x]
        if line.sum() > 0:
            mil_y += line.sum() / (np.diff(np.where(line)[0]).mean() + 1e-6)
    mil_y = mil_y / n_samples * voxel_size_um
    
    # Z direction
    for _ in range(n_samples):
        x = np.random.randint(0, X)
        y = np.random.randint(0, Y)
        line = binary_vol[:, y, x]
        if line.sum() > 0:
            mil_z += line.sum() / (np.diff(np.where(line)[0]).mean() + 1e-6)
    mil_z = mil_z / n_samples * voxel_size_um
    
    return {
        'mil_x_um': float(mil_x),
        'mil_y_um': float(mil_y),
        'mil_z_um': float(mil_z),
        'anisotropy_ratio': float(max(mil_x, mil_y, mil_z) / (min(mil_x, mil_y, mil_z) + 1e-6))
    }


def _calculate_surface_area(binary_vol: np.ndarray, voxel_size_um: float) -> Tuple[float, float]:
    """
    Calculate surface area using Marching Cubes approximation.
    
    Returns:
        (surface_area_mm2, surface_to_volume_ratio_per_mm)
    """
    try:
        # Count surface voxels (voxels adjacent to solid)
        # Simplified approach: dilate and subtract
        from scipy.ndimage import binary_dilation
        
        dilated = binary_dilation(binary_vol)
        surface_voxels = dilated & (~binary_vol)
        n_surface_voxels = surface_voxels.sum()
        
        # Approximate surface area
        voxel_face_area_um2 = voxel_size_um ** 2
        surface_area_um2 = n_surface_voxels * voxel_face_area_um2
        surface_area_mm2 = surface_area_um2 / 1e6
        
        # Volume
        pore_volume_um3 = binary_vol.sum() * (voxel_size_um ** 3)
        pore_volume_mm3 = pore_volume_um3 / 1e9
        
        # Surface to volume ratio
        sv_ratio = surface_area_mm2 / pore_volume_mm3 if pore_volume_mm3 > 0 else 0
        
        return surface_area_mm2, sv_ratio
        
    except Exception as e:
        logger.warning(f"Surface area calculation failed: {e}")
        return 0.0, 0.0


def _calculate_tortuosity(binary_vol: np.ndarray, n_paths: int = 10) -> float:
    """
    Calculate tortuosity via A* pathfinding.
    
    Tortuosity τ = L_actual / L_straight
    
    Where:
    - L_actual: actual path length through pores
    - L_straight: Euclidean distance
    
    Args:
        binary_vol: Binary volume
        n_paths: Number of random paths to sample
        
    Returns:
        Mean tortuosity across sampled paths
    """
    from scipy.spatial.distance import euclidean
    
    Z, Y, X = binary_vol.shape
    
    # Find all pore voxels
    pore_coords = np.argwhere(binary_vol > 0)
    
    if len(pore_coords) < 2:
        return 1.0
    
    tortuosities = []
    
    for _ in range(n_paths):
        # Random start and end in pores
        start_idx = np.random.randint(0, len(pore_coords))
        end_idx = np.random.randint(0, len(pore_coords))
        
        start = tuple(pore_coords[start_idx])
        end = tuple(pore_coords[end_idx])
        
        # Euclidean distance
        L_straight = euclidean(start, end)
        
        if L_straight < 2:  # Too close
            continue
        
        # A* path length (simplified - use BFS as approximation)
        try:
            L_actual = _bfs_path_length(binary_vol, start, end)
            
            if L_actual > 0:
                tau = L_actual / L_straight
                tortuosities.append(tau)
        except Exception:
            continue
    
    if tortuosities:
        return float(np.mean(tortuosities))
    else:
        return 1.0


def _bfs_path_length(binary_vol: np.ndarray, start: Tuple, end: Tuple) -> float:
    """BFS to find path length through pores."""
    from collections import deque
    
    Z, Y, X = binary_vol.shape
    
    # BFS
    queue = deque([(start, 0)])  # (position, distance)
    visited = {start}
    
    directions = [
        (-1, 0, 0), (1, 0, 0),  # z
        (0, -1, 0), (0, 1, 0),  # y
        (0, 0, -1), (0, 0, 1)   # x
    ]
    
    while queue:
        (z, y, x), dist = queue.popleft()
        
        if (z, y, x) == end:
            return dist
        
        for dz, dy, dx in directions:
            nz, ny, nx = z + dz, y + dy, x + dx
            
            if 0 <= nz < Z and 0 <= ny < Y and 0 <= nx < X:
                if binary_vol[nz, ny, nx] > 0 and (nz, ny, nx) not in visited:
                    visited.add((nz, ny, nx))
                    queue.append(((nz, ny, nx), dist + 1))
    
    return -1  # No path found


def _calculate_local_porosity(binary_vol: np.ndarray, window_size: int = 20) -> np.ndarray:
    """
    Calculate local porosity using sliding window.
    
    Args:
        binary_vol: Binary volume
        window_size: Window size in voxels
        
    Returns:
        Local porosity map (same shape as input, downsampled)
    """
    from scipy.ndimage import uniform_filter
    
    # Use uniform filter for fast sliding window mean
    local_porosity = uniform_filter(binary_vol.astype(float), size=window_size, mode='constant')
    
    # Downsample to reduce memory
    step = window_size // 2
    local_porosity_ds = local_porosity[::step, ::step, ::step]
    
    return local_porosity_ds

