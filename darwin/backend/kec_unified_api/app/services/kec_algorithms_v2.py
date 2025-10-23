"""
KEC 2.0 Algorithms - Scientific Implementation

Implementação rigorosa das métricas KEC baseada no paper de mestrado:
"Análise da Microarquitetura de Scaffolds Porosos via Métricas de Rede 
(Entropia, Curvatura e Coerência) como Preditores de Desempenho em Engenharia Tecidual"

Autor: Demetrios Chiuratto Agourakis
Data: Setembro 2025

Métricas Implementadas:
- H (Entropia): Spectral entropy (von Neumann) via Laplaciano normalizado
- K (Curvatura): Forman 2-complex + Ollivier-Ricci (amostragem)
- C (Coerência): Small-worldness (σ, ϕ)
- d_perc: Diâmetro de percolação
- σ_Q (opcional): Coerência quântica

Referências:
[1] Teschendorff & Severini (2010) - Spectral entropy
[2] Sreejith et al. (2016) - Forman curvature
[3] Baptista et al. (2024) - Ollivier-Ricci em diferenciação celular
[4] Humphries & Gurney (2008) - Small-worldness index
[5] Muldoon et al. (2016) - Small-World Propensity
[6] Ashworth et al. (2015) - Percolation diameter
[7] Palmroth et al. (2020) - MicroCT percolation
"""

import logging
import random
from typing import Dict, Tuple, Optional, List
import numpy as np
import networkx as nx

logger = logging.getLogger(__name__)

# Importações opcionais
try:
    from scipy.sparse.linalg import eigsh
    HAS_SCIPY = True
except ImportError:
    logger.warning("SciPy não disponível - usando fallbacks")
    HAS_SCIPY = False

try:
    from GraphRicciCurvature.OllivierRicci import OllivierRicci
    HAS_RICCI = True
except ImportError:
    logger.warning("GraphRicciCurvature não disponível - curvatura Ricci desabilitada")
    HAS_RICCI = False


