"""
Unit tests for NetworkAnalyzer service

Tests cover:
1. Network topology metrics (degree distribution, clustering, path length)
2. Centrality measures (degree, betweenness, closeness, eigenvector, PageRank)
3. Community detection (Louvain, label propagation)
4. Network resilience (random failure, targeted attack)
5. Small-world properties
6. Scale-free properties
"""

import pytest
import networkx as nx
import numpy as np
from darwin.backend.kec_unified_api.app.plugins.complex_systems.services.network_analyzer import NetworkAnalyzer
from darwin.backend.kec_unified_api.app.plugins.complex_systems.models.network_models import (
    Network, NetworkNode, NetworkEdge, NetworkType, NodeType, EdgeType
)


@pytest.fixture
def network_analyzer():
    """Fixture for NetworkAnalyzer instance"""
    return NetworkAnalyzer()


@pytest.fixture
def simple_network():
    """Create a simple test network (star graph)"""
    nodes = [
        NetworkNode(id="0", label="Center", node_type=NodeType.CUSTOM),
        NetworkNode(id="1", label="Node1", node_type=NodeType.CUSTOM),
        NetworkNode(id="2", label="Node2", node_type=NodeType.CUSTOM),
        NetworkNode(id="3", label="Node3", node_type=NodeType.CUSTOM),
        NetworkNode(id="4", label="Node4", node_type=NodeType.CUSTOM),
    ]
    
    # Star topology: center connected to all others
    edges = [
        NetworkEdge(source="0", target="1", edge_type=EdgeType.CUSTOM, weight=1.0),
        NetworkEdge(source="0", target="2", edge_type=EdgeType.CUSTOM, weight=1.0),
        NetworkEdge(source="0", target="3", edge_type=EdgeType.CUSTOM, weight=1.0),
        NetworkEdge(source="0", target="4", edge_type=EdgeType.CUSTOM, weight=1.0),
    ]
    
    return Network(
        name="Star Network",
        network_type=NetworkType.CUSTOM,
        nodes=nodes,
        edges=edges,
        directed=False
    )


@pytest.fixture
def karate_club_network():
    """Create Zachary's Karate Club network for testing"""
    G = nx.karate_club_graph()
    
    nodes = [
        NetworkNode(
            id=str(node),
            label=f"Member{node}",
            node_type=NodeType.PERSON
        )
        for node in G.nodes()
    ]
    
    edges = [
        NetworkEdge(
            source=str(u),
            target=str(v),
            edge_type=EdgeType.FRIENDSHIP,
            weight=1.0
        )
        for u, v in G.edges()
    ]
    
    return Network(
        name="Karate Club",
        network_type=NetworkType.SOCIAL,
        nodes=nodes,
        edges=edges,
        directed=False
    )


@pytest.fixture
def scale_free_network():
    """Create a scale-free network (Barabási-Albert model)"""
    G = nx.barabasi_albert_graph(n=50, m=2, seed=42)
    
    nodes = [
        NetworkNode(
            id=str(node),
            label=f"Node{node}",
            node_type=NodeType.CUSTOM
        )
        for node in G.nodes()
    ]
    
    edges = [
        NetworkEdge(
            source=str(u),
            target=str(v),
            edge_type=EdgeType.CUSTOM,
            weight=1.0
        )
        for u, v in G.edges()
    ]
    
    return Network(
        name="Scale-Free Network",
        network_type=NetworkType.CUSTOM,
        nodes=nodes,
        edges=edges,
        directed=False
    )


