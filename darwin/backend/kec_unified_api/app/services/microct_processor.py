"""
MicroCT Image Processor

Pipeline completo para processar imagens de microtomografia computadorizada (μCT)
e extrair grafos de poros para análise KEC.

Pipeline:
1. Leitura de imagem 3D (TIFF, DICOM, NPY)
2. Filtro de ruído (bilateral/gaussiano)
3. Segmentação (Otsu/adaptativa)
4. Abertura morfológica (remoção de ruído)
5. SNOW partitioning (watershed + distance transform)
6. Extração de network (poros + gargantas)
7. Conversão para NetworkX graph

Baseado em:
- PoreSpy: Python toolkit for porous media analysis
- OpenPNM: Pore Network Modeling
- Palmroth et al. (2020): MicroCT scaffold evaluation

Autor: Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
import networkx as nx
from typing import Dict, Tuple, Optional, Any
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

# Importações opcionais
try:
    import porespy as ps
    HAS_PORESPY = True
except ImportError:
    logger.warning("PoreSpy não disponível - processamento MicroCT desabilitado")
    HAS_PORESPY = False

try:
    from skimage import io, filters, morphology
    from skimage.filters import threshold_otsu
    HAS_SKIMAGE = True
except ImportError:
    logger.warning("scikit-image não disponível")
    HAS_SKIMAGE = False


@dataclass
class MicroCTData:
    """Dados de MicroCT processados"""
    image_3d: np.ndarray
    binary: np.ndarray
    regions: np.ndarray
    voxel_size_um: float
    dimensions_um: Tuple[float, float, float]
    porosity: float
    metadata: Dict[str, Any]


@dataclass
class PoreNetworkData:
    """Rede de poros extraída"""
    graph: nx.Graph
    pore_volumes: Dict[int, float]
    pore_diameters: Dict[int, float]
    throat_diameters: Dict[Tuple[int, int], float]
    throat_lengths: Dict[Tuple[int, int], float]
    n_pores: int
    n_throats: int
    connectivity: float


class MicroCTProcessor:
    """
    Processador completo de imagens MicroCT para análise KEC.
    
    Métodos:
    - load_image: Carregar imagem de arquivo
    - generate_synthetic: Gerar imagem sintética para testes
    - process_image: Pipeline completo de processamento
    - extract_pore_network: Extrair grafo de poros
    """
    
    def __init__(self, voxel_size_um: float = 10.0):
        """
        Args:
            voxel_size_um: Tamanho do voxel em micrometros (default: 10 μm)
        """
        self.voxel_size_um = voxel_size_um
        
        if not HAS_PORESPY:
            logger.error("PoreSpy é necessário para processamento MicroCT")
        
        if not HAS_SKIMAGE:
            logger.error("scikit-image é necessário para processamento de imagens")
    
    def load_image(self, file_path: str) -> np.ndarray:
        """
        Carregar imagem 3D de arquivo.
        
        Suporta:
        - TIFF stack (.tif, .tiff)
        - NumPy array (.npy, .npz)
        - DICOM (via pydicom - futuro)
        
        Args:
            file_path: Caminho para arquivo
        
        Returns:
            Array 3D (Z, Y, X)
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        logger.info(f"Carregando imagem MicroCT: {file_path}")
        
        if path.suffix.lower() in ['.npy']:
            image = np.load(file_path)
        elif path.suffix.lower() in ['.npz']:
            data = np.load(file_path)
            image = data['image'] if 'image' in data else data[data.files[0]]
        elif path.suffix.lower() in ['.tif', '.tiff']:
            if HAS_SKIMAGE:
                image = io.imread(file_path)
            else:
                raise ImportError("scikit-image necessário para ler TIFF")
        else:
            raise ValueError(f"Formato não suportado: {path.suffix}")
        
        logger.info(f"Imagem carregada: shape={image.shape}, dtype={image.dtype}")
        
        return image
    
    def generate_synthetic_scaffold(
        self, 
        size: Tuple[int, int, int] = (100, 100, 100),
        porosity: float = 0.7,
        structure_type: str = "blobs"
    ) -> np.ndarray:
        """
        Gerar scaffold sintético para testes.
        
        Args:
            size: Dimensões (Z, Y, X)
            porosity: Porosidade alvo (0-1)
            structure_type: "blobs" | "cylinders" | "lattice"
        
        Returns:
            Array 3D binário (1=poro, 0=sólido)
        """
        if not HAS_PORESPY:
            raise ImportError("PoreSpy necessário para gerar scaffolds sintéticos")
        
        logger.info(f"Gerando scaffold sintético: {structure_type}, ε={porosity:.2f}")
        
        if structure_type == "blobs":
            # Estrutura aleatória com blobs
            image = ps.generators.blobs(shape=size, porosity=porosity, blobiness=2)
        
        elif structure_type == "cylinders":
            # Canais cilíndricos
            image = ps.generators.cylinders(shape=size, radius=5, ncylinders=20)
        
        elif structure_type == "lattice":
            # Lattice regular
            image = ps.generators.lattice_spheres(shape=size, radius=3, spacing=15)
        
        else:
            raise ValueError(f"Tipo não suportado: {structure_type}")
        
        actual_porosity = np.sum(image) / image.size
        logger.info(f"Scaffold gerado: ε_real={actual_porosity:.3f}")
        
        return image
    
    def process_image(
        self, 
        image_3d: np.ndarray,
        filter_sigma: float = 1.0,
        threshold_method: str = "otsu"
    ) -> MicroCTData:
        """
        Pipeline completo de processamento de imagem MicroCT.
        
        Steps:
        1. Normalização
        2. Filtro de ruído (Gaussiano)
        3. Segmentação (Otsu/adaptativo)
        4. Abertura morfológica
        5. Cálculo de porosidade
        
        Args:
            image_3d: Imagem 3D (Z, Y, X)
            filter_sigma: Sigma do filtro Gaussiano
            threshold_method: "otsu" | "adaptive"
        
        Returns:
            MicroCTData com imagem processada
        """
        if not HAS_SKIMAGE:
            raise ImportError("scikit-image necessário")
        
        logger.info(f"Processando imagem MicroCT: shape={image_3d.shape}")
        
        # 1. Normalizar para 0-1
        if image_3d.dtype != bool:
            image_norm = (image_3d - image_3d.min()) / (image_3d.max() - image_3d.min() + 1e-10)
        else:
            image_norm = image_3d.astype(float)
        
        # 2. Filtro Gaussiano (reduz ruído, preserva estrutura)
        if filter_sigma > 0 and image_3d.dtype != bool:
            logger.debug(f"Aplicando filtro Gaussiano: σ={filter_sigma}")
            image_filtered = filters.gaussian(image_norm, sigma=filter_sigma, preserve_range=True)
        else:
            image_filtered = image_norm
        
        # 3. Segmentação
        if image_3d.dtype == bool:
            binary = image_3d
            logger.debug("Imagem já é binária")
        else:
            if threshold_method == "otsu":
                threshold = threshold_otsu(image_filtered)
                binary = image_filtered > threshold
                logger.debug(f"Threshold Otsu: {threshold:.3f}")
            else:
                # Threshold adaptativo (média local)
                binary = image_filtered > 0.5
                logger.debug("Threshold fixo: 0.5")
        
        # 4. Abertura morfológica (remove pequenos artefatos)
        binary = morphology.binary_opening(binary, footprint=morphology.ball(1))
        
        # 5. Calcular porosidade
        porosity = np.sum(binary) / binary.size
        
        # 6. Dimensões físicas
        dimensions_um = tuple(d * self.voxel_size_um for d in image_3d.shape)
        
        logger.info(f"Processamento completo: ε={porosity:.3f}, dim={dimensions_um} μm")
        
        return MicroCTData(
            image_3d=image_3d,
            binary=binary,
            regions=np.zeros_like(binary, dtype=int),  # Será preenchido no SNOW
            voxel_size_um=self.voxel_size_um,
            dimensions_um=dimensions_um,
            porosity=porosity,
            metadata={
                "filter_sigma": filter_sigma,
                "threshold_method": threshold_method,
                "shape": image_3d.shape
            }
        )
    
    def extract_pore_network(
        self, 
        microct_data: MicroCTData,
        r_max: int = 4
    ) -> PoreNetworkData:
        """
        Extrair rede de poros via SNOW partitioning.
        
        SNOW (Sub-Network of Oversegmented Watershed):
        1. Distance transform
        2. Peak finding
        3. Watershed segmentation
        4. Region labeling
        5. Network extraction
        
        Args:
            microct_data: Dados processados do MicroCT
            r_max: Raio máximo para SNOW (em voxels)
        
        Returns:
            PoreNetworkData com grafo NetworkX
        
        Reference:
        - Gostick et al. (2019): PoreSpy toolkit
        - Palmroth et al. (2020): MicroCT scaffold evaluation
        """
        if not HAS_PORESPY:
            raise ImportError("PoreSpy necessário para extração de rede")
        
        logger.info("Extraindo rede de poros via SNOW partitioning...")
        
        # 1. SNOW partitioning
        snow_output = ps.filters.snow_partitioning(
            microct_data.binary, 
            r_max=r_max
        )
        
        # Snow retorna NamedTuple ou dict dependendo da versão
        if hasattr(snow_output, 'regions'):
            regions = snow_output.regions
        else:
            # Versão antiga retorna apenas o array
            regions = snow_output
        microct_data.regions = regions
        
        n_pores = len(np.unique(regions)) - 1  # -1 para excluir background (0)
        logger.info(f"SNOW: {n_pores} poros identificados")
        
        # 2. Extrair network
        net = ps.networks.regions_to_network(
            regions, 
            voxel_size=microct_data.voxel_size_um
        )
        
        # 3. Converter para NetworkX
        graph = self._porespy_to_networkx(net, microct_data.voxel_size_um)
        
        # 4. Extrair propriedades
        pore_volumes = {}
        pore_diameters = {}
        throat_diameters = {}
        throat_lengths = {}
        
        for node in graph.nodes():
            pore_volumes[node] = graph.nodes[node].get('volume', 0.0)
            pore_diameters[node] = graph.nodes[node].get('diameter', 0.0)
        
        for u, v in graph.edges():
            edge_data = graph.edges[u, v]
            throat_diameters[(u, v)] = edge_data.get('diameter', 0.0)
            throat_lengths[(u, v)] = edge_data.get('length', 0.0)
        
        # 5. Calcular conectividade média
        connectivity = np.mean([graph.degree(n) for n in graph.nodes()]) if graph.number_of_nodes() > 0 else 0.0
        
        logger.info(f"Rede extraída: {graph.number_of_nodes()} poros, "
                   f"{graph.number_of_edges()} gargantas, ⟨k⟩={connectivity:.2f}")
        
        return PoreNetworkData(
            graph=graph,
            pore_volumes=pore_volumes,
            pore_diameters=pore_diameters,
            throat_diameters=throat_diameters,
            throat_lengths=throat_lengths,
            n_pores=graph.number_of_nodes(),
            n_throats=graph.number_of_edges(),
            connectivity=connectivity
        )
    
    def _porespy_to_networkx(
        self, 
        net: Any, 
        voxel_size: float
    ) -> nx.Graph:
        """
        Converter PoreSpy network para NetworkX graph.
        
        Args:
            net: PoreSpy network object
            voxel_size: Tamanho do voxel em μm
        
        Returns:
            NetworkX Graph com pesos
        """
        G = nx.Graph()
        
        # Adicionar nós (poros)
        n_pores = len(net.get('pore.coords', []))
        for i in range(n_pores):
            G.add_node(
                i,
                volume=float(net.get('pore.volume', [0])[i]) if 'pore.volume' in net else 0.0,
                diameter=float(net.get('pore.diameter', [0])[i]) if 'pore.diameter' in net else 0.0,
                coords=net.get('pore.coords', [[0,0,0]])[i] if 'pore.coords' in net else [0,0,0]
            )
        
        # Adicionar arestas (gargantas)
        if 'throat.conns' in net:
            for i, (p1, p2) in enumerate(net['throat.conns']):
                throat_diam = float(net.get('throat.diameter', [0])[i]) if 'throat.diameter' in net else 0.0
                throat_len = float(net.get('throat.length', [voxel_size])[i]) if 'throat.length' in net else voxel_size
                
                G.add_edge(
                    int(p1), 
                    int(p2),
                    diameter=throat_diam,
                    length=throat_len,
                    conductance=throat_diam**2 / throat_len if throat_len > 0 else 0.0
                )
        
        logger.debug(f"NetworkX graph criado: n={G.number_of_nodes()}, m={G.number_of_edges()}")
        
        return G
    
    def process_pipeline_complete(
        self,
        image_3d: np.ndarray,
        filter_sigma: float = 1.0,
        r_max: int = 4
    ) -> Tuple[MicroCTData, PoreNetworkData]:
        """
        Pipeline completo end-to-end.
        
        MicroCT Image → Processamento → Rede de Poros
        
        Args:
            image_3d: Imagem 3D
            filter_sigma: Sigma do filtro
            r_max: Raio máximo SNOW
        
        Returns:
            (MicroCTData, PoreNetworkData)
        """
        logger.info("="*80)
        logger.info("PIPELINE COMPLETO: MicroCT → Grafo de Poros")
        logger.info("="*80)
        
        # Step 1: Processar imagem
        microct_data = self.process_image(image_3d, filter_sigma=filter_sigma)
        
        # Step 2: Extrair rede de poros
        pore_network = self.extract_pore_network(microct_data, r_max=r_max)
        
        logger.info("="*80)
        logger.info(f"Pipeline completo: ε={microct_data.porosity:.3f}, "
                   f"{pore_network.n_pores} poros, {pore_network.n_throats} gargantas")
        logger.info("="*80)
        
        return microct_data, pore_network


# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("\n=== MicroCT Processor - Teste com Scaffold Sintético ===\n")
    
    # 1. Criar processador
    processor = MicroCTProcessor(voxel_size_um=10.0)
    
    # 2. Gerar scaffold sintético
    scaffold_image = processor.generate_synthetic_scaffold(
        size=(80, 80, 80),
        porosity=0.7,
        structure_type="blobs"
    )
    
    # 3. Pipeline completo
    microct_data, pore_network = processor.process_pipeline_complete(
        scaffold_image,
        filter_sigma=0.5,
        r_max=4
    )
    
    # 4. Exibir resultados
    print(f"\nResultados:")
    print(f"  Porosidade: {microct_data.porosity:.3f}")
    print(f"  Poros: {pore_network.n_pores}")
    print(f"  Gargantas: {pore_network.n_throats}")
    print(f"  Conectividade média: {pore_network.connectivity:.2f}")
    print(f"  Diâmetro médio dos poros: {np.mean(list(pore_network.pore_diameters.values())):.1f} μm")
    print(f"  Diâmetro médio das gargantas: {np.mean(list(pore_network.throat_diameters.values())):.1f} μm")

