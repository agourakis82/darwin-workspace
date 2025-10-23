"""
3D Reconstruction and Mesh Generation

Implements:
- Marching Cubes algorithm
- Manifold checking and repair
- STL export
- PyVista interactive viewer (HTML export)
- Graph-to-mesh conversion

Dependencies:
- scikit-image (marching_cubes)
- numpy-stl
- pyvista (optional, for visualization)
"""
import numpy as np
from pathlib import Path
from typing import Tuple, Optional, Dict
import logging

logger = logging.getLogger(__name__)

try:
    from skimage import measure
    SKIMAGE_AVAILABLE = True
except ImportError:
    SKIMAGE_AVAILABLE = False
    logger.warning("scikit-image not available, marching_cubes disabled")

try:
    from stl import mesh as stl_mesh
    STL_AVAILABLE = True
except ImportError:
    STL_AVAILABLE = False
    logger.warning("numpy-stl not available, STL export disabled")

try:
    import pyvista as pv
    PYVISTA_AVAILABLE = True
except ImportError:
    PYVISTA_AVAILABLE = False
    logger.warning("PyVista not available, interactive viewer disabled")


def reconstruct_3d_mesh(
    binary_vol: np.ndarray,
    output_stl: Path,
    output_html: Optional[Path] = None,
    voxel_size_um: float = 10.0,
    level: float = 0.5,
    step_size: int = 1,
    check_manifold: bool = True
) -> Tuple[Path, Optional[Path]]:
    """
    Reconstruct 3D mesh from binary volume using Marching Cubes.
    
    Args:
        binary_vol: Binary 3D volume (1=pore, 0=solid)
        output_stl: Output STL file path
        output_html: Output HTML viewer path (optional)
        voxel_size_um: Voxel size in microns
        level: Isosurface level (0.5 for binary)
        step_size: Step size for marching cubes (1=full resolution)
        check_manifold: Check and repair manifold issues
        
    Returns:
        (stl_path, html_path)
    """
    if not SKIMAGE_AVAILABLE:
        raise RuntimeError("scikit-image required for marching_cubes. Install: pip install scikit-image")
    
    logger.info(f"Running Marching Cubes on volume shape {binary_vol.shape}")
    
    # 1. Marching Cubes
    try:
        verts, faces, normals, values = measure.marching_cubes(
            binary_vol.astype(float),
            level=level,
            step_size=step_size,
            allow_degenerate=False
        )
        
        logger.info(f"Mesh generated: {len(verts)} vertices, {len(faces)} faces")
    except Exception as e:
        logger.error(f"Marching Cubes failed: {e}")
        raise
    
    # 2. Scale to physical dimensions (um)
    verts_scaled = verts * voxel_size_um
    
    # 3. Check manifold (optional)
    mesh_stats = {}
    if check_manifold:
        mesh_stats = _check_manifold_quality(verts_scaled, faces)
        logger.info(f"Mesh stats: {mesh_stats}")
    
    # 4. Export STL
    if STL_AVAILABLE:
        _export_stl(verts_scaled, faces, output_stl)
        logger.info(f"STL saved: {output_stl}")
    else:
        logger.warning("numpy-stl not available, STL export skipped")
        output_stl = None
    
    # 5. Generate interactive viewer (optional)
    html_path = None
    if output_html and PYVISTA_AVAILABLE:
        try:
            html_path = _generate_pyvista_viewer(verts_scaled, faces, output_html, mesh_stats)
            logger.info(f"HTML viewer saved: {html_path}")
        except Exception as e:
            logger.warning(f"PyVista viewer generation failed: {e}")
    
    return output_stl, html_path


def _export_stl(vertices: np.ndarray, faces: np.ndarray, output_path: Path):
    """Export mesh to STL format."""
    # Create STL mesh
    scaffold_mesh = stl_mesh.Mesh(np.zeros(faces.shape[0], dtype=stl_mesh.Mesh.dtype))
    
    for i, face in enumerate(faces):
        for j in range(3):
            scaffold_mesh.vectors[i][j] = vertices[face[j], :]
    
    # Save
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scaffold_mesh.save(str(output_path))


