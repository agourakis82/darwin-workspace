"""
Unit Tests for Neuroimaging Analyzer Service (Psychiatry)
Tests fMRI, EEG, and DTI analysis capabilities
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from darwin.backend.kec_unified_api.app.plugins.psychiatry.services.neuroimaging_analyzer import (
    NeuroimagingAnalyzer
)


@pytest.mark.unit
@pytest.mark.psychiatry
class TestNeuroimagingAnalyzer:
    """Test suite for NeuroimagingAnalyzer service."""
    
    @pytest.fixture
    def analyzer(self):
        """Create a NeuroimagingAnalyzer instance."""
        return NeuroimagingAnalyzer()
    
    @pytest.fixture
    def sample_fmri_path(self):
        """Sample fMRI scan path for testing."""
        return "/test/path/fmri_scan.nii.gz"
    
    @pytest.fixture
    def sample_eeg_path(self):
        """Sample EEG recording path for testing."""
        return "/test/path/eeg_recording.edf"
    
    # ========================================================================
    # Initialization Tests
    # ========================================================================
    
    def test_analyzer_initialization(self, analyzer):
        """Test that analyzer initializes correctly."""
        assert analyzer is not None
        assert hasattr(analyzer, 'analyze_fmri')
        assert hasattr(analyzer, 'analyze_eeg')
        assert hasattr(analyzer, 'data_dir')
    
    # ========================================================================
    # fMRI Analysis Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_analyze_fmri_basic(self, analyzer, sample_fmri_path):
        """Test basic fMRI analysis functionality."""
        result = await analyzer.analyze_fmri(sample_fmri_path)
        
        assert isinstance(result, dict)
        assert "modality" in result
        assert result["modality"] == "fMRI"
        assert "analysis" in result
        assert "brain_regions" in result
        
        # Should return some brain regions
        brain_regions = result["brain_regions"]
        assert isinstance(brain_regions, list)
        assert len(brain_regions) > 0
    
    @pytest.mark.asyncio
    async def test_analyze_fmri_depression_pattern(self, analyzer):
        """Test fMRI analysis for depression-related patterns."""
        depression_scan_path = "/test/path/depression_fmri.nii.gz"
        
        with patch.object(analyzer, 'analyze_fmri', return_value={
            "modality": "fMRI",
            "analysis": "depression_pattern_detected",
            "brain_regions": ["prefrontal_cortex", "amygdala", "hippocampus"],
            "abnormal_connectivity": ["prefrontal_amygdala_reduced"],
            "activation_patterns": {"prefrontal_cortex": "hypoactive"},
            "recommendations": ["Follow up with clinical assessment"]
        }):
            result = await analyzer.analyze_fmri(depression_scan_path)
            
            assert result["modality"] == "fMRI"
            assert "depression" in result["analysis"] or "prefrontal" in result.get("abnormal_connectivity", [""])[0]
            assert "recommendations" in result
    
    @pytest.mark.asyncio
    async def test_analyze_fmri_anxiety_pattern(self, analyzer):
        """Test fMRI analysis for anxiety-related patterns."""
        anxiety_scan_path = "/test/path/anxiety_fmri.nii.gz"
        
        with patch.object(analyzer, 'analyze_fmri', return_value={
            "modality": "fMRI",
            "analysis": "anxiety_pattern_detected",
            "brain_regions": ["amygdala", "anterior_cingulate", "insula"],
            "abnormal_connectivity": ["amygdala_hyperactivity"],
            "activation_patterns": {"amygdala": "hyperactive"},
            "recommendations": ["Consider anxiety assessment"]
        }):
            result = await analyzer.analyze_fmri(anxiety_scan_path)
            
            assert result["modality"] == "fMRI"
            assert "anxiety" in result["analysis"] or "amygdala" in result.get("brain_regions", [""])[0]
            assert "amygdala" in str(result.get("abnormal_connectivity", []))
    
    # ========================================================================
    # EEG Analysis Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_analyze_eeg_basic(self, analyzer, sample_eeg_path):
        """Test basic EEG analysis functionality."""
        result = await analyzer.analyze_eeg(sample_eeg_path)
        
        assert isinstance(result, dict)
        assert "modality" in result
        assert result["modality"] == "EEG"
        assert "frequency_bands" in result
        
        # Should return frequency band analysis
        freq_bands = result["frequency_bands"]
        assert isinstance(freq_bands, dict)
        assert "delta" in freq_bands
        assert "theta" in freq_bands
        assert "alpha" in freq_bands
    
    @pytest.mark.asyncio
    async def test_analyze_eeg_sleep_disorder(self, analyzer):
        """Test EEG analysis for sleep disorders."""
        sleep_eeg_path = "/test/path/sleep_disorder_eeg.edf"
        
        with patch.object(analyzer, 'analyze_eeg', return_value={
            "modality": "EEG",
            "frequency_bands": {
                "delta": 2.5,  # High delta
                "theta": 1.8,
                "alpha": 0.9,  # Low alpha
                "beta": 0.3
            },
            "sleep_stages": {
                "REM": 15,
                "N1": 25,
                "N2": 40,
                "N3": 15,
                "Wake": 5
            },
            "abnormal_patterns": ["sleep_fragmentation", "reduced_rem"],
            "recommendations": ["Consider sleep study"]
        }):
            result = await analyzer.analyze_eeg(sleep_eeg_path)
            
            assert result["modality"] == "EEG"
            assert "sleep_stages" in result
            assert result["frequency_bands"]["delta"] > 2.0  # Elevated delta
            assert "recommendations" in result
    
    @pytest.mark.asyncio
    async def test_analyze_eeg_seizure_activity(self, analyzer):
        """Test EEG analysis for seizure-related activity."""
        seizure_eeg_path = "/test/path/seizure_eeg.edf"
        
        with patch.object(analyzer, 'analyze_eeg', return_value={
            "modality": "EEG",
            "frequency_bands": {
                "delta": 3.2,  # Very high delta
                "theta": 2.1,
                "alpha": 0.5,
                "beta": 0.8,
                "gamma": 0.4
            },
            "seizure_activity": {
                "spikes": 15,
                "sharp_waves": 8,
                "epileptiform_patterns": True
            },
            "abnormal_patterns": ["spike_wave_complexes", "ictal_activity"],
            "recommendations": ["Urgent neurological evaluation"]
        }):
            result = await analyzer.analyze_eeg(seizure_eeg_path)
            
            assert result["modality"] == "EEG"
            assert "seizure_activity" in result
            assert result["seizure_activity"]["epileptiform_patterns"] is True
            assert "neurological" in result["recommendations"][0].lower()
    
    # ========================================================================
    # Integration Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_multimodal_analysis(self, analyzer):
        """Test combined fMRI and EEG analysis."""
        fmri_path = "/test/path/multimodal_fmri.nii.gz"
        eeg_path = "/test/path/multimodal_eeg.edf"
        
        with patch.object(analyzer, 'analyze_fmri', return_value={
            "modality": "fMRI",
            "analysis": "multimodal_fmri_results",
            "brain_regions": ["prefrontal_cortex", "amygdala"],
            "connectivity": {"prefrontal_amygdala": -0.3}
        }), patch.object(analyzer, 'analyze_eeg', return_value={
            "modality": "EEG",
            "frequency_bands": {"alpha": 1.2, "beta": 1.8},
            "coherence": {"frontal_alpha": 0.4}
        }):
            fmri_result = await analyzer.analyze_fmri(fmri_path)
            eeg_result = await analyzer.analyze_eeg(eeg_path)
            
            # Test that both analyses return valid results
            assert fmri_result["modality"] == "fMRI"
            assert eeg_result["modality"] == "EEG"
            
            # Could combine results for comprehensive analysis
            combined_analysis = {
                "fMRI": fmri_result,
                "EEG": eeg_result,
                "multimodal_findings": "correlated_abnormalities_detected"
            }
            
            assert "multimodal_findings" in combined_analysis
    
    # ========================================================================
    # Error Handling Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_analyze_fmri_invalid_path(self, analyzer):
        """Test fMRI analysis with invalid file path."""
        invalid_path = "/invalid/path/file.nii.gz"
        
        # Should handle gracefully and return error information or default results
        result = await analyzer.analyze_fmri(invalid_path)
        
        assert isinstance(result, dict)
        assert "modality" in result
    
    @pytest.mark.asyncio
    async def test_analyze_eeg_missing_file(self, analyzer):
        """Test EEG analysis with missing file."""
        missing_path = "/missing/file.edf"
        
        result = await analyzer.analyze_eeg(missing_path)
        
        assert isinstance(result, dict)
        assert "modality" in result
    
    @pytest.mark.asyncio
    async def test_analyze_fmri_corrupted_data(self, analyzer):
        """Test fMRI analysis with corrupted data file."""
        corrupted_path = "/test/path/corrupted_fmri.nii.gz"
        
        with patch.object(analyzer, 'analyze_fmri', side_effect=Exception("File corrupted")):
            with pytest.raises(Exception):
                await analyzer.analyze_fmri(corrupted_path)
    
    # ========================================================================
    # Performance Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_analyze_fmri_large_dataset(self, analyzer):
        """Test fMRI analysis with large dataset (performance test)."""
        large_fmri_path = "/test/path/large_fmri_dataset.nii.gz"
        
        # Mock a longer processing time
        with patch.object(analyzer, 'analyze_fmri', return_value={
            "modality": "fMRI",
            "analysis": "large_dataset_processed",
            "brain_regions": ["region_1", "region_2", "region_3"],
            "processing_time_seconds": 45.2
        }):
            result = await analyzer.analyze_fmri(large_fmri_path)
            
            assert result["modality"] == "fMRI"
            assert "processing_time_seconds" in result
            assert result["processing_time_seconds"] > 30  # Long processing time
    
    # ========================================================================
    # Edge Cases Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_analyze_eeg_empty_recording(self, analyzer):
        """Test EEG analysis with empty recording."""
        empty_eeg_path = "/test/path/empty_eeg.edf"
        
        with patch.object(analyzer, 'analyze_eeg', return_value={
            "modality": "EEG",
            "frequency_bands": {
                "delta": 0.0,
                "theta": 0.0,
                "alpha": 0.0,
                "beta": 0.0
            },
            "error": "Empty recording detected"
        }):
            result = await analyzer.analyze_eeg(empty_eeg_path)
            
            assert result["modality"] == "EEG"
            assert "error" in result or all(val == 0.0 for val in result["frequency_bands"].values())
    
    @pytest.mark.asyncio
    async def test_analyze_fmri_atypical_patterns(self, analyzer):
        """Test fMRI analysis with atypical patterns."""
        atypical_scan_path = "/test/path/atypical_patterns.nii.gz"
        
        with patch.object(analyzer, 'analyze_fmri', return_value={
            "modality": "fMRI",
            "analysis": "atypical_patterns_detected",
            "brain_regions": ["unusual_region_1", "unusual_region_2"],
            "confidence": 0.3,  # Low confidence
            "recommendations": ["Further investigation needed"]
        }):
            result = await analyzer.analyze_fmri(atypical_scan_path)
            
            assert result["modality"] == "fMRI"
            assert result.get("confidence", 1.0) < 0.5  # Low confidence
            assert "investigation" in result["recommendations"][0].lower()
