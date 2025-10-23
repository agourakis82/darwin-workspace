"""
Unit Tests for Cognitive Profiler Service (Psychiatry)
Tests cognitive profiling and assessment scoring
"""

import pytest
from unittest.mock import Mock, patch
from darwin.backend.kec_unified_api.app.plugins.psychiatry.services.cognitive_profiler import (
    CognitiveProfiler
)


@pytest.mark.unit
@pytest.mark.psychiatry
class TestCognitiveProfiler:
    """Test suite for CognitiveProfiler service."""
    
    @pytest.fixture
    def profiler(self):
        """Create a CognitiveProfiler instance."""
        return CognitiveProfiler()
    
    @pytest.fixture
    def sample_test_results(self):
        """Sample test results for cognitive assessment."""
        return {
            "attention": {"score": 85, "max_score": 100},
            "memory": {"score": 78, "max_score": 100},
            "executive_function": {"score": 82, "max_score": 100}
        }
    
    # ========================================================================
    # Initialization Tests
    # ========================================================================
    
    def test_profiler_initialization(self, profiler):
        """Test that profiler initializes correctly."""
        assert profiler is not None
        assert hasattr(profiler, 'assess_cognitive_profile')
    
    # ========================================================================
    # Cognitive Profile Assessment Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_basic(self, profiler, sample_test_results):
        """Test basic cognitive profile assessment."""
        result = await profiler.assess_cognitive_profile(sample_test_results)
        
        assert isinstance(result, dict)
        assert "domains" in result
        assert "overall_profile" in result
        assert "strengths" in result
        assert "weaknesses" in result
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_domains(self, profiler, sample_test_results):
        """Test that cognitive profile includes proper domain analysis."""
        result = await profiler.assess_cognitive_profile(sample_test_results)
        
        domains = result["domains"]
        assert "attention" in domains
        assert "memory" in domains
        assert "executive_function" in domains
        
        # Check domain structure
        for domain, data in domains.items():
            assert isinstance(data, dict)
            assert "score" in data
            assert "percentile" in data
            assert isinstance(data["score"], (int, float))
            assert isinstance(data["percentile"], (int, float))
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_strengths_weaknesses(self, profiler, sample_test_results):
        """Test that cognitive profile identifies strengths and weaknesses."""
        result = await profiler.assess_cognitive_profile(sample_test_results)
        
        assert isinstance(result["strengths"], list)
        assert isinstance(result["weaknesses"], list)
        
        # Should have at least one strength and one weakness identified
        assert len(result["strengths"]) > 0
        assert len(result["weaknesses"]) > 0
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_overall_profile(self, profiler, sample_test_results):
        """Test that cognitive profile provides overall assessment."""
        result = await profiler.assess_cognitive_profile(sample_test_results)
        
        assert "overall_profile" in result
        assert isinstance(result["overall_profile"], str)
        assert len(result["overall_profile"]) > 0
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_with_different_scores(self, profiler):
        """Test cognitive profile with different score patterns."""
        high_performance_results = {
            "attention": {"score": 95, "max_score": 100},
            "memory": {"score": 92, "max_score": 100},
            "executive_function": {"score": 88, "max_score": 100}
        }
        
        result = await profiler.assess_cognitive_profile(high_performance_results)
        
        assert isinstance(result, dict)
        assert "domains" in result
        assert "overall_profile" in result
        assert "strengths" in result
        assert "weaknesses" in result
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_low_performance(self, profiler):
        """Test cognitive profile with low performance scores."""
        low_performance_results = {
            "attention": {"score": 45, "max_score": 100},
            "memory": {"score": 52, "max_score": 100},
            "executive_function": {"score": 48, "max_score": 100}
        }
        
        result = await profiler.assess_cognitive_profile(low_performance_results)
        
        assert isinstance(result, dict)
        assert "domains" in result
        
        # Check that low scores are reflected in domains
        domains = result["domains"]
        for domain, data in domains.items():
            assert data["score"] < 70  # Should reflect low performance
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_mixed_performance(self, profiler):
        """Test cognitive profile with mixed performance."""
        mixed_results = {
            "attention": {"score": 95, "max_score": 100},  # High
            "memory": {"score": 35, "max_score": 100},     # Low
            "executive_function": {"score": 75, "max_score": 100}  # Average
        }
        
        result = await profiler.assess_cognitive_profile(mixed_results)
        
        assert isinstance(result, dict)
        assert len(result["strengths"]) > 0
        assert len(result["weaknesses"]) > 0
        
        # Should identify attention as strength and memory as weakness
        strengths = result["strengths"]
        weaknesses = result["weaknesses"]
        
        assert any("attention" in str(strength).lower() for strength in strengths) or \
               any("memory" in str(weakness).lower() for weakness in weaknesses)
    
    # ========================================================================
    # Error Handling Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_empty_results(self, profiler):
        """Test cognitive profile with empty test results."""
        empty_results = {}
        
        result = await profiler.assess_cognitive_profile(empty_results)
        
        # Should handle gracefully
        assert isinstance(result, dict)
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_invalid_format(self, profiler):
        """Test cognitive profile with invalid data format."""
        invalid_results = {
            "attention": "invalid",  # Should be dict
            "memory": 85,           # Should be dict
            "executive_function": {"score": 82, "max_score": 100}
        }
        
        # Should handle gracefully or raise appropriate error
        try:
            result = await profiler.assess_cognitive_profile(invalid_results)
            assert isinstance(result, dict)
        except (ValueError, TypeError, KeyError):
            # Expected for invalid input
            pass
    
    # ========================================================================
    # Edge Cases Tests
    # ========================================================================
    
    @pytest.mark.asyncio
    async def test_assess_cognitive_profile_boundary_scores(self, profiler):
        """Test cognitive profile at boundary score values."""
        boundary_results = {
            "attention": {"score": 0, "max_score": 100},      # Minimum
            "memory": {"score": 100, "max_score": 100},       # Maximum
            "executive_function": {"score": 50, "max_score": 100}  # Midpoint
        }
        
        result = await profiler.assess_cognitive_profile(boundary_results)
        
        assert isinstance(result, dict)
        assert "domains" in result
        
        domains = result["domains"]
        attention_score = domains.get("attention", {}).get("score", 0)
        memory_score = domains.get("memory", {}).get("score", 100)
        
        # Should handle boundary values appropriately
        assert attention_score >= 0
        assert memory_score <= 100