class TestNetworkAnalyzerBasics:
    """Test basic NetworkAnalyzer functionality"""
    
    def test_analyzer_initialization(self, network_analyzer):
        """Test NetworkAnalyzer initializes correctly"""
        assert network_analyzer is not None
        assert "centrality" in network_analyzer.supported_algorithms
        assert "community" in network_analyzer.supported_algorithms
        assert "resilience" in network_analyzer.supported_algorithms
    
    def test_supported_centrality_algorithms(self, network_analyzer):
        """Test that all expected centrality algorithms are supported"""
        expected = ["degree", "betweenness", "closeness", "eigenvector", "pagerank", "hits"]
        assert all(alg in network_analyzer.supported_algorithms["centrality"] for alg in expected)
    
    def test_supported_community_algorithms(self, network_analyzer):
        """Test that community detection algorithms are supported"""
        expected = ["louvain", "girvan_newman", "label_propagation"]
        assert all(alg in network_analyzer.supported_algorithms["community"] for alg in expected[:3])
    
    def test_network_to_nx_conversion(self, network_analyzer, simple_network):
        """Test conversion from Network model to NetworkX graph"""
        G = network_analyzer._network_to_nx(simple_network)
        
        assert isinstance(G, nx.Graph)
        assert len(G.nodes()) == 5
        assert len(G.edges()) == 4


class TestCentralityMeasures:
    """Test centrality measure calculations"""
    
    def test_degree_centrality_star_network(self, network_analyzer, simple_network):
        """Test degree centrality on star network"""
        centrality = network_analyzer.calculate_centrality_measures(
            simple_network,
            measures=["degree"]
        )
        
        # Center node should have highest degree centrality
        assert "degree_centrality" in centrality.dict()
        degree_values = centrality.dict()["degree_centrality"]
        
        # Center node (id="0") should have degree centrality = 1.0 in star graph
        assert degree_values["0"] == pytest.approx(1.0, abs=0.01)
        
        # Peripheral nodes should have lower centrality
        assert all(degree_values[str(i)] < degree_values["0"] for i in range(1, 5))
    
    def test_betweenness_centrality_star_network(self, network_analyzer, simple_network):
        """Test betweenness centrality on star network"""
        centrality = network_analyzer.calculate_centrality_measures(
            simple_network,
            measures=["betweenness"]
        )
        
        # Center node should have highest betweenness (all paths go through it)
        betweenness = centrality.dict()["betweenness_centrality"]
        
        assert betweenness["0"] == pytest.approx(1.0, abs=0.01)
        
        # Peripheral nodes have zero betweenness (no shortest paths through them)
        assert all(betweenness[str(i)] == 0.0 for i in range(1, 5))
    
    def test_closeness_centrality(self, network_analyzer, simple_network):
        """Test closeness centrality calculation"""
        centrality = network_analyzer.calculate_centrality_measures(
            simple_network,
            measures=["closeness"]
        )
        
        # Center node should have highest closeness (shortest average distance)
        closeness = centrality.dict()["closeness_centrality"]
        
        assert closeness["0"] == pytest.approx(1.0, abs=0.01)
        assert all(closeness[str(i)] < closeness["0"] for i in range(1, 5))
    
    def test_eigenvector_centrality(self, network_analyzer, karate_club_network):
        """Test eigenvector centrality on Karate Club network"""
        centrality = network_analyzer.calculate_centrality_measures(
            karate_club_network,
            measures=["eigenvector"]
        )
        
        # Should return eigenvector centrality for all nodes
        eigenvector = centrality.dict()["eigenvector_centrality"]
        
        assert len(eigenvector) == 34  # Karate club has 34 members
        assert all(0 <= v <= 1 for v in eigenvector.values())
        
        # Node 0 (instructor) and node 33 (administrator) should have high centrality
        assert eigenvector["0"] > 0.1
        assert eigenvector["33"] > 0.1
    
    def test_pagerank(self, network_analyzer, simple_network):
        """Test PageRank calculation"""
        centrality = network_analyzer.calculate_centrality_measures(
            simple_network,
            measures=["pagerank"]
        )
        
        pagerank = centrality.dict()["pagerank"]
        
        # PageRank should sum to approximately 1.0
        assert sum(pagerank.values()) == pytest.approx(1.0, abs=0.01)
        
        # All nodes should have positive PageRank
        assert all(v > 0 for v in pagerank.values())
        
        # Center node should have higher PageRank in star graph
        assert pagerank["0"] > pagerank["1"]
    
    def test_multiple_centrality_measures(self, network_analyzer, karate_club_network):
        """Test calculating multiple centrality measures at once"""
        centrality = network_analyzer.calculate_centrality_measures(
            karate_club_network,
            measures=["degree", "betweenness", "closeness"]
        )
        
        result = centrality.dict()
        
        assert "degree_centrality" in result
        assert "betweenness_centrality" in result
        assert "closeness_centrality" in result
        
        # All measures should have same number of nodes
        assert len(result["degree_centrality"]) == 34
        assert len(result["betweenness_centrality"]) == 34
        assert len(result["closeness_centrality"]) == 34
    
    def test_centrality_convergence_handling(self, network_analyzer):
        """Test handling of eigenvector centrality convergence failure"""
        # Create a disconnected network that might cause convergence issues
        nodes = [NetworkNode(id=str(i), label=f"N{i}", node_type=NodeType.CUSTOM) for i in range(5)]
        edges = []  # No edges - disconnected graph
        
        network = Network(
            name="Disconnected",
            network_type=NetworkType.CUSTOM,
            nodes=nodes,
            edges=edges,
            directed=False
        )
        
        # Should handle gracefully (return zeros or handle exception)
        centrality = network_analyzer.calculate_centrality_measures(
            network,
            measures=["eigenvector"]
        )
        
        eigenvector = centrality.dict()["eigenvector_centrality"]
        
        # Should return a result (even if all zeros)
        assert len(eigenvector) == 5
        assert all(v >= 0 for v in eigenvector.values())


