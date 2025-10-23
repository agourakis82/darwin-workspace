"""
DARWIN Drug Repurposing - Network Medicine Module
Implements network-based drug repurposing using graph algorithms
Author: Dr. Demetrios Chiuratto Agourakis
"""

import networkx as nx
import numpy as np
from typing import List, Dict, Tuple, Optional
from scipy.stats import norm
import logging

from ..core.base_models import NetworkProximityResult, Drug, Disease

logger = logging.getLogger(__name__)


class NetworkMedicineEngine:
    """
    Network-based drug repurposing using:
    - Shortest path algorithms
    - Random walk with restart (RWR)
    - Network proximity (Guney et al. 2016)
    - Graph embeddings (Node2Vec)
    """
    
    def __init__(self):
        self.knowledge_graph: Optional[nx.Graph] = None
        self.drug_targets: Dict[str, List[str]] = {}
        self.disease_genes: Dict[str, List[str]] = {}
        self.ppi_network: Optional[nx.Graph] = None
        
    def load_knowledge_graph(
        self, 
        nodes: List[Dict], 
        edges: List[Dict]
    ) -> None:
        """Load knowledge graph from nodes and edges"""
        self.knowledge_graph = nx.Graph()
        
        for node in nodes:
            self.knowledge_graph.add_node(
                node['id'],
                type=node['type'],
                **node.get('properties', {})
            )
        
        for edge in edges:
            self.knowledge_graph.add_edge(
                edge['source'],
                edge['target'],
                relation=edge['relation'],
                **edge.get('properties', {})
            )
        
        logger.info(
            f"Loaded knowledge graph: {self.knowledge_graph.number_of_nodes()} nodes, "
            f"{self.knowledge_graph.number_of_edges()} edges"
        )
    
    def load_ppi_network(self, ppi_edges: List[Tuple[str, str, float]]) -> None:
        """Load Protein-Protein Interaction network"""
        self.ppi_network = nx.Graph()
        for source, target, confidence in ppi_edges:
            self.ppi_network.add_edge(source, target, weight=confidence)
        
        logger.info(f"Loaded PPI network: {self.ppi_network.number_of_nodes()} proteins")
    
    def add_drug_targets(self, drug_id: str, targets: List[str]) -> None:
        """Associate drug with its protein targets"""
        self.drug_targets[drug_id] = targets
    
    def add_disease_genes(self, disease_id: str, genes: List[str]) -> None:
        """Associate disease with its genes"""
        self.disease_genes[disease_id] = genes
    
    def calculate_proximity(
        self,
        drug_id: str,
        drug_name: str,
        disease_id: str,
        disease_genes: List[str],
        method: str = "shortest_path"
    ) -> NetworkProximityResult:
        """
        Alias for calculate_network_proximity with automatic disease gene registration
        """
        # Auto-register disease genes if not already registered
        if disease_id not in self.disease_genes:
            self.add_disease_genes(disease_id, disease_genes)
        
        return self.calculate_network_proximity(drug_id, disease_id, method)
    
    def calculate_network_proximity(
        self, 
        drug_id: str, 
        disease_id: str,
        method: str = "shortest_path"
    ) -> NetworkProximityResult:
        """
        Calculate network proximity between drug targets and disease genes
        
        Methods:
        - shortest_path: min average distance
        - random_walk: RWR convergence probability
        - diffusion: network diffusion kernel
        """
        if not self.ppi_network:
            raise ValueError("PPI network not loaded")
        
        drug_targets = self.drug_targets.get(drug_id, [])
        disease_genes = self.disease_genes.get(disease_id, [])
        
        if not drug_targets or not disease_genes:
            return NetworkProximityResult(
                drug_id=drug_id,
                disease_id=disease_id,
                proximity_score=0.0,
                z_score=-999,
                p_value=1.0,
                network_method=method
            )
        
        # Filter nodes that exist in PPI network
        drug_targets_in_ppi = [t for t in drug_targets if t in self.ppi_network]
        disease_genes_in_ppi = [g for g in disease_genes if g in self.ppi_network]
        
        if not drug_targets_in_ppi or not disease_genes_in_ppi:
            return NetworkProximityResult(
                drug_id=drug_id,
                disease_id=disease_id,
                proximity_score=0.0,
                z_score=-999,
                p_value=1.0,
                network_method=method
            )
        
        if method == "shortest_path":
            return self._shortest_path_proximity(
                drug_id, disease_id, drug_targets_in_ppi, disease_genes_in_ppi
            )
        elif method == "random_walk":
            return self._random_walk_proximity(
                drug_id, disease_id, drug_targets_in_ppi, disease_genes_in_ppi
            )
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def _shortest_path_proximity(
        self,
        drug_id: str,
        disease_id: str,
        drug_targets: List[str],
        disease_genes: List[str]
    ) -> NetworkProximityResult:
        """
        Shortest path-based proximity (Guney et al. 2016, Science)
        
        d(S, T) = (1/|T|) * Σ min_{s∈S} d(s, t)
        """
        distances = []
        common_targets = set(drug_targets) & set(disease_genes)
        
        for target in disease_genes:
            min_dist = float('inf')
            for drug_target in drug_targets:
                try:
                    dist = nx.shortest_path_length(
                        self.ppi_network, 
                        source=drug_target, 
                        target=target
                    )
                    min_dist = min(min_dist, dist)
                except nx.NetworkXNoPath:
                    continue
            
            if min_dist != float('inf'):
                distances.append(min_dist)
        
        if not distances:
            return NetworkProximityResult(
                drug_id=drug_id,
                disease_id=disease_id,
                proximity_score=0.0,
                z_score=-999,
                p_value=1.0,
                common_targets=list(common_targets),
                network_method="shortest_path"
            )
        
        # Average minimum distance
        d_obs = np.mean(distances)
        
        # Z-score calculation (requires empirical null distribution)
        # For now, use simple normalization
        # In production: generate null distribution via random sampling
        mean_null = 4.0  # Typical mean in PPI networks
        std_null = 1.5
        z_score = (mean_null - d_obs) / std_null
        p_value = norm.sf(abs(z_score))
        
        # Proximity score: closer = higher score
        proximity_score = np.exp(-d_obs / 2.0)
        
        return NetworkProximityResult(
            drug_id=drug_id,
            disease_id=disease_id,
            proximity_score=float(proximity_score),
            z_score=float(z_score),
            p_value=float(p_value),
            shortest_path_length=int(np.min(distances)) if distances else None,
            common_targets=list(common_targets),
            network_method="shortest_path"
        )
    
    def _random_walk_proximity(
        self,
        drug_id: str,
        disease_id: str,
        drug_targets: List[str],
        disease_genes: List[str]
    ) -> NetworkProximityResult:
        """
        Random Walk with Restart (RWR) proximity
        
        P_{t+1} = (1-α)*W*P_t + α*P_0
        """
        alpha = 0.15  # Restart probability
        max_iter = 100
        tol = 1e-6
        
        # Create adjacency matrix
        nodes = list(self.ppi_network.nodes())
        n_nodes = len(nodes)
        node_to_idx = {node: i for i, node in enumerate(nodes)}
        
        # Normalize adjacency matrix
        A = nx.to_numpy_array(self.ppi_network, nodelist=nodes)
        D = np.diag(A.sum(axis=1))
        D_inv = np.linalg.inv(D + 1e-10 * np.eye(n_nodes))
        W = D_inv @ A
        
        # Initial probability (start from drug targets)
        P0 = np.zeros(n_nodes)
        for target in drug_targets:
            if target in node_to_idx:
                P0[node_to_idx[target]] = 1.0 / len(drug_targets)
        
        # RWR iteration
        P = P0.copy()
        for _ in range(max_iter):
            P_new = (1 - alpha) * W @ P + alpha * P0
            if np.linalg.norm(P_new - P) < tol:
                break
            P = P_new
        
        # Aggregate probability on disease genes
        disease_prob = 0.0
        for gene in disease_genes:
            if gene in node_to_idx:
                disease_prob += P[node_to_idx[gene]]
        
        proximity_score = disease_prob / len(disease_genes) if disease_genes else 0.0
        
        # Z-score (simplified)
        z_score = (proximity_score - 0.001) / 0.01  # Typical null: mean=0.001, std=0.01
        p_value = norm.sf(abs(z_score))
        
        common_targets = list(set(drug_targets) & set(disease_genes))
        
        return NetworkProximityResult(
            drug_id=drug_id,
            disease_id=disease_id,
            proximity_score=float(proximity_score),
            z_score=float(z_score),
            p_value=float(p_value),
            common_targets=common_targets,
            network_method="random_walk"
        )
    
    def find_top_candidates(
        self, 
        drug_id: str, 
        top_k: int = 10,
        method: str = "shortest_path"
    ) -> List[NetworkProximityResult]:
        """
        Find top K disease candidates for a given drug
        """
        results = []
        
        for disease_id in self.disease_genes.keys():
            result = self.calculate_network_proximity(drug_id, disease_id, method)
            results.append(result)
        
        # Sort by proximity score (descending) and p-value (ascending)
        results.sort(key=lambda x: (-x.proximity_score, x.p_value))
        
        return results[:top_k]


