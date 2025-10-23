"""
Unit tests for GNN Predictor Service.

Tests Graph Neural Network predictions for scaffold optimization.
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch, AsyncMock
from darwin.backend.kec_unified_api.app.plugins.biomaterials.services.gnn_predictor import (
    GNNPredictor,
    GNNSuggestion
)


@pytest.mark.unit
@pytest.mark.biomaterials
class TestGNNPredictor:
    """Test suite for GNN Predictor service."""
    
    @pytest.fixture
    def mock_processor(self):
        """Create a mock MicroCT processor."""
        processor = Mock()
        processor.get_metrics.return_value = {
            "summary": {
                "porosity": 0.7,
                "surface_area_density": 0.5,
                "voxel_count": 1000,
                "permeability_index": 0.3,
                "void_volume": 700,
                "solid_volume": 300
            }
        }
        return processor
    
    @pytest.fixture
    def mock_percolation_analyzer(self):
        """Create a mock Percolation analyzer."""
        analyzer = AsyncMock()
        analyzer.compute.return_value = Mock(
            axis_percolation={
                "x": {"percolates": True},
                "y": {"percolates": False}, 
                "z": {"percolates": True}
            }
        )
        return analyzer
    
    @pytest.fixture
    def gnn_predictor(self, mock_processor, mock_percolation_analyzer):
        """Create a GNNPredictor instance with mocked dependencies."""
        return GNNPredictor(mock_processor, mock_percolation_analyzer)
    
    # ========================================================================
    # Initialization Tests
    # ========================================================================
    
    def test_predictor_initialization(self, gnn_predictor):
        """Test that predictor initializes correctly."""
        assert gnn_predictor is not None
        assert gnn_predictor.processor is not None
        assert gnn_predictor.percolation_analyzer is not None
    
    # ========================================================================
    # Prediction Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_predict_basic(self, gnn_predictor):
        """Test basic GNN prediction."""
        file_id = "test_scaffold_001"
        
        result = await gnn_predictor.predict(file_id)
        
        assert isinstance(result, GNNSuggestion)
        assert result.file_id == file_id
        assert result.predicted_mesh_id == f"optimized_{file_id}"
        assert 0.0 <= result.porosity <= 1.0
        assert result.permeability_score >= 0.0
    
    @pytest.mark.asyncio
    async def test_predict_with_targets(self, gnn_predictor):
        """Test prediction with specific target values."""
        file_id = "test_scaffold_002"
        target_porosity = 0.8
        target_permeability = 0.5
        
        result = await gnn_predictor.predict(
            file_id,
            target_porosity=target_porosity,
            target_permeability=target_permeability
        )
        
        assert result.porosity == target_porosity
        assert result.metadata["target_porosity"] == target_porosity
        assert result.metadata["target_permeability"] == target_permeability
    
    @pytest.mark.asyncio
    async def test_predict_porosity_scoring(self, gnn_predictor, mock_processor):
        """Test that porosity scoring is calculated correctly."""
        file_id = "test_scaffold_003"
        
        # Modify mock to have specific porosity
        mock_processor.get_metrics.return_value = {
            "summary": {
                "porosity": 0.6,
                "surface_area_density": 0.4,
                "voxel_count": 1000,
                "permeability_index": 0.3,
                "void_volume": 600,
                "solid_volume": 400
            }
        }
        
        result = await gnn_predictor.predict(file_id, target_porosity=0.7)
        
        # Porosity score should be based on difference from target
        assert result.metadata["porosity"] == 0.6
        assert result.metadata["target_porosity"] == 0.7
    
    @pytest.mark.asyncio
    async def test_predict_percolation_integration(self, gnn_predictor, mock_percolation_analyzer):
        """Test integration with percolation analyzer."""
        file_id = "test_scaffold_004"
        
        # Mock percolation result (2 out of 3 axes percolate)
        mock_percolation_analyzer.compute.return_value = Mock(
            axis_percolation={
                "x": {"percolates": True},
                "y": {"percolates": True},
                "z": {"percolates": False}
            }
        )
        
        result = await gnn_predictor.predict(file_id)
        
        # Verify percolation analyzer was called
        mock_percolation_analyzer.compute.assert_called_once_with(file_id, threshold=0.0)
        
        # Percolation score should be 2/3 = 0.667
        expected_percolation_score = 2.0 / 3.0
        assert abs(result.metadata["percolation_score"] - expected_percolation_score) < 0.01
    
    @pytest.mark.asyncio
    async def test_predict_metadata_completeness(self, gnn_predictor):
        """Test that all required metadata is included."""
        file_id = "test_scaffold_005"
        
        result = await gnn_predictor.predict(file_id)
        
        required_keys = [
            "porosity", "target_porosity",
            "permeability_index", "target_permeability", 
            "percolation_score", "void_volume", "solid_volume"
        ]
        
        for key in required_keys:
            assert key in result.metadata
    
    # ========================================================================
    # Edge Cases Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_predict_zero_porosity_target(self, gnn_predictor):
        """Test prediction with zero target porosity."""
        file_id = "test_scaffold_006"
        
        result = await gnn_predictor.predict(file_id, target_porosity=0.0)
        
        assert result.porosity == 0.0
        assert result.metadata["target_porosity"] == 0.0
    
    @pytest.mark.asyncio
    async def test_predict_high_porosity_target(self, gnn_predictor):
        """Test prediction with high target porosity."""
        file_id = "test_scaffold_007"
        
        result = await gnn_predictor.predict(file_id, target_porosity=0.95)
        
        assert result.porosity == 0.95
        assert result.metadata["target_porosity"] == 0.95
    
    # ========================================================================
    # Error Handling Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_predict_missing_surface_area(self, gnn_predictor, mock_processor):
        """Test handling when surface_area is missing but surface_area_density is available."""
        file_id = "test_scaffold_008"
        
        mock_processor.get_metrics.return_value = {
            "summary": {
                "porosity": 0.7,
                "surface_area_density": 0.5,
                "voxel_count": 1000,
                "permeability_index": 0.3,
                "void_volume": 700,
                "solid_volume": 300
                # Note: No "surface_area" key
            }
        }
        
        result = await gnn_predictor.predict(file_id)
        
        # Should calculate surface_area from density * voxel_count
        expected_surface_area = 0.5 * 1000
        assert result.surface_area == expected_surface_area
    
    # ========================================================================
    # Performance Tests
    # ========================================================================
    
    @pytest.mark.slow
    @pytest.mark.asyncio
    async def test_predict_performance(self, gnn_predictor):
        """Test prediction performance with multiple calls."""
        file_ids = [f"test_scaffold_{i:03d}" for i in range(10)]
        
        results = []
        for file_id in file_ids:
            result = await gnn_predictor.predict(file_id)
            results.append(result)
        
        assert len(results) == 10
        assert all(isinstance(r, GNNSuggestion) for r in results)