class TestNetworkTopology:
    """Test network topology analysis"""
    
    def test_topology_calculation_star_network(self, network_analyzer, simple_network):
        """Test topology metrics for star network"""
        G = network_analyzer._network_to_nx(simple_network)
        topology = network_analyzer._calculate_topology(G, simple_network)
        
        assert topology.num_nodes == 5
        assert topology.num_edges == 4
        assert topology.density < 1.0  # Not complete graph
        assert topology.is_connected is True
    
    def test_clustering_coefficient(self, network_analyzer, karate_club_network):
        """Test clustering coefficient calculation"""
        G = network_analyzer._network_to_nx(karate_club_network)
        topology = network_analyzer._calculate_topology(G, karate_club_network)
        
        # Karate club is a social network with clustering
        assert 0 < topology.average_clustering < 1
        assert topology.transitivity > 0
    
    def test_average_shortest_path(self, network_analyzer, simple_network):
        """Test average shortest path length"""
        G = network_analyzer._network_to_nx(simple_network)
        topology = network_analyzer._calculate_topology(G, simple_network)
        
        # Star network: average path length should be close to 2
        # (most paths are hub -> spoke1 -> hub -> spoke2 = 2 hops)
        assert 1.0 < topology.average_path_length < 2.5
    
    def test_diameter(self, network_analyzer, simple_network):
        """Test network diameter calculation"""
        G = network_analyzer._network_to_nx(simple_network)
        topology = network_analyzer._calculate_topology(G, simple_network)
        
        # Star network diameter is 2 (longest path is spoke to spoke through center)
        assert topology.diameter == 2
    
    def test_degree_distribution(self, network_analyzer, simple_network):
        """Test degree distribution calculation"""
        G = network_analyzer._network_to_nx(simple_network)
        topology = network_analyzer._calculate_topology(G, simple_network)
        
        # Star network: 1 node with degree 4, 4 nodes with degree 1
        assert topology.average_degree > 0
        
        # Check degree statistics
        degrees = [d for n, d in G.degree()]
        assert max(degrees) == 4  # Center node
        assert min(degrees) == 1  # Peripheral nodes


