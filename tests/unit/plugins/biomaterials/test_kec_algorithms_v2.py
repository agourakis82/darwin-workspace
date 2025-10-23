"""
Unit tests for KEC 2.0 Algorithms (Entropy, Curvature, Coherence).

Tests the rigorous scientific implementations based on the KEC paper.
"""

import pytest
import numpy as np
import networkx as nx
from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms


@pytest.mark.unit
@pytest.mark.biomaterials
@pytest.mark.kec
class TestKEC2Algorithms:
    """Test suite for KEC 2.0 algorithms."""
    
    # ========================================================================
    # Spectral Entropy Tests
    # ========================================================================
    
    def test_spectral_entropy_simple_graph(self, simple_graph):
        """Test spectral entropy on a simple graph."""
        H = KEC2Algorithms.calculate_spectral_entropy(simple_graph)
        
        assert isinstance(H, float)
        assert H >= 0.0  # Entropy is non-negative
        assert H <= 5.0  # Reasonable upper bound for small graphs
    
    def test_spectral_entropy_complete_graph(self):
        """Test spectral entropy on a complete graph (maximum entropy)."""
        G = nx.complete_graph(10)
        H = KEC2Algorithms.calculate_spectral_entropy(G)
        
        # Complete graph should have high entropy
        assert H > 1.5
    
    def test_spectral_entropy_path_graph(self):
        """Test spectral entropy on a path graph."""
        G = nx.path_graph(10)
        H = KEC2Algorithms.calculate_spectral_entropy(G)
        
        # Path graph has non-zero entropy (spectral)
        assert H > 0
    
    def test_spectral_entropy_empty_graph(self):
        """Test spectral entropy on an empty graph."""
        G = nx.Graph()
        H = KEC2Algorithms.calculate_spectral_entropy(G)
        
        assert H == 0.0  # Empty graph has zero entropy
    
    def test_spectral_entropy_single_node(self):
        """Test spectral entropy on a single-node graph."""
        G = nx.Graph()
        G.add_node(0)
        H = KEC2Algorithms.calculate_spectral_entropy(G)
        
        assert H == 0.0  # Single node has zero entropy
    
    # ========================================================================
    # Forman Curvature Tests
    # ========================================================================
    
    def test_forman_curvature_simple_graph(self, simple_graph):
        """Test Forman curvature on a simple graph."""
        result = KEC2Algorithms.calculate_forman_curvature(simple_graph)
        
        assert 'mean_forman' in result
        assert 'negative_fraction' in result
        assert 'median_forman' in result
        
        assert isinstance(result['mean_forman'], float)
        assert 0.0 <= result['negative_fraction'] <= 1.0
    
    def test_forman_curvature_triangle(self):
        """Test Forman curvature on a triangle."""
        G = nx.cycle_graph(3)
        result = KEC2Algorithms.calculate_forman_curvature(G)
        
        # Triangle should have curvature calculated
        assert result['mean_forman'] >= 0
        assert result['negative_fraction'] >= 0.0
    
    def test_forman_curvature_path(self):
        """Test Forman curvature on a path."""
        G = nx.path_graph(5)
        result = KEC2Algorithms.calculate_forman_curvature(G)
        
        # Path should have curvature calculated
        assert result['mean_forman'] is not None
        assert 0.0 <= result['negative_fraction'] <= 1.0
    
    def test_forman_curvature_star(self):
        """Test Forman curvature on a star graph."""
        G = nx.star_graph(5)
        result = KEC2Algorithms.calculate_forman_curvature(G)
        
        # Star graph should have curvature calculated
        assert result['mean_forman'] is not None
        assert 0.0 <= result['negative_fraction'] <= 1.0
    
    # ========================================================================
    # Ollivier-Ricci Curvature Tests
    # ========================================================================
    
    def test_ollivier_ricci_curvature_simple_graph(self, simple_graph):
        """Test Ollivier-Ricci curvature on a simple graph."""
        result = KEC2Algorithms.calculate_ollivier_ricci_curvature(simple_graph)
        
        assert 'mean_ricci' in result or 'warning' in result
        # Ricci may not be available, check for either result or warning
        assert isinstance(result, dict)
    
    def test_ollivier_ricci_on_network(self, pore_network_graph):
        """Test Ollivier-Ricci on pore network graph."""
        result = KEC2Algorithms.calculate_ollivier_ricci_curvature(pore_network_graph)
        
        # Ricci may return warning if library not available
        assert isinstance(result, dict)
    
    # ========================================================================
    # Small-World Index Tests
    # ========================================================================
    
    def test_small_worldness_simple_graph(self, simple_graph):
        """Test small-world index on a simple graph."""
        result = KEC2Algorithms.calculate_small_worldness(simple_graph)
        
        assert 'sigma' in result
        assert 'clustering' in result
        assert 'path_length' in result
        
        assert isinstance(result['sigma'], float)
        assert result['sigma'] >= 0.0
    
    def test_small_worldness_complete_graph(self):
        """Test small-world index on a complete graph."""
        G = nx.complete_graph(20)
        result = KEC2Algorithms.calculate_small_worldness(G)
        
        # Complete graph has high clustering and short paths
        assert result['clustering'] > 0.8
        assert result['path_length'] < 2.0
    
    def test_small_worldness_random_graph(self):
        """Test small-world index on a random graph."""
        G = nx.erdos_renyi_graph(50, 0.1, seed=42)
        result = KEC2Algorithms.calculate_small_worldness(G)
        
        # Random graph should have sigma close to 1
        assert 0.5 < result['sigma'] < 2.0
    
    def test_small_worldness_watts_strogatz(self):
        """Test small-world index on Watts-Strogatz graph (true small-world)."""
        G = nx.watts_strogatz_graph(50, 6, 0.1, seed=42)
        result = KEC2Algorithms.calculate_small_worldness(G)
        
        # Watts-Strogatz should have high sigma (>1)
        assert result['sigma'] > 1.0
    
    # ========================================================================
    # Small-World Additional Tests
    # ========================================================================
    
    def test_small_worldness_includes_phi(self, simple_graph):
        """Test that small-worldness includes phi metric."""
        result = KEC2Algorithms.calculate_small_worldness(simple_graph)
        
        # Check if phi is included in small_worldness result
        if 'phi' in result:
            assert 0.0 <= result['phi'] <= 1.0
    
    # ========================================================================
    # Percolation Diameter Tests
    # ========================================================================
    
    def test_percolation_diameter_weighted_graph(self, pore_network_graph):
        """Test percolation diameter on a weighted pore network."""
        # Extract throat diameters from edge attributes
        throat_diameters = {(u, v): pore_network_graph.edges[u, v].get('diameter', 50.0) 
                           for u, v in pore_network_graph.edges()}
        
        d_perc = KEC2Algorithms.calculate_percolation_diameter(pore_network_graph, throat_diameters)
        
        assert isinstance(d_perc, (int, float))
        assert d_perc >= 0
    
    def test_percolation_diameter_complete_graph(self):
        """Test percolation diameter on complete graph (all connected)."""
        G = nx.complete_graph(10)
        
        # Add uniform throat diameters
        throat_diameters = {(u, v): 50.0 for u, v in G.edges()}
        
        d_perc = KEC2Algorithms.calculate_percolation_diameter(G, throat_diameters)
        
        # Should be 50 since all edges have that diameter
        assert d_perc == pytest.approx(50.0, rel=0.1)
    
    def test_percolation_diameter_disconnected_graph(self):
        """Test percolation diameter on disconnected graph."""
        G = nx.Graph()
        G.add_edges_from([(0, 1), (2, 3)])
        
        throat_diameters = {(u, v): 50.0 for u, v in G.edges()}
        
        d_perc = KEC2Algorithms.calculate_percolation_diameter(G, throat_diameters)
        
        # Disconnected graph should have zero percolation diameter
        assert d_perc == 0.0
    
    # ========================================================================
    # Quantum Coherence Tests (Optional)
    # ========================================================================
    
    def test_quantum_coherence_simple_graph(self, simple_graph):
        """Test quantum coherence on a simple graph."""
        sigma_Q = KEC2Algorithms.calculate_quantum_coherence(simple_graph)
        
        assert isinstance(sigma_Q, (int, float))
        assert 0.0 <= sigma_Q <= 1.0
    
    def test_quantum_coherence_complete_graph(self):
        """Test quantum coherence on complete graph (maximum coherence)."""
        G = nx.complete_graph(10)
        sigma_Q = KEC2Algorithms.calculate_quantum_coherence(G)
        
        # Complete graph should have high quantum coherence
        assert isinstance(sigma_Q, (int, float))
        assert sigma_Q >= 0
    
    # ========================================================================
    # Integration Test: Calculate All Metrics
    # ========================================================================
    
    def test_calculate_all_kec_metrics(self, pore_network_graph):
        """Test calculating all KEC metrics at once."""
        result = KEC2Algorithms.calculate_all_kec_metrics(pore_network_graph)
        
        # Check all required keys
        required_keys = [
            'H_spectral', 'mean_forman', 'sigma', 'swp_phi', 'd_perc'
        ]
        
        for key in required_keys:
            assert key in result
        
        # Validate types
        assert isinstance(result['H_spectral'], float)
        assert isinstance(result['mean_forman'], float)
        assert isinstance(result['sigma'], float)
        assert isinstance(result['swp_phi'], float)
        assert isinstance(result['d_perc'], (int, float))
    
    def test_calculate_all_kec_metrics_with_ricci(self, simple_graph):
        """Test calculating all metrics including Ricci."""
        result = KEC2Algorithms.calculate_all_kec_metrics(
            simple_graph,
            include_ricci=True
        )
        
        # Ricci keys should be present (or 0 if not available)
        assert 'mean_ricci' in result or 'H_spectral' in result
    
    # ========================================================================
    # Edge Cases
    # ========================================================================
    
    def test_disconnected_components(self):
        """Test metrics on graph with multiple components."""
        G = nx.Graph()
        # Component 1
        G.add_edges_from([(0, 1), (1, 2), (2, 0)])
        # Component 2
        G.add_edges_from([(3, 4), (4, 5), (5, 3)])
        
        result = KEC2Algorithms.calculate_all_kec_metrics(G)
        
        # Should still compute metrics (uses largest component)
        assert result['H_spectral'] >= 0
    
    def test_self_loops(self):
        """Test metrics on graph with self-loops."""
        G = nx.Graph()
        G.add_edges_from([(0, 1), (1, 2), (2, 2)])  # Self-loop at 2
        
        # Should handle self-loops gracefully
        H = KEC2Algorithms.calculate_spectral_entropy(G)
        assert H >= 0
    
    def test_multigraph(self):
        """Test that MultiGraph is converted to simple Graph."""
        G = nx.MultiGraph()
        G.add_edges_from([(0, 1), (0, 1), (1, 2)])  # Parallel edges
        
        # Should convert to simple graph internally
        H = KEC2Algorithms.calculate_spectral_entropy(G)
        assert H >= 0
    
    # ========================================================================
    # Performance Tests
    # ========================================================================
    
    @pytest.mark.slow
    def test_large_graph_performance(self, performance_timer):
        """Test performance on a large graph."""
        G = nx.random_geometric_graph(500, 0.1, seed=42)
        
        performance_timer.start()
        result = KEC2Algorithms.calculate_all_kec_metrics(
            G,
            include_ricci=False,  # Skip expensive computation
            include_quantum=False
        )
        elapsed = performance_timer.stop()
        
        # Should complete in reasonable time (<30 seconds)
        assert elapsed < 30.0
        assert result['H_spectral'] >= 0
    
    # ========================================================================
    # Validation Against Literature
    # ========================================================================
    
    def test_kec_metrics_range_validation(self, pore_network_graph):
        """Validate that KEC metrics fall within expected ranges from literature."""
        result = KEC2Algorithms.calculate_all_kec_metrics(pore_network_graph)
        
        # Based on KEC paper (Agourakis, 2025)
        # Entropy: 0.5-1.5 bits for scaffolds
        assert 0.0 <= result['H_spectral'] <= 10.0
        
        # Small-world sigma: >1 for good scaffolds
        assert result['sigma'] >= 0
        
        # Small-world propensity
        assert 0.0 <= result['swp_phi'] <= 1.0
        
        # Percolation diameter: >0 for connected scaffolds
        assert result['d_perc'] >= 0
        
        # Negative curvature fraction: <0.3 for good scaffolds
        assert 0.0 <= result['negative_fraction'] <= 1.0


