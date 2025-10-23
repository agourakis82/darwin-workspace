"""
Complex Systems Plugin - Network Analysis Router
FastAPI endpoints for network analysis and visualization
"""

import logging
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, Any, List, Optional
from ..services.network_analyzer import NetworkAnalyzer
from ..models.network_models import (
    Network, CentralityMeasures, CommunityStructure,
    NetworkTopology, NetworkResilience
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/network", tags=["Network Analysis"])

# Dependency injection
def get_network_analyzer():
    return NetworkAnalyzer()


@router.post("/analyze")
async def analyze_network(request: dict):
    """
    Perform comprehensive network analysis
    """
    try:
        analyzer = get_network_analyzer()
        analysis_results = analyzer.analyze_network(request.network)
        return analysis_results
        
    except Exception as e:
        logger.error(f"Error analyzing network: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/centrality", response_model=CentralityMeasures)
async def calculate_centrality_measures(
    network: Network,
    measures: List[str] = Query(default=["degree", "betweenness", "closeness", "eigenvector", "pagerank"])
):
    """
    Calculate centrality measures for network nodes
    """
    try:
        analyzer = get_network_analyzer()
        centrality = analyzer.calculate_centrality_measures(network, measures)
        return centrality
        
    except Exception as e:
        logger.error(f"Error calculating centrality measures: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/communities", response_model=CommunityStructure)
async def detect_communities(
    network: Network,
    algorithm: str = Query("louvain", description="Community detection algorithm")
):
    """
    Detect communities in the network
    """
    try:
        if algorithm not in ["louvain", "girvan_newman", "label_propagation"]:
            raise HTTPException(
                status_code=400,
                detail="Unsupported algorithm. Supported: louvain, girvan_newman, label_propagation"
            )
        
        analyzer = get_network_analyzer()
        communities = analyzer.detect_communities(network, algorithm)
        return communities
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error detecting communities: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/resilience", response_model=NetworkResilience)
async def analyze_network_resilience(
    network: Network,
    attack_type: str = Query("random", description="Type of attack simulation")
):
    """
    Analyze network resilience to failures and attacks
    """
    try:
        if attack_type not in ["random", "targeted"]:
            raise HTTPException(
                status_code=400,
                detail="Unsupported attack type. Supported: random, targeted"
            )
        
        analyzer = get_network_analyzer()
        resilience = analyzer.analyze_network_resilience(network, attack_type)
        return resilience
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing network resilience: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/topology", response_model=NetworkTopology)
async def calculate_network_topology(network: Network):
    """
    Calculate network topology metrics
    """
    try:
        analyzer = get_network_analyzer()
        topology = analyzer.calculate_network_topology(network)
        return topology
        
    except Exception as e:
        logger.error(f"Error calculating network topology: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Temporarily commented until NetworkVisualization model is defined
# @router.post("/visualize", response_model=NetworkVisualization)
# async def generate_network_visualization(
#     network: Network,
#     layout: str = Query("spring", description="Layout algorithm")
# ):
#     """
#     Generate network layout for visualization
#     """
#     try:
#         if layout not in ["spring", "circular", "random", "shell", "kamada_kawai"]:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Unsupported layout. Supported: spring, circular, random, shell, kamada_kawai"
#             )
#         
#         analyzer = get_network_analyzer()
#         visualization = analyzer.generate_network_layout(network, layout)
#         return visualization
#         
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error generating network visualization: {e}")
#         raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/algorithms")
async def get_supported_algorithms():
    """
    Get list of supported algorithms
    """
    try:
        analyzer = get_network_analyzer()
        algorithms = analyzer.get_supported_algorithms()
        return {
            "supported_algorithms": algorithms,
            "descriptions": {
                "centrality": {
                    "degree": "Degree centrality - number of connections",
                    "betweenness": "Betweenness centrality - shortest path intermediary",
                    "closeness": "Closeness centrality - average distance to other nodes",
                    "eigenvector": "Eigenvector centrality - influence based on connections",
                    "pagerank": "PageRank - importance based on link structure",
                    "hits": "HITS algorithm - hub and authority scores"
                },
                "community": {
                    "louvain": "Louvain algorithm - modularity optimization",
                    "girvan_newman": "Girvan-Newman algorithm - edge betweenness",
                    "label_propagation": "Label propagation - local community detection",
                    "leiden": "Leiden algorithm - improved Louvain"
                },
                "layout": {
                    "spring": "Spring layout - force-directed positioning",
                    "circular": "Circular layout - nodes in circle",
                    "random": "Random layout - random positioning",
                    "shell": "Shell layout - concentric circles",
                    "kamada_kawai": "Kamada-Kawai layout - stress minimization"
                },
                "resilience": {
                    "random_failure": "Random node removal simulation",
                    "targeted_attack": "Targeted attack on high-degree nodes",
                    "percolation": "Percolation threshold analysis"
                }
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting supported algorithms: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/compare")
async def compare_networks(
    networks: List[Network],
    comparison_metrics: List[str] = Query(default=["topology", "centrality", "communities"])
):
    """
    Compare multiple networks
    """
    try:
        if len(networks) < 2:
            raise HTTPException(
                status_code=400,
                detail="At least 2 networks are required for comparison"
            )
        
        analyzer = get_network_analyzer()
        comparison_results = []
        
        for i, network in enumerate(networks):
            network_analysis = {}
            
            if "topology" in comparison_metrics:
                topology = analyzer.calculate_network_topology(network)
                network_analysis["topology"] = topology.dict()
            
            if "centrality" in comparison_metrics:
                centrality = analyzer.calculate_centrality_measures(network)
                network_analysis["centrality"] = centrality.dict()
            
            if "communities" in comparison_metrics:
                communities = analyzer.detect_communities(network)
                network_analysis["communities"] = communities.dict()
            
            comparison_results.append({
                "network_id": i,
                "network_name": network.name,
                "analysis": network_analysis
            })
        
        # Calculate comparative metrics
        comparative_analysis = {}
        
        if "topology" in comparison_metrics:
            comparative_analysis["topology_comparison"] = {
                "densities": [r["analysis"]["topology"]["density"] for r in comparison_results],
                "average_degrees": [r["analysis"]["topology"]["average_degree"] for r in comparison_results],
                "clustering_coefficients": [r["analysis"]["topology"]["clustering_coefficient"] for r in comparison_results]
            }
        
        if "communities" in comparison_metrics:
            comparative_analysis["community_comparison"] = {
                "modularities": [r["analysis"]["communities"]["modularity"] for r in comparison_results],
                "num_communities": [r["analysis"]["communities"]["num_communities"] for r in comparison_results]
            }
        
        return {
            "network_comparisons": comparison_results,
            "comparative_analysis": comparative_analysis,
            "summary": {
                "num_networks": len(networks),
                "comparison_metrics": comparison_metrics
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error comparing networks: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/sample-networks")
async def generate_sample_networks(
    network_types: List[str] = Query(default=["erdos_renyi", "barabasi_albert", "watts_strogatz"]),
    num_nodes: int = Query(100, ge=10, le=1000),
    num_networks: int = Query(3, ge=1, le=10)
):
    """
    Generate sample networks for testing and demonstration
    """
    try:
        import networkx as nx
        from ...models.network_models import NetworkNode, NetworkEdge, NetworkType, NodeType, EdgeType
        
        sample_networks = []
        
        for i, network_type in enumerate(network_types):
            if network_type == "erdos_renyi":
                G = nx.erdos_renyi_graph(num_nodes, 0.1)
            elif network_type == "barabasi_albert":
                G = nx.barabasi_albert_graph(num_nodes, 3)
            elif network_type == "watts_strogatz":
                G = nx.watts_strogatz_graph(num_nodes, 6, 0.3)
            else:
                continue
            
            # Convert to our Network model
            nodes = []
            for node_id in G.nodes():
                nodes.append(NetworkNode(
                    id=str(node_id),
                    label=f"Node {node_id}",
                    node_type=NodeType.CUSTOM,
                    attributes={"degree": G.degree(node_id)}
                ))
            
            edges = []
            for source, target in G.edges():
                edges.append(NetworkEdge(
                    source=str(source),
                    target=str(target),
                    edge_type=EdgeType.CUSTOM,
                    weight=1.0,
                    directed=False
                ))
            
            network = Network(
                name=f"{network_type.title()} Network {i+1}",
                network_type=NetworkType.CUSTOM,
                nodes=nodes,
                edges=edges,
                directed=G.is_directed(),
                weighted=False
            )
            
            sample_networks.append(network)
        
        return {
            "sample_networks": [network.dict() for network in sample_networks],
            "network_info": [
                {
                    "name": network.name,
                    "num_nodes": len(network.nodes),
                    "num_edges": len(network.edges),
                    "network_type": network.network_type
                }
                for network in sample_networks
            ]
        }
        
    except Exception as e:
        logger.error(f"Error generating sample networks: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