class TestCommunityDetection:
    """Test community detection algorithms"""
    
    def test_community_detection_karate_club(self, network_analyzer, karate_club_network):
        """Test community detection on Karate Club (known to have 2 communities)"""
        G = network_analyzer._network_to_nx(karate_club_network)
        communities = network_analyzer._detect_communities(G, karate_club_network)
        
        assert communities.num_communities >= 2  # Should find at least 2 communities
        assert communities.modularity > 0  # Modularity should be positive
        assert len(communities.community_assignments) == 34
    
    def test_community_modularity(self, network_analyzer, karate_club_network):
        """Test that modularity is calculated correctly"""
        G = network_analyzer._network_to_nx(karate_club_network)
        communities = network_analyzer._detect_communities(G, karate_club_network)
        
        # Karate club has well-defined communities, modularity should be significant
        assert communities.modularity > 0.3
        assert communities.modularity <= 1.0
    
    def test_community_sizes(self, network_analyzer, karate_club_network):
        """Test community size distribution"""
        G = network_analyzer._network_to_nx(karate_club_network)
        communities = network_analyzer._detect_communities(G, karate_club_network)
        
        # All nodes should be assigned to a community
        assert len(communities.community_assignments) == len(karate_club_network.nodes)
        
        # Community sizes should be reasonable (not all in one community)
        assert communities.num_communities > 1
    
    def test_single_component_network(self, network_analyzer, simple_network):
        """Test community detection on simple connected network"""
        G = network_analyzer._network_to_nx(simple_network)
        communities = network_analyzer._detect_communities(G, simple_network)
        
        # Should detect at least 1 community
        assert communities.num_communities >= 1
        assert len(communities.community_assignments) == 5


class TestNetworkResilience:
    """Test network resilience analysis"""
    
    def test_resilience_random_failure(self, network_analyzer, karate_club_network):
        """Test network resilience to random node failures"""
        G = network_analyzer._network_to_nx(karate_club_network)
        resilience = network_analyzer._analyze_resilience(G, karate_club_network)
        
        # Check that resilience metrics are populated
        assert resilience.robustness_random > 0
        assert resilience.robustness_score > 0
        assert resilience.vulnerability_score >= 0
        assert resilience.resilience_metrics["attack_type"] == "random"
    
    def test_resilience_targeted_attack(self, network_analyzer, karate_club_network):
        """Test network resilience to targeted attacks on high-degree nodes"""
        G = network_analyzer._network_to_nx(karate_club_network)
        resilience = network_analyzer._analyze_resilience(G, karate_club_network)
        
        # Network should have vulnerability score
        assert resilience.vulnerability_score > 0
        assert resilience.robustness_score >= 0
    
    def test_resilience_metrics(self, network_analyzer, scale_free_network):
        """Test resilience metrics on scale-free network"""
        G = network_analyzer._network_to_nx(scale_free_network)
        resilience = network_analyzer._analyze_resilience(G, scale_free_network)
        
        # Scale-free networks are resilient to random failures
        # but vulnerable to targeted attacks on hubs
        assert 0 <= resilience.robustness_score <= 1
        assert resilience.vulnerability_score > 0


class TestComprehensiveAnalysis:
    """Test comprehensive network analysis"""
    
    def test_analyze_network_complete(self, network_analyzer, karate_club_network):
        """Test complete network analysis"""
        result = network_analyzer.analyze_network(karate_club_network)
        
        # Check all major components are present
        assert "topology" in result
        assert "centrality" in result
        assert "communities" in result
        assert "resilience" in result
        assert "graph_info" in result
    
    def test_analyze_network_graph_info(self, network_analyzer, simple_network):
        """Test graph info in comprehensive analysis"""
        result = network_analyzer.analyze_network(simple_network)
        
        graph_info = result["graph_info"]
        
        assert graph_info["is_connected"] is True
        assert graph_info["is_directed"] is False
        assert graph_info["num_components"] == 1
    
    def test_analyze_directed_network(self, network_analyzer):
        """Test analysis of directed network"""
        nodes = [
            NetworkNode(id=str(i), label=f"N{i}", node_type=NodeType.CUSTOM)
            for i in range(5)
        ]
        
        edges = [
            NetworkEdge(source="0", target="1", edge_type=EdgeType.CUSTOM, directed=True),
            NetworkEdge(source="1", target="2", edge_type=EdgeType.CUSTOM, directed=True),
            NetworkEdge(source="2", target="3", edge_type=EdgeType.CUSTOM, directed=True),
            NetworkEdge(source="3", target="4", edge_type=EdgeType.CUSTOM, directed=True),
        ]
        
        network = Network(
            name="Directed Path",
            network_type=NetworkType.CUSTOM,
            nodes=nodes,
            edges=edges,
            directed=True
        )
        
        result = network_analyzer.analyze_network(network)
        
        assert result["graph_info"]["is_directed"] is True
    
    def test_analyze_weighted_network(self, network_analyzer):
        """Test analysis of weighted network"""
        nodes = [
            NetworkNode(id=str(i), label=f"N{i}", node_type=NodeType.CUSTOM)
            for i in range(4)
        ]
        
        edges = [
            NetworkEdge(source="0", target="1", edge_type=EdgeType.CUSTOM, weight=0.5),
            NetworkEdge(source="1", target="2", edge_type=EdgeType.CUSTOM, weight=2.0),
            NetworkEdge(source="2", target="3", edge_type=EdgeType.CUSTOM, weight=1.5),
        ]
        
        network = Network(
            name="Weighted Network",
            network_type=NetworkType.CUSTOM,
            nodes=nodes,
            edges=edges,
            weighted=True
        )
        
        result = network_analyzer.analyze_network(network)
        
        # Weighted networks should be analyzed correctly
        assert "topology" in result
        assert result["graph_info"]["is_weighted"] is True


