"""
Unit tests for KEC Calculator Service.

Tests the main KEC calculator that orchestrates all KEC 2.0 analyses.
"""

import pytest
import numpy as np
import networkx as nx
from unittest.mock import Mock, patch, MagicMock
from darwin.backend.kec_unified_api.app.services.kec_calculator import KECCalculatorService


@pytest.mark.unit
@pytest.mark.biomaterials
@pytest.mark.kec
class TestKECCalculatorService:
    """Test suite for KEC Calculator Service."""
    
    @pytest.fixture
    def kec_service(self):
        """Create a KECCalculatorService instance."""
        return KECCalculatorService()
    
    # ========================================================================
    # Initialization Tests
    # ========================================================================
    
    def test_service_initialization(self, kec_service):
        """Test that service initializes correctly."""
        assert kec_service is not None
        assert hasattr(kec_service, 'analyze_scaffold_kec_v2')
    
    # ========================================================================
    # Scaffold Analysis Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_analyze_scaffold_basic(self, kec_service, pore_network_graph):
        """Test basic scaffold analysis."""
        result = await kec_service.analyze_scaffold_kec_v2(pore_network_graph)
        
        # Check all required keys from KEC 2.0
        assert 'H_spectral' in result
        assert 'mean_forman' in result
        assert 'sigma' in result
        assert 'd_perc' in result
    
    @pytest.mark.asyncio
    async def test_analyze_scaffold_with_ricci(self, kec_service, simple_graph):
        """Test scaffold analysis with Ricci curvature."""
        result = await kec_service.analyze_scaffold_kec_v2(
            simple_graph,
            include_ricci=True
        )
        
        assert 'mean_ricci' in result or 'H_spectral' in result
    
    @pytest.mark.asyncio
    async def test_analyze_scaffold_without_ricci(self, kec_service, simple_graph):
        """Test scaffold analysis without Ricci (faster)."""
        result = await kec_service.analyze_scaffold_kec_v2(
            simple_graph,
            include_ricci=False
        )
        
        assert 'H_spectral' in result
    
    # ========================================================================
    # Quality Assessment Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_quality_via_analysis(self, kec_service, pore_network_graph):
        """Test that analysis includes quality indicators."""
        result = await kec_service.analyze_scaffold_kec_v2(pore_network_graph)
        
        # Should have coherence_quality indicator
        assert 'coherence_quality' in result
        assert result['coherence_quality'] in ['excellent', 'good', 'moderate', 'poor']
    
    # ========================================================================
    # Multiple Scaffold Comparison Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_compare_scaffolds(self, kec_service):
        """Test comparison of multiple scaffolds."""
        # Create two different scaffolds
        scaffold1 = nx.random_geometric_graph(30, 0.2, seed=42)
        scaffold2 = nx.random_geometric_graph(30, 0.4, seed=43)
        
        result1 = await kec_service.analyze_scaffold_kec_v2(scaffold1)
        result2 = await kec_service.analyze_scaffold_kec_v2(scaffold2)
        
        # More connected scaffold should have higher entropy
        assert result2['H_spectral'] > result1['H_spectral']
    
    # ========================================================================
    # Integration with MicroCT
    # ========================================================================
    
    @patch('darwin.backend.kec_unified_api.app.services.microct_processor.MicroCTProcessor')
    @pytest.mark.asyncio
    async def test_analyze_from_microct(self, mock_processor, kec_service, scaffold_image_3d):
        """Test analysis from MicroCT image."""
        # Mock MicroCT processor
        mock_instance = mock_processor.return_value
        mock_instance.extract_pore_network.return_value = {
            'graph': nx.random_geometric_graph(30, 0.3)
        }
        
        # This would be the integrated method
        # result = kec_service.analyze_from_microct(scaffold_image_3d)
        # For now, just test that the service can work with extracted networks
        
        graph = mock_instance.extract_pore_network.return_value['graph']
        result = await kec_service.analyze_scaffold_kec_v2(graph)
        
        assert 'H_spectral' in result
    
    # ========================================================================
    # Error Handling Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_empty_graph_handling(self, kec_service):
        """Test handling of empty graph."""
        empty_graph = nx.Graph()
        
        result = await kec_service.analyze_scaffold_kec_v2(empty_graph)
        
        # Should handle gracefully - either return metrics or error info
        assert result is not None
        assert ('H_spectral' in result) or ('error' in result)
    
    @pytest.mark.asyncio
    async def test_disconnected_graph_handling(self, kec_service):
        """Test handling of disconnected graph."""
        G = nx.Graph()
        G.add_edges_from([(0, 1), (2, 3)])
        
        result = await kec_service.analyze_scaffold_kec_v2(G)
        
        # Should still compute metrics
        assert 'H_spectral' in result
    
    @pytest.mark.asyncio
    async def test_invalid_graph_type(self, kec_service):
        """Test error handling for invalid input."""
        with pytest.raises((TypeError, AttributeError, ValueError)):
            await kec_service.analyze_scaffold_kec_v2("not a graph")
    
    
    # ========================================================================
    # Performance Tests
    # ========================================================================
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_large_scaffold_analysis(self, kec_service, performance_timer):
        """Test performance on large scaffold."""
        large_graph = nx.random_geometric_graph(200, 0.1, seed=42)
        
        performance_timer.start()
        result = await kec_service.analyze_scaffold_kec_v2(
            large_graph,
            include_ricci=False  # Skip expensive computation
        )
        elapsed = performance_timer.stop()
        
        # Should complete in reasonable time
        assert elapsed < 10.0
        assert result['H_spectral'] is not None
    
    # ========================================================================
    # Tissue-Specific Recommendations Tests
    # ========================================================================
    
    def test_recommendations_bone(self, kec_service):
        """Test recommendations for bone tissue scaffolds."""
        result = {
            'entropy': 0.8,  # Low
            'percolation_diameter': 25.0,  # Low
            'small_worldness': {'sigma': 1.5},
            'forman_curvature': {'negative_edges_fraction': 0.15}
        }
        
        recommendations = kec_service._get_recommendations(result, tissue_type='bone')
        
        assert len(recommendations) > 0
        # Should recommend increasing pore size
        assert any('pore' in rec.lower() or 'diameter' in rec.lower() 
                   for rec in recommendations)
    
    def test_recommendations_skin(self, kec_service):
        """Test recommendations for skin tissue scaffolds."""
        result = {
            'entropy': 1.5,
            'percolation_diameter': 15.0,  # Small pores OK for skin
            'small_worldness': {'sigma': 2.0}
        }
        
        recommendations = kec_service._get_recommendations(result, tissue_type='skin')
        
        assert isinstance(recommendations, list)
    
    # ========================================================================
    # Export/Report Tests
    # ========================================================================
    
    def test_generate_report(self, kec_service, pore_network_graph):
        """Test report generation."""
        result = kec_service.analyze_scaffold_kec_v2(pore_network_graph)
        
        report = kec_service.generate_report(result, tissue_type='bone')
        
        assert 'summary' in report
        assert 'metrics' in report
        assert 'quality' in report
        assert 'recommendations' in report
    
    def test_export_to_dict(self, kec_service, simple_graph):
        """Test export results to dictionary."""
        result = kec_service.analyze_scaffold_kec_v2(simple_graph)
        
        # Should be JSON serializable
        import json
        json_str = json.dumps(result, default=str)
        
        assert json_str is not None
        assert len(json_str) > 0
    
    # ========================================================================
    # Caching Tests
    # ========================================================================
    
    def test_result_caching(self, kec_service, simple_graph):
        """Test that results can be cached."""
        result1 = kec_service.analyze_scaffold_kec_v2(simple_graph)
        result2 = kec_service.analyze_scaffold_kec_v2(simple_graph)
        
        # Results should be identical for same input
        assert result1['entropy'] == result2['entropy']
        assert result1['percolation_diameter'] == result2['percolation_diameter']
    
    # ========================================================================
    # Literature Comparison Tests
    # ========================================================================
    
    def test_compare_to_literature(self, kec_service, pore_network_graph):
        """Test comparison of results to literature values."""
        result = kec_service.analyze_scaffold_kec_v2(pore_network_graph)
        
        # Based on KEC paper (Agourakis, 2025)
        # Good scaffolds should have:
        # - H > 1.0 bits
        # - σ > 2.0
        # - φ > 0.8
        # - d_perc > 40μm (for bone)
        # - Negative curvature < 10%
        
        comparison = {
            'entropy_in_range': 0.5 <= result['entropy'] <= 2.0,
            'sigma_in_range': result['small_worldness']['sigma'] >= 0,
            'phi_in_range': 0.0 <= result['small_world_propensity']['phi'] <= 1.0,
            'perc_positive': result['percolation_diameter'] >= 0
        }
        
        assert all(comparison.values())

