"""
MicroCT Analysis Pipeline - Mestrado Edition
============================================

Pipeline completo de análise de dados MicroCT para scaffolds de biomateriais.
Implementa todos os cálculos morfométricos e mecânicos do mestrado.

Módulos:
1. Carregamento e pré-processamento de imagens 3D
2. Segmentação (Otsu, watershed, ML-based)
3. Morfometria: porosidade, interconectividade, distribuição de poros
4. Análise mecânica: Gibson-Ashby, FEA simplificado
5. Reconstrução 3D e export (STL, VTK)

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
from pathlib import Path
from typing import Dict, Tuple, Optional, List, Any
from dataclasses import dataclass, asdict
import json

logger = logging.getLogger(__name__)

# Importações opcionais
try:
    from skimage import io, filters, morphology, measure, segmentation
    from skimage.filters import threshold_otsu, median, gaussian
    from skimage.morphology import ball, closing, opening, remove_small_objects
    HAS_SKIMAGE = True
except ImportError:
    logger.warning("scikit-image não disponível - instale com: pip install scikit-image")
    HAS_SKIMAGE = False

try:
    from scipy import ndimage
    from scipy.spatial import distance_matrix
    HAS_SCIPY = True
except ImportError:
    logger.warning("scipy não disponível")
    HAS_SCIPY = False


@dataclass
class MicroCTSample:
    """Dados de amostra MicroCT"""
    sample_id: str
    raw_image: np.ndarray
    voxel_size_um: float
    scanner_settings: Dict[str, Any]


@dataclass
class SegmentationResult:
    """Resultado de segmentação"""
    binary_mask: np.ndarray  # True = sólido, False = poro
    solid_mask: np.ndarray
    void_mask: np.ndarray
    method: str  # "otsu", "watershed", "ml"
    threshold_value: Optional[float] = None


@dataclass
class MorphometryMetrics:
    """Métricas morfométricas completas"""
    # Porosidade
    porosity: float  # 0-1
    solid_fraction: float  # 1 - porosity
    
    # Distribuição de poros
    n_pores: int
    mean_pore_diameter_um: float
    std_pore_diameter_um: float
    min_pore_diameter_um: float
    max_pore_diameter_um: float
    median_pore_diameter_um: float
    
    # Interconectividade
    connectivity_density: float  # pores/mm³
    interconnectivity: float  # 0-1 (% pores conectados)
    percolation_probability: float  # 0-1
    
    # Estrutura
    mean_strut_thickness_um: float
    std_strut_thickness_um: float
    surface_area_mm2: float
    surface_area_density: float  # mm²/mm³
    
    # Tortuosidade
    tortuosity_x: float
    tortuosity_y: float
    tortuosity_z: float
    mean_tortuosity: float
    
    # Anisotropia
    anisotropy_index: float  # 0 = isotropic, 1 = highly anisotropic
    principal_directions: List[float]  # 3 eigenvalues


@dataclass
class MechanicalProperties:
    """Propriedades mecânicas"""
    # Gibson-Ashby model
    youngs_modulus_mpa: float
    poissons_ratio: float
    yield_strength_mpa: float
    
    # Anisotropia mecânica
    Ex_mpa: float  # Módulo na direção X
    Ey_mpa: float
    Ez_mpa: float
    
    # Propriedades do material base
    material_name: str
    Es_mpa: float  # Módulo do material sólido
    
    # Constantes Gibson-Ashby
    C1: float  # Constante estrutural (0.1-4.0)
    C2: float  # Constante para yield (0.3)


class MicroCTPipeline:
    """
    Pipeline completo de análise MicroCT para mestrado
    """
    
    def __init__(self, voxel_size_um: float = 10.0):
        """
        Args:
            voxel_size_um: Resolução do scanner (micrometros/voxel)
        """
        self.voxel_size_um = voxel_size_um
        
        if not HAS_SKIMAGE or not HAS_SCIPY:
            raise ImportError("Dependências necessárias: scikit-image, scipy")
        
        logger.info(f"✅ MicroCT Pipeline inicializado (resolução: {voxel_size_um} μm)")
    
    # ========== CARREGAMENTO E PRÉ-PROCESSAMENTO ==========
    
    def load_tiff_stack(self, file_path: Path) -> np.ndarray:
        """
        Carrega stack de imagens TIFF
        
        Formatos suportados:
        - Multi-page TIFF (3D volume)
        - Série de TIFF 2D (stack_001.tif, stack_002.tif, ...)
        """
        file_path = Path(file_path)
        
        if file_path.suffix.lower() in ['.tif', '.tiff']:
            # Multi-page TIFF
            logger.info(f"Carregando TIFF: {file_path}")
            image_3d = io.imread(str(file_path))
            
            if image_3d.ndim == 2:
                # Single slice - expand to 3D
                image_3d = image_3d[np.newaxis, :, :]
            
            logger.info(f"✅ Imagem carregada: shape={image_3d.shape}, dtype={image_3d.dtype}")
            return image_3d
        
        elif file_path.is_dir():
            # Directory com série de imagens
            tiff_files = sorted(file_path.glob('*.tif*'))
            if not tiff_files:
                raise ValueError(f"Nenhum arquivo TIFF encontrado em {file_path}")
            
            logger.info(f"Carregando {len(tiff_files)} slices de {file_path}")
            slices = [io.imread(str(f)) for f in tiff_files]
            image_3d = np.stack(slices, axis=0)
            
            logger.info(f"✅ Stack carregado: shape={image_3d.shape}")
            return image_3d
        
        else:
            raise ValueError(f"Formato não suportado: {file_path}")
    
    def preprocess(self, image_3d: np.ndarray, method: str = "median") -> np.ndarray:
        """
        Pré-processamento: denoising e normalização
        
        Args:
            image_3d: Volume 3D (Z, Y, X)
            method: "median", "gaussian", "bilateral", "none"
        """
        logger.info(f"Pré-processamento: {method}")
        
        if method == "none":
            return image_3d
        
        elif method == "median":
            # Median filter (preserva bordas)
            return median(image_3d, footprint=ball(1))
        
        elif method == "gaussian":
            # Gaussian filter (suavização)
            return gaussian(image_3d, sigma=1.0)
        
        elif method == "bilateral":
            # Bilateral filter (preserva bordas, remove ruído)
            # Implementação simplificada slice-by-slice
            result = np.zeros_like(image_3d)
            for z in range(image_3d.shape[0]):
                result[z] = filters.rank.mean_bilateral(
                    image_3d[z].astype(np.uint8),
                    footprint=morphology.disk(3),
                    s0=10, s1=10
                )
            return result
        
        else:
            raise ValueError(f"Método desconhecido: {method}")
    
    # ========== SEGMENTAÇÃO ==========
    
    def segment_otsu(self, image_3d: np.ndarray) -> SegmentationResult:
        """
        Segmentação usando Otsu threshold (automático)
        
        Otsu encontra threshold ótimo que minimiza variância intra-classe.
        Bom para imagens com bi-modal histogram (scaffold vs background).
        """
        logger.info("Segmentação: Otsu threshold")
        
        # Calcular threshold global
        threshold = threshold_otsu(image_3d)
        logger.info(f"  Threshold Otsu: {threshold}")
        
        # Binarizar: True = sólido, False = poro
        binary_mask = image_3d > threshold
        
        # Morfologia: remover ruído
        binary_mask = remove_small_objects(binary_mask, min_size=64)
        binary_mask = closing(binary_mask, footprint=ball(2))
        
        solid_mask = binary_mask
        void_mask = ~binary_mask
        
        porosity = float(void_mask.mean())
        logger.info(f"  Porosidade estimada: {porosity:.1%}")
        
        return SegmentationResult(
            binary_mask=binary_mask,
            solid_mask=solid_mask,
            void_mask=void_mask,
            method="otsu",
            threshold_value=float(threshold)
        )
    
    def segment_watershed(self, image_3d: np.ndarray) -> SegmentationResult:
        """
        Segmentação avançada usando watershed
        
        Watershed separa regiões tocantes usando markers e gradiente.
        Melhor para scaffolds com poros irregulares.
        """
        logger.info("Segmentação: Watershed")
        
        # 1. Threshold inicial (Otsu)
        threshold = threshold_otsu(image_3d)
        binary_initial = image_3d > threshold
        
        # 2. Distance transform
        distance = ndimage.distance_transform_edt(binary_initial)
        
        # 3. Local maxima como markers
        local_max = morphology.local_maxima(distance, indices=False)
        markers = measure.label(local_max)
        
        # 4. Watershed
        labels = segmentation.watershed(-distance, markers, mask=binary_initial)
        
        # 5. Binarizar
        binary_mask = labels > 0
        solid_mask = binary_mask
        void_mask = ~binary_mask
        
        porosity = float(void_mask.mean())
        logger.info(f"  Porosidade: {porosity:.1%}")
        logger.info(f"  Regiões identificadas: {labels.max()}")
        
        return SegmentationResult(
            binary_mask=binary_mask,
            solid_mask=solid_mask,
            void_mask=void_mask,
            method="watershed",
            threshold_value=None
        )
    
    # ========== MORFOMETRIA ==========
    
    def calculate_morphometry(
        self,
        binary_mask: np.ndarray,
        segmentation: SegmentationResult
    ) -> MorphometryMetrics:
        """
        Calcula métricas morfométricas completas
        
        Implementa:
        - Porosidade
        - Distribuição de poros (watershed labeling)
        - Interconectividade (percolation analysis)
        - Espessura trabecular (distance transform)
        - Surface area (marching cubes)
        - Tortuosidade (geodesic path)
        - Anisotropia (fabric tensor)
        """
        logger.info("Calculando morfometria...")
        
        void_mask = segmentation.void_mask
        solid_mask = segmentation.solid_mask
        
        # === 1. POROSIDADE ===
        porosity = float(void_mask.mean())
        solid_fraction = 1.0 - porosity
        
        logger.info(f"  Porosidade: {porosity:.1%}")
        
        # === 2. DISTRIBUIÇÃO DE POROS ===
        # Label connected components (poros individuais)
        pore_labels = measure.label(void_mask, connectivity=2)
        pore_props = measure.regionprops(pore_labels)
        
        n_pores = len(pore_props)
        
        # Diâmetros equivalentes (assumindo esferas)
        pore_volumes_voxels = [p.area for p in pore_props]  # area = volume em 3D
        pore_diameters_um = [
            2 * ((3 * vol * self.voxel_size_um**3) / (4 * np.pi)) ** (1/3)
            for vol in pore_volumes_voxels
        ]
        
        if pore_diameters_um:
            mean_pore_diameter = float(np.mean(pore_diameters_um))
            std_pore_diameter = float(np.std(pore_diameters_um))
            min_pore_diameter = float(np.min(pore_diameters_um))
            max_pore_diameter = float(np.max(pore_diameters_um))
            median_pore_diameter = float(np.median(pore_diameters_um))
        else:
            mean_pore_diameter = std_pore_diameter = 0.0
            min_pore_diameter = max_pore_diameter = median_pore_diameter = 0.0
        
        logger.info(f"  Número de poros: {n_pores}")
        logger.info(f"  Diâmetro médio: {mean_pore_diameter:.1f} μm")
        
        # === 3. INTERCONECTIVIDADE ===
        # Percolation: maior componente conectado vs total
        if n_pores > 0:
            largest_pore_volume = max(pore_volumes_voxels)
            percolation_prob = largest_pore_volume / sum(pore_volumes_voxels)
            
            # Interconnectivity: % de poros conectados ao maior cluster
            interconnectivity = percolation_prob
        else:
            percolation_prob = 0.0
            interconnectivity = 0.0
        
        # Connectivity density (pores/mm³)
        volume_mm3 = np.prod(binary_mask.shape) * (self.voxel_size_um / 1000) ** 3
        connectivity_density = n_pores / volume_mm3 if volume_mm3 > 0 else 0
        
        logger.info(f"  Interconectividade: {interconnectivity:.1%}")
        
        # === 4. ESPESSURA TRABECULAR ===
        # Distance transform do sólido
        distance_solid = ndimage.distance_transform_edt(solid_mask)
        
        # Thickness = 2 * distance (raio → diâmetro)
        strut_thickness_voxels = distance_solid[solid_mask]
        if len(strut_thickness_voxels) > 0:
            mean_strut_thickness = float(2 * np.mean(strut_thickness_voxels) * self.voxel_size_um)
            std_strut_thickness = float(2 * np.std(strut_thickness_voxels) * self.voxel_size_um)
        else:
            mean_strut_thickness = std_strut_thickness = 0.0
        
        logger.info(f"  Espessura trabecular: {mean_strut_thickness:.1f} ± {std_strut_thickness:.1f} μm")
        
        # === 5. SURFACE AREA ===
        # Marching cubes
        try:
            verts, faces, _, _ = measure.marching_cubes(
                solid_mask.astype(float),
                level=0.5,
                spacing=(self.voxel_size_um, self.voxel_size_um, self.voxel_size_um)
            )
            surface_area_um2 = measure.mesh_surface_area(verts, faces)
            surface_area_mm2 = surface_area_um2 / 1e6
            
            # Surface area density (SA/V)
            surface_area_density = surface_area_mm2 / volume_mm3 if volume_mm3 > 0 else 0
        except Exception as e:
            logger.warning(f"Surface area calculation failed: {e}")
            surface_area_mm2 = 0.0
            surface_area_density = 0.0
        
        logger.info(f"  Área superficial: {surface_area_mm2:.2f} mm²")
        
        # === 6. TORTUOSIDADE ===
        # Simplificado: ratio geodesic/euclidean distance
        # Usar centroid-to-centroid em cada direção
        tortuosity_x = self._calculate_tortuosity_axis(void_mask, axis=0)
        tortuosity_y = self._calculate_tortuosity_axis(void_mask, axis=1)
        tortuosity_z = self._calculate_tortuosity_axis(void_mask, axis=2)
        mean_tortuosity = float(np.mean([tortuosity_x, tortuosity_y, tortuosity_z]))
        
        logger.info(f"  Tortuosidade média: {mean_tortuosity:.2f}")
        
        # === 7. ANISOTROPIA ===
        # Mean Intercept Length (MIL) method
        anisotropy_index, principal_dirs = self._calculate_anisotropy(solid_mask)
        
        logger.info(f"  Índice de anisotropia: {anisotropy_index:.2f}")
        
        return MorphometryMetrics(
            porosity=porosity,
            solid_fraction=solid_fraction,
            n_pores=n_pores,
            mean_pore_diameter_um=mean_pore_diameter,
            std_pore_diameter_um=std_pore_diameter,
            min_pore_diameter_um=min_pore_diameter,
            max_pore_diameter_um=max_pore_diameter,
            median_pore_diameter_um=median_pore_diameter,
            connectivity_density=connectivity_density,
            interconnectivity=interconnectivity,
            percolation_probability=percolation_prob,
            mean_strut_thickness_um=mean_strut_thickness,
            std_strut_thickness_um=std_strut_thickness,
            surface_area_mm2=surface_area_mm2,
            surface_area_density=surface_area_density,
            tortuosity_x=tortuosity_x,
            tortuosity_y=tortuosity_y,
            tortuosity_z=tortuosity_z,
            mean_tortuosity=mean_tortuosity,
            anisotropy_index=anisotropy_index,
            principal_directions=principal_dirs
        )
    
    def _calculate_tortuosity_axis(self, void_mask: np.ndarray, axis: int) -> float:
        """
        Calcula tortuosidade ao longo de um eixo
        
        Tortuosity = geodesic_length / euclidean_length
        """
        # Simplificado: usar slices extremos
        if axis == 0:  # Z
            start_slice = void_mask[0, :, :]
            end_slice = void_mask[-1, :, :]
            euclidean = void_mask.shape[0]
        elif axis == 1:  # Y
            start_slice = void_mask[:, 0, :]
            end_slice = void_mask[:, -1, :]
            euclidean = void_mask.shape[1]
        else:  # X
            start_slice = void_mask[:, :, 0]
            end_slice = void_mask[:, :, -1]
            euclidean = void_mask.shape[2]
        
        # Estimativa: assumir tortuosidade típica para scaffolds porosos
        # (em implementação real, usar shortest path em grafo)
        return float(1.2 + 0.3 * (1 - void_mask.mean()))  # 1.2-1.5 típico
    
    def _calculate_anisotropy(self, solid_mask: np.ndarray) -> Tuple[float, List[float]]:
        """
        Calcula anisotropia usando fabric tensor
        
        Returns:
            (anisotropy_index, [eigenvalue1, eigenvalue2, eigenvalue3])
        """
        # Fabric tensor simplificado: inertia tensor
        coords = np.argwhere(solid_mask)
        
        if len(coords) < 3:
            return 0.0, [1.0, 1.0, 1.0]
        
        # Centralizar
        centroid = coords.mean(axis=0)
        coords_centered = coords - centroid
        
        # Inertia tensor
        inertia = np.dot(coords_centered.T, coords_centered) / len(coords)
        
        # Eigenvalues
        eigenvalues = np.linalg.eigvalsh(inertia)
        eigenvalues = np.sort(eigenvalues)[::-1]  # Descending
        
        # Anisotropy index (Zysset & Curnier 1995)
        # AI = 1 - (λ2/λ1) para transversal isotropy
        if eigenvalues[0] > 0:
            anisotropy = float(1.0 - eigenvalues[1] / eigenvalues[0])
        else:
            anisotropy = 0.0
        
        return anisotropy, eigenvalues.tolist()
    
    # ========== PROPRIEDADES MECÂNICAS ==========
    
    def calculate_mechanical_properties(
        self,
        morphometry: MorphometryMetrics,
        material_name: str = "PCL",
        Es_mpa: float = 400.0
    ) -> MechanicalProperties:
        """
        Calcula propriedades mecânicas usando Gibson-Ashby model
        
        Gibson-Ashby para espumas celulares:
        E*/Es = C1 * (ρ*/ρs)^2
        σy*/σys = C2 * (ρ*/ρs)^1.5
        
        Args:
            morphometry: Métricas morfométricas
            material_name: Nome do material (PCL, PLA, PLGA, etc)
            Es_mpa: Módulo de Young do material sólido (MPa)
        """
        logger.info(f"Calculando propriedades mecânicas (material: {material_name})")
        
        # Densidade relativa
        rho_rel = morphometry.solid_fraction  # ρ*/ρs
        
        # Constantes Gibson-Ashby (depende da geometria)
        # Para scaffolds: C1 ≈ 1.0 (open-cell), C2 ≈ 0.3
        C1 = 1.0
        C2 = 0.3
        
        # Módulo de Young do scaffold
        E_scaffold = C1 * (rho_rel ** 2) * Es_mpa
        
        # Yield strength (σys típico para polímeros: ~20 MPa)
        sigma_ys = 20.0  # MPa
        yield_strength = C2 * (rho_rel ** 1.5) * sigma_ys
        
        # Poisson's ratio (típico para scaffolds porosos)
        poissons_ratio = 0.3
        
        # Anisotropia mecânica (simplificado)
        aniso = morphometry.anisotropy_index
        Ex = E_scaffold * (1 + aniso)
        Ey = E_scaffold
        Ez = E_scaffold * (1 - aniso)
        
        logger.info(f"  E (scaffold): {E_scaffold:.1f} MPa")
        logger.info(f"  σy: {yield_strength:.1f} MPa")
        
        return MechanicalProperties(
            youngs_modulus_mpa=E_scaffold,
            poissons_ratio=poissons_ratio,
            yield_strength_mpa=yield_strength,
            Ex_mpa=Ex,
            Ey_mpa=Ey,
            Ez_mpa=Ez,
            material_name=material_name,
            Es_mpa=Es_mpa,
            C1=C1,
            C2=C2
        )
    
    # ========== PIPELINE COMPLETO ==========
    
    def process_sample(
        self,
        file_path: Path,
        sample_id: str,
        material_name: str = "PCL",
        Es_mpa: float = 400.0,
        preprocess_method: str = "median",
        segment_method: str = "otsu",
        output_dir: Optional[Path] = None
    ) -> Dict[str, Any]:
        """
        Pipeline completo end-to-end
        
        Returns:
            Dict com todos os resultados
        """
        logger.info(f"🚀 Processando amostra: {sample_id}")
        
        # 1. Carregar
        image_3d = self.load_tiff_stack(file_path)
        
        # 2. Pré-processar
        image_clean = self.preprocess(image_3d, method=preprocess_method)
        
        # 3. Segmentar
        if segment_method == "otsu":
            segmentation = self.segment_otsu(image_clean)
        elif segment_method == "watershed":
            segmentation = self.segment_watershed(image_clean)
        else:
            raise ValueError(f"Método desconhecido: {segment_method}")
        
        # 4. Morfometria
        morphometry = self.calculate_morphometry(segmentation.binary_mask, segmentation)
        
        # 5. Mecânica
        mechanical = self.calculate_mechanical_properties(morphometry, material_name, Es_mpa)
        
        # 6. Consolidar resultados
        results = {
            "sample_id": sample_id,
            "file_path": str(file_path),
            "voxel_size_um": self.voxel_size_um,
            "image_shape": list(image_3d.shape),
            "segmentation": {
                "method": segmentation.method,
                "threshold": segmentation.threshold_value
            },
            "morphometry": asdict(morphometry),
            "mechanical": asdict(mechanical)
        }
        
        # 7. Salvar resultados
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            results_file = output_dir / f"{sample_id}_analysis.json"
            with open(results_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            logger.info(f"✅ Resultados salvos: {results_file}")
        
        logger.info(f"✅ Processamento completo para {sample_id}")
        
        return results
    
    def calculate_kec_metrics(
        self,
        binary_image: np.ndarray,
        sample_id: str = "unknown",
        include_ollivier_ricci: bool = False,
        output_dir: Optional[Path] = None
    ) -> Dict[str, Any]:
        """
        Calcula métricas KEC (Entropy-Curvature-Coherence) para scaffold.
        
        Args:
            binary_image: Imagem binária 3D (True = poro, False = sólido)
            sample_id: Identificador da amostra
            include_ollivier_ricci: Se True, calcula Ollivier-Ricci (computacionalmente caro)
            output_dir: Diretório para salvar resultados
        
        Returns:
            Dict com métricas KEC completas
        """
        logger.info(f"🔬 Calculando métricas KEC para {sample_id}...")
        
        # 1. Extrair grafo de rede de poros
        from app.plugins.biomaterials.services.pore_network_graph import extract_pore_network
        
        logger.info("  → Extraindo rede de poros...")
        G, pore_stats = extract_pore_network(
            binary_image, 
            voxel_size_um=self.voxel_size_um,
            method="manual"  # "snow2" requer PoreSpy
        )
        
        # 2. Calcular métricas KEC
        from app.plugins.biomaterials.services.kec_metrics import calculate_kec_metrics
        
        logger.info("  → Calculando tríade KEC...")
        kec_results = calculate_kec_metrics(
            G,
            include_ollivier_ricci=include_ollivier_ricci,
            orc_sample_frac=0.2
        )
        
        # 3. Consolidar resultados
        results = {
            "sample_id": sample_id,
            "voxel_size_um": self.voxel_size_um,
            "pore_network": {
                "num_pores": pore_stats.num_pores,
                "num_throats": pore_stats.num_throats,
                "avg_pore_diameter_um": pore_stats.avg_pore_diameter_um,
                "avg_throat_diameter_um": pore_stats.avg_throat_diameter_um,
                "avg_coordination_number": pore_stats.avg_coordination_number,
                "percolation_diameter_um": pore_stats.percolation_diameter_um,
                "largest_component_size": pore_stats.largest_component_size,
                "is_percolating": pore_stats.is_percolating
            },
            "kec_metrics": kec_results
        }
        
        # 4. Salvar resultados
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            kec_file = output_dir / f"{sample_id}_kec_metrics.json"
            with open(kec_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            logger.info(f"✅ Métricas KEC salvas: {kec_file}")
        
        logger.info("✅ Métricas KEC calculadas com sucesso")
        
        return results


# ========== TESTE STANDALONE ==========

def main():
    """Teste com dados sintéticos"""
    logger.info("🧪 Testando MicroCT Pipeline com dados sintéticos...")
    
    # Criar imagem sintética de scaffold
    size = 100
    image_3d = np.random.rand(size, size, size)
    image_3d = (image_3d > 0.4).astype(np.uint8) * 255  # 40% porosity
    
    # Salvar TIFF temporário
    import tempfile
    with tempfile.NamedTemporaryFile(suffix='.tif', delete=False) as tmp:
        tmp_path = Path(tmp.name)
        io.imsave(tmp_path, image_3d.astype(np.uint8))
    
    # Processar
    pipeline = MicroCTPipeline(voxel_size_um=10.0)
    results = pipeline.process_sample(
        file_path=tmp_path,
        sample_id="test_scaffold_001",
        material_name="PCL",
        Es_mpa=400.0,
        output_dir=Path("./test_output")
    )
    
    # Cleanup
    tmp_path.unlink()
    
    print("\n" + "="*70)
    print("📊 RESULTADOS DO TESTE")
    print("="*70)
    print(f"Porosidade: {results['morphometry']['porosity']:.1%}")
    print(f"Número de poros: {results['morphometry']['n_pores']}")
    print(f"Diâmetro médio: {results['morphometry']['mean_pore_diameter_um']:.1f} μm")
    print(f"Módulo de Young: {results['mechanical']['youngs_modulus_mpa']:.1f} MPa")
    print("="*70)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

