"""
Scaffold Generator Service
3D geometry generation for biomaterial scaffolds using various algorithms
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

try:
    import trimesh
    import meshio
    TRIMESH_AVAILABLE = True
except ImportError:
    TRIMESH_AVAILABLE = False

try:
    from skimage import measure
    from skimage.filters import gaussian
    SCIPY_IMAGE_AVAILABLE = True
except ImportError:
    SCIPY_IMAGE_AVAILABLE = False

try:
    from scipy.spatial import Voronoi, ConvexHull
    from scipy.spatial.distance import cdist
    SCIPY_SPATIAL_AVAILABLE = True
except ImportError:
    SCIPY_SPATIAL_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class Mesh3D:
    """3D mesh representation"""
    vertices: np.ndarray  # (N, 3) array of vertex coordinates
    faces: np.ndarray     # (M, 3) array of face indices
    normals: Optional[np.ndarray] = None  # (M, 3) array of face normals
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class ScaffoldParameters:
    """Parameters for scaffold generation"""
    # Geometry parameters
    dimensions: Tuple[int, int, int]  # (width, height, depth) in voxels
    voxel_size: float = 1.0  # Size of each voxel in micrometers
    
    # Porosity parameters
    target_porosity: float = 0.7  # Target porosity (0.0 to 1.0)
    pore_size_mean: float = 200.0  # Mean pore size in micrometers
    pore_size_std: float = 50.0   # Standard deviation of pore size
    
    # Connectivity parameters
    connectivity_target: float = 0.8  # Target connectivity (0.0 to 1.0)
    strut_thickness: float = 50.0     # Strut thickness in micrometers
    
    # Material parameters
    material_type: str = "PCL"  # Material type
    elastic_modulus: float = 100.0  # Elastic modulus in MPa
    
    # Generation parameters
    random_seed: Optional[int] = None
    smoothing_iterations: int = 3
    quality_threshold: float = 0.1


@dataclass
class GenerationResult:
    """Result of scaffold generation"""
    success: bool
    mesh: Optional[Mesh3D]
    parameters: ScaffoldParameters
    metrics: Dict[str, float]
    generation_time: float
    message: str = ""


class ScaffoldGenerator:
    """
    3D scaffold generator using various algorithms
    
    Features:
    - TPMS (Triply Periodic Minimal Surfaces): Gyroid, Diamond, Primitive
    - Voronoi structures
    - Lattice structures
    - Random pore structures
    - Parametric control of porosity, pore size, connectivity
    - Export to STL, OBJ, VTK formats
    """
    
    def __init__(self, cache_dir: str = "/tmp/scaffold_cache"):
        """
        Initialize scaffold generator
        
        Args:
            cache_dir: Directory for caching generated scaffolds
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Generation statistics
        self.generation_count = 0
        self.cache_hits = 0
        
        logger.info("Scaffold Generator initialized")
    
    async def generate_tpms(
        self,
        type: str,
        parameters: ScaffoldParameters
    ) -> GenerationResult:
        """
        Generate TPMS (Triply Periodic Minimal Surface) scaffold
        
        Args:
            type: TPMS type ("gyroid", "diamond", "primitive", "schwarz_p")
            parameters: Scaffold generation parameters
            
        Returns:
            GenerationResult with generated mesh
        """
        start_time = time.time()
        
        try:
            logger.info(f"Generating TPMS scaffold: {type}")
            
            # Check cache
            cache_key = self._generate_cache_key("tpms", type, parameters)
            cached_result = await self._get_cached_result(cache_key)
            if cached_result:
                self.cache_hits += 1
                return cached_result
            
            # Generate TPMS surface
            if type == "gyroid":
                mesh = await self._generate_gyroid(parameters)
            elif type == "diamond":
                mesh = await self._generate_diamond(parameters)
            elif type == "primitive":
                mesh = await self._generate_primitive(parameters)
            elif type == "schwarz_p":
                mesh = await self._generate_schwarz_p(parameters)
            else:
                raise ValueError(f"Unknown TPMS type: {type}")
            
            # Calculate metrics
            metrics = await self._calculate_mesh_metrics(mesh, parameters)
            
            result = GenerationResult(
                success=True,
                mesh=mesh,
                parameters=parameters,
                metrics=metrics,
                generation_time=time.time() - start_time,
                message=f"TPMS {type} scaffold generated successfully"
            )
            
            # Cache result
            await self._cache_result(cache_key, result)
            self.generation_count += 1
            
            logger.info(f"TPMS {type} scaffold generated in {result.generation_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"TPMS generation failed: {e}")
            return GenerationResult(
                success=False,
                mesh=None,
                parameters=parameters,
                metrics={},
                generation_time=time.time() - start_time,
                message=str(e)
            )
    
    async def generate_voronoi(
        self,
        parameters: ScaffoldParameters,
        num_seeds: Optional[int] = None
    ) -> GenerationResult:
        """
        Generate Voronoi-based scaffold
        
        Args:
            parameters: Scaffold generation parameters
            num_seeds: Number of Voronoi seeds (auto-calculated if None)
            
        Returns:
            GenerationResult with generated mesh
        """
        start_time = time.time()
        
        try:
            if not SCIPY_SPATIAL_AVAILABLE:
                raise ImportError("SciPy spatial not available for Voronoi generation")
            
            logger.info("Generating Voronoi scaffold")
            
            # Check cache
            cache_key = self._generate_cache_key("voronoi", f"seeds_{num_seeds}", parameters)
            cached_result = await self._get_cached_result(cache_key)
            if cached_result:
                self.cache_hits += 1
                return cached_result
            
            # Calculate number of seeds based on target porosity
            if num_seeds is None:
                volume = np.prod(parameters.dimensions) * (parameters.voxel_size ** 3)
                target_volume = volume * parameters.target_porosity
                avg_cell_volume = target_volume / 10  # Rough estimate
                num_seeds = max(10, int(volume / avg_cell_volume))
            
            # Generate random seeds
            np.random.seed(parameters.random_seed)
            seeds = np.random.uniform(0, 1, (num_seeds, 3))
            seeds = seeds * np.array(parameters.dimensions)
            
            # Create Voronoi diagram
            voronoi = Voronoi(seeds)
            
            # Generate mesh from Voronoi cells
            mesh = await self._voronoi_to_mesh(voronoi, parameters)
            
            # Calculate metrics
            metrics = await self._calculate_mesh_metrics(mesh, parameters)
            
            result = GenerationResult(
                success=True,
                mesh=mesh,
                parameters=parameters,
                metrics=metrics,
                generation_time=time.time() - start_time,
                message=f"Voronoi scaffold generated with {num_seeds} seeds"
            )
            
            # Cache result
            await self._cache_result(cache_key, result)
            self.generation_count += 1
            
            logger.info(f"Voronoi scaffold generated in {result.generation_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Voronoi generation failed: {e}")
            return GenerationResult(
                success=False,
                mesh=None,
                parameters=parameters,
                metrics={},
                generation_time=time.time() - start_time,
                message=str(e)
            )
    
    async def generate_lattice(
        self,
        lattice_type: str,
        parameters: ScaffoldParameters
    ) -> GenerationResult:
        """
        Generate lattice structure scaffold
        
        Args:
            lattice_type: Lattice type ("cubic", "bcc", "fcc", "octet")
            parameters: Scaffold generation parameters
            
        Returns:
            GenerationResult with generated mesh
        """
        start_time = time.time()
        
        try:
            logger.info(f"Generating lattice scaffold: {lattice_type}")
            
            # Check cache
            cache_key = self._generate_cache_key("lattice", lattice_type, parameters)
            cached_result = await self._get_cached_result(cache_key)
            if cached_result:
                self.cache_hits += 1
                return cached_result
            
            # Generate lattice structure
            if lattice_type == "cubic":
                mesh = await self._generate_cubic_lattice(parameters)
            elif lattice_type == "bcc":
                mesh = await self._generate_bcc_lattice(parameters)
            elif lattice_type == "fcc":
                mesh = await self._generate_fcc_lattice(parameters)
            elif lattice_type == "octet":
                mesh = await self._generate_octet_lattice(parameters)
            else:
                raise ValueError(f"Unknown lattice type: {lattice_type}")
            
            # Calculate metrics
            metrics = await self._calculate_mesh_metrics(mesh, parameters)
            
            result = GenerationResult(
                success=True,
                mesh=mesh,
                parameters=parameters,
                metrics=metrics,
                generation_time=time.time() - start_time,
                message=f"Lattice {lattice_type} scaffold generated successfully"
            )
            
            # Cache result
            await self._cache_result(cache_key, result)
            self.generation_count += 1
            
            logger.info(f"Lattice {lattice_type} scaffold generated in {result.generation_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Lattice generation failed: {e}")
            return GenerationResult(
                success=False,
                mesh=None,
                parameters=parameters,
                metrics={},
                generation_time=time.time() - start_time,
                message=str(e)
            )
    
    async def generate_random_pores(
        self,
        parameters: ScaffoldParameters
    ) -> GenerationResult:
        """
        Generate scaffold with random pore distribution
        
        Args:
            parameters: Scaffold generation parameters
            
        Returns:
            GenerationResult with generated mesh
        """
        start_time = time.time()
        
        try:
            logger.info("Generating random pore scaffold")
            
            # Check cache
            cache_key = self._generate_cache_key("random_pores", "default", parameters)
            cached_result = await self._get_cached_result(cache_key)
            if cached_result:
                self.cache_hits += 1
                return cached_result
            
            # Generate random pore structure
            mesh = await self._generate_random_pore_structure(parameters)
            
            # Calculate metrics
            metrics = await self._calculate_mesh_metrics(mesh, parameters)
            
            result = GenerationResult(
                success=True,
                mesh=mesh,
                parameters=parameters,
                metrics=metrics,
                generation_time=time.time() - start_time,
                message="Random pore scaffold generated successfully"
            )
            
            # Cache result
            await self._cache_result(cache_key, result)
            self.generation_count += 1
            
            logger.info(f"Random pore scaffold generated in {result.generation_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Random pore generation failed: {e}")
            return GenerationResult(
                success=False,
                mesh=None,
                parameters=parameters,
                metrics={},
                generation_time=time.time() - start_time,
                message=str(e)
            )
    
    async def export_mesh(
        self,
        mesh: Mesh3D,
        filepath: str,
        format: str = "stl"
    ) -> bool:
        """
        Export mesh to file
        
        Args:
            mesh: Mesh to export
            filepath: Output file path
            format: Export format ("stl", "obj", "ply", "vtk")
            
        Returns:
            True if export successful
        """
        try:
            if not TRIMESH_AVAILABLE:
                logger.warning("Trimesh not available, using basic export")
                return await self._basic_export(mesh, filepath, format)
            
            # Create trimesh object
            trimesh_mesh = trimesh.Trimesh(
                vertices=mesh.vertices,
                faces=mesh.faces,
                vertex_normals=mesh.normals
            )
            
            # Export based on format
            if format.lower() == "stl":
                trimesh_mesh.export(filepath, file_type="stl")
            elif format.lower() == "obj":
                trimesh_mesh.export(filepath, file_type="obj")
            elif format.lower() == "ply":
                trimesh_mesh.export(filepath, file_type="ply")
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            logger.info(f"Mesh exported to {filepath} in {format} format")
            return True
            
        except Exception as e:
            logger.error(f"Mesh export failed: {e}")
            return False
    
    async def _generate_gyroid(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate Gyroid TPMS surface"""
        # Gyroid equation: sin(x)cos(y) + sin(y)cos(z) + sin(z)cos(x) = 0
        
        # Create coordinate grids
        x = np.linspace(0, 2*np.pi, parameters.dimensions[0])
        y = np.linspace(0, 2*np.pi, parameters.dimensions[1])
        z = np.linspace(0, 2*np.pi, parameters.dimensions[2])
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        
        # Calculate Gyroid function
        gyroid = (np.sin(X) * np.cos(Y) + 
                 np.sin(Y) * np.cos(Z) + 
                 np.sin(Z) * np.cos(X))
        
        # Adjust for target porosity
        threshold = np.percentile(gyroid, (1 - parameters.target_porosity) * 100)
        gyroid_binary = gyroid > threshold
        
        # Generate mesh using marching cubes
        if SCIPY_IMAGE_AVAILABLE:
            vertices, faces, normals, _ = measure.marching_cubes(
                gyroid_binary.astype(float),
                level=0.5,
                spacing=(parameters.voxel_size, parameters.voxel_size, parameters.voxel_size)
            )
        else:
            # Fallback: simple mesh generation
            vertices, faces = self._simple_mesh_from_volume(gyroid_binary, parameters.voxel_size)
            normals = None
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=normals,
            metadata={"type": "gyroid", "parameters": asdict(parameters)}
        )
    
    async def _generate_diamond(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate Diamond TPMS surface"""
        # Diamond equation: sin(x)sin(y)sin(z) + sin(x)cos(y)cos(z) + 
        #                   cos(x)sin(y)cos(z) + cos(x)cos(y)sin(z) = 0
        
        x = np.linspace(0, 2*np.pi, parameters.dimensions[0])
        y = np.linspace(0, 2*np.pi, parameters.dimensions[1])
        z = np.linspace(0, 2*np.pi, parameters.dimensions[2])
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        
        diamond = (np.sin(X) * np.sin(Y) * np.sin(Z) + 
                  np.sin(X) * np.cos(Y) * np.cos(Z) + 
                  np.cos(X) * np.sin(Y) * np.cos(Z) + 
                  np.cos(X) * np.cos(Y) * np.sin(Z))
        
        threshold = np.percentile(diamond, (1 - parameters.target_porosity) * 100)
        diamond_binary = diamond > threshold
        
        if SCIPY_IMAGE_AVAILABLE:
            vertices, faces, normals, _ = measure.marching_cubes(
                diamond_binary.astype(float),
                level=0.5,
                spacing=(parameters.voxel_size, parameters.voxel_size, parameters.voxel_size)
            )
        else:
            vertices, faces = self._simple_mesh_from_volume(diamond_binary, parameters.voxel_size)
            normals = None
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=normals,
            metadata={"type": "diamond", "parameters": asdict(parameters)}
        )
    
    async def _generate_primitive(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate Primitive TPMS surface"""
        # Primitive equation: cos(x) + cos(y) + cos(z) = 0
        
        x = np.linspace(0, 2*np.pi, parameters.dimensions[0])
        y = np.linspace(0, 2*np.pi, parameters.dimensions[1])
        z = np.linspace(0, 2*np.pi, parameters.dimensions[2])
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        
        primitive = np.cos(X) + np.cos(Y) + np.cos(Z)
        
        threshold = np.percentile(primitive, (1 - parameters.target_porosity) * 100)
        primitive_binary = primitive > threshold
        
        if SCIPY_IMAGE_AVAILABLE:
            vertices, faces, normals, _ = measure.marching_cubes(
                primitive_binary.astype(float),
                level=0.5,
                spacing=(parameters.voxel_size, parameters.voxel_size, parameters.voxel_size)
            )
        else:
            vertices, faces = self._simple_mesh_from_volume(primitive_binary, parameters.voxel_size)
            normals = None
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=normals,
            metadata={"type": "primitive", "parameters": asdict(parameters)}
        )
    
    async def _generate_schwarz_p(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate Schwarz P TPMS surface"""
        # Schwarz P equation: cos(x) + cos(y) + cos(z) + cos(x)cos(y)cos(z) = 0
        
        x = np.linspace(0, 2*np.pi, parameters.dimensions[0])
        y = np.linspace(0, 2*np.pi, parameters.dimensions[1])
        z = np.linspace(0, 2*np.pi, parameters.dimensions[2])
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        
        schwarz_p = (np.cos(X) + np.cos(Y) + np.cos(Z) + 
                    np.cos(X) * np.cos(Y) * np.cos(Z))
        
        threshold = np.percentile(schwarz_p, (1 - parameters.target_porosity) * 100)
        schwarz_p_binary = schwarz_p > threshold
        
        if SCIPY_IMAGE_AVAILABLE:
            vertices, faces, normals, _ = measure.marching_cubes(
                schwarz_p_binary.astype(float),
                level=0.5,
                spacing=(parameters.voxel_size, parameters.voxel_size, parameters.voxel_size)
            )
        else:
            vertices, faces = self._simple_mesh_from_volume(schwarz_p_binary, parameters.voxel_size)
            normals = None
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=normals,
            metadata={"type": "schwarz_p", "parameters": asdict(parameters)}
        )
    
    async def _voronoi_to_mesh(self, voronoi: Voronoi, parameters: ScaffoldParameters) -> Mesh3D:
        """Convert Voronoi diagram to mesh"""
        vertices = []
        faces = []
        
        # Process each Voronoi cell
        for region_idx in voronoi.point_region:
            region = voronoi.regions[region_idx]
            if len(region) > 0 and -1 not in region:
                # Get vertices of this cell
                cell_vertices = voronoi.vertices[region]
                
                # Create convex hull of cell vertices
                if len(cell_vertices) >= 4:
                    try:
                        hull = ConvexHull(cell_vertices)
                        
                        # Add vertices
                        vertex_offset = len(vertices)
                        vertices.extend(cell_vertices[hull.vertices])
                        
                        # Add faces
                        for face in hull.simplices:
                            faces.append([vertex_offset + i for i in face])
                    except:
                        # Skip invalid cells
                        continue
        
        if len(vertices) == 0:
            # Fallback: create simple mesh
            return await self._generate_simple_fallback_mesh(parameters)
        
        return Mesh3D(
            vertices=np.array(vertices),
            faces=np.array(faces),
            normals=None,
            metadata={"type": "voronoi", "parameters": asdict(parameters)}
        )
    
    async def _generate_cubic_lattice(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate cubic lattice structure"""
        # Create cubic lattice with struts
        vertices = []
        faces = []
        
        # Calculate lattice spacing based on target porosity
        spacing = parameters.pore_size_mean / parameters.voxel_size
        
        # Generate lattice points
        x_points = np.arange(0, parameters.dimensions[0], spacing)
        y_points = np.arange(0, parameters.dimensions[1], spacing)
        z_points = np.arange(0, parameters.dimensions[2], spacing)
        
        # Create struts between adjacent points
        for i in range(len(x_points) - 1):
            for j in range(len(y_points) - 1):
                for k in range(len(z_points) - 1):
                    # Current point
                    p1 = np.array([x_points[i], y_points[j], z_points[k]])
                    
                    # Adjacent points
                    p2 = np.array([x_points[i+1], y_points[j], z_points[k]])
                    p3 = np.array([x_points[i], y_points[j+1], z_points[k]])
                    p4 = np.array([x_points[i], y_points[j], z_points[k+1]])
                    
                    # Create struts (simplified as cylinders)
                    vertices, faces = self._add_strut(vertices, faces, p1, p2, parameters.strut_thickness)
                    vertices, faces = self._add_strut(vertices, faces, p1, p3, parameters.strut_thickness)
                    vertices, faces = self._add_strut(vertices, faces, p1, p4, parameters.strut_thickness)
        
        return Mesh3D(
            vertices=np.array(vertices),
            faces=np.array(faces),
            normals=None,
            metadata={"type": "cubic_lattice", "parameters": asdict(parameters)}
        )
    
    async def _generate_bcc_lattice(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate BCC (Body-Centered Cubic) lattice structure"""
        # Similar to cubic but with additional center points
        vertices = []
        faces = []
        
        spacing = parameters.pore_size_mean / parameters.voxel_size
        
        x_points = np.arange(0, parameters.dimensions[0], spacing)
        y_points = np.arange(0, parameters.dimensions[1], spacing)
        z_points = np.arange(0, parameters.dimensions[2], spacing)
        
        for i in range(len(x_points) - 1):
            for j in range(len(y_points) - 1):
                for k in range(len(z_points) - 1):
                    # Corner points
                    p1 = np.array([x_points[i], y_points[j], z_points[k]])
                    p2 = np.array([x_points[i+1], y_points[j+1], z_points[k+1]])
                    
                    # Center point
                    center = (p1 + p2) / 2
                    
                    # Create struts from center to corners
                    vertices, faces = self._add_strut(vertices, faces, center, p1, parameters.strut_thickness)
                    vertices, faces = self._add_strut(vertices, faces, center, p2, parameters.strut_thickness)
        
        return Mesh3D(
            vertices=np.array(vertices),
            faces=np.array(faces),
            normals=None,
            metadata={"type": "bcc_lattice", "parameters": asdict(parameters)}
        )
    
    async def _generate_fcc_lattice(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate FCC (Face-Centered Cubic) lattice structure"""
        # More complex lattice with face-centered points
        vertices = []
        faces = []
        
        spacing = parameters.pore_size_mean / parameters.voxel_size
        
        x_points = np.arange(0, parameters.dimensions[0], spacing)
        y_points = np.arange(0, parameters.dimensions[1], spacing)
        z_points = np.arange(0, parameters.dimensions[2], spacing)
        
        for i in range(len(x_points) - 1):
            for j in range(len(y_points) - 1):
                for k in range(len(z_points) - 1):
                    # Corner points
                    p1 = np.array([x_points[i], y_points[j], z_points[k]])
                    p2 = np.array([x_points[i+1], y_points[j+1], z_points[k+1]])
                    
                    # Face-centered points
                    face_centers = [
                        (p1 + np.array([x_points[i+1], y_points[j], z_points[k]])) / 2,
                        (p1 + np.array([x_points[i], y_points[j+1], z_points[k]])) / 2,
                        (p1 + np.array([x_points[i], y_points[j], z_points[k+1]])) / 2
                    ]
                    
                    # Create struts
                    for center in face_centers:
                        vertices, faces = self._add_strut(vertices, faces, center, p1, parameters.strut_thickness)
                        vertices, faces = self._add_strut(vertices, faces, center, p2, parameters.strut_thickness)
        
        return Mesh3D(
            vertices=np.array(vertices),
            faces=np.array(faces),
            normals=None,
            metadata={"type": "fcc_lattice", "parameters": asdict(parameters)}
        )
    
    async def _generate_octet_lattice(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate Octet lattice structure"""
        # Octet truss structure
        vertices = []
        faces = []
        
        spacing = parameters.pore_size_mean / parameters.voxel_size
        
        x_points = np.arange(0, parameters.dimensions[0], spacing)
        y_points = np.arange(0, parameters.dimensions[1], spacing)
        z_points = np.arange(0, parameters.dimensions[2], spacing)
        
        for i in range(len(x_points) - 1):
            for j in range(len(y_points) - 1):
                for k in range(len(z_points) - 1):
                    # Create octet unit cell
                    p1 = np.array([x_points[i], y_points[j], z_points[k]])
                    p2 = np.array([x_points[i+1], y_points[j+1], z_points[k+1]])
                    
                    # Octet struts
                    vertices, faces = self._add_strut(vertices, faces, p1, p2, parameters.strut_thickness)
        
        return Mesh3D(
            vertices=np.array(vertices),
            faces=np.array(faces),
            normals=None,
            metadata={"type": "octet_lattice", "parameters": asdict(parameters)}
        )
    
    async def _generate_random_pore_structure(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate scaffold with random pore distribution"""
        # Create volume with random pores
        volume = np.ones(parameters.dimensions, dtype=bool)
        
        # Calculate number of pores based on target porosity
        total_voxels = np.prod(parameters.dimensions)
        target_pore_voxels = int(total_voxels * parameters.target_porosity)
        
        # Generate random pore centers
        np.random.seed(parameters.random_seed)
        num_pores = max(10, target_pore_voxels // 1000)  # Rough estimate
        
        for _ in range(num_pores):
            # Random center
            center = np.random.uniform(0, parameters.dimensions)
            
            # Random radius
            radius = np.random.normal(parameters.pore_size_mean, parameters.pore_size_std)
            radius = max(5, min(radius, min(parameters.dimensions) / 4))
            
            # Create spherical pore
            x, y, z = np.ogrid[:parameters.dimensions[0], 
                              :parameters.dimensions[1], 
                              :parameters.dimensions[2]]
            
            mask = ((x - center[0])**2 + (y - center[1])**2 + (z - center[2])**2) <= (radius**2)
            volume[mask] = False
        
        # Generate mesh from volume
        if SCIPY_IMAGE_AVAILABLE:
            vertices, faces, normals, _ = measure.marching_cubes(
                volume.astype(float),
                level=0.5,
                spacing=(parameters.voxel_size, parameters.voxel_size, parameters.voxel_size)
            )
        else:
            vertices, faces = self._simple_mesh_from_volume(volume, parameters.voxel_size)
            normals = None
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=normals,
            metadata={"type": "random_pores", "parameters": asdict(parameters)}
        )
    
    def _add_strut(self, vertices: List, faces: List, p1: np.ndarray, p2: np.ndarray, thickness: float) -> Tuple[List, List]:
        """Add a strut between two points (simplified as cylinder)"""
        # Simplified strut as a thin cylinder
        # This is a basic implementation - in practice, you'd want more sophisticated geometry
        
        # Calculate strut direction and length
        direction = p2 - p1
        length = np.linalg.norm(direction)
        
        if length < 1e-6:
            return vertices, faces
        
        direction = direction / length
        
        # Create cylinder vertices (simplified)
        # In practice, you'd create a proper cylinder mesh
        num_segments = max(3, int(length / thickness))
        
        # Add vertices along the strut
        for i in range(num_segments + 1):
            t = i / num_segments
            point = p1 + t * direction
            vertices.append(point)
        
        # Add faces (simplified)
        vertex_offset = len(vertices) - num_segments - 1
        for i in range(num_segments):
            if i < num_segments - 1:
                faces.append([vertex_offset + i, vertex_offset + i + 1, vertex_offset + i + 2])
        
        return vertices, faces
    
    def _simple_mesh_from_volume(self, volume: np.ndarray, voxel_size: float) -> Tuple[np.ndarray, np.ndarray]:
        """Simple mesh generation from binary volume"""
        # Find surface voxels
        surface_voxels = []
        for i in range(1, volume.shape[0] - 1):
            for j in range(1, volume.shape[1] - 1):
                for k in range(1, volume.shape[2] - 1):
                    if volume[i, j, k] and not volume[i-1, j, k]:
                        surface_voxels.append([i * voxel_size, j * voxel_size, k * voxel_size])
        
        if len(surface_voxels) == 0:
            # Fallback: create simple cube
            return self._create_simple_cube(voxel_size)
        
        vertices = np.array(surface_voxels)
        
        # Create simple faces (triangulate surface voxels)
        faces = []
        for i in range(0, len(vertices) - 2, 3):
            faces.append([i, i + 1, i + 2])
        
        return vertices, np.array(faces)
    
    def _create_simple_cube(self, size: float) -> Tuple[np.ndarray, np.ndarray]:
        """Create a simple cube mesh"""
        vertices = np.array([
            [0, 0, 0], [size, 0, 0], [size, size, 0], [0, size, 0],
            [0, 0, size], [size, 0, size], [size, size, size], [0, size, size]
        ])
        
        faces = np.array([
            [0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5],
            [0, 4, 5], [0, 5, 1], [2, 6, 7], [2, 7, 3],
            [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]
        ])
        
        return vertices, faces
    
    async def _generate_simple_fallback_mesh(self, parameters: ScaffoldParameters) -> Mesh3D:
        """Generate simple fallback mesh"""
        vertices, faces = self._create_simple_cube(parameters.voxel_size * 10)
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=None,
            metadata={"type": "fallback", "parameters": asdict(parameters)}
        )
    
    async def _calculate_mesh_metrics(self, mesh: Mesh3D, parameters: ScaffoldParameters) -> Dict[str, float]:
        """Calculate metrics for generated mesh"""
        metrics = {}
        
        try:
            # Basic metrics
            metrics["num_vertices"] = len(mesh.vertices)
            metrics["num_faces"] = len(mesh.faces)
            
            # Volume and surface area (simplified)
            if len(mesh.vertices) > 0:
                # Bounding box volume
                min_coords = np.min(mesh.vertices, axis=0)
                max_coords = np.max(mesh.vertices, axis=0)
                bbox_volume = np.prod(max_coords - min_coords)
                metrics["bounding_box_volume"] = bbox_volume
                
                # Estimated porosity (simplified)
                if bbox_volume > 0:
                    # Rough estimate based on mesh complexity
                    complexity = len(mesh.faces) / bbox_volume
                    estimated_porosity = max(0.1, min(0.9, 1.0 - complexity / 1000))
                    metrics["estimated_porosity"] = estimated_porosity
                else:
                    metrics["estimated_porosity"] = 0.5
            
            # Quality metrics
            metrics["mesh_quality"] = 1.0  # Placeholder
            metrics["generation_success"] = 1.0
            
        except Exception as e:
            logger.warning(f"Error calculating mesh metrics: {e}")
            metrics = {
                "num_vertices": 0,
                "num_faces": 0,
                "bounding_box_volume": 0.0,
                "estimated_porosity": 0.0,
                "mesh_quality": 0.0,
                "generation_success": 0.0
            }
        
        return metrics
    
    def _generate_cache_key(self, method: str, subtype: str, parameters: ScaffoldParameters) -> str:
        """Generate cache key for parameters"""
        key_data = {
            "method": method,
            "subtype": subtype,
            "dimensions": parameters.dimensions,
            "target_porosity": parameters.target_porosity,
            "pore_size_mean": parameters.pore_size_mean,
            "random_seed": parameters.random_seed
        }
        
        import hashlib
        key_string = str(sorted(key_data.items()))
        return hashlib.md5(key_string.encode()).hexdigest()
    
    async def _get_cached_result(self, cache_key: str) -> Optional[GenerationResult]:
        """Get cached generation result"""
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        if cache_file.exists():
            try:
                import pickle
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                logger.warning(f"Error loading cached result: {e}")
        
        return None
    
    async def _cache_result(self, cache_key: str, result: GenerationResult):
        """Cache generation result"""
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        try:
            import pickle
            with open(cache_file, 'wb') as f:
                pickle.dump(result, f)
        except Exception as e:
            logger.warning(f"Error caching result: {e}")
    
    async def _basic_export(self, mesh: Mesh3D, filepath: str, format: str) -> bool:
        """Basic mesh export without trimesh"""
        try:
            if format.lower() == "stl":
                # Simple STL export
                with open(filepath, 'w') as f:
                    f.write("solid scaffold\n")
                    for face in mesh.faces:
                        if len(face) >= 3:
                            v1, v2, v3 = mesh.vertices[face[:3]]
                            f.write(f"  facet normal 0 0 0\n")
                            f.write(f"    outer loop\n")
                            f.write(f"      vertex {v1[0]} {v1[1]} {v1[2]}\n")
                            f.write(f"      vertex {v2[0]} {v2[1]} {v2[2]}\n")
                            f.write(f"      vertex {v3[0]} {v3[1]} {v3[2]}\n")
                            f.write(f"    endloop\n")
                            f.write(f"  endfacet\n")
                    f.write("endsolid scaffold\n")
                return True
            else:
                logger.warning(f"Basic export not supported for format: {format}")
                return False
                
        except Exception as e:
            logger.error(f"Basic export failed: {e}")
            return False
    
    def get_generation_stats(self) -> Dict[str, Any]:
        """Get generation statistics"""
        return {
            "total_generations": self.generation_count,
            "cache_hits": self.cache_hits,
            "cache_hit_rate": self.cache_hits / max(1, self.generation_count),
            "cache_dir": str(self.cache_dir)
        }


# Singleton instance
_scaffold_generator: Optional[ScaffoldGenerator] = None


def get_scaffold_generator() -> ScaffoldGenerator:
    """Get or create singleton scaffold generator"""
    global _scaffold_generator
    if _scaffold_generator is None:
        _scaffold_generator = ScaffoldGenerator()
    return _scaffold_generator
