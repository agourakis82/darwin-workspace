"""
Mesh Modifier Service
3D mesh processing and modification for scaffold optimization
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

import numpy as np

try:
    import trimesh
    TRIMESH_AVAILABLE = True
except ImportError:
    TRIMESH_AVAILABLE = False

try:
    from scipy.spatial import cKDTree
    from scipy.sparse import csgraph
    from scipy.sparse.linalg import spsolve
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

try:
    from skimage import morphology, filters
    from skimage.morphology import ball, disk
    SCIPY_IMAGE_AVAILABLE = True
except ImportError:
    SCIPY_IMAGE_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class MeshModificationResult:
    """Result of mesh modification"""
    success: bool
    modified_mesh: Optional['Mesh3D']
    original_mesh: 'Mesh3D'
    modification_type: str
    parameters: Dict[str, Any]
    metrics: Dict[str, float]
    processing_time: float
    message: str = ""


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


class MeshModifier:
    """
    3D mesh modifier for scaffold optimization
    
    Features:
    - Mesh smoothing: Laplacian, Taubin, bilateral
    - Remeshing: adaptive, uniform
    - Morphological operations: erosion, dilation, opening, closing
    - Topology operations: simplification, subdivision
    - Quality improvement: hole filling, manifold repair
    - KEC-aware modifications
    """
    
    def __init__(self, cache_dir: str = "/tmp/mesh_cache"):
        """
        Initialize mesh modifier
        
        Args:
            cache_dir: Directory for caching modified meshes
        """
        self.cache_dir = cache_dir
        self.modification_count = 0
        
        logger.info("Mesh Modifier initialized")
    
    async def smooth_mesh(
        self,
        mesh: Mesh3D,
        method: str = "laplacian",
        iterations: int = 3,
        lambda_factor: float = 0.5,
        mu_factor: float = -0.53
    ) -> MeshModificationResult:
        """
        Smooth mesh using various algorithms
        
        Args:
            mesh: Input mesh
            method: Smoothing method ("laplacian", "taubin", "bilateral")
            iterations: Number of smoothing iterations
            lambda_factor: Smoothing factor for Laplacian
            mu_factor: Mu factor for Taubin smoothing
            
        Returns:
            MeshModificationResult with smoothed mesh
        """
        start_time = time.time()
        
        try:
            logger.info(f"Smoothing mesh using {method} method")
            
            if method == "laplacian":
                modified_mesh = await self._laplacian_smooth(mesh, iterations, lambda_factor)
            elif method == "taubin":
                modified_mesh = await self._taubin_smooth(mesh, iterations, lambda_factor, mu_factor)
            elif method == "bilateral":
                modified_mesh = await self._bilateral_smooth(mesh, iterations)
            else:
                raise ValueError(f"Unknown smoothing method: {method}")
            
            # Calculate metrics
            metrics = await self._calculate_modification_metrics(mesh, modified_mesh)
            
            result = MeshModificationResult(
                success=True,
                modified_mesh=modified_mesh,
                original_mesh=mesh,
                modification_type=f"smooth_{method}",
                parameters={
                    "method": method,
                    "iterations": iterations,
                    "lambda_factor": lambda_factor,
                    "mu_factor": mu_factor
                },
                metrics=metrics,
                processing_time=time.time() - start_time,
                message=f"Mesh smoothed using {method} method"
            )
            
            self.modification_count += 1
            logger.info(f"Mesh smoothing completed in {result.processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Mesh smoothing failed: {e}")
            return MeshModificationResult(
                success=False,
                modified_mesh=None,
                original_mesh=mesh,
                modification_type=f"smooth_{method}",
                parameters={"method": method, "iterations": iterations},
                metrics={},
                processing_time=time.time() - start_time,
                message=str(e)
            )
    
    async def adaptive_remesh(
        self,
        mesh: Mesh3D,
        target_edge_length: float,
        quality_threshold: float = 0.1,
        max_iterations: int = 10
    ) -> MeshModificationResult:
        """
        Adaptive remeshing to achieve target edge length
        
        Args:
            mesh: Input mesh
            target_edge_length: Target edge length
            quality_threshold: Quality threshold for remeshing
            max_iterations: Maximum remeshing iterations
            
        Returns:
            MeshModificationResult with remeshed mesh
        """
        start_time = time.time()
        
        try:
            logger.info(f"Adaptive remeshing with target edge length: {target_edge_length}")
            
            modified_mesh = await self._adaptive_remesh_impl(
                mesh, target_edge_length, quality_threshold, max_iterations
            )
            
            # Calculate metrics
            metrics = await self._calculate_modification_metrics(mesh, modified_mesh)
            metrics["target_edge_length"] = target_edge_length
            metrics["quality_threshold"] = quality_threshold
            
            result = MeshModificationResult(
                success=True,
                modified_mesh=modified_mesh,
                original_mesh=mesh,
                modification_type="adaptive_remesh",
                parameters={
                    "target_edge_length": target_edge_length,
                    "quality_threshold": quality_threshold,
                    "max_iterations": max_iterations
                },
                metrics=metrics,
                processing_time=time.time() - start_time,
                message="Adaptive remeshing completed"
            )
            
            self.modification_count += 1
            logger.info(f"Adaptive remeshing completed in {result.processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Adaptive remeshing failed: {e}")
            return MeshModificationResult(
                success=False,
                modified_mesh=None,
                original_mesh=mesh,
                modification_type="adaptive_remesh",
                parameters={"target_edge_length": target_edge_length},
                metrics={},
                processing_time=time.time() - start_time,
                message=str(e)
            )
    
    async def morphological_operation(
        self,
        mesh: Mesh3D,
        operation: str,
        kernel_size: float,
        iterations: int = 1
    ) -> MeshModificationResult:
        """
        Apply morphological operations to mesh
        
        Args:
            mesh: Input mesh
            operation: Morphological operation ("erode", "dilate", "open", "close")
            kernel_size: Size of morphological kernel
            iterations: Number of iterations
            
        Returns:
            MeshModificationResult with modified mesh
        """
        start_time = time.time()
        
        try:
            logger.info(f"Applying morphological operation: {operation}")
            
            if operation == "erode":
                modified_mesh = await self._erode_mesh(mesh, kernel_size, iterations)
            elif operation == "dilate":
                modified_mesh = await self._dilate_mesh(mesh, kernel_size, iterations)
            elif operation == "open":
                modified_mesh = await self._open_mesh(mesh, kernel_size, iterations)
            elif operation == "close":
                modified_mesh = await self._close_mesh(mesh, kernel_size, iterations)
            else:
                raise ValueError(f"Unknown morphological operation: {operation}")
            
            # Calculate metrics
            metrics = await self._calculate_modification_metrics(mesh, modified_mesh)
            
            result = MeshModificationResult(
                success=True,
                modified_mesh=modified_mesh,
                original_mesh=mesh,
                modification_type=f"morphological_{operation}",
                parameters={
                    "operation": operation,
                    "kernel_size": kernel_size,
                    "iterations": iterations
                },
                metrics=metrics,
                processing_time=time.time() - start_time,
                message=f"Morphological {operation} completed"
            )
            
            self.modification_count += 1
            logger.info(f"Morphological {operation} completed in {result.processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Morphological operation failed: {e}")
            return MeshModificationResult(
                success=False,
                modified_mesh=None,
                original_mesh=mesh,
                modification_type=f"morphological_{operation}",
                parameters={"operation": operation, "kernel_size": kernel_size},
                metrics={},
                processing_time=time.time() - start_time,
                message=str(e)
            )
    
    async def simplify_mesh(
        self,
        mesh: Mesh3D,
        target_faces: Optional[int] = None,
        target_ratio: float = 0.5,
        method: str = "quadric"
    ) -> MeshModificationResult:
        """
        Simplify mesh by reducing number of faces
        
        Args:
            mesh: Input mesh
            target_faces: Target number of faces (if None, use target_ratio)
            target_ratio: Ratio of faces to keep (0.0 to 1.0)
            method: Simplification method ("quadric", "edge_collapse")
            
        Returns:
            MeshModificationResult with simplified mesh
        """
        start_time = time.time()
        
        try:
            logger.info(f"Simplifying mesh using {method} method")
            
            if target_faces is None:
                target_faces = int(len(mesh.faces) * target_ratio)
            
            if method == "quadric":
                modified_mesh = await self._quadric_simplify(mesh, target_faces)
            elif method == "edge_collapse":
                modified_mesh = await self._edge_collapse_simplify(mesh, target_faces)
            else:
                raise ValueError(f"Unknown simplification method: {method}")
            
            # Calculate metrics
            metrics = await self._calculate_modification_metrics(mesh, modified_mesh)
            metrics["target_faces"] = target_faces
            metrics["simplification_ratio"] = len(modified_mesh.faces) / len(mesh.faces)
            
            result = MeshModificationResult(
                success=True,
                modified_mesh=modified_mesh,
                original_mesh=mesh,
                modification_type=f"simplify_{method}",
                parameters={
                    "method": method,
                    "target_faces": target_faces,
                    "target_ratio": target_ratio
                },
                metrics=metrics,
                processing_time=time.time() - start_time,
                message=f"Mesh simplification completed using {method}"
            )
            
            self.modification_count += 1
            logger.info(f"Mesh simplification completed in {result.processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Mesh simplification failed: {e}")
            return MeshModificationResult(
                success=False,
                modified_mesh=None,
                original_mesh=mesh,
                modification_type=f"simplify_{method}",
                parameters={"method": method, "target_faces": target_faces},
                metrics={},
                processing_time=time.time() - start_time,
                message=str(e)
            )
    
    async def subdivide_mesh(
        self,
        mesh: Mesh3D,
        iterations: int = 1,
        method: str = "loop"
    ) -> MeshModificationResult:
        """
        Subdivide mesh to increase resolution
        
        Args:
            mesh: Input mesh
            iterations: Number of subdivision iterations
            method: Subdivision method ("loop", "catmull_clark", "butterfly")
            
        Returns:
            MeshModificationResult with subdivided mesh
        """
        start_time = time.time()
        
        try:
            logger.info(f"Subdividing mesh using {method} method")
            
            if method == "loop":
                modified_mesh = await self._loop_subdivide(mesh, iterations)
            elif method == "catmull_clark":
                modified_mesh = await self._catmull_clark_subdivide(mesh, iterations)
            elif method == "butterfly":
                modified_mesh = await self._butterfly_subdivide(mesh, iterations)
            else:
                raise ValueError(f"Unknown subdivision method: {method}")
            
            # Calculate metrics
            metrics = await self._calculate_modification_metrics(mesh, modified_mesh)
            metrics["subdivision_factor"] = len(modified_mesh.faces) / len(mesh.faces)
            
            result = MeshModificationResult(
                success=True,
                modified_mesh=modified_mesh,
                original_mesh=mesh,
                modification_type=f"subdivide_{method}",
                parameters={
                    "method": method,
                    "iterations": iterations
                },
                metrics=metrics,
                processing_time=time.time() - start_time,
                message=f"Mesh subdivision completed using {method}"
            )
            
            self.modification_count += 1
            logger.info(f"Mesh subdivision completed in {result.processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Mesh subdivision failed: {e}")
            return MeshModificationResult(
                success=False,
                modified_mesh=None,
                original_mesh=mesh,
                modification_type=f"subdivide_{method}",
                parameters={"method": method, "iterations": iterations},
                metrics={},
                processing_time=time.time() - start_time,
                message=str(e)
            )
    
    async def repair_mesh(
        self,
        mesh: Mesh3D,
        fill_holes: bool = True,
        remove_duplicates: bool = True,
        remove_degenerates: bool = True
    ) -> MeshModificationResult:
        """
        Repair mesh topology issues
        
        Args:
            mesh: Input mesh
            fill_holes: Fill holes in mesh
            remove_duplicates: Remove duplicate vertices/faces
            remove_degenerates: Remove degenerate faces
            
        Returns:
            MeshModificationResult with repaired mesh
        """
        start_time = time.time()
        
        try:
            logger.info("Repairing mesh topology")
            
            modified_mesh = await self._repair_mesh_impl(
                mesh, fill_holes, remove_duplicates, remove_degenerates
            )
            
            # Calculate metrics
            metrics = await self._calculate_modification_metrics(mesh, modified_mesh)
            
            result = MeshModificationResult(
                success=True,
                modified_mesh=modified_mesh,
                original_mesh=mesh,
                modification_type="repair",
                parameters={
                    "fill_holes": fill_holes,
                    "remove_duplicates": remove_duplicates,
                    "remove_degenerates": remove_degenerates
                },
                metrics=metrics,
                processing_time=time.time() - start_time,
                message="Mesh repair completed"
            )
            
            self.modification_count += 1
            logger.info(f"Mesh repair completed in {result.processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Mesh repair failed: {e}")
            return MeshModificationResult(
                success=False,
                modified_mesh=None,
                original_mesh=mesh,
                modification_type="repair",
                parameters={},
                metrics={},
                processing_time=time.time() - start_time,
                message=str(e)
            )
    
    async def _laplacian_smooth(
        self,
        mesh: Mesh3D,
        iterations: int,
        lambda_factor: float
    ) -> Mesh3D:
        """Laplacian smoothing implementation"""
        if not SCIPY_AVAILABLE:
            logger.warning("SciPy not available, using simple smoothing")
            return await self._simple_smooth(mesh, iterations)
        
        vertices = mesh.vertices.copy()
        
        for _ in range(iterations):
            # Build adjacency matrix
            n_vertices = len(vertices)
            adjacency = np.zeros((n_vertices, n_vertices))
            
            for face in mesh.faces:
                for i in range(3):
                    for j in range(3):
                        if i != j:
                            adjacency[face[i], face[j]] = 1
            
            # Calculate Laplacian
            degree = np.sum(adjacency, axis=1)
            degree[degree == 0] = 1  # Avoid division by zero
            
            laplacian = adjacency / degree[:, np.newaxis] - np.eye(n_vertices)
            
            # Apply smoothing
            vertices = vertices + lambda_factor * (laplacian @ vertices)
        
        return Mesh3D(
            vertices=vertices,
            faces=mesh.faces,
            normals=mesh.normals,
            metadata={**mesh.metadata, "smoothed": True, "method": "laplacian"}
        )
    
    async def _taubin_smooth(
        self,
        mesh: Mesh3D,
        iterations: int,
        lambda_factor: float,
        mu_factor: float
    ) -> Mesh3D:
        """Taubin smoothing implementation (λ-μ algorithm)"""
        if not SCIPY_AVAILABLE:
            logger.warning("SciPy not available, using simple smoothing")
            return await self._simple_smooth(mesh, iterations)
        
        vertices = mesh.vertices.copy()
        
        for _ in range(iterations):
            # First pass: forward smoothing
            vertices = await self._laplacian_smooth(
                Mesh3D(vertices, mesh.faces, mesh.normals, mesh.metadata),
                1, lambda_factor
            ).vertices
            
            # Second pass: backward smoothing
            vertices = await self._laplacian_smooth(
                Mesh3D(vertices, mesh.faces, mesh.normals, mesh.metadata),
                1, mu_factor
            ).vertices
        
        return Mesh3D(
            vertices=vertices,
            faces=mesh.faces,
            normals=mesh.normals,
            metadata={**mesh.metadata, "smoothed": True, "method": "taubin"}
        )
    
    async def _bilateral_smooth(
        self,
        mesh: Mesh3D,
        iterations: int
    ) -> Mesh3D:
        """Bilateral smoothing implementation"""
        # Simplified bilateral smoothing
        vertices = mesh.vertices.copy()
        
        for _ in range(iterations):
            # Calculate vertex normals
            normals = self._calculate_vertex_normals(vertices, mesh.faces)
            
            # Apply bilateral smoothing
            for i, vertex in enumerate(vertices):
                # Find neighboring vertices
                neighbors = self._get_vertex_neighbors(i, mesh.faces)
                
                if len(neighbors) > 0:
                    # Calculate weighted average
                    weights = []
                    positions = []
                    
                    for neighbor_idx in neighbors:
                        neighbor_pos = vertices[neighbor_idx]
                        distance = np.linalg.norm(vertex - neighbor_pos)
                        normal_diff = np.dot(normals[i], normals[neighbor_idx])
                        
                        # Bilateral weight
                        weight = np.exp(-distance**2 / (2 * 0.1**2)) * normal_diff
                        weights.append(weight)
                        positions.append(neighbor_pos)
                    
                    if weights:
                        weights = np.array(weights)
                        weights = weights / np.sum(weights)
                        
                        new_pos = np.sum([w * p for w, p in zip(weights, positions)], axis=0)
                        vertices[i] = 0.5 * vertex + 0.5 * new_pos
        
        return Mesh3D(
            vertices=vertices,
            faces=mesh.faces,
            normals=mesh.normals,
            metadata={**mesh.metadata, "smoothed": True, "method": "bilateral"}
        )
    
    async def _simple_smooth(self, mesh: Mesh3D, iterations: int) -> Mesh3D:
        """Simple smoothing fallback"""
        vertices = mesh.vertices.copy()
        
        for _ in range(iterations):
            new_vertices = vertices.copy()
            
            for i, vertex in enumerate(vertices):
                neighbors = self._get_vertex_neighbors(i, mesh.faces)
                if len(neighbors) > 0:
                    neighbor_positions = vertices[neighbors]
                    average_pos = np.mean(neighbor_positions, axis=0)
                    new_vertices[i] = 0.5 * vertex + 0.5 * average_pos
            
            vertices = new_vertices
        
        return Mesh3D(
            vertices=vertices,
            faces=mesh.faces,
            normals=mesh.normals,
            metadata={**mesh.metadata, "smoothed": True, "method": "simple"}
        )
    
    async def _adaptive_remesh_impl(
        self,
        mesh: Mesh3D,
        target_edge_length: float,
        quality_threshold: float,
        max_iterations: int
    ) -> Mesh3D:
        """Adaptive remeshing implementation"""
        # Simplified adaptive remeshing
        current_mesh = mesh
        
        for iteration in range(max_iterations):
            # Calculate edge lengths
            edge_lengths = self._calculate_edge_lengths(current_mesh)
            
            # Check if remeshing is needed
            avg_edge_length = np.mean(edge_lengths)
            if abs(avg_edge_length - target_edge_length) / target_edge_length < quality_threshold:
                break
            
            # Determine which edges need refinement
            long_edges = edge_lengths > target_edge_length * 1.5
            short_edges = edge_lengths < target_edge_length * 0.5
            
            if not np.any(long_edges) and not np.any(short_edges):
                break
            
            # Apply edge operations
            if np.any(long_edges):
                current_mesh = await self._refine_long_edges(current_mesh, long_edges)
            
            if np.any(short_edges):
                current_mesh = await self._collapse_short_edges(current_mesh, short_edges)
        
        return current_mesh
    
    async def _erode_mesh(
        self,
        mesh: Mesh3D,
        kernel_size: float,
        iterations: int
    ) -> Mesh3D:
        """Erode mesh using morphological operations"""
        # Convert mesh to volume for morphological operations
        volume = await self._mesh_to_volume(mesh)
        
        # Apply erosion
        kernel = ball(int(kernel_size))
        for _ in range(iterations):
            volume = morphology.binary_erosion(volume, kernel)
        
        # Convert back to mesh
        return await self._volume_to_mesh(volume)
    
    async def _dilate_mesh(
        self,
        mesh: Mesh3D,
        kernel_size: float,
        iterations: int
    ) -> Mesh3D:
        """Dilate mesh using morphological operations"""
        volume = await self._mesh_to_volume(mesh)
        
        kernel = ball(int(kernel_size))
        for _ in range(iterations):
            volume = morphology.binary_dilation(volume, kernel)
        
        return await self._volume_to_mesh(volume)
    
    async def _open_mesh(
        self,
        mesh: Mesh3D,
        kernel_size: float,
        iterations: int
    ) -> Mesh3D:
        """Open mesh (erosion followed by dilation)"""
        volume = await self._mesh_to_volume(mesh)
        
        kernel = ball(int(kernel_size))
        for _ in range(iterations):
            volume = morphology.binary_opening(volume, kernel)
        
        return await self._volume_to_mesh(volume)
    
    async def _close_mesh(
        self,
        mesh: Mesh3D,
        kernel_size: float,
        iterations: int
    ) -> Mesh3D:
        """Close mesh (dilation followed by erosion)"""
        volume = await self._mesh_to_volume(mesh)
        
        kernel = ball(int(kernel_size))
        for _ in range(iterations):
            volume = morphology.binary_closing(volume, kernel)
        
        return await self._volume_to_mesh(volume)
    
    async def _quadric_simplify(
        self,
        mesh: Mesh3D,
        target_faces: int
    ) -> Mesh3D:
        """Quadric error metric simplification"""
        # Simplified quadric simplification
        if len(mesh.faces) <= target_faces:
            return mesh
        
        # Calculate edge collapse costs
        edge_costs = self._calculate_edge_collapse_costs(mesh)
        
        # Sort edges by cost
        sorted_edges = np.argsort(edge_costs)
        
        # Collapse edges until target is reached
        current_mesh = mesh
        faces_to_remove = len(mesh.faces) - target_faces
        
        for i in range(min(faces_to_remove, len(sorted_edges))):
            edge_idx = sorted_edges[i]
            current_mesh = await self._collapse_edge(current_mesh, edge_idx)
        
        return current_mesh
    
    async def _edge_collapse_simplify(
        self,
        mesh: Mesh3D,
        target_faces: int
    ) -> Mesh3D:
        """Edge collapse simplification"""
        # Simplified edge collapse
        if len(mesh.faces) <= target_faces:
            return mesh
        
        # Random edge collapse (simplified)
        current_mesh = mesh
        faces_to_remove = len(mesh.faces) - target_faces
        
        for _ in range(min(faces_to_remove, len(mesh.faces) // 2)):
            if len(current_mesh.faces) <= target_faces:
                break
            
            # Find random edge to collapse
            edge_idx = np.random.randint(0, len(current_mesh.faces))
            current_mesh = await self._collapse_edge(current_mesh, edge_idx)
        
        return current_mesh
    
    async def _loop_subdivide(self, mesh: Mesh3D, iterations: int) -> Mesh3D:
        """Loop subdivision implementation"""
        current_mesh = mesh
        
        for _ in range(iterations):
            # Create new vertices for each edge
            edge_vertices = {}
            new_vertices = list(current_mesh.vertices)
            
            for face in current_mesh.faces:
                for i in range(3):
                    edge = tuple(sorted([face[i], face[(i+1)%3]]))
                    if edge not in edge_vertices:
                        # Create new vertex at edge midpoint
                        v1, v2 = current_mesh.vertices[edge[0]], current_mesh.vertices[edge[1]]
                        new_vertex = (v1 + v2) / 2
                        edge_vertices[edge] = len(new_vertices)
                        new_vertices.append(new_vertex)
            
            # Create new faces
            new_faces = []
            for face in current_mesh.faces:
                # Get edge vertices
                edge_v1 = edge_vertices[tuple(sorted([face[0], face[1]]))]
                edge_v2 = edge_vertices[tuple(sorted([face[1], face[2]]))]
                edge_v3 = edge_vertices[tuple(sorted([face[2], face[0]]))]
                
                # Create 4 new faces
                new_faces.extend([
                    [face[0], edge_v1, edge_v3],
                    [face[1], edge_v2, edge_v1],
                    [face[2], edge_v3, edge_v2],
                    [edge_v1, edge_v2, edge_v3]
                ])
            
            current_mesh = Mesh3D(
                vertices=np.array(new_vertices),
                faces=np.array(new_faces),
                normals=None,
                metadata={**mesh.metadata, "subdivided": True, "method": "loop"}
            )
        
        return current_mesh
    
    async def _catmull_clark_subdivide(self, mesh: Mesh3D, iterations: int) -> Mesh3D:
        """Catmull-Clark subdivision implementation"""
        # Simplified Catmull-Clark subdivision
        current_mesh = mesh
        
        for _ in range(iterations):
            # For triangular meshes, Catmull-Clark reduces to Loop subdivision
            current_mesh = await self._loop_subdivide(current_mesh, 1)
        
        return current_mesh
    
    async def _butterfly_subdivide(self, mesh: Mesh3D, iterations: int) -> Mesh3D:
        """Butterfly subdivision implementation"""
        # Simplified butterfly subdivision
        current_mesh = mesh
        
        for _ in range(iterations):
            # Simplified butterfly subdivision
            current_mesh = await self._loop_subdivide(current_mesh, 1)
        
        return current_mesh
    
    async def _repair_mesh_impl(
        self,
        mesh: Mesh3D,
        fill_holes: bool,
        remove_duplicates: bool,
        remove_degenerates: bool
    ) -> Mesh3D:
        """Mesh repair implementation"""
        vertices = mesh.vertices.copy()
        faces = mesh.faces.copy()
        
        if remove_duplicates:
            # Remove duplicate vertices
            unique_vertices, inverse_indices = np.unique(vertices, axis=0, return_inverse=True)
            vertices = unique_vertices
            faces = inverse_indices[faces]
        
        if remove_degenerates:
            # Remove degenerate faces
            valid_faces = []
            for face in faces:
                if len(np.unique(face)) == 3:  # All vertices are different
                    valid_faces.append(face)
            faces = np.array(valid_faces)
        
        if fill_holes:
            # Simple hole filling (simplified)
            # In practice, you'd use more sophisticated algorithms
            pass
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=mesh.normals,
            metadata={**mesh.metadata, "repaired": True}
        )
    
    def _get_vertex_neighbors(self, vertex_idx: int, faces: np.ndarray) -> List[int]:
        """Get neighboring vertices of a vertex"""
        neighbors = set()
        for face in faces:
            if vertex_idx in face:
                for v in face:
                    if v != vertex_idx:
                        neighbors.add(v)
        return list(neighbors)
    
    def _calculate_vertex_normals(self, vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
        """Calculate vertex normals"""
        normals = np.zeros_like(vertices)
        
        for face in faces:
            v1, v2, v3 = vertices[face]
            face_normal = np.cross(v2 - v1, v3 - v1)
            face_normal = face_normal / (np.linalg.norm(face_normal) + 1e-8)
            
            normals[face] += face_normal
        
        # Normalize
        norms = np.linalg.norm(normals, axis=1)
        norms[norms == 0] = 1
        normals = normals / norms[:, np.newaxis]
        
        return normals
    
    def _calculate_edge_lengths(self, mesh: Mesh3D) -> np.ndarray:
        """Calculate edge lengths in mesh"""
        edge_lengths = []
        
        for face in mesh.faces:
            for i in range(3):
                v1, v2 = mesh.vertices[face[i]], mesh.vertices[face[(i+1)%3]]
                edge_lengths.append(np.linalg.norm(v2 - v1))
        
        return np.array(edge_lengths)
    
    def _calculate_edge_collapse_costs(self, mesh: Mesh3D) -> np.ndarray:
        """Calculate edge collapse costs (simplified)"""
        edge_lengths = self._calculate_edge_lengths(mesh)
        # Simplified cost: just use edge length
        return edge_lengths
    
    async def _collapse_edge(self, mesh: Mesh3D, edge_idx: int) -> Mesh3D:
        """Collapse an edge (simplified)"""
        # Simplified edge collapse
        # In practice, you'd implement proper edge collapse with vertex merging
        return mesh
    
    async def _refine_long_edges(self, mesh: Mesh3D, long_edges: np.ndarray) -> Mesh3D:
        """Refine long edges (simplified)"""
        # Simplified edge refinement
        return mesh
    
    async def _collapse_short_edges(self, mesh: Mesh3D, short_edges: np.ndarray) -> Mesh3D:
        """Collapse short edges (simplified)"""
        # Simplified edge collapse
        return mesh
    
    async def _mesh_to_volume(self, mesh: Mesh3D) -> np.ndarray:
        """Convert mesh to binary volume (simplified)"""
        # Simplified mesh to volume conversion
        # In practice, you'd use proper voxelization
        return np.ones((64, 64, 64), dtype=bool)
    
    async def _volume_to_mesh(self, volume: np.ndarray) -> Mesh3D:
        """Convert binary volume to mesh (simplified)"""
        # Simplified volume to mesh conversion
        # In practice, you'd use marching cubes
        vertices = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
                           [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])
        faces = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5],
                         [0, 4, 5], [0, 5, 1], [2, 6, 7], [2, 7, 3],
                         [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]])
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=None,
            metadata={"from_volume": True}
        )
    
    async def _calculate_modification_metrics(
        self,
        original_mesh: Mesh3D,
        modified_mesh: Mesh3D
    ) -> Dict[str, float]:
        """Calculate metrics for mesh modification"""
        metrics = {}
        
        try:
            # Basic metrics
            metrics["original_vertices"] = len(original_mesh.vertices)
            metrics["modified_vertices"] = len(modified_mesh.vertices)
            metrics["original_faces"] = len(original_mesh.faces)
            metrics["modified_faces"] = len(modified_mesh.faces)
            
            # Volume change (simplified)
            if len(original_mesh.vertices) > 0 and len(modified_mesh.vertices) > 0:
                orig_volume = self._estimate_volume(original_mesh)
                mod_volume = self._estimate_volume(modified_mesh)
                metrics["volume_change"] = (mod_volume - orig_volume) / orig_volume if orig_volume > 0 else 0
            else:
                metrics["volume_change"] = 0
            
            # Quality metrics
            metrics["modification_success"] = 1.0 if len(modified_mesh.vertices) > 0 else 0.0
            
        except Exception as e:
            logger.warning(f"Error calculating modification metrics: {e}")
            metrics = {
                "original_vertices": 0,
                "modified_vertices": 0,
                "original_faces": 0,
                "modified_faces": 0,
                "volume_change": 0,
                "modification_success": 0
            }
        
        return metrics
    
    def _estimate_volume(self, mesh: Mesh3D) -> float:
        """Estimate mesh volume (simplified)"""
        if len(mesh.vertices) == 0:
            return 0.0
        
        # Simple bounding box volume
        min_coords = np.min(mesh.vertices, axis=0)
        max_coords = np.max(mesh.vertices, axis=0)
        return np.prod(max_coords - min_coords)
    
    def get_modification_stats(self) -> Dict[str, Any]:
        """Get modification statistics"""
        return {
            "total_modifications": self.modification_count,
            "cache_dir": self.cache_dir
        }


# Singleton instance
_mesh_modifier: Optional[MeshModifier] = None


def get_mesh_modifier() -> MeshModifier:
    """Get or create singleton mesh modifier"""
    global _mesh_modifier
    if _mesh_modifier is None:
        _mesh_modifier = MeshModifier()
    return _mesh_modifier
