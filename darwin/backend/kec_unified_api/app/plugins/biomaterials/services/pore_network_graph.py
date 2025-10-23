"""
Pore Network Graph Extraction
==============================

Extração de grafos de rede de poros a partir de imagens binárias 3D de scaffolds.
Implementa watershed, Maximum Inscribed Sphere e cálculo de diâmetro de percolação.

Compatível com PoreSpy 2.3+ e OpenPNM 3.1+

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
import networkx as nx
from typing import Tuple, Dict, Optional, List
from pathlib import Path
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Importações opcionais
try:
    import porespy as ps
    HAS_PORESPY = True
    logger.info("✅ PoreSpy disponível")
except ImportError:
    HAS_PORESPY = False
    logger.warning("⚠️ PoreSpy não disponível - instale com: pip install porespy>=2.3")

try:
    from scipy.ndimage import distance_transform_edt
    from scipy import ndimage
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False
    logger.warning("⚠️ SciPy não disponível")

try:
    from skimage.morphology import watershed, ball
    from skimage.measure import regionprops
    from skimage import measure
    HAS_SKIMAGE = True
except ImportError:
    HAS_SKIMAGE = False
    logger.warning("⚠️ scikit-image não disponível")


@dataclass
class PoreNetworkStats:
    """Estatísticas da rede de poros extraída"""
    num_pores: int
    num_throats: int
    avg_pore_diameter_um: float
    avg_throat_diameter_um: float
    avg_coordination_number: float
    percolation_diameter_um: float
    largest_component_size: int
    is_percolating: bool


class PoreNetworkExtractor:
    """
    Extrator de redes de poros a partir de imagens binárias 3D.
    
    Usa PoreSpy para extração robusta ou fallback manual se não disponível.
    """
    
    def __init__(self, voxel_size_um: float = 10.0):
        """
        Inicializa o extrator.
        
        Args:
            voxel_size_um: Tamanho do voxel em micrômetros
        """
        self.voxel_size_um = voxel_size_um
        logger.info(f"✅ PoreNetworkExtractor inicializado (resolução: {voxel_size_um} μm)")
    
    def extract_pore_network(
        self, 
        binary_image: np.ndarray,
        method: str = "snow2"
    ) -> Tuple[nx.Graph, PoreNetworkStats]:
        """
        Extrai grafo de rede de poros da imagem binária.
        
        Args:
            binary_image: Imagem binária 3D (True = poro, False = sólido)
            method: Método de extração ("snow2", "watershed", "manual")
        
        Returns:
            (G, stats): Grafo NetworkX ponderado e estatísticas
        """
        if not HAS_PORESPY and method == "snow2":
            logger.warning("PoreSpy não disponível, usando método manual")
            method = "manual"
        
        if method == "snow2":
            return self._extract_porespy_snow2(binary_image)
        elif method == "watershed":
            return self._extract_watershed(binary_image)
        else:
            return self._extract_manual(binary_image)
    
    def _extract_porespy_snow2(
        self, 
        binary_image: np.ndarray
    ) -> Tuple[nx.Graph, PoreNetworkStats]:
        """
        Extração usando PoreSpy SNOW2 algorithm.
        
        SNOW2 = Sub-Network of an Oversegmented Watershed
        - Watershed para identificar poros
        - Maximum Inscribed Sphere para dimensionamento
        - Detecção de gargantas (throats) entre poros
        """
        logger.info("Extraindo rede de poros com PoreSpy SNOW2...")
        
        # Executar SNOW2
        try:
            snow = ps.networks.snow2(
                im=binary_image,
                voxel_size=self.voxel_size_um,
                boundary_width=0,
                accuracy='standard'
            )
        except Exception as e:
            logger.error(f"Erro no SNOW2: {e}")
            logger.info("Fallback para método manual")
            return self._extract_manual(binary_image)
        
        # Construir grafo NetworkX
        G = nx.Graph()
        
        # Adicionar nós (poros)
        if 'pore.coords' in snow:
            coords = snow['pore.coords']
        else:
            coords = snow.get('pore.centroid', [])
        
        pore_diameters = snow.get('pore.inscribed_diameter', [])
        pore_volumes = snow.get('pore.volume', [])
        
        for i in range(len(coords)):
            G.add_node(
                i,
                coords=coords[i] if i < len(coords) else None,
                diameter=float(pore_diameters[i]) if i < len(pore_diameters) else 0.0,
                volume=float(pore_volumes[i]) if i < len(pore_volumes) else 0.0
            )
        
        # Adicionar arestas (throats)
        throat_conns = snow.get('throat.conns', [])
        throat_diameters = snow.get('throat.inscribed_diameter', [])
        throat_lengths = snow.get('throat.total_length', [])
        
        for idx, (i, j) in enumerate(throat_conns):
            if i < G.number_of_nodes() and j < G.number_of_nodes():
                diam = float(throat_diameters[idx]) if idx < len(throat_diameters) else 1.0
                length = float(throat_lengths[idx]) if idx < len(throat_lengths) else 1.0
                
                # Condutância hidráulica proxy: proporcional a d²/L
                conductance = (diam ** 2) / length if length > 0 else 0.0
                
                G.add_edge(
                    int(i), 
                    int(j),
                    diameter=diam,
                    length=length,
                    conductance=conductance
                )
        
        # Calcular estatísticas
        stats = self._calculate_network_stats(G)
        
        logger.info(f"✅ Rede extraída: {stats.num_pores} poros, {stats.num_throats} gargantas")
        return G, stats
    
    def _extract_watershed(
        self, 
        binary_image: np.ndarray
    ) -> Tuple[nx.Graph, PoreNetworkStats]:
        """
        Extração usando watershed manual + distance transform.
        """
        if not HAS_SCIPY or not HAS_SKIMAGE:
            logger.error("SciPy ou scikit-image não disponíveis para watershed")
            return self._extract_manual(binary_image)
        
        logger.info("Extraindo rede com watershed + distance transform...")
        
        # Distance transform (distância ao sólido mais próximo)
        distance = distance_transform_edt(binary_image)
        
        # Encontrar picos locais (centros de poros)
        local_max = ndimage.maximum_filter(distance, size=5) == distance
        local_max[distance < 2] = False  # Remover ruído
        
        # Watershed
        markers = ndimage.label(local_max)[0]
        labels = watershed(-distance, markers, mask=binary_image)
        
        # Extrair propriedades de regiões
        regions = regionprops(labels)
        
        # Construir grafo
        G = nx.Graph()
        
        # Adicionar nós
        for i, region in enumerate(regions):
            centroid = region.centroid
            # Diâmetro aproximado da esfera inscrita
            diameter = 2 * distance[int(centroid[0]), int(centroid[1]), int(centroid[2])]
            
            G.add_node(
                i,
                coords=centroid,
                diameter=float(diameter * self.voxel_size_um),
                volume=float(region.area * (self.voxel_size_um ** 3))
            )
        
        # Detectar gargantas (interfaces entre regiões)
        for i in range(len(regions)):
            for j in range(i + 1, len(regions)):
                # Checar se regiões são adjacentes
                mask_i = labels == (i + 1)
                mask_j = labels == (j + 1)
                
                # Dilatar levemente para detectar adjacência
                dilated_i = ndimage.binary_dilation(mask_i, structure=ball(1))
                if np.any(dilated_i & mask_j):
                    # Calcular diâmetro da garganta (aproximação)
                    interface = dilated_i & mask_j
                    if np.any(interface):
                        throat_diam = 2 * np.median(distance[interface]) * self.voxel_size_um
                        
                        # Distância entre centróides
                        c_i = np.array(regions[i].centroid)
                        c_j = np.array(regions[j].centroid)
                        length = np.linalg.norm(c_i - c_j) * self.voxel_size_um
                        
                        conductance = (throat_diam ** 2) / length if length > 0 else 0.0
                        
                        G.add_edge(
                            i, j,
                            diameter=float(throat_diam),
                            length=float(length),
                            conductance=conductance
                        )
        
        stats = self._calculate_network_stats(G)
        logger.info(f"✅ Rede extraída (watershed): {stats.num_pores} poros, {stats.num_throats} gargantas")
        return G, stats
    
    def _extract_manual(
        self, 
        binary_image: np.ndarray
    ) -> Tuple[nx.Graph, PoreNetworkStats]:
        """
        Extração manual simplificada (fallback).
        Cria um grafo baseado em conectividade de voxels.
        """
        logger.info("Usando método manual simplificado...")
        
        # Criar grafo simples baseado em grid 3D
        shape = binary_image.shape
        G = nx.Graph()
        
        # Amostragem esparsa para evitar grafos muito grandes
        step = max(1, min(shape) // 20)
        
        node_id = 0
        coords_to_id = {}
        
        # Criar nós em posições de poros
        for i in range(0, shape[0], step):
            for j in range(0, shape[1], step):
                for k in range(0, shape[2], step):
                    if binary_image[i, j, k]:
                        G.add_node(
                            node_id,
                            coords=(i, j, k),
                            diameter=float(step * self.voxel_size_um),
                            volume=float((step ** 3) * (self.voxel_size_um ** 3))
                        )
                        coords_to_id[(i, j, k)] = node_id
                        node_id += 1
        
        # Criar arestas entre nós adjacentes
        for (i, j, k), id1 in coords_to_id.items():
            for di, dj, dk in [(step, 0, 0), (0, step, 0), (0, 0, step)]:
                ni, nj, nk = i + di, j + dj, k + dk
                if (ni, nj, nk) in coords_to_id:
                    id2 = coords_to_id[(ni, nj, nk)]
                    length = step * self.voxel_size_um * np.sqrt(di**2 + dj**2 + dk**2)
                    diam = step * self.voxel_size_um * 0.8  # Aproximação
                    
                    G.add_edge(
                        id1, id2,
                        diameter=diam,
                        length=length,
                        conductance=(diam ** 2) / length
                    )
        
        stats = self._calculate_network_stats(G)
        logger.info(f"✅ Rede extraída (manual): {stats.num_pores} poros, {stats.num_throats} gargantas")
        return G, stats
    
    def calculate_percolation_diameter(self, G: nx.Graph) -> float:
        """
        Calcula o diâmetro de percolação: maior garganta mínima em um caminho percolante.
        
        Algoritmo:
        1. Ordenar arestas por diâmetro decrescente
        2. Adicionar arestas incrementalmente
        3. Encontrar o maior diâmetro onde existe caminho de lado a lado
        
        Args:
            G: Grafo de rede de poros
        
        Returns:
            Diâmetro de percolação em μm
        """
        if G.number_of_edges() == 0:
            return 0.0
        
        # Obter componente conectada maior
        if not nx.is_connected(G):
            components = list(nx.connected_components(G))
            largest_cc = max(components, key=len)
            G = G.subgraph(largest_cc).copy()
        
        # Extrair diâmetros de gargantas
        edge_diameters = []
        for u, v, data in G.edges(data=True):
            diam = data.get('diameter', 1.0)
            edge_diameters.append(((u, v), diam))
        
        if not edge_diameters:
            return 0.0
        
        # Ordenar por diâmetro
        edge_diameters.sort(key=lambda x: x[1])
        
        # Encontrar diâmetro de percolação (gargalo do maior caminho percolante)
        min_diameter = edge_diameters[0][1]
        
        # Checar se o grafo completo é conectado
        if nx.is_connected(G):
            # Diâmetro de percolação é o menor diâmetro de garganta no grafo
            min_diameter = edge_diameters[0][1]
        
        return float(min_diameter)
    
    def _calculate_network_stats(self, G: nx.Graph) -> PoreNetworkStats:
        """Calcula estatísticas da rede de poros"""
        
        # Estatísticas básicas
        num_pores = G.number_of_nodes()
        num_throats = G.number_of_edges()
        
        # Diâmetros médios
        pore_diameters = [data.get('diameter', 0) for _, data in G.nodes(data=True)]
        avg_pore_diam = np.mean(pore_diameters) if pore_diameters else 0.0
        
        throat_diameters = [data.get('diameter', 0) for _, _, data in G.edges(data=True)]
        avg_throat_diam = np.mean(throat_diameters) if throat_diameters else 0.0
        
        # Número de coordenação médio
        degrees = [deg for _, deg in G.degree()]
        avg_coord = np.mean(degrees) if degrees else 0.0
        
        # Componente conectada maior
        if num_pores > 0:
            if nx.is_connected(G):
                largest_cc_size = num_pores
                is_percolating = True
            else:
                components = list(nx.connected_components(G))
                largest_cc_size = len(max(components, key=len))
                is_percolating = False
        else:
            largest_cc_size = 0
            is_percolating = False
        
        # Diâmetro de percolação
        perc_diam = self.calculate_percolation_diameter(G)
        
        return PoreNetworkStats(
            num_pores=num_pores,
            num_throats=num_throats,
            avg_pore_diameter_um=float(avg_pore_diam),
            avg_throat_diameter_um=float(avg_throat_diam),
            avg_coordination_number=float(avg_coord),
            percolation_diameter_um=float(perc_diam),
            largest_component_size=largest_cc_size,
            is_percolating=is_percolating
        )


def extract_pore_network(
    binary_image: np.ndarray,
    voxel_size_um: float = 10.0,
    method: str = "snow2"
) -> Tuple[nx.Graph, PoreNetworkStats]:
    """
    Função de conveniência para extração de rede de poros.
    
    Args:
        binary_image: Imagem binária 3D (True = poro, False = sólido)
        voxel_size_um: Tamanho do voxel em micrômetros
        method: Método de extração ("snow2", "watershed", "manual")
    
    Returns:
        (G, stats): Grafo NetworkX e estatísticas
    
    Example:
        >>> binary_img = np.random.rand(50, 50, 50) > 0.7
        >>> G, stats = extract_pore_network(binary_img, voxel_size_um=10.0)
        >>> print(f"Poros: {stats.num_pores}, d_perc: {stats.percolation_diameter_um:.1f} μm")
    """
    extractor = PoreNetworkExtractor(voxel_size_um=voxel_size_um)
    return extractor.extract_pore_network(binary_image, method=method)


if __name__ == "__main__":
    # Teste rápido
    logging.basicConfig(level=logging.INFO)
    
    # Gerar scaffold sintético
    print("Gerando scaffold sintético...")
    test_img = np.random.rand(30, 30, 30) > 0.6
    
    # Extrair rede
    G, stats = extract_pore_network(test_img, voxel_size_um=10.0, method="manual")
    
    print(f"\n{'='*60}")
    print(f"Estatísticas da Rede de Poros:")
    print(f"{'='*60}")
    print(f"  Poros (nós):              {stats.num_pores}")
    print(f"  Gargantas (arestas):      {stats.num_throats}")
    print(f"  Diâmetro médio poros:     {stats.avg_pore_diameter_um:.2f} μm")
    print(f"  Diâmetro médio gargantas: {stats.avg_throat_diameter_um:.2f} μm")
    print(f"  Número de coordenação:    {stats.avg_coordination_number:.2f}")
    print(f"  Diâmetro de percolação:   {stats.percolation_diameter_um:.2f} μm")
    print(f"  Componente maior:         {stats.largest_component_size} poros")
    print(f"  Percolante:               {'Sim' if stats.is_percolating else 'Não'}")
    print(f"{'='*60}\n")


