"""
KEC Metrics for Pore Networks
==============================

Implementação da tríade KEC (Entropy-Curvature-Coherence) para análise
de microarquitetura de scaffolds porosos.

Métricas:
- **Entropy (H)**: Entropia espectral (von Neumann) + Random walk entropy
- **Curvature (κ)**: Forman 2-complex + Ollivier-Ricci (amostrada)
- **Coherence (σ/ϕ)**: Small-worldness (σ de Humphries, ϕ de Muldoon)

Conforme proposta de mestrado e Adendo Metodológico Set/2025.

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
import networkx as nx
from typing import Dict, Tuple, Optional, List, Any
from dataclasses import dataclass, asdict
import random

logger = logging.getLogger(__name__)

# Importações opcionais
try:
    from scipy.sparse.linalg import eigsh
    from scipy.linalg import eigh
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False
    logger.warning("⚠️ SciPy não disponível - métricas espectrais limitadas")

try:
    from GraphRicciCurvature.OllivierRicci import OllivierRicci
    HAS_GRAPHRICCI = True
    logger.info("✅ GraphRicciCurvature disponível")
except ImportError:
    HAS_GRAPHRICCI = False
    logger.warning("⚠️ GraphRicciCurvature não disponível - instale com: pip install GraphRicciCurvature")


@dataclass
class EntropyMetrics:
    """Métricas de entropia"""
    H_spectral: float  # Von Neumann entropy (bits)
    H_random_walk: float  # Random walk entropy (bits)
    eigenvalue_stats: Dict[str, float]  # Estatísticas dos autovalores


@dataclass
class CurvatureMetrics:
    """Métricas de curvatura"""
    forman: Dict[str, float]  # Estatísticas Forman curvature
    ollivier_ricci: Optional[Dict[str, float]]  # Estatísticas Ollivier-Ricci (se disponível)
    bottleneck_edges: List[Tuple[int, int]]  # Arestas críticas (curvatura muito negativa)


@dataclass
class CoherenceMetrics:
    """Métricas de coerência"""
    sigma: float  # Small-world index (Humphries & Gurney)
    phi: float  # Small-world propensity (Muldoon et al.)
    global_efficiency: float  # Eficiência global
    modularity: float  # Modularidade (Louvain)
    clustering_coefficient: float  # Coeficiente de agrupamento médio
    avg_path_length: float  # Comprimento médio de caminho


class EntropyCalculator:
    """
    Calculadora de entropia para grafos de poros.
    
    Implementa:
    - Entropia espectral (von Neumann) via autovalores do Laplaciano normalizado
    - Random walk entropy via distribuição estacionária
    """
    
    @staticmethod
    def spectral_entropy(G: nx.Graph, k: int = 64, normalized: bool = True) -> Tuple[float, Dict]:
        """
        Calcula entropia espectral (von Neumann) do grafo.
        
        H_spectral = -Σ pᵢ log₂(pᵢ), onde pᵢ = λᵢ / Σλᵢ
        λᵢ = autovalores do Laplaciano normalizado
        
        Args:
            G: Grafo NetworkX
            k: Número de autovalores a calcular (para grafos grandes, usa Lanczos)
            normalized: Se True, retorna entropia normalizada por log₂(N)
        
        Returns:
            (entropy, stats): Entropia em bits e estatísticas dos autovalores
        """
        if not HAS_SCIPY:
            logger.error("SciPy não disponível para entropia espectral")
            return 0.0, {}
        
        if G.number_of_nodes() < 2:
            return 0.0, {"method": "trivial", "n_eigenvalues": 0}
        
        try:
            # Matriz Laplaciana normalizada
            L_norm = nx.normalized_laplacian_matrix(G).astype(float)
            n_nodes = G.number_of_nodes()
            
            # Escolher método baseado no tamanho do grafo
            if n_nodes <= k or n_nodes <= 100:
                # Grafo pequeno: calcular todos os autovalores
                eigenvalues = eigh(L_norm.toarray(), eigvals_only=True)
                method = "dense"
            else:
                # Grafo grande: usar Lanczos para k maiores autovalores
                try:
                    k_actual = min(k, n_nodes - 2)
                    eigenvalues = eigsh(
                        L_norm, 
                        k=k_actual,
                        which='LA',  # Largest Algebraic
                        return_eigenvectors=False,
                        tol=1e-8,
                        maxiter=1000
                    )
                    method = "lanczos"
                except Exception as e:
                    logger.warning(f"Lanczos falhou: {e}, usando método denso")
                    eigenvalues = eigh(L_norm.toarray(), eigvals_only=True)
                    method = "dense_fallback"
            
            # Remover autovalores numericamente zero ou negativos
            eigenvalues = eigenvalues[eigenvalues > 1e-10]
            
            if len(eigenvalues) == 0:
                return 0.0, {"method": method, "n_eigenvalues": 0, "warning": "no_positive_eigenvalues"}
            
            # Normalizar para formar distribuição de probabilidade
            p = eigenvalues / eigenvalues.sum()
            
            # Calcular entropia de Shannon
            entropy = -np.sum(p * np.log2(p + 1e-16))  # +epsilon para estabilidade numérica
            
            # Normalizar por log₂(N) se solicitado
            if normalized:
                entropy = entropy / np.log2(n_nodes)
            
            # Estatísticas dos autovalores
            stats = {
                "method": method,
                "n_eigenvalues": len(eigenvalues),
                "lambda_max": float(eigenvalues.max()),
                "lambda_min": float(eigenvalues.min()),
                "lambda_mean": float(eigenvalues.mean()),
                "lambda_std": float(eigenvalues.std()),
                "spectral_gap": float(eigenvalues[-1] - eigenvalues[-2]) if len(eigenvalues) > 1 else 0.0
            }
            
            return float(entropy), stats
            
        except Exception as e:
            logger.error(f"Erro ao calcular entropia espectral: {e}")
            return 0.0, {"error": str(e)}
    
    @staticmethod
    def random_walk_entropy(G: nx.Graph) -> float:
        """
        Calcula entropia de passeio aleatório (random walk entropy).
        
        H_rw = -Σᵢ πᵢ Σⱼ Pᵢⱼ log₂(Pᵢⱼ)
        
        onde:
        - πᵢ = distribuição estacionária (proporcional ao grau)
        - Pᵢⱼ = probabilidade de transição i → j
        
        Args:
            G: Grafo NetworkX
        
        Returns:
            Entropia de passeio aleatório em bits
        """
        if G.number_of_nodes() < 2 or G.number_of_edges() == 0:
            return 0.0
        
        try:
            # Distribuição estacionária (proporcional ao grau)
            degrees = dict(G.degree())
            total_degree = sum(degrees.values())
            
            if total_degree == 0:
                return 0.0
            
            pi = {node: deg / total_degree for node, deg in degrees.items()}
            
            # Calcular entropia
            entropy = 0.0
            
            for node in G.nodes():
                if degrees[node] == 0:
                    continue
                
                # Probabilidades de transição a partir de 'node'
                for neighbor in G.neighbors(node):
                    p_ij = 1.0 / degrees[node]  # Uniform transition to neighbors
                    entropy -= pi[node] * p_ij * np.log2(p_ij + 1e-16)
            
            return float(entropy)
            
        except Exception as e:
            logger.error(f"Erro ao calcular random walk entropy: {e}")
            return 0.0


class CurvatureCalculator:
    """
    Calculadora de curvatura discreta para grafos de poros.
    
    Implementa:
    - Forman curvature (2-complex, rápida O(|E|))
    - Ollivier-Ricci curvature (amostrada, computacionalmente cara)
    """
    
    @staticmethod
    def forman_curvature(G: nx.Graph, return_distribution: bool = False) -> Dict[str, Any]:
        """
        Calcula curvatura de Forman para todas as arestas.
        
        F(u,v) = deg(u) + deg(v) - 2 - 2·(#triângulos contendo (u,v))
        
        Args:
            G: Grafo NetworkX
            return_distribution: Se True, retorna também dict de curvaturas por aresta
        
        Returns:
            Dict com estatísticas: mean, std, min, max, p05, p95, negative_pct
        """
        if G.number_of_edges() == 0:
            return {
                "mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0,
                "p05": 0.0, "p95": 0.0, "negative_pct": 0.0,
                "n_edges": 0
            }
        
        # Pré-computar triângulos por nó
        triangles = nx.triangles(G)
        
        curvatures = {}
        
        for u, v in G.edges():
            # Número de vizinhos compartilhados (triângulos)
            shared_neighbors = len(set(G.neighbors(u)) & set(G.neighbors(v)))
            
            # Fórmula de Forman
            curvature = G.degree(u) + G.degree(v) - 2 - 2 * shared_neighbors
            curvatures[(u, v)] = curvature
        
        # Estatísticas
        curv_values = list(curvatures.values())
        
        stats = {
            "mean": float(np.mean(curv_values)),
            "std": float(np.std(curv_values)),
            "min": float(np.min(curv_values)),
            "max": float(np.max(curv_values)),
            "p05": float(np.percentile(curv_values, 5)),
            "p95": float(np.percentile(curv_values, 95)),
            "negative_pct": float(100 * np.mean([c < 0 for c in curv_values])),
            "n_edges": len(curv_values)
        }
        
        if return_distribution:
            stats["edge_curvatures"] = curvatures
        
        return stats
    
    @staticmethod
    def ollivier_ricci_sampled(
        G: nx.Graph,
        sample_frac: float = 0.2,
        alpha: float = 0.5,
        verbose: bool = False
    ) -> Optional[Dict[str, float]]:
        """
        Calcula curvatura de Ollivier-Ricci para amostra de arestas.
        
        ORC usa transporte ótimo (Wasserstein) entre vizinhanças.
        Computacionalmente caro, então amostramos 10-30% das arestas.
        
        Args:
            G: Grafo NetworkX
            sample_frac: Fração de arestas a amostrar (0.1-0.3 recomendado)
            alpha: Parâmetro de teleporte (0.0-1.0)
            verbose: Se True, mostra progresso
        
        Returns:
            Dict com estatísticas ou None se biblioteca não disponível
        """
        if not HAS_GRAPHRICCI:
            logger.warning("GraphRicciCurvature não disponível, pulando Ollivier-Ricci")
            return None
        
        if G.number_of_edges() == 0:
            return {
                "mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0,
                "p05": 0.0, "p95": 0.0, "negative_pct": 0.0,
                "n_edges_sampled": 0, "sample_fraction": 0.0
            }
        
        try:
            # Amostrar arestas
            n_sample = max(1, int(len(G.edges()) * sample_frac))
            edges_sample = random.sample(list(G.edges()), n_sample)
            
            # Criar subgrafo com arestas amostradas
            G_sample = G.edge_subgraph(edges_sample).copy()
            
            logger.info(f"Calculando Ollivier-Ricci para {n_sample} arestas...")
            
            # Computar Ollivier-Ricci
            orc = OllivierRicci(
                G_sample,
                alpha=alpha,
                verbose="INFO" if verbose else "ERROR"
            )
            orc.compute_ricci_curvature()
            
            # Extrair curvaturas
            curvatures = [
                data['ricciCurvature']
                for u, v, data in orc.G.edges(data=True)
                if 'ricciCurvature' in data
            ]
            
            if not curvatures:
                return {
                    "mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0,
                    "p05": 0.0, "p95": 0.0, "negative_pct": 0.0,
                    "n_edges_sampled": 0, "sample_fraction": sample_frac,
                    "warning": "no_curvatures_computed"
                }
            
            # Estatísticas
            stats = {
                "mean": float(np.mean(curvatures)),
                "std": float(np.std(curvatures)),
                "min": float(np.min(curvatures)),
                "max": float(np.max(curvatures)),
                "p05": float(np.percentile(curvatures, 5)),
                "p95": float(np.percentile(curvatures, 95)),
                "negative_pct": float(100 * np.mean([c < 0 for c in curvatures])),
                "n_edges_sampled": len(curvatures),
                "sample_fraction": sample_frac
            }
            
            logger.info(f"✅ Ollivier-Ricci: mean={stats['mean']:.3f}, negative%={stats['negative_pct']:.1f}%")
            return stats
            
        except Exception as e:
            logger.error(f"Erro ao calcular Ollivier-Ricci: {e}")
            return {
                "error": str(e),
                "n_edges_sampled": 0,
                "sample_fraction": sample_frac
            }
    
    @staticmethod
    def identify_bottlenecks(
        G: nx.Graph,
        curvature_threshold: float = -3.0,
        method: str = "forman"
    ) -> List[Tuple[int, int]]:
        """
        Identifica arestas gargalo (bottlenecks) com curvatura muito negativa.
        
        Args:
            G: Grafo NetworkX
            curvature_threshold: Limiar de curvatura para considerar gargalo
            method: "forman" ou "ollivier_ricci"
        
        Returns:
            Lista de arestas (u, v) identificadas como gargalos
        """
        if method == "forman":
            result = CurvatureCalculator.forman_curvature(G, return_distribution=True)
            edge_curvatures = result.get("edge_curvatures", {})
        else:
            logger.warning("Identificação de gargalos via Ollivier-Ricci não implementada (muito caro)")
            return []
        
        bottlenecks = [
            edge for edge, curv in edge_curvatures.items()
            if curv < curvature_threshold
        ]
        
        return bottlenecks


class CoherenceCalculator:
    """
    Calculadora de coerência (small-worldness) para grafos de poros.
    
    Implementa:
    - σ (small-world index de Humphries & Gurney)
    - ϕ (small-world propensity de Muldoon et al.)
    - Eficiência global
    - Modularidade (Louvain)
    """
    
    @staticmethod
    def small_world_sigma(
        G: nx.Graph,
        n_random: int = 3,
        n_lattice: int = 5
    ) -> float:
        """
        Calcula índice de small-world σ (Humphries & Gurney 2008).
        
        σ = (C/C_rand) / (L/L_rand)
        
        σ > 1: rede small-world
        σ ≈ 1: rede aleatória
        σ < 1: rede regular
        
        Args:
            G: Grafo NetworkX
            n_random: Número de grafos aleatórios para média (default: 3, otimizado)
            n_lattice: Número de grafos regulares para média (não usado em σ clássico)
        
        Returns:
            σ (small-world index)
        """
        if G.number_of_nodes() < 3 or G.number_of_edges() == 0:
            return np.nan
        
        try:
            # Usar componente conectada maior
            if not nx.is_connected(G):
                components = list(nx.connected_components(G))
                G = G.subgraph(max(components, key=len)).copy()
            
            # Métricas do grafo real
            C = nx.average_clustering(G)
            
            try:
                L = nx.average_shortest_path_length(G)
            except:
                # Grafo desconexo mesmo após filtro
                return np.nan
            
            # Gerar grafos aleatórios degree-preserving
            C_rands, L_rands = [], []
            
            for _ in range(n_random):
                try:
                    G_rand = nx.random_reference(G, connectivity=True, seed=None)
                    C_rands.append(nx.average_clustering(G_rand))
                    
                    try:
                        L_rands.append(nx.average_shortest_path_length(G_rand))
                    except:
                        continue
                except:
                    continue
            
            if not C_rands or not L_rands:
                logger.warning("Não foi possível gerar grafos aleatórios válidos")
                return np.nan
            
            C_rand = np.mean(C_rands)
            L_rand = np.mean(L_rands)
            
            if C_rand == 0 or L_rand == 0:
                return np.nan
            
            # Calcular σ
            sigma = (C / C_rand) / (L / L_rand)
            
            return float(sigma)
            
        except Exception as e:
            logger.error(f"Erro ao calcular small-world σ: {e}")
            return np.nan
    
    @staticmethod
    def small_world_propensity(G: nx.Graph) -> float:
        """
        Calcula small-world propensity ϕ (Muldoon et al. 2016).
        
        ϕ ∈ [0, 1]: normalizada, menos sensível à densidade que σ
        
        Args:
            G: Grafo NetworkX
        
        Returns:
            ϕ (small-world propensity)
        """
        # Implementação simplificada (versão completa requer lattice comparisons)
        # Usamos aproximação via σ
        sigma = CoherenceCalculator.small_world_sigma(G, n_random=5)
        
        if np.isnan(sigma):
            return 0.0
        
        # Mapear σ para [0, 1]
        # σ > 3 ≈ ϕ = 1 (strong small-world)
        # σ ≈ 1 ≈ ϕ = 0.5 (random)
        # σ < 0.5 ≈ ϕ = 0 (regular)
        
        if sigma >= 3:
            phi = 1.0
        elif sigma >= 1:
            phi = 0.5 + 0.25 * (sigma - 1)
        else:
            phi = 0.5 * sigma
        
        return float(np.clip(phi, 0, 1))
    
    @staticmethod
    def global_efficiency(G: nx.Graph) -> float:
        """
        Calcula eficiência global do grafo.
        
        E_global = (1 / (N(N-1))) Σᵢ≠ⱼ (1 / d(i,j))
        
        Args:
            G: Grafo NetworkX
        
        Returns:
            Eficiência global [0, 1]
        """
        try:
            return float(nx.global_efficiency(G))
        except Exception as e:
            logger.error(f"Erro ao calcular eficiência global: {e}")
            return 0.0
    
    @staticmethod
    def modularity(G: nx.Graph, resolution: float = 1.0) -> float:
        """
        Calcula modularidade usando algoritmo de Louvain.
        
        Q ∈ [-0.5, 1]: modularidade da partição em comunidades
        Q > 0.3: estrutura modular clara
        
        Args:
            G: Grafo NetworkX
            resolution: Parâmetro de resolução do Louvain
        
        Returns:
            Modularidade Q
        """
        try:
            communities = nx.community.louvain_communities(G, resolution=resolution, seed=42)
            Q = nx.community.modularity(G, communities)
            return float(Q)
        except Exception as e:
            logger.error(f"Erro ao calcular modularidade: {e}")
            return 0.0


def calculate_kec_metrics(
    G: nx.Graph,
    include_ollivier_ricci: bool = True,
    orc_sample_frac: float = 0.2
) -> Dict[str, Any]:
    """
    Calcula todas as métricas KEC para um grafo de poros.
    
    Args:
        G: Grafo NetworkX de rede de poros
        include_ollivier_ricci: Se True, calcula Ollivier-Ricci (caro)
        orc_sample_frac: Fração de arestas para amostrar em ORC
    
    Returns:
        Dict com todas as métricas KEC organizadas
    
    Example:
        >>> G = nx.karate_club_graph()
        >>> kec = calculate_kec_metrics(G)
        >>> print(f"Entropia: {kec['entropy']['H_spectral']:.2f} bits")
        >>> print(f"Small-world σ: {kec['coherence']['sigma']:.2f}")
    """
    logger.info(f"Calculando métricas KEC para grafo com {G.number_of_nodes()} nós, {G.number_of_edges()} arestas")
    
    results = {}
    
    # 1. ENTROPY
    logger.info("Calculando entropia...")
    H_spectral, eigen_stats = EntropyCalculator.spectral_entropy(G)
    H_rw = EntropyCalculator.random_walk_entropy(G)
    
    results['entropy'] = {
        'H_spectral': H_spectral,
        'H_random_walk': H_rw,
        'eigenvalue_stats': eigen_stats
    }
    
    # 2. CURVATURE
    logger.info("Calculando curvatura...")
    forman_stats = CurvatureCalculator.forman_curvature(G)
    
    orc_stats = None
    if include_ollivier_ricci and HAS_GRAPHRICCI:
        orc_stats = CurvatureCalculator.ollivier_ricci_sampled(G, sample_frac=orc_sample_frac)
    
    bottlenecks = CurvatureCalculator.identify_bottlenecks(G, curvature_threshold=-3.0)
    
    results['curvature'] = {
        'forman': forman_stats,
        'ollivier_ricci': orc_stats,
        'bottleneck_edges': [(int(u), int(v)) for u, v in bottlenecks[:10]]  # Top 10
    }
    
    # 3. COHERENCE
    logger.info("Calculando coerência...")
    sigma = CoherenceCalculator.small_world_sigma(G, n_random=10)
    phi = CoherenceCalculator.small_world_propensity(G)
    efficiency = CoherenceCalculator.global_efficiency(G)
    Q = CoherenceCalculator.modularity(G)
    
    # Métricas auxiliares
    clustering = nx.average_clustering(G) if G.number_of_nodes() > 0 else 0.0
    
    try:
        if nx.is_connected(G):
            avg_path_len = nx.average_shortest_path_length(G)
        else:
            components = list(nx.connected_components(G))
            largest_cc = max(components, key=len)
            avg_path_len = nx.average_shortest_path_length(G.subgraph(largest_cc))
    except:
        avg_path_len = np.nan
    
    results['coherence'] = {
        'sigma': sigma,
        'phi': phi,
        'global_efficiency': efficiency,
        'modularity': Q,
        'clustering_coefficient': float(clustering),
        'avg_path_length': float(avg_path_len) if not np.isnan(avg_path_len) else None
    }
    
    logger.info("✅ Métricas KEC calculadas com sucesso")
    return results


if __name__ == "__main__":
    # Teste rápido com grafos conhecidos
    logging.basicConfig(level=logging.INFO)
    
    print("\n" + "="*70)
    print("TESTE KEC METRICS - Grafos Sintéticos")
    print("="*70 + "\n")
    
    # 1. Lattice 3D (esperado: H médio, K~0, σ>1)
    print("1. LATTICE 3D (10x10x10)")
    print("-" * 70)
    G_lattice = nx.grid_graph(dim=[10, 10, 10])
    kec_lattice = calculate_kec_metrics(G_lattice, include_ollivier_ricci=False)
    print(f"  H_spectral:     {kec_lattice['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec_lattice['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec_lattice['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec_lattice['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec_lattice['coherence']['phi']:.3f}")
    
    # 2. Random graph (esperado: H alto, K negativo, σ~1)
    print("\n2. RANDOM GRAPH (Erdős-Rényi, n=100, p=0.05)")
    print("-" * 70)
    G_random = nx.erdos_renyi_graph(100, 0.05, seed=42)
    kec_random = calculate_kec_metrics(G_random, include_ollivier_ricci=False)
    print(f"  H_spectral:     {kec_random['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec_random['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec_random['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec_random['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec_random['coherence']['phi']:.3f}")
    
    # 3. Small-world (esperado: H alto, K>0, σ>>1)
    print("\n3. SMALL-WORLD (Watts-Strogatz, n=100, k=6, p=0.3)")
    print("-" * 70)
    G_sw = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)
    kec_sw = calculate_kec_metrics(G_sw, include_ollivier_ricci=False)
    print(f"  H_spectral:     {kec_sw['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec_sw['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec_sw['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec_sw['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec_sw['coherence']['phi']:.3f}")
    
    print("\n" + "="*70)
    print("INTERPRETAÇÃO:")
    print("="*70)
    print("  • Lattice: estrutura regular, σ moderado")
    print("  • Random: entropia alta, σ≈1 (não small-world)")
    print("  • Small-world: entropia alta + σ>>1 (ideal para scaffolds!)")
    print("="*70 + "\n")


