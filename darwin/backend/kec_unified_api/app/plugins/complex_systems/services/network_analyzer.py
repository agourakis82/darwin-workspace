"""
Complex Systems Plugin - Network Analysis Service
Implements network analysis using NetworkX and igraph
"""

import logging
import networkx as nx
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from ..models.network_models import (
    Network, NetworkNode, NetworkEdge, CentralityMeasures, CommunityStructure,
    NetworkTopology, NetworkResilience, NetworkType, NodeType, EdgeType
)

logger = logging.getLogger(__name__)


class NetworkAnalyzer:
    """Service for network analysis using NetworkX and igraph"""
    
    def __init__(self):
        self.supported_algorithms = {
            "centrality": ["degree", "betweenness", "closeness", "eigenvector", "pagerank", "hits"],
            "community": ["louvain", "girvan_newman", "label_propagation", "leiden"],
            "layout": ["spring", "circular", "random", "shell", "kamada_kawai", "force_atlas2"],
            "resilience": ["random_failure", "targeted_attack", "percolation"]
        }

    def analyze_network(self, network: Network) -> Dict[str, Any]:
        """Perform comprehensive network analysis"""
        try:
            # Convert to NetworkX graph
            G = self._network_to_nx(network)
            
            # Calculate topology metrics
            topology = self._calculate_topology(G, network)
            
            # Calculate centrality measures
            centrality = self._calculate_centrality(G, network)
            
            # Detect communities
            communities = self._detect_communities(G, network)
            
            # Analyze resilience
            resilience = self._analyze_resilience(G, network)
            
            # Check connectivity based on graph type
            is_connected = nx.is_connected(G) if not G.is_directed() else nx.is_weakly_connected(G)
            num_components = nx.number_connected_components(G) if not G.is_directed() else nx.number_weakly_connected_components(G)
            
            return {
                "topology": topology.dict(),
                "centrality": centrality.dict(),
                "communities": communities.dict(),
                "resilience": resilience.dict(),
                "graph_info": {
                    "is_connected": is_connected,
                    "is_directed": G.is_directed(),
                    "is_weighted": nx.is_weighted(G),
                    "num_components": num_components
                }
            }
            
        except Exception as e:
            logger.error(f"Error analyzing network: {e}")
            raise

    def calculate_centrality_measures(self, network: Network, 
                                    measures: List[str] = None) -> CentralityMeasures:
        """Calculate centrality measures for network nodes"""
        try:
            if measures is None:
                measures = ["degree", "betweenness", "closeness", "eigenvector", "pagerank"]
            
            G = self._network_to_nx(network)
            
            centrality_results = {}
            
            if "degree" in measures:
                centrality_results["degree_centrality"] = nx.degree_centrality(G)
            
            if "betweenness" in measures:
                centrality_results["betweenness_centrality"] = nx.betweenness_centrality(G)
            
            if "closeness" in measures:
                centrality_results["closeness_centrality"] = nx.closeness_centrality(G)
            
            if "eigenvector" in measures:
                try:
                    centrality_results["eigenvector_centrality"] = nx.eigenvector_centrality(G)
                except nx.PowerIterationFailedConvergence:
                    centrality_results["eigenvector_centrality"] = {node: 0.0 for node in G.nodes()}
            
            if "pagerank" in measures:
                centrality_results["pagerank"] = nx.pagerank(G)
            
            if "hits" in measures and G.is_directed():
                try:
                    hub_scores, authority_scores = nx.hits(G)
                    centrality_results["hub_scores"] = hub_scores
                    centrality_results["authority_scores"] = authority_scores
                except nx.PowerIterationFailedConvergence:
                    centrality_results["hub_scores"] = {node: 0.0 for node in G.nodes()}
                    centrality_results["authority_scores"] = {node: 0.0 for node in G.nodes()}
            
            return CentralityMeasures(**centrality_results)
            
        except Exception as e:
            logger.error(f"Error calculating centrality measures: {e}")
            raise

    def detect_communities(self, network: Network, algorithm: str = "louvain") -> CommunityStructure:
        """Detect communities in the network"""
        try:
            G = self._network_to_nx(network)
            
            if algorithm == "louvain":
                communities = self._louvain_communities(G)
            elif algorithm == "girvan_newman":
                communities = self._girvan_newman_communities(G)
            elif algorithm == "label_propagation":
                communities = self._label_propagation_communities(G)
            else:
                raise ValueError(f"Unsupported community detection algorithm: {algorithm}")
            
            # Calculate modularity
            modularity = nx.community.modularity(G, communities.values())
            
            # Calculate community sizes
            community_sizes = {i: len(nodes) for i, nodes in communities.items()}
            
            # Create node to community mapping
            community_assignments = {}
            for community_id, nodes in communities.items():
                for node in nodes:
                    community_assignments[node] = community_id
            
            return CommunityStructure(
                communities=communities,
                community_assignments=community_assignments,
                modularity=modularity,
                num_communities=len(communities),
                community_sizes=community_sizes,
                algorithm_used=algorithm
            )
            
        except Exception as e:
            logger.error(f"Error detecting communities: {e}")
            raise

    def analyze_network_resilience(self, network: Network, 
                                 attack_type: str = "random") -> NetworkResilience:
        """Analyze network resilience to failures and attacks"""
        try:
            G = self._network_to_nx(network)
            
            if attack_type == "random":
                robustness_random = self._random_failure_robustness(G)
                robustness_targeted = 0.0
                critical_nodes = []
                critical_edges = []
            elif attack_type == "targeted":
                robustness_random = 0.0
                robustness_targeted, critical_nodes = self._targeted_attack_robustness(G)
                critical_edges = []
            else:
                raise ValueError(f"Unsupported attack type: {attack_type}")
            
            # Calculate overall scores
            robustness_score = max(robustness_random, robustness_targeted)
            vulnerability_score = 1.0 - robustness_score if robustness_score > 0 else 0.5
            
            # Calculate percolation threshold
            percolation_threshold = self._calculate_percolation_threshold(G)
            
            return NetworkResilience(
                robustness_random=robustness_random,
                robustness_targeted=robustness_targeted,
                robustness_score=robustness_score,
                vulnerability_score=vulnerability_score,
                critical_nodes=critical_nodes,
                critical_edges=critical_edges,
                percolation_threshold=percolation_threshold,
                resilience_metrics={
                    "attack_type": attack_type,
                    "robustness": robustness_score
                }
            )
            
        except Exception as e:
            logger.error(f"Error analyzing network resilience: {e}")
            raise

    def calculate_network_topology(self, network: Network) -> NetworkTopology:
        """Calculate network topology metrics"""
        try:
            G = self._network_to_nx(network)
            
            # Basic metrics
            num_nodes = G.number_of_nodes()
            num_edges = G.number_of_edges()
            density = nx.density(G)
            average_degree = sum(dict(G.degree()).values()) / num_nodes if num_nodes > 0 else 0
            
            # Degree distribution
            degrees = [d for n, d in G.degree()]
            degree_distribution = {}
            for degree in degrees:
                degree_distribution[degree] = degree_distribution.get(degree, 0) + 1
            
            # Clustering
            clustering_coefficient = nx.transitivity(G)
            average_clustering = nx.average_clustering(G)
            transitivity = clustering_coefficient  # Same as global clustering coefficient
            
            # Connectivity
            is_connected = nx.is_connected(G) if not G.is_directed() else nx.is_weakly_connected(G)
            
            # Path length metrics (only for connected networks)
            diameter = None
            average_path_length = None
            if is_connected:
                try:
                    diameter = nx.diameter(G)
                    average_path_length = nx.average_shortest_path_length(G)
                except (nx.NetworkXError, nx.NetworkXPointlessConcept):
                    pass
            
            # Assortativity
            assortativity = None
            try:
                import warnings
                with warnings.catch_warnings():
                    warnings.filterwarnings('error', category=RuntimeWarning)
                    assortativity = nx.degree_assortativity_coefficient(G)
            except (nx.NetworkXError, ZeroDivisionError, RuntimeWarning):
                pass
            
            return NetworkTopology(
                num_nodes=num_nodes,
                num_edges=num_edges,
                density=density,
                average_degree=average_degree,
                degree_distribution=degree_distribution,
                clustering_coefficient=clustering_coefficient,
                average_clustering=average_clustering,
                transitivity=transitivity,
                diameter=diameter,
                average_path_length=average_path_length,
                is_connected=is_connected,
                assortativity=assortativity
            )
            
        except Exception as e:
            logger.error(f"Error calculating network topology: {e}")
            raise

    def _network_to_nx(self, network: Network) -> nx.Graph:
        """Convert Network model to NetworkX graph"""
        try:
            if network.directed:
                G = nx.DiGraph()
            else:
                G = nx.Graph()
            
            # Add nodes
            for node in network.nodes:
                G.add_node(node.id, **node.attributes)
            
            # Add edges
            for edge in network.edges:
                G.add_edge(edge.source, edge.target, 
                          weight=edge.weight, **edge.attributes)
            
            return G
            
        except Exception as e:
            logger.error(f"Error converting network to NetworkX: {e}")
            raise

    def _calculate_topology(self, G: nx.Graph, network: Network) -> NetworkTopology:
        """Calculate topology metrics for NetworkX graph"""
        return self.calculate_network_topology(network)

    def _calculate_centrality(self, G: nx.Graph, network: Network) -> CentralityMeasures:
        """Calculate centrality measures for NetworkX graph"""
        return self.calculate_centrality_measures(network)

    def _detect_communities(self, G: nx.Graph, network: Network) -> CommunityStructure:
        """Detect communities in NetworkX graph"""
        return self.detect_communities(network)

    def _analyze_resilience(self, G: nx.Graph, network: Network) -> NetworkResilience:
        """Analyze resilience of NetworkX graph"""
        return self.analyze_network_resilience(network)

    def _louvain_communities(self, G: nx.Graph) -> Dict[int, List[str]]:
        """Detect communities using Louvain algorithm"""
        try:
            import networkx.algorithms.community as nx_comm
            communities = nx_comm.louvain_communities(G)
            return {i: list(community) for i, community in enumerate(communities)}
        except ImportError:
            # Fallback to simple community detection
            return self._simple_communities(G)

    def _girvan_newman_communities(self, G: nx.Graph) -> Dict[int, List[str]]:
        """Detect communities using Girvan-Newman algorithm"""
        try:
            import networkx.algorithms.community as nx_comm
            communities = nx_comm.girvan_newman(G)
            # Get the first level of communities
            first_level = next(communities)
            return {i: list(community) for i, community in enumerate(first_level)}
        except (ImportError, StopIteration):
            return self._simple_communities(G)

    def _label_propagation_communities(self, G: nx.Graph) -> Dict[int, List[str]]:
        """Detect communities using label propagation"""
        try:
            import networkx.algorithms.community as nx_comm
            communities = nx_comm.label_propagation_communities(G)
            return {i: list(community) for i, community in enumerate(communities)}
        except ImportError:
            return self._simple_communities(G)

    def _simple_communities(self, G: nx.Graph) -> Dict[int, List[str]]:
        """Simple community detection based on connected components"""
        if G.is_directed():
            components = nx.weakly_connected_components(G)
        else:
            components = nx.connected_components(G)
        
        return {i: list(component) for i, component in enumerate(components)}

    def _random_failure_robustness(self, G: nx.Graph) -> float:
        """Calculate robustness to random failures"""
        try:
            # Simulate random node removal
            nodes = list(G.nodes())
            np.random.shuffle(nodes)
            
            largest_component_sizes = []
            temp_G = G.copy()
            
            for i, node in enumerate(nodes):
                temp_G.remove_node(node)
                if temp_G.number_of_nodes() == 0:
                    break
                
                if temp_G.is_directed():
                    largest_cc = max(nx.weakly_connected_components(temp_G), key=len)
                else:
                    largest_cc = max(nx.connected_components(temp_G), key=len)
                
                largest_component_sizes.append(len(largest_cc) / G.number_of_nodes())
            
            # Calculate robustness as area under the curve
            robustness = np.trapz(largest_component_sizes, dx=1.0/len(nodes))
            return robustness
            
        except Exception as e:
            logger.error(f"Error calculating random failure robustness: {e}")
            return 0.0

    def _targeted_attack_robustness(self, G: nx.Graph) -> Tuple[float, List[str]]:
        """Calculate robustness to targeted attacks"""
        try:
            # Sort nodes by degree (highest first)
            degrees = dict(G.degree())
            sorted_nodes = sorted(degrees.keys(), key=lambda x: degrees[x], reverse=True)
            
            largest_component_sizes = []
            critical_nodes = []
            temp_G = G.copy()
            
            for i, node in enumerate(sorted_nodes):
                if node not in temp_G:
                    continue
                    
                temp_G.remove_node(node)
                critical_nodes.append(node)
                
                if temp_G.number_of_nodes() == 0:
                    break
                
                if temp_G.is_directed():
                    largest_cc = max(nx.weakly_connected_components(temp_G), key=len)
                else:
                    largest_cc = max(nx.connected_components(temp_G), key=len)
                
                largest_component_sizes.append(len(largest_cc) / G.number_of_nodes())
            
            # Calculate robustness as area under the curve
            robustness = np.trapz(largest_component_sizes, dx=1.0/len(sorted_nodes))
            return robustness, critical_nodes[:10]  # Return top 10 critical nodes
            
        except Exception as e:
            logger.error(f"Error calculating targeted attack robustness: {e}")
            return 0.0, []

    def _calculate_percolation_threshold(self, G: nx.Graph) -> Optional[float]:
        """Calculate percolation threshold"""
        try:
            # Simple estimation based on average degree
            if G.number_of_nodes() == 0:
                return None
            
            average_degree = sum(dict(G.degree()).values()) / G.number_of_nodes()
            # For random networks, percolation threshold is approximately 1
            # This is a simplified calculation
            return 1.0 / average_degree if average_degree > 0 else None
            
        except Exception as e:
            logger.error(f"Error calculating percolation threshold: {e}")
            return None

    def generate_network_layout(self, network: Network, layout: str = "spring") -> Dict[str, Any]:
        """Generate network layout for visualization"""
        try:
            G = self._network_to_nx(network)
            
            if layout == "spring":
                pos = nx.spring_layout(G)
            elif layout == "circular":
                pos = nx.circular_layout(G)
            elif layout == "random":
                pos = nx.random_layout(G)
            elif layout == "shell":
                pos = nx.shell_layout(G)
            elif layout == "kamada_kawai":
                pos = nx.kamada_kawai_layout(G)
            else:
                pos = nx.spring_layout(G)  # Default fallback
            
            # Convert positions to node data
            nodes_data = []
            for node in network.nodes:
                node_pos = pos.get(node.id, (0, 0))
                nodes_data.append({
                    "id": node.id,
                    "label": node.label,
                    "x": node_pos[0],
                    "y": node_pos[1],
                    "type": node.node_type,
                    "attributes": node.attributes
                })
            
            # Convert edges to edge data
            edges_data = []
            for edge in network.edges:
                edges_data.append({
                    "source": edge.source,
                    "target": edge.target,
                    "weight": edge.weight,
                    "type": edge.edge_type,
                    "attributes": edge.attributes
                })
            
            return {
                "nodes": nodes_data,
                "edges": edges_data,
                "layout": layout,
                "metadata": {
                    "num_nodes": len(nodes_data),
                    "num_edges": len(edges_data)
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating network layout: {e}")
            raise

    def get_supported_algorithms(self) -> Dict[str, List[str]]:
        """Get list of supported algorithms"""
        return self.supported_algorithms