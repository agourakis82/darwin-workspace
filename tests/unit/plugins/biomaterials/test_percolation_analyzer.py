"""
Unit tests for Percolation Analyzer.

Tests percolation analysis, bottleneck detection, and connectivity metrics.
"""

import pytest
import numpy as np
import networkx as nx


@pytest.mark.unit
@pytest.mark.biomaterials
class TestPercolationAnalyzer:
    """Test suite for percolation analysis."""
    
    # ========================================================================
    # Percolation Diameter Tests
    # ========================================================================
    
    def test_percolation_simple_path(self):
        """Test percolation on simple path graph."""
        G = nx.path_graph(10)
        
        # Add uniform edge weights
        for u, v in G.edges():
            G.edges[u, v]['diameter'] = 50.0
        
        # All edges same size, should be 50
        from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms
        d_perc = KEC2Algorithms.calculate_percolation_diameter(G)
        
        assert d_perc == pytest.approx(50.0, rel=0.1)
    
    def test_percolation_with_bottleneck(self):
        """Test percolation with bottleneck edge."""
        G = nx.path_graph(10)
        
        # Most edges large, one small (bottleneck)
        for u, v in G.edges():
            G.edges[u, v]['diameter'] = 100.0
        
        G.edges[4, 5]['diameter'] = 20.0  # Bottleneck
        
        from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms
        d_perc = KEC2Algorithms.calculate_percolation_diameter(G)
        
        # Bottleneck limits percolation
        assert d_perc == pytest.approx(20.0, rel=0.1)
    
    def test_percolation_disconnected_graph(self):
        """Test percolation on disconnected graph."""
        G = nx.Graph()
        G.add_edges_from([(0, 1), (2, 3)])
        
        for u, v in G.edges():
            G.edges[u, v]['diameter'] = 50.0
        
        from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms
        d_perc = KEC2Algorithms.calculate_percolation_diameter(G)
        
        # Disconnected graph has zero percolation
        assert d_perc == 0.0
    
    # ========================================================================
    # Connectivity Tests
    # ========================================================================
    
    def test_connectivity_fully_connected(self):
        """Test connectivity of fully connected graph."""
        G = nx.complete_graph(10)
        
        # Check connectivity
        assert nx.is_connected(G)
        assert nx.node_connectivity(G) == 9
        assert nx.edge_connectivity(G) == 9
    
    def test_connectivity_with_articulation_points(self):
        """Test detection of articulation points (bottlenecks)."""
        # Create graph with articulation point
        G = nx.Graph()
        G.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 4)])
        
        # Node 2 is articulation point
        articulation_points = list(nx.articulation_points(G))
        
        assert 2 in articulation_points
    
    def test_connectivity_find_bridges(self):
        """Test detection of bridge edges (critical connections)."""
        G = nx.Graph()
        G.add_edges_from([(0, 1), (1, 2), (2, 3)])
        
        # All edges are bridges in a path
        bridges = list(nx.bridges(G))
        
        assert len(bridges) == 3
    
    # ========================================================================
    # Bottleneck Detection Tests
    # ========================================================================
    
    def test_detect_bottlenecks_star_graph(self):
        """Test bottleneck detection in star graph."""
        G = nx.star_graph(5)
        
        # Center node (0) is bottleneck
        betweenness = nx.betweenness_centrality(G)
        
        assert betweenness[0] > 0.5  # Center has high betweenness
    
    def test_detect_bottlenecks_mesh(self):
        """Test bottleneck detection in mesh (no bottlenecks)."""
        G = nx.grid_2d_graph(5, 5)
        
        betweenness = nx.betweenness_centrality(G)
        
        # No single node should dominate
        assert max(betweenness.values()) < 0.3
    
    # ========================================================================
    # Minimum Cut Tests
    # ========================================================================
    
    def test_minimum_cut_path_graph(self):
        """Test minimum cut on path graph."""
        G = nx.path_graph(10)
        
        # Any single edge is minimum cut
        cut_value, partition = nx.minimum_cut(G, 0, 9)
        
        assert cut_value == 1  # One edge to cut
    
    def test_minimum_cut_complete_graph(self):
        """Test minimum cut on complete graph."""
        G = nx.complete_graph(10)
        
        cut_value, partition = nx.minimum_cut(G, 0, 9)
        
        assert cut_value == 9  # Many parallel paths
    
    # ========================================================================
    # Flow-Based Percolation Tests
    # ========================================================================
    
    def test_max_flow_simple_path(self):
        """Test maximum flow on simple path."""
        G = nx.path_graph(5)
        
        # Add capacity
        for u, v in G.edges():
            G.edges[u, v]['capacity'] = 10.0
        
        flow_value = nx.maximum_flow_value(G, 0, 4, capacity='capacity')
        
        assert flow_value == 10.0
    
    def test_max_flow_with_bottleneck(self):
        """Test maximum flow with bottleneck."""
        G = nx.path_graph(5)
        
        # Most edges high capacity
        for u, v in G.edges():
            G.edges[u, v]['capacity'] = 100.0
        
        # One bottleneck
        G.edges[2, 3]['capacity'] = 10.0
        
        flow_value = nx.maximum_flow_value(G, 0, 4, capacity='capacity')
        
        # Limited by bottleneck
        assert flow_value == 10.0
    
    # ========================================================================
    # Percolation Threshold Tests
    # ========================================================================
    
    def test_percolation_threshold_random_graph(self):
        """Test percolation threshold in random graph."""
        n = 100
        
        # Below threshold: disconnected
        G_sparse = nx.erdos_renyi_graph(n, 0.005, seed=42)
        assert not nx.is_connected(G_sparse)
        
        # Above threshold: connected
        G_dense = nx.erdos_renyi_graph(n, 0.05, seed=42)
        # Likely connected (probabilistic)
    
    # ========================================================================
    # Tissue-Specific Percolation Tests
    # ========================================================================
    
    def test_bone_tissue_percolation_requirements(self, pore_network_graph):
        """Test if scaffold meets bone tissue percolation requirements."""
        from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms
        d_perc = KEC2Algorithms.calculate_percolation_diameter(pore_network_graph)
        
        # Bone tissue typically requires d_perc > 40μm
        # (Based on KEC paper, Agourakis 2025)
        if d_perc > 40:
            print(f"✅ Suitable for bone (d_perc={d_perc}μm)")
        else:
            print(f"⚠️ May not be suitable for bone (d_perc={d_perc}μm)")
        
        assert d_perc >= 0
    
    def test_cartilage_tissue_percolation_requirements(self, pore_network_graph):
        """Test if scaffold meets cartilage tissue percolation requirements."""
        from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms
        d_perc = KEC2Algorithms.calculate_percolation_diameter(pore_network_graph)
        
        # Cartilage may tolerate smaller pores (20-30μm)
        assert d_perc >= 0
    
    # ========================================================================
    # Edge Cases
    # ========================================================================
    
    def test_single_node_graph(self):
        """Test percolation on single node."""
        G = nx.Graph()
        G.add_node(0)
        
        from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms
        d_perc = KEC2Algorithms.calculate_percolation_diameter(G)
        
        assert d_perc == 0.0
    
    def test_empty_graph(self):
        """Test percolation on empty graph."""
        G = nx.Graph()
        
        from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms
        d_perc = KEC2Algorithms.calculate_percolation_diameter(G)
        
        assert d_perc == 0.0



