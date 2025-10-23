"""
3D Reconstruction Module - MicroCT Scaffolds
============================================

Reconstrução 3D de scaffolds a partir de dados MicroCT usando:
- Marching Cubes (scikit-image)
- PyVista para visualização interativa
- Export STL/OBJ/VTK para impressão 3D e análise

Funcionalidades:
1. Mesh generation (marching cubes)
2. Mesh smoothing (Laplacian, Taubin)
3. Mesh decimation (simplificação)
4. Interactive visualization (PyVista)
5. Export formats (STL, OBJ, VTK, PLY)

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Importações opcionais
try:
    from skimage import measure
    HAS_SKIMAGE = True
except ImportError:
    logger.warning("scikit-image não disponível")
    HAS_SKIMAGE = False

try:
    import pyvista as pv
    HAS_PYVISTA = True
except ImportError:
    logger.warning("PyVista não disponível - instale com: pip install pyvista")
    HAS_PYVISTA = False

try:
    import trimesh
    HAS_TRIMESH = True
except ImportError:
    logger.warning("trimesh não disponível - instale com: pip install trimesh")
    HAS_TRIMESH = False


@dataclass
class Mesh3D:
    """Representação de mesh 3D"""
    vertices: np.ndarray  # (N, 3) - coordenadas XYZ
    faces: np.ndarray     # (M, 3) - triângulos (índices)
    normals: Optional[np.ndarray] = None  # (N, 3) - normais
    
    # Propriedades
    n_vertices: int = 0
    n_faces: int = 0
    volume_mm3: float = 0.0
    surface_area_mm2: float = 0.0
    
    def __post_init__(self):
        self.n_vertices = len(self.vertices)
        self.n_faces = len(self.faces)


class Reconstruction3D:
    """
    Engine de reconstrução 3D para scaffolds MicroCT
    """
    
    def __init__(self, voxel_size_um: float = 10.0):
        """
        Args:
            voxel_size_um: Resolução espacial (micrometros/voxel)
        """
        self.voxel_size_um = voxel_size_um
        
        if not HAS_SKIMAGE:
            raise ImportError("scikit-image é necessário para marching cubes")
        
        logger.info(f"✅ Reconstruction3D inicializado (resolução: {voxel_size_um} μm)")
    
    # ========== MARCHING CUBES ==========
    
    def generate_mesh(
        self,
        binary_volume: np.ndarray,
        level: float = 0.5,
        step_size: int = 1
    ) -> Mesh3D:
        """
        Gera mesh 3D usando Marching Cubes algorithm
        
        Marching Cubes (Lorensen & Cline, 1987):
        - Percorre volume voxel-by-voxel
        - Para cada cubo de 8 voxels, determina configuração de isosurface
        - Gera triângulos que aproximam superfície
        
        Args:
            binary_volume: Volume binário (True = sólido)
            level: Isovalue (0.5 para binário)
            step_size: Downsampling (1 = full resolution)
        
        Returns:
            Mesh3D object
        """
        logger.info(f"Gerando mesh 3D (marching cubes, level={level})...")
        
        # Spacing em micrometros
        spacing = (
            self.voxel_size_um * step_size,
            self.voxel_size_um * step_size,
            self.voxel_size_um * step_size
        )
        
        # Marching cubes
        verts, faces, normals, _ = measure.marching_cubes(
            binary_volume.astype(float),
            level=level,
            spacing=spacing,
            step_size=step_size,
            allow_degenerate=False
        )
        
        logger.info(f"  Vertices: {len(verts):,}")
        logger.info(f"  Faces: {len(faces):,}")
        
        # Calcular propriedades
        surface_area = measure.mesh_surface_area(verts, faces)
        surface_area_mm2 = surface_area / 1e6  # um² → mm²
        
        # Volume (usando trimesh se disponível)
        if HAS_TRIMESH:
            mesh_trimesh = trimesh.Trimesh(vertices=verts, faces=faces)
            volume_um3 = abs(mesh_trimesh.volume)
            volume_mm3 = volume_um3 / 1e9  # um³ → mm³
        else:
            volume_mm3 = 0.0
        
        logger.info(f"  Área superficial: {surface_area_mm2:.2f} mm²")
        logger.info(f"  Volume: {volume_mm3:.3f} mm³")
        
        return Mesh3D(
            vertices=verts,
            faces=faces,
            normals=normals,
            n_vertices=len(verts),
            n_faces=len(faces),
            volume_mm3=volume_mm3,
            surface_area_mm2=surface_area_mm2
        )
    
    # ========== MESH PROCESSING ==========
    
    def smooth_mesh(
        self,
        mesh: Mesh3D,
        method: str = "laplacian",
        n_iter: int = 10
    ) -> Mesh3D:
        """
        Suaviza mesh usando Laplacian smoothing
        
        Args:
            mesh: Mesh input
            method: "laplacian" ou "taubin"
            n_iter: Número de iterações
        """
        if not HAS_PYVISTA:
            logger.warning("PyVista não disponível - mesh não suavizada")
            return mesh
        
        logger.info(f"Suavizando mesh ({method}, {n_iter} iter)...")
        
        # Converter para PyVista
        pv_mesh = pv.PolyData(mesh.vertices, faces=np.hstack([
            np.full((len(mesh.faces), 1), 3),  # 3 vertices per face
            mesh.faces
        ]))
        
        # Smooth
        if method == "laplacian":
            pv_mesh_smooth = pv_mesh.smooth(
                n_iter=n_iter,
                relaxation_factor=0.1,
                feature_smoothing=False
            )
        elif method == "taubin":
            pv_mesh_smooth = pv_mesh.smooth_taubin(
                n_iter=n_iter,
                pass_band=0.1
            )
        else:
            raise ValueError(f"Método desconhecido: {method}")
        
        # Extrair vertices e faces
        verts_smooth = np.array(pv_mesh_smooth.points)
        faces_smooth = pv_mesh_smooth.faces.reshape(-1, 4)[:, 1:]
        
        logger.info(f"  Mesh suavizada: {len(verts_smooth)} vertices")
        
        return Mesh3D(
            vertices=verts_smooth,
            faces=faces_smooth,
            normals=None,
            n_vertices=len(verts_smooth),
            n_faces=len(faces_smooth),
            volume_mm3=mesh.volume_mm3,
            surface_area_mm2=mesh.surface_area_mm2
        )
    
    def decimate_mesh(
        self,
        mesh: Mesh3D,
        target_reduction: float = 0.5
    ) -> Mesh3D:
        """
        Simplifica mesh (decimation) para reduzir número de triângulos
        
        Args:
            mesh: Mesh input
            target_reduction: Fração de faces a remover (0.5 = 50% reduction)
        """
        if not HAS_PYVISTA:
            logger.warning("PyVista não disponível - mesh não decimada")
            return mesh
        
        logger.info(f"Decimando mesh (target: {target_reduction:.0%} reduction)...")
        
        # Converter para PyVista
        pv_mesh = pv.PolyData(mesh.vertices, faces=np.hstack([
            np.full((len(mesh.faces), 1), 3),
            mesh.faces
        ]))
        
        # Decimate
        pv_mesh_decimated = pv_mesh.decimate(target_reduction)
        
        # Extrair
        verts_dec = np.array(pv_mesh_decimated.points)
        faces_dec = pv_mesh_decimated.faces.reshape(-1, 4)[:, 1:]
        
        reduction_actual = 1 - (len(faces_dec) / len(mesh.faces))
        logger.info(f"  Reduction: {reduction_actual:.1%}")
        logger.info(f"  Faces: {len(mesh.faces):,} → {len(faces_dec):,}")
        
        return Mesh3D(
            vertices=verts_dec,
            faces=faces_dec,
            normals=None,
            n_vertices=len(verts_dec),
            n_faces=len(faces_dec),
            volume_mm3=mesh.volume_mm3,
            surface_area_mm2=mesh.surface_area_mm2
        )
    
    # ========== VISUALIZAÇÃO ==========
    
    def visualize_mesh(
        self,
        mesh: Mesh3D,
        window_size: Tuple[int, int] = (1024, 768),
        screenshot_path: Optional[Path] = None,
        interactive: bool = False
    ):
        """
        Visualiza mesh usando PyVista
        
        Args:
            mesh: Mesh a visualizar
            window_size: Tamanho da janela
            screenshot_path: Se fornecido, salva screenshot
            interactive: Se True, abre janela interativa
        """
        if not HAS_PYVISTA:
            logger.error("PyVista não disponível para visualização")
            return
        
        logger.info("Gerando visualização 3D...")
        
        # Criar mesh PyVista
        pv_mesh = pv.PolyData(mesh.vertices, faces=np.hstack([
            np.full((len(mesh.faces), 1), 3),
            mesh.faces
        ]))
        
        # Plotter
        plotter = pv.Plotter(off_screen=not interactive, window_size=window_size)
        plotter.add_mesh(
            pv_mesh,
            color='tan',
            show_edges=False,
            lighting=True,
            smooth_shading=True
        )
        plotter.add_axes()
        plotter.set_background('white')
        plotter.camera_position = 'iso'
        
        # Screenshot
        if screenshot_path:
            plotter.show(screenshot=str(screenshot_path))
            logger.info(f"✅ Screenshot salvo: {screenshot_path}")
        
        # Interativo
        if interactive:
            plotter.show()
        else:
            plotter.close()
    
    # ========== EXPORT ==========
    
    def export_stl(self, mesh: Mesh3D, output_path: Path):
        """Export mesh as STL (para impressão 3D)"""
        logger.info(f"Exportando STL: {output_path}")
        
        if HAS_PYVISTA:
            pv_mesh = pv.PolyData(mesh.vertices, faces=np.hstack([
                np.full((len(mesh.faces), 1), 3),
                mesh.faces
            ]))
            pv_mesh.save(str(output_path))
        elif HAS_TRIMESH:
            mesh_trimesh = trimesh.Trimesh(vertices=mesh.vertices, faces=mesh.faces)
            mesh_trimesh.export(str(output_path))
        else:
            # Fallback: export manual
            self._export_stl_manual(mesh, output_path)
        
        logger.info(f"✅ STL salvo: {output_path}")
    
    def export_obj(self, mesh: Mesh3D, output_path: Path):
        """Export mesh as OBJ (para Blender, MeshLab, etc)"""
        logger.info(f"Exportando OBJ: {output_path}")
        
        with open(output_path, 'w') as f:
            f.write("# OBJ file generated by DARWIN\n")
            f.write(f"# Vertices: {mesh.n_vertices}\n")
            f.write(f"# Faces: {mesh.n_faces}\n\n")
            
            # Vertices
            for v in mesh.vertices:
                f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
            
            # Faces (OBJ usa indexação 1-based)
            for face in mesh.faces:
                f.write(f"f {face[0]+1} {face[1]+1} {face[2]+1}\n")
        
        logger.info(f"✅ OBJ salvo: {output_path}")
    
    def export_vtk(self, mesh: Mesh3D, output_path: Path):
        """Export mesh as VTK (para ParaView, etc)"""
        if not HAS_PYVISTA:
            logger.error("PyVista necessário para export VTK")
            return
        
        logger.info(f"Exportando VTK: {output_path}")
        
        pv_mesh = pv.PolyData(mesh.vertices, faces=np.hstack([
            np.full((len(mesh.faces), 1), 3),
            mesh.faces
        ]))
        pv_mesh.save(str(output_path))
        
        logger.info(f"✅ VTK salvo: {output_path}")
    
    def _export_stl_manual(self, mesh: Mesh3D, output_path: Path):
        """Export STL em formato ASCII (fallback)"""
        with open(output_path, 'w') as f:
            f.write("solid scaffold\n")
            
            for face in mesh.faces:
                v1 = mesh.vertices[face[0]]
                v2 = mesh.vertices[face[1]]
                v3 = mesh.vertices[face[2]]
                
                # Normal (não calculada corretamente, apenas placeholder)
                normal = [0, 0, 1]
                
                f.write(f"  facet normal {normal[0]} {normal[1]} {normal[2]}\n")
                f.write("    outer loop\n")
                f.write(f"      vertex {v1[0]} {v1[1]} {v1[2]}\n")
                f.write(f"      vertex {v2[0]} {v2[1]} {v2[2]}\n")
                f.write(f"      vertex {v3[0]} {v3[1]} {v3[2]}\n")
                f.write("    endloop\n")
                f.write("  endfacet\n")
            
            f.write("endsolid scaffold\n")
    
    # ========== PIPELINE COMPLETO ==========
    
    def reconstruct_and_export(
        self,
        binary_volume: np.ndarray,
        output_dir: Path,
        sample_id: str,
        smooth: bool = True,
        decimate: bool = True,
        target_reduction: float = 0.7,
        formats: list = ["stl", "obj", "vtk"]
    ) -> Dict[str, Any]:
        """
        Pipeline completo: marching cubes → smooth → decimate → export
        
        Returns:
            Dict com estatísticas do mesh
        """
        logger.info(f"🚀 Reconstrução 3D: {sample_id}")
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Marching Cubes
        mesh = self.generate_mesh(binary_volume)
        
        # 2. Smooth (opcional)
        if smooth:
            mesh = self.smooth_mesh(mesh, method="taubin", n_iter=10)
        
        # 3. Decimate (opcional)
        if decimate:
            mesh = self.decimate_mesh(mesh, target_reduction=target_reduction)
        
        # 4. Visualização
        screenshot_path = output_dir / f"{sample_id}_3d_preview.png"
        self.visualize_mesh(mesh, screenshot_path=screenshot_path, interactive=False)
        
        # 5. Export
        if "stl" in formats:
            self.export_stl(mesh, output_dir / f"{sample_id}.stl")
        if "obj" in formats:
            self.export_obj(mesh, output_dir / f"{sample_id}.obj")
        if "vtk" in formats and HAS_PYVISTA:
            self.export_vtk(mesh, output_dir / f"{sample_id}.vtk")
        
        # 6. Estatísticas
        stats = {
            "sample_id": sample_id,
            "n_vertices": mesh.n_vertices,
            "n_faces": mesh.n_faces,
            "volume_mm3": mesh.volume_mm3,
            "surface_area_mm2": mesh.surface_area_mm2,
            "smooth": smooth,
            "decimated": decimate,
            "target_reduction": target_reduction if decimate else 0.0
        }
        
        logger.info(f"✅ Reconstrução completa: {sample_id}")
        
        return stats


# ========== TESTE ==========

def main():
    """Teste com volume sintético"""
    from skimage import io
    
    logger.info("🧪 Testando Reconstruction3D...")
    
    # Volume sintético (esfera)
    size = 100
    center = size // 2
    radius = 30
    
    coords = np.indices((size, size, size))
    dist = np.sqrt(
        (coords[0] - center)**2 +
        (coords[1] - center)**2 +
        (coords[2] - center)**2
    )
    binary_volume = dist < radius
    
    # Reconstruir
    reconstructor = Reconstruction3D(voxel_size_um=10.0)
    stats = reconstructor.reconstruct_and_export(
        binary_volume=binary_volume,
        output_dir=Path("./test_reconstruction"),
        sample_id="sphere_test",
        smooth=True,
        decimate=True,
        target_reduction=0.5,
        formats=["stl", "obj"]
    )
    
    print("\n" + "="*70)
    print("📊 ESTATÍSTICAS DO MESH")
    print("="*70)
    print(f"Vertices: {stats['n_vertices']:,}")
    print(f"Faces: {stats['n_faces']:,}")
    print(f"Volume: {stats['volume_mm3']:.3f} mm³")
    print(f"Área superficial: {stats['surface_area_mm2']:.2f} mm²")
    print("="*70)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()