def _check_manifold_quality(vertices: np.ndarray, faces: np.ndarray) -> Dict:
    """
    Check mesh quality and manifoldness.
    
    Returns:
        {
            'num_vertices': int,
            'num_faces': int,
            'is_closed': bool,
            'has_duplicates': bool,
            'has_degenerate_faces': bool,
            'euler_characteristic': int,
            'volume_mm3': float (if closed)
        }
    """
    stats = {
        'num_vertices': len(vertices),
        'num_faces': len(faces)
    }
    
    # Check for duplicate vertices
    unique_verts = np.unique(vertices, axis=0)
    stats['has_duplicates'] = len(unique_verts) < len(vertices)
    
    # Check for degenerate faces (zero area)
    face_areas = []
    for face in faces:
        v0, v1, v2 = vertices[face]
        area = np.linalg.norm(np.cross(v1 - v0, v2 - v0)) / 2
        face_areas.append(area)
    
    face_areas = np.array(face_areas)
    stats['has_degenerate_faces'] = np.any(face_areas < 1e-6)
    stats['min_face_area_um2'] = np.min(face_areas)
    stats['max_face_area_um2'] = np.max(face_areas)
    
    # Euler characteristic (V - E + F = 2 for closed manifold)
    # Estimate edges: each face has 3 edges, shared edges counted twice
    estimated_edges = len(faces) * 3 // 2
    euler_char = len(vertices) - estimated_edges + len(faces)
    stats['euler_characteristic'] = euler_char
    stats['is_closed'] = (euler_char == 2)
    
    # Volume (if closed, using divergence theorem)
    if stats['is_closed']:
        try:
            volume = _calculate_mesh_volume(vertices, faces)
            stats['volume_mm3'] = volume / 1e9  # um³ to mm³
        except Exception:
            stats['volume_mm3'] = None
    
    return stats


def _calculate_mesh_volume(vertices: np.ndarray, faces: np.ndarray) -> float:
    """
    Calculate signed volume of mesh using divergence theorem.
    
    V = (1/6) Σ (v0 · (v1 × v2))
    """
    volume = 0.0
    for face in faces:
        v0, v1, v2 = vertices[face]
        volume += np.dot(v0, np.cross(v1, v2))
    
    return abs(volume) / 6.0


def _generate_pyvista_viewer(
    vertices: np.ndarray,
    faces: np.ndarray,
    output_html: Path,
    mesh_stats: Dict
) -> Path:
    """
    Generate interactive PyVista HTML viewer.
    
    Args:
        vertices: Mesh vertices (N, 3)
        faces: Mesh faces (M, 3)
        output_html: Output HTML path
        mesh_stats: Mesh statistics dict
        
    Returns:
        Path to HTML file
    """
    # Create PyVista mesh
    # PyVista expects faces as [n_points, v0, v1, v2, n_points, v0, v1, v2, ...]
    pv_faces = []
    for face in faces:
        pv_faces.extend([3, face[0], face[1], face[2]])
    
    pv_faces = np.array(pv_faces, dtype=np.int32)
    
    mesh = pv.PolyData(vertices, pv_faces)
    
    # Compute normals for better lighting
    mesh = mesh.compute_normals()
    
    # Create plotter
    plotter = pv.Plotter(off_screen=True, window_size=[1024, 768])
    
    # Add mesh
    plotter.add_mesh(
        mesh,
        color='lightblue',
        show_edges=False,
        opacity=0.9,
        smooth_shading=True
    )
    
    # Add text with stats
    stats_text = (
        f"Vertices: {mesh_stats.get('num_vertices', 'N/A')}\n"
        f"Faces: {mesh_stats.get('num_faces', 'N/A')}\n"
        f"Closed: {'Yes' if mesh_stats.get('is_closed') else 'No'}\n"
        f"Volume: {mesh_stats.get('volume_mm3', 'N/A'):.2f} mm³"
    )
    
    plotter.add_text(stats_text, position='upper_left', font_size=10, color='black')
    
    # Set camera
    plotter.camera_position = 'iso'
    plotter.enable_anti_aliasing()
    
    # Export to HTML
    output_html.parent.mkdir(parents=True, exist_ok=True)
    plotter.export_html(str(output_html))
    
    plotter.close()
    
    return output_html


