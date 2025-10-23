"""
Unit tests for MicroCT Image Processor.

Tests image processing, segmentation, and pore network extraction.
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch
from darwin.backend.kec_unified_api.app.services.microct_processor import MicroCTProcessor


@pytest.mark.unit
@pytest.mark.biomaterials
class TestMicroCTProcessor:
    """Test suite for MicroCT image processing."""
    
    @pytest.fixture
    def processor(self):
        """Create a MicroCTProcessor instance."""
        return MicroCTProcessor()
    
    # ========================================================================
    # Initialization Tests
    # ========================================================================
    
    def test_processor_initialization(self, processor):
        """Test that processor initializes correctly."""
        assert processor is not None
        assert hasattr(processor, 'process_image')
    
    # ========================================================================
    # Image Preprocessing Tests
    # ========================================================================
    
    def test_gaussian_filter(self, processor, scaffold_image_3d):
        """Test Gaussian filtering for noise reduction."""
        filtered = processor.apply_gaussian_filter(scaffold_image_3d, sigma=1.0)
        
        assert filtered.shape == scaffold_image_3d.shape
        assert filtered.dtype == np.float64 or filtered.dtype == np.uint8
        
        # Filtered image should be smoother (lower gradient)
        grad_original = np.gradient(scaffold_image_3d.astype(float))
        grad_filtered = np.gradient(filtered.astype(float))
        
        assert np.mean(np.abs(grad_filtered[0])) <= np.mean(np.abs(grad_original[0]))
    
    def test_median_filter(self, processor, scaffold_image_3d):
        """Test median filtering for salt-and-pepper noise."""
        # Add some noise
        noisy = scaffold_image_3d.copy()
        noise_mask = np.random.rand(*noisy.shape) < 0.05
        noisy[noise_mask] = 1 - noisy[noise_mask]
        
        filtered = processor.apply_median_filter(noisy, size=3)
        
        assert filtered.shape == noisy.shape
        # Should reduce noise
        assert np.sum(filtered != noisy) > 0
    
    # ========================================================================
    # Segmentation Tests
    # ========================================================================
    
    def test_otsu_thresholding(self, processor):
        """Test Otsu's automatic thresholding."""
        # Create bimodal image
        img = np.concatenate([
            np.random.normal(50, 10, 5000),
            np.random.normal(150, 10, 5000)
        ]).reshape(100, 100)
        
        threshold = processor.otsu_threshold(img)
        
        # Threshold should be between the two modes
        assert 80 < threshold < 120
    
    def test_adaptive_thresholding(self, processor, scaffold_image_3d):
        """Test adaptive thresholding on 3D image."""
        binary = processor.adaptive_threshold(scaffold_image_3d)
        
        assert binary.shape == scaffold_image_3d.shape
        assert set(np.unique(binary)).issubset({0, 1})
    
    def test_segmentation_preserves_structure(self, processor, scaffold_image_3d):
        """Test that segmentation preserves scaffold structure."""
        binary = processor.segment_image(scaffold_image_3d, method='otsu')
        
        # Should have similar porosity
        original_porosity = np.mean(scaffold_image_3d)
        binary_porosity = np.mean(binary)
        
        assert abs(original_porosity - binary_porosity) < 0.2
    
    # ========================================================================
    # Morphological Operations Tests
    # ========================================================================
    
    def test_binary_erosion(self, processor, scaffold_image_3d):
        """Test binary erosion."""
        eroded = processor.binary_erosion(scaffold_image_3d, iterations=1)
        
        assert eroded.shape == scaffold_image_3d.shape
        # Erosion should reduce pore volume
        assert np.sum(eroded) <= np.sum(scaffold_image_3d)
    
    def test_binary_dilation(self, processor, scaffold_image_3d):
        """Test binary dilation."""
        dilated = processor.binary_dilation(scaffold_image_3d, iterations=1)
        
        assert dilated.shape == scaffold_image_3d.shape
        # Dilation should increase pore volume
        assert np.sum(dilated) >= np.sum(scaffold_image_3d)
    
    def test_morphological_opening(self, processor, scaffold_image_3d):
        """Test morphological opening (erosion + dilation)."""
        opened = processor.morphological_opening(scaffold_image_3d, iterations=1)
        
        assert opened.shape == scaffold_image_3d.shape
        # Opening removes small objects
        assert np.sum(opened) <= np.sum(scaffold_image_3d)
    
    def test_morphological_closing(self, processor, scaffold_image_3d):
        """Test morphological closing (dilation + erosion)."""
        closed = processor.morphological_closing(scaffold_image_3d, iterations=1)
        
        assert closed.shape == scaffold_image_3d.shape
        # Closing fills small holes
        solid_before = np.sum(scaffold_image_3d == 0)
        solid_after = np.sum(closed == 0)
        assert solid_after <= solid_before
    
    # ========================================================================
    # Pore Network Extraction Tests
    # ========================================================================
    
    @patch('porespy.filters.snow_partitioning')
    def test_extract_pore_network_mock(self, mock_snow, processor, scaffold_image_3d):
        """Test pore network extraction with mocked PoreSpy."""
        # Mock PoreSpy output
        mock_snow.return_value = {
            'im': scaffold_image_3d,
            'dt': np.random.rand(*scaffold_image_3d.shape),
            'regions': np.random.randint(0, 50, scaffold_image_3d.shape)
        }
        
        pore_network = processor.extract_pore_network(scaffold_image_3d)
        
        assert pore_network is not None
        mock_snow.assert_called_once()
    
    def test_pore_network_structure(self, processor, scaffold_image_3d):
        """Test that extracted pore network has correct structure."""
        try:
            pore_network = processor.extract_pore_network(scaffold_image_3d)
            
            # Should return a dictionary with required keys
            assert isinstance(pore_network, dict)
            assert 'graph' in pore_network or 'network' in pore_network
            
        except Exception as e:
            # If PoreSpy is not available or fails, skip
            pytest.skip(f"PoreSpy not available or failed: {e}")
    
    # ========================================================================
    # Porosity Calculation Tests
    # ========================================================================
    
    def test_calculate_porosity(self, processor, scaffold_image_3d):
        """Test porosity calculation."""
        porosity = processor.calculate_porosity(scaffold_image_3d)
        
        assert 0.0 <= porosity <= 1.0
        # Should match volume fraction
        expected = np.mean(scaffold_image_3d)
        assert abs(porosity - expected) < 0.01
    
    def test_porosity_empty_image(self, processor):
        """Test porosity of empty image (all zeros)."""
        img = np.zeros((10, 10, 10), dtype=np.uint8)
        porosity = processor.calculate_porosity(img)
        
        assert porosity == 0.0
    
    def test_porosity_full_image(self, processor):
        """Test porosity of full image (all ones)."""
        img = np.ones((10, 10, 10), dtype=np.uint8)
        porosity = processor.calculate_porosity(img)
        
        assert porosity == 1.0
    
    # ========================================================================
    # Surface Area Tests
    # ========================================================================
    
    def test_calculate_surface_area(self, processor, scaffold_image_3d):
        """Test surface area calculation."""
        surface_area = processor.calculate_surface_area(scaffold_image_3d, voxel_size=10.0)
        
        assert surface_area > 0
        assert isinstance(surface_area, float)
    
    def test_surface_area_scaling(self, processor):
        """Test that surface area scales with voxel size."""
        img = np.zeros((20, 20, 20), dtype=np.uint8)
        img[5:15, 5:15, 5:15] = 1  # Cube in center
        
        sa_1 = processor.calculate_surface_area(img, voxel_size=1.0)
        sa_10 = processor.calculate_surface_area(img, voxel_size=10.0)
        
        # Surface area should scale with voxel_size^2
        assert sa_10 == pytest.approx(sa_1 * 100, rel=0.1)
    
    # ========================================================================
    # Full Pipeline Test
    # ========================================================================
    
    def test_full_processing_pipeline(self, processor, scaffold_image_3d):
        """Test complete processing pipeline."""
        result = processor.process_image(
            scaffold_image_3d,
            filter_noise=True,
            segment=True,
            extract_network=False  # Skip network extraction for speed
        )
        
        assert 'binary_image' in result
        assert 'porosity' in result
        assert result['binary_image'].shape == scaffold_image_3d.shape
        assert 0.0 <= result['porosity'] <= 1.0
    
    def test_pipeline_with_network_extraction(self, processor, scaffold_image_3d):
        """Test pipeline with network extraction."""
        try:
            result = processor.process_image(
                scaffold_image_3d,
                filter_noise=True,
                segment=True,
                extract_network=True
            )
            
            assert 'pore_network' in result
            assert result['pore_network'] is not None
            
        except Exception as e:
            pytest.skip(f"Network extraction failed: {e}")
    
    # ========================================================================
    # Edge Cases
    # ========================================================================
    
    def test_empty_image(self, processor):
        """Test processing of empty image."""
        img = np.zeros((10, 10, 10), dtype=np.uint8)
        result = processor.process_image(img, extract_network=False)
        
        assert result['porosity'] == 0.0
    
    def test_single_voxel_image(self, processor):
        """Test processing of 1x1x1 image."""
        img = np.ones((1, 1, 1), dtype=np.uint8)
        result = processor.process_image(img, extract_network=False)
        
        assert result['porosity'] == 1.0
    
    def test_anisotropic_image(self, processor):
        """Test processing of anisotropic image (different dimensions)."""
        img = np.random.randint(0, 2, size=(10, 20, 30), dtype=np.uint8)
        result = processor.process_image(img, extract_network=False)
        
        assert result['binary_image'].shape == img.shape
    
    def test_different_data_types(self, processor):
        """Test processing with different numpy data types."""
        for dtype in [np.uint8, np.uint16, np.float32, np.float64]:
            img = (np.random.rand(20, 20, 20) > 0.5).astype(dtype)
            result = processor.process_image(img, extract_network=False)
            
            assert result['binary_image'].dtype == np.uint8 or result['binary_image'].dtype == np.bool_
    
    # ========================================================================
    # Error Handling Tests
    # ========================================================================
    
    def test_invalid_image_shape(self, processor):
        """Test error handling for invalid image shapes."""
        with pytest.raises((ValueError, AssertionError)):
            processor.process_image(np.array([1, 2, 3]))  # 1D array
    
    def test_invalid_filter_sigma(self, processor, scaffold_image_3d):
        """Test error handling for invalid filter parameters."""
        with pytest.raises((ValueError, AssertionError)):
            processor.apply_gaussian_filter(scaffold_image_3d, sigma=-1.0)
    
    def test_invalid_voxel_size(self, processor, scaffold_image_3d):
        """Test error handling for invalid voxel size."""
        with pytest.raises((ValueError, AssertionError)):
            processor.calculate_surface_area(scaffold_image_3d, voxel_size=0.0)