class KEC2Algorithms:
    """
    Algoritmos KEC 2.0 com rigor científico Q1/Nature.
    
    Valores de Referência Literatura:
    - H_espectral: 1.0-1.5 bits (well-connected), 0.5-0.8 bits (bottlenecks)
    - d_perc: 40-50 μm (osso), 30-40 μm (cartilagem)
    - σ: >2 (small-world claro), >1.5 (aceitável)
    - ϕ: >0.8 (excellent), >0.6 (good)
    - Forman: <10% arestas negativas (ideal), <15% (aceitável)
    - Ricci: ⟨κ_OR⟩ ≈ 0, <10% arestas κ<0
    """
    
    @staticmethod
    def calculate_spectral_entropy(graph: nx.Graph, k_eigs: int = 64, tol: float = 1e-8) -> float:
        """
        Entropia espectral (von Neumann) via Laplaciano normalizado.
        
        Fórmula: H_spectral = -Σ pᵢ log₂(pᵢ), onde pᵢ = λᵢ/Σλᵢ
        
        Args:
            graph: NetworkX graph (non-directed)
            k_eigs: Número de autovalores para grafos grandes (usa Lanczos)
            tol: Tolerância numérica
        
        Returns:
            H em bits (base 2)
        
        Literatura:
        - Teschendorff & Severini (2010): Spectral entropy in cancer networks
        - Valores: 1.0-1.5 bits (well-connected), 0.5-0.8 bits (bottlenecks)
        
        Reference: Paper KEC 2.0 - Seção "Entropia Espectral"
        """
        n = graph.number_of_nodes()
        
        if n == 0:
            return 0.0
        
        if n == 1:
            return 0.0  # Single node has zero entropy
        
        try:
            # Laplaciano normalizado L = D^(-1/2) (D-A) D^(-1/2)
            L_norm = nx.normalized_laplacian_matrix(graph)
            
            # Calcular autovalores
            if HAS_SCIPY and n > 64:
                # Grafo grande: usar Lanczos (rápido)
                k = min(k_eigs, n - 2)
                eigenvalues = eigsh(L_norm, k=k, which='SM', return_eigenvectors=False, tol=tol)
            else:
                # Grafo pequeno: autovalores completos
                if hasattr(L_norm, "toarray"):
                    L_norm = L_norm.toarray()
                eigenvalues = np.linalg.eigvalsh(L_norm)
            
            # Normalizar para probabilidades
            eigenvalues = np.abs(eigenvalues)
            eigenvalues = eigenvalues[eigenvalues > tol]  # Remover zeros numéricos
            
            if len(eigenvalues) == 0:
                return 0.0
            
            probs = eigenvalues / np.sum(eigenvalues)
            
            # Shannon entropy H = -Σ pᵢ log₂(pᵢ)
            H = -np.sum(probs * np.log2(probs + 1e-12))
            
            logger.debug(f"Spectral entropy: H={H:.3f} bits (n={n}, λ={len(eigenvalues)})")
            
            return float(H)
            
        except Exception as e:
            logger.error(f"Erro ao calcular entropia espectral: {e}")
            return 0.0
    
    @staticmethod
    def calculate_forman_curvature(graph: nx.Graph) -> Dict[str, float]:
        """
        Curvatura de Forman 2-complex (combinatória).
        
        Fórmula: F(u,v) = deg(u) + deg(v) - 2 - 2×triangles(u,v)
        
        Args:
            graph: NetworkX graph
        
        Returns:
            Dict com estatísticas da curvatura:
            - mean_forman: Média
            - median_forman: Mediana
            - p05_forman: Percentil 5%
            - p95_forman: Percentil 95%
            - negative_fraction: Fração de arestas com F<0 (gargalos)
            - edge_curvatures: Dict {(u,v): F}
        
        Literatura:
        - Sreejith et al. (2016): Forman curvature for networks
        - Ideal: <10% arestas negativas
        - Aceitável: <15% arestas negativas
        
        Reference: Paper KEC 2.0 - Seção "Curvatura de Forman"
        """
        if graph.number_of_edges() == 0:
            return {
                "mean_forman": 0.0,
                "median_forman": 0.0,
                "p05_forman": 0.0,
                "p95_forman": 0.0,
                "negative_fraction": 0.0,
                "edge_curvatures": {}
            }
        
        curvatures = {}
        
        for u, v in graph.edges():
            deg_u = graph.degree(u)
            deg_v = graph.degree(v)
            
            # Contar triângulos compartilhados
            neighbors_u = set(graph.neighbors(u))
            neighbors_v = set(graph.neighbors(v))
            triangles = len(neighbors_u & neighbors_v)
            
            # Forman curvature: F(u,v) = deg(u) + deg(v) - 2 - 2×triangles
            F = deg_u + deg_v - 2 - 2 * triangles
            curvatures[(u, v)] = F
        
        values = list(curvatures.values())
        negative_count = sum(1 for c in values if c < 0)
        
        result = {
            "mean_forman": float(np.mean(values)),
            "median_forman": float(np.median(values)),
            "p05_forman": float(np.percentile(values, 5)),
            "p95_forman": float(np.percentile(values, 95)),
            "negative_fraction": negative_count / len(values)
            # edge_curvatures removed for JSON serialization
        }
        
        logger.debug(f"Forman curvature: mean={result['mean_forman']:.2f}, "
                    f"neg%={result['negative_fraction']*100:.1f}%")
        
        return result
    
    @staticmethod
    def calculate_ollivier_ricci_curvature(
        graph: nx.Graph, 
        sample_fraction: float = 0.2, 
        alpha: float = 0.5
    ) -> Dict[str, float]:
        """
        Curvatura de Ollivier-Ricci com amostragem de arestas.
        
        Fórmula: κ_OR(u,v) = 1 - W₁(mᵤ, mᵥ) / d(u,v)
        onde W₁ é a distância de Wasserstein entre distribuições de vizinhos
        
        Args:
            graph: NetworkX graph
            sample_fraction: Fração de arestas a amostrar (0.1-0.3 recomendado)
            alpha: Parâmetro de teleport (0.5 padrão)
        
        Returns:
            Dict com:
            - mean_ricci: Média κ_OR
            - median_ricci: Mediana
            - std_ricci: Desvio padrão
            - negative_fraction: Fração de arestas κ<0
            - sampled_edges: Número de arestas amostradas
            - total_edges: Total de arestas
        
        Literatura:
        - Baptista et al. (2024): Ricci flow em diferenciação celular
        - Ni et al. (2019): Community detection com Ricci flow
        - Ideal: ⟨κ_OR⟩ ≈ 0, <10% κ<0
        
        Reference: Paper KEC 2.0 - Seção "Curvatura de Ollivier-Ricci"
        
        Note: Computacionalmente custoso, por isso amostragem de 10-30%
        """
        if not HAS_RICCI:
            logger.warning("GraphRicciCurvature não disponível")
            return {
                "mean_ricci": 0.0,
                "median_ricci": 0.0,
                "std_ricci": 0.0,
                "negative_fraction": 0.0,
                "sampled_edges": 0,
                "total_edges": graph.number_of_edges()
            }
        
        if graph.number_of_edges() == 0:
            return {
                "mean_ricci": 0.0,
                "median_ricci": 0.0,
                "std_ricci": 0.0,
                "negative_fraction": 0.0,
                "sampled_edges": 0,
                "total_edges": 0
            }
        
        try:
            # Amostrar arestas (10-30% é suficiente)
            edges = list(graph.edges())
            n_sample = max(1, int(len(edges) * sample_fraction))
            sampled_edges = random.sample(edges, n_sample)
            
            # Criar subgrafo com arestas amostradas
            subgraph = graph.edge_subgraph(sampled_edges).copy()
            
            # Calcular Ollivier-Ricci curvature (método Sinkhorn - rápido)
            orc = OllivierRicci(subgraph, alpha=alpha, method="Sinkhorn")
            orc.compute_ricci_curvature()
            
            # Extrair curvaturas calculadas
            curv_values = []
            for e in sampled_edges:
                if 'ricciCurvature' in orc.G[e[0]][e[1]]:
                    curv_values.append(orc.G[e[0]][e[1]]['ricciCurvature'])
            
            if len(curv_values) == 0:
                logger.warning("Nenhuma curvatura Ricci calculada")
                return {
                    "mean_ricci": 0.0,
                    "median_ricci": 0.0,
                    "std_ricci": 0.0,
                    "negative_fraction": 0.0,
                    "sampled_edges": n_sample,
                    "total_edges": len(edges)
                }
            
            negative_count = sum(1 for c in curv_values if c < 0)
            
            result = {
                "mean_ricci": float(np.mean(curv_values)),
                "median_ricci": float(np.median(curv_values)),
                "std_ricci": float(np.std(curv_values)),
                "negative_fraction": negative_count / len(curv_values),
                "sampled_edges": len(curv_values),
                "total_edges": len(edges)
            }
            
            logger.debug(f"Ollivier-Ricci curvature: mean={result['mean_ricci']:.3f}, "
                        f"sampled={result['sampled_edges']}/{result['total_edges']}")
            
            return result
            
        except Exception as e:
            logger.error(f"Erro ao calcular Ollivier-Ricci curvature: {e}")
            return {
                "mean_ricci": 0.0,
                "median_ricci": 0.0,
                "std_ricci": 0.0,
                "negative_fraction": 0.0,
                "sampled_edges": 0,
                "total_edges": graph.number_of_edges()
            }
    
    @staticmethod
    def calculate_small_worldness(graph: nx.Graph, n_random: int = 3) -> Dict[str, float]:
        """
        Small-worldness: σ (Humphries & Gurney) e ϕ (Muldoon et al.).
        
        Fórmulas:
        - σ = (C/C_rand) / (L/L_rand)  [Humphries & Gurney, 2008]
        - ϕ = (C - C_rand) / (1 - C_rand)  [Muldoon et al., 2016 - simplificado]
        
        Args:
            graph: NetworkX graph
            n_random: Número de grafos aleatórios para comparação
        
        Returns:
            Dict com:
            - clustering: C do grafo
            - path_length: L do grafo
            - sigma: Índice σ
            - swp_phi: Small-World Propensity ϕ
            - is_small_world: σ > 1.0
            - coherence_quality: "excellent" | "good" | "moderate" | "poor"
        
        Literatura:
        - Humphries & Gurney (2008): Small-world index
        - Muldoon et al. (2016): Small-World Propensity
        - Ideal: σ > 2, ϕ > 0.8
        - Aceitável: σ > 1.5, ϕ > 0.6
        
        Reference: Paper KEC 2.0 - Seção "Coerência (Small-Worldness)"
        """
        n = graph.number_of_nodes()
        m = graph.number_of_edges()
        
        if n < 2 or m == 0:
            return {
                "clustering": 0.0,
                "path_length": 0.0,
                "sigma": 0.0,
                "swp_phi": 0.0,
                "is_small_world": False,
                "coherence_quality": "poor"
            }
        
        try:
            # Parâmetros do grafo real
            C = nx.average_clustering(graph)
            
            # Path length do maior componente conectado
            if nx.is_connected(graph):
                L = nx.average_shortest_path_length(graph)
            else:
                gcc = max(nx.connected_components(graph), key=len)
                subgraph = graph.subgraph(gcc)
                L = nx.average_shortest_path_length(subgraph)
            
            # Gerar grafos aleatórios equivalentes (Erdős-Rényi)
            p = 2 * m / (n * (n - 1))  # Probabilidade de aresta
            
            C_rands = []
            L_rands = []
            
            for _ in range(n_random):
                rand_graph = nx.erdos_renyi_graph(n, p)
                C_rands.append(nx.average_clustering(rand_graph))
                
                if nx.is_connected(rand_graph):
                    L_rands.append(nx.average_shortest_path_length(rand_graph))
                else:
                    # Usar maior componente
                    gcc_rand = max(nx.connected_components(rand_graph), key=len)
                    subgraph_rand = rand_graph.subgraph(gcc_rand)
                    L_rands.append(nx.average_shortest_path_length(subgraph_rand))
            
            C_rand = np.mean(C_rands)
            L_rand = np.mean(L_rands) if L_rands else L
            
            # Small-worldness index σ = (C/C_rand) / (L/L_rand)
            if C_rand > 0 and L_rand > 0:
                sigma = (C / C_rand) / (L / L_rand)
            else:
                sigma = 0.0
            
            # Small-World Propensity ϕ (simplificado)
            if C_rand < 1:
                phi = (C - C_rand) / (1 - C_rand)
                phi = max(0.0, min(1.0, phi))  # Clip [0, 1]
            else:
                phi = 0.0
            
            # Classificação de coerência
            if phi > 0.8:
                quality = "excellent"
            elif phi > 0.6:
                quality = "good"
            elif phi > 0.4:
                quality = "moderate"
            else:
                quality = "poor"
            
            result = {
                "clustering": float(C),
                "path_length": float(L),
                "sigma": float(sigma),
                "swp_phi": float(phi),
                "is_small_world": sigma > 1.0,
                "coherence_quality": quality
            }
            
            logger.debug(f"Small-worldness: σ={sigma:.2f}, ϕ={phi:.2f}, quality={quality}")
            
            return result
            
        except Exception as e:
            logger.error(f"Erro ao calcular small-worldness: {e}")
            return {
                "clustering": 0.0,
                "path_length": 0.0,
                "sigma": 0.0,
                "swp_phi": 0.0,
                "is_small_world": False,
                "coherence_quality": "poor"
            }
    
    @staticmethod
    def calculate_percolation_diameter(
        graph: nx.Graph, 
        throat_diameters: Dict[Tuple[int, int], float]
    ) -> float:
        """
        Diâmetro de percolação: maior d tal que existe caminho completo com throats ≥ d.
        
        Algoritmo:
        1. Ordenar arestas por diâmetro (decrescente)
        2. Para cada d único, criar subgrafo com arestas diameter ≥ d
        3. Verificar se subgrafo está conectado
        4. Retornar maior d que mantém conectividade
        
        Args:
            graph: NetworkX graph
            throat_diameters: Dict {(u, v): diameter_μm}
        
        Returns:
            d_perc em μm
        
        Literatura:
        - Ashworth et al. (2015): Percolation threshold para scaffolds
        - Palmroth et al. (2020): MicroCT percolation diameter
        - Osso: d_perc ≈ 40-50 μm
        - Cartilagem: d_perc ≈ 30-40 μm
        
        Reference: Paper KEC 2.0 - Seção "Diâmetro de Percolação"
        """
        if not throat_diameters or graph.number_of_nodes() == 0:
            return 0.0
        
        # Diâmetros únicos ordenados (decrescente)
        unique_diameters = sorted(set(throat_diameters.values()), reverse=True)
        
        # Binary search para encontrar d_perc
        for diameter in unique_diameters:
            # Criar subgrafo com arestas diameter ≥ d
            subgraph = nx.Graph()
            for (u, v), d in throat_diameters.items():
                if d >= diameter:
                    subgraph.add_edge(u, v)
            
            # Verificar percolação completa (conectividade)
            if subgraph.number_of_nodes() > 0 and nx.is_connected(subgraph):
                logger.debug(f"Percolation diameter: d_perc={diameter:.1f} μm")
                return diameter
        
        logger.debug("Percolation diameter: d_perc=0.0 (não percolante)")
        return 0.0
    
    @staticmethod
    def calculate_quantum_coherence(graph: nx.Graph) -> float:
        """
        Coerência quântica σ_Q via network density matrix (OPCIONAL).
        
        Fórmula: σ_Q = S(diag ρ) - S(ρ)
        onde ρ é a density matrix do grafo
        
        Args:
            graph: NetworkX graph
        
        Returns:
            σ_Q (0 = clássico, >0 = coerência quântica)
        
        Note: Experimental. Não essencial para validação Q1.
        
        Reference: Paper KEC 2.0 - Seção "Coerência Quântica (Opcional)"
        """
        n = graph.number_of_nodes()
        
        if n == 0:
            return 0.0
        
        try:
            # Adjacency matrix normalizada
            A = nx.adjacency_matrix(graph).toarray()
            degrees = np.array([graph.degree(node) for node in graph.nodes()])
            D_sqrt_inv = np.diag(1.0 / np.sqrt(degrees + 1e-10))
            
            # Network density matrix ρ = D^(-1/2) A D^(-1/2) / Tr
            rho = D_sqrt_inv @ A @ D_sqrt_inv
            trace_rho = np.trace(rho)
            if trace_rho > 0:
                rho = rho / trace_rho
            
            # Entropia von Neumann S(ρ)
            eigenvalues = np.linalg.eigvalsh(rho)
            eigenvalues = eigenvalues[eigenvalues > 1e-10]
            if len(eigenvalues) == 0:
                return 0.0
            S_rho = -np.sum(eigenvalues * np.log(eigenvalues + 1e-12))
            
            # Entropia diagonal S(diag ρ)
            diag_rho = np.diag(rho)
            diag_rho = diag_rho[diag_rho > 1e-10]
            if len(diag_rho) == 0:
                return 0.0
            S_diag = -np.sum(diag_rho * np.log(diag_rho + 1e-12))
            
            # Coerência quântica
            sigma_Q = S_diag - S_rho
            
            logger.debug(f"Quantum coherence: σ_Q={sigma_Q:.3f}")
            
            return float(sigma_Q)
            
        except Exception as e:
            logger.error(f"Erro ao calcular coerência quântica: {e}")
            return 0.0
    
    @staticmethod
    def calculate_all_kec_metrics(
        graph: nx.Graph,
        throat_diameters: Optional[Dict[Tuple[int, int], float]] = None,
        include_ricci: bool = False,
        include_quantum: bool = False
    ) -> Dict[str, any]:
        """
        Calcular TODAS as métricas KEC 2.0 de uma vez.
        
        Args:
            graph: NetworkX graph
            throat_diameters: Opcional - diâmetros das gargantas para d_perc
            include_ricci: Incluir Ollivier-Ricci (lento)
            include_quantum: Incluir coerência quântica (experimental)
        
        Returns:
            Dict completo com todas as métricas KEC
        """
        logger.info(f"Calculando métricas KEC 2.0 para grafo: n={graph.number_of_nodes()}, m={graph.number_of_edges()}")
        
        metrics = {}
        
        # 1. Entropia Espectral
        metrics["H_spectral"] = KEC2Algorithms.calculate_spectral_entropy(graph)
        
        # 2. Curvatura de Forman
        forman = KEC2Algorithms.calculate_forman_curvature(graph)
        metrics.update(forman)
        
        # 3. Small-Worldness
        sw = KEC2Algorithms.calculate_small_worldness(graph)
        metrics.update(sw)
        
        # 4. Diâmetro de Percolação (se throat_diameters disponível)
        if throat_diameters:
            metrics["d_perc"] = KEC2Algorithms.calculate_percolation_diameter(graph, throat_diameters)
        else:
            metrics["d_perc"] = 0.0
        
        # 5. Ollivier-Ricci (opcional - lento)
        if include_ricci and HAS_RICCI:
            ricci = KEC2Algorithms.calculate_ollivier_ricci_curvature(graph)
            metrics.update(ricci)
        else:
            metrics["mean_ricci"] = 0.0
            metrics["median_ricci"] = 0.0
            metrics["negative_fraction_ricci"] = 0.0
        
        # 6. Coerência Quântica (opcional - experimental)
        if include_quantum:
            metrics["sigma_Q"] = KEC2Algorithms.calculate_quantum_coherence(graph)
        else:
            metrics["sigma_Q"] = 0.0
        
        logger.info(f"KEC 2.0 metrics calculados: H={metrics['H_spectral']:.2f}, "
                   f"σ={metrics['sigma']:.2f}, ϕ={metrics['swp_phi']:.2f}")
        
        return metrics


# Exemplo de uso
if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    
    # Teste com grafo sintético
    G = nx.karate_club_graph()
    
    print("\n=== KEC 2.0 Metrics - Karate Club Graph ===\n")
    
    metrics = KEC2Algorithms.calculate_all_kec_metrics(
        G, 
        include_ricci=True,
        include_quantum=True
    )
    
    print(f"Entropia Espectral: H = {metrics['H_spectral']:.3f} bits")
    print(f"Forman Curvature: mean = {metrics['mean_forman']:.2f}, neg% = {metrics['negative_fraction']*100:.1f}%")
    print(f"Small-Worldness: σ = {metrics['sigma']:.2f}, ϕ = {metrics['swp_phi']:.2f}")
    print(f"Coherence Quality: {metrics['coherence_quality']}")
    print(f"Is Small-World: {metrics['is_small_world']}")
    
    if metrics.get("mean_ricci"):
        print(f"Ollivier-Ricci: mean = {metrics['mean_ricci']:.3f}")
    
    if metrics.get("sigma_Q"):
        print(f"Quantum Coherence: σ_Q = {metrics['sigma_Q']:.3f}")

