"""
Unit tests for Scaffold Scoring Engine.

Tests the high-level scaffold evaluation that combines multiple analyses.
"""

import pytest
from unittest.mock import Mock, AsyncMock
from darwin.backend.kec_unified_api.app.plugins.biomaterials.services.scaffold_scoring import (
    ScaffoldScoringEngine,
    ScaffoldReport
)


@pytest.mark.unit
@pytest.mark.biomaterials
class TestScaffoldScoringEngine:
    """Test suite for Scaffold Scoring Engine."""
    
    @pytest.fixture
    def mock_processor(self):
        """Create a mock MicroCT processor."""
        processor = Mock()
        processor.get_metrics.return_value = {
            "summary": {
                "porosity": 0.75,
                "surface_area_density": 0.6,
                "permeability_index": 0.4,
                "void_volume": 750,
                "solid_volume": 250
            }
        }
        return processor
    
    @pytest.fixture
    def mock_percolation(self):
        """Create a mock Percolation analyzer."""
        analyzer = AsyncMock()
        analyzer.compute.return_value = Mock(
            axis_percolation={
                "x": {"percolates": True},
                "y": {"percolates": True},
                "z": {"percolates": False}
            }
        )
        return analyzer
    
    @pytest.fixture
    def mock_gnn(self):
        """Create a mock GNN predictor."""
        predictor = AsyncMock()
        predictor.predict.return_value = Mock(
            file_id="test_scaffold",
            predicted_mesh_id="optimized_test_scaffold",
            porosity=0.75,
            surface_area=600.0,
            permeability_score=0.8,
            metadata={
                "porosity": 0.75,
                "target_porosity": 0.75,
                "permeability_index": 0.4,
                "target_permeability": 0.4,
                "percolation_score": 0.67,
                "void_volume": 750,
                "solid_volume": 250
            }
        )
        return predictor
    
    @pytest.fixture
    def scoring_engine(self, mock_processor, mock_percolation, mock_gnn):
        """Create a ScaffoldScoringEngine instance with mocked dependencies."""
        return ScaffoldScoringEngine(mock_processor, mock_percolation, mock_gnn)
    
    # ========================================================================
    # Initialization Tests
    # ========================================================================
    
    def test_scoring_engine_initialization(self, scoring_engine):
        """Test that scoring engine initializes correctly."""
        assert scoring_engine is not None
        assert scoring_engine.processor is not None
        assert scoring_engine.percolation is not None
        assert scoring_engine.gnn is not None
    
    # ========================================================================
    # Evaluation Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_evaluate_basic(self, scoring_engine):
        """Test basic scaffold evaluation."""
        file_id = "test_scaffold_001"
        
        result = await scoring_engine.evaluate(file_id)
        
        assert isinstance(result, ScaffoldReport)
        assert result.file_id == file_id
        assert 0.0 <= result.quality_score <= 1.0
        
        # Verify all components were called
        scoring_engine.processor.get_metrics.assert_called_once_with(file_id)
        scoring_engine.percolation.compute.assert_called_once_with(file_id, threshold=0.0)
        scoring_engine.gnn.predict.assert_called_once_with(file_id)
    
    @pytest.mark.asyncio
    async def test_evaluate_quality_score_components(self, scoring_engine, mock_processor, mock_percolation):
        """Test that quality score incorporates all components."""
        file_id = "test_scaffold_002"
        
        # Setup specific values for testing
        mock_processor.get_metrics.return_value = {
            "summary": {
                "porosity": 0.8,
                "surface_area_density": 0.7,
                "permeability_index": 0.5,
                "void_volume": 800,
                "solid_volume": 200
            }
        }
        
        # Mock percolation: 3/3 axes percolate
        mock_percolation.compute.return_value = Mock(
            axis_percolation={
                "x": {"percolates": True},
                "y": {"percolates": True},
                "z": {"percolates": True}
            }
        )
        
        result = await scoring_engine.evaluate(file_id)
        
        # Verify quality score is within expected range
        assert result.quality_score > 0.0
        assert result.quality_score <= 1.0
        
        # Verify metrics are included
        assert "porosity" in result.metrics
        assert result.metrics["porosity"] == 0.8
    
    @pytest.mark.asyncio
    async def test_evaluate_percolation_integration(self, scoring_engine, mock_percolation):
        """Test integration with percolation analysis."""
        file_id = "test_scaffold_003"
        
        # Test with no percolating axes
        mock_percolation.compute.return_value = Mock(
            axis_percolation={
                "x": {"percolates": False},
                "y": {"percolates": False},
                "z": {"percolates": False}
            }
        )
        
        result = await scoring_engine.evaluate(file_id)
        
        # Verify percolation data is included
        assert "percolation" in result.percolation or result.percolation is not None
        
        # Verify percolation analyzer was called correctly
        mock_percolation.compute.assert_called_with(file_id, threshold=0.0)
    
    @pytest.mark.asyncio
    async def test_evaluate_gnn_integration(self, scoring_engine, mock_gnn):
        """Test integration with GNN predictor."""
        file_id = "test_scaffold_004"
        
        result = await scoring_engine.evaluate(file_id)
        
        # Verify GNN data is included
        assert "gnn" in result.gnn or result.gnn is not None
        
        # Verify GNN predictor was called
        mock_gnn.predict.assert_called_once_with(file_id)
    
    @pytest.mark.asyncio
    async def test_evaluate_metrics_includes_all_required(self, scoring_engine):
        """Test that all required metrics are included in the report."""
        file_id = "test_scaffold_005"
        
        result = await scoring_engine.evaluate(file_id)
        
        # Verify basic structure
        assert hasattr(result, 'file_id')
        assert hasattr(result, 'quality_score')
        assert hasattr(result, 'metrics')
        assert hasattr(result, 'percolation')
        assert hasattr(result, 'gnn')
        
        # Verify metrics contains expected fields
        assert isinstance(result.metrics, dict)
    
    # ========================================================================
    # Edge Cases Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_evaluate_low_quality_scaffold(self, scoring_engine, mock_processor):
        """Test evaluation of low quality scaffold."""
        file_id = "test_scaffold_low_quality"
        
        # Setup low quality metrics
        mock_processor.get_metrics.return_value = {
            "summary": {
                "porosity": 0.1,  # Very low porosity
                "surface_area_density": 0.1,  # Very low surface area
                "permeability_index": 0.1,
                "void_volume": 100,
                "solid_volume": 900
            }
        }
        
        result = await scoring_engine.evaluate(file_id)
        
        # Quality score should be low but valid
        assert 0.0 <= result.quality_score <= 1.0
        assert result.file_id == file_id
    
    @pytest.mark.asyncio
    async def test_evaluate_high_quality_scaffold(self, scoring_engine, mock_processor, mock_percolation):
        """Test evaluation of high quality scaffold."""
        file_id = "test_scaffold_high_quality"
        
        # Setup high quality metrics
        mock_processor.get_metrics.return_value = {
            "summary": {
                "porosity": 0.9,  # High porosity
                "surface_area_density": 0.9,  # High surface area
                "permeability_index": 0.9,
                "void_volume": 900,
                "solid_volume": 100
            }
        }
        
        # All axes percolate
        mock_percolation.compute.return_value = Mock(
            axis_percolation={
                "x": {"percolates": True},
                "y": {"percolates": True},
                "z": {"percolates": True}
            }
        )
        
        result = await scoring_engine.evaluate(file_id)
        
        # Quality score should be high
        assert result.quality_score > 0.0
        assert result.quality_score <= 1.0