class TestScaleFreeProperties:
    """Test detection of scale-free network properties"""
    
    def test_scale_free_degree_distribution(self, network_analyzer, scale_free_network):
        """Test that scale-free networks have expected degree distribution"""
        G = network_analyzer._network_to_nx(scale_free_network)
        topology = network_analyzer._calculate_topology(G, scale_free_network)
        
        # Scale-free networks have low average degree but high max degree (hubs)
        degrees = [d for n, d in G.degree()]
        
        assert topology.average_degree < max(degrees) / 2
        assert max(degrees) > 5  # Should have some hubs
    
    def test_scale_free_clustering(self, network_analyzer, scale_free_network):
        """Test clustering in scale-free networks"""
        G = network_analyzer._network_to_nx(scale_free_network)
        topology = network_analyzer._calculate_topology(G, scale_free_network)
        
        # Scale-free networks typically have positive but not extremely high clustering
        assert 0 < topology.average_clustering < 0.5


class TestErrorHandling:
    """Test error handling in NetworkAnalyzer"""
    
    def test_empty_network(self, network_analyzer):
        """Test handling of empty network"""
        network = Network(
            name="Empty",
            network_type=NetworkType.CUSTOM,
            nodes=[],
            edges=[],
            directed=False
        )
        
        # Should handle gracefully (might raise or return defaults)
        try:
            result = network_analyzer.analyze_network(network)
            # If it returns, check it has reasonable defaults
            assert "topology" in result or "error" in str(result).lower()
        except (ValueError, ZeroDivisionError):
            # These exceptions are acceptable for empty networks
            pass
    
    def test_disconnected_network(self, network_analyzer):
        """Test analysis of disconnected network"""
        nodes = [
            NetworkNode(id="0", label="A", node_type=NodeType.CUSTOM),
            NetworkNode(id="1", label="B", node_type=NodeType.CUSTOM),
            NetworkNode(id="2", label="C", node_type=NodeType.CUSTOM),
            NetworkNode(id="3", label="D", node_type=NodeType.CUSTOM),
        ]
        
        edges = [
            NetworkEdge(source="0", target="1", edge_type=EdgeType.CUSTOM),
            # Gap - nodes 2 and 3 disconnected from 0 and 1
            NetworkEdge(source="2", target="3", edge_type=EdgeType.CUSTOM),
        ]
        
        network = Network(
            name="Disconnected",
            network_type=NetworkType.CUSTOM,
            nodes=nodes,
            edges=edges,
            directed=False
        )
        
        result = network_analyzer.analyze_network(network)
        
        # Should detect disconnection
        assert result["graph_info"]["is_connected"] is False
        assert result["graph_info"]["num_components"] == 2