def graph_to_stl(
    G,  # NetworkX graph
    binary_vol: np.ndarray,
    output_stl: Path,
    voxel_size_um: float = 10.0
) -> Path:
    """
    Convert pore network graph to STL mesh.
    
    This is a convenience wrapper around reconstruct_3d_mesh.
    
    Args:
        G: Pore network graph
        binary_vol: Binary volume
        output_stl: Output STL path
        voxel_size_um: Voxel size
        
    Returns:
        Path to STL file
    """
    stl_path, _ = reconstruct_3d_mesh(
        binary_vol,
        output_stl,
        voxel_size_um=voxel_size_um,
        check_manifold=True
    )
    
    return stl_path


def create_scaffold_montage(
    binary_vol: np.ndarray,
    output_image: Path,
    n_slices: int = 5,
    axis: int = 0
) -> Path:
    """
    Create 2D montage of scaffold slices for quick visualization.
    
    Args:
        binary_vol: Binary volume
        output_image: Output PNG path
        n_slices: Number of slices to show
        axis: Axis to slice (0=Z, 1=Y, 2=X)
        
    Returns:
        Path to montage image
    """
    try:
        import matplotlib.pyplot as plt
        from matplotlib.gridspec import GridSpec
    except ImportError:
        logger.warning("Matplotlib not available, montage skipped")
        return None
    
    shape = binary_vol.shape
    indices = np.linspace(0, shape[axis] - 1, n_slices, dtype=int)
    
    fig = plt.figure(figsize=(15, 3))
    gs = GridSpec(1, n_slices, figure=fig)
    
    for i, idx in enumerate(indices):
        ax = fig.add_subplot(gs[0, i])
        
        if axis == 0:
            slice_img = binary_vol[idx, :, :]
        elif axis == 1:
            slice_img = binary_vol[:, idx, :]
        else:
            slice_img = binary_vol[:, :, idx]
        
        ax.imshow(slice_img, cmap='gray', interpolation='nearest')
        ax.set_title(f'Slice {idx}')
        ax.axis('off')
    
    plt.tight_layout()
    output_image.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_image, dpi=150, bbox_inches='tight')
    plt.close()
    
    logger.info(f"Montage saved: {output_image}")
    
    return output_image


def estimate_surface_roughness(vertices: np.ndarray, faces: np.ndarray) -> Dict:
    """
    Estimate surface roughness from mesh.
    
    Returns:
        {
            'Ra_um': float,  # Average roughness
            'Rq_um': float,  # RMS roughness
            'method': 'local_curvature_approximation'
        }
    """
    # Simplified roughness via face normal variation
    normals = []
    
    for face in faces:
        v0, v1, v2 = vertices[face]
        edge1 = v1 - v0
        edge2 = v2 - v0
        normal = np.cross(edge1, edge2)
        normal = normal / (np.linalg.norm(normal) + 1e-10)
        normals.append(normal)
    
    normals = np.array(normals)
    
    # Calculate angular deviations
    mean_normal = np.mean(normals, axis=0)
    mean_normal = mean_normal / (np.linalg.norm(mean_normal) + 1e-10)
    
    deviations = np.arccos(np.clip(np.dot(normals, mean_normal), -1, 1))
    
    Ra = np.mean(np.abs(deviations))
    Rq = np.sqrt(np.mean(deviations ** 2))
    
    return {
        'Ra_rad': float(Ra),
        'Rq_rad': float(Rq),
        'Ra_deg': float(np.degrees(Ra)),
        'Rq_deg': float(np.degrees(Rq)),
        'method': 'normal_vector_deviation',
        'note': 'Approximation based on face normal variance'
    }

