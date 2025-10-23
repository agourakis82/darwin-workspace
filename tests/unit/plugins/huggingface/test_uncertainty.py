"""
Unit Tests for HuggingFace Uncertainty Quantification Service

Tests coverage:
- Uncertainty quantification metrics
- Mean confidence calculation
- Standard deviation
- Entropy calculation
- Reliability scoring
- Disagreement analysis
"""

import pytest
from unittest.mock import MagicMock
import numpy as np

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.uncertainty import UncertaintyQuantifier


class TestUncertaintyQuantifier:
    """Test suite for UncertaintyQuantifier"""
    
    @pytest.fixture
    def quantifier(self):
        """Create UncertaintyQuantifier instance"""
        return UncertaintyQuantifier()
    
    @pytest.mark.asyncio
    async def test_quantify_high_confidence_low_variance(self, quantifier):
        """Test quantification with high confidence and low variance"""
        opinions = [
            {"confidence": 0.9},
            {"confidence": 0.91},
            {"confidence": 0.89}
        ]
        
        result = await quantifier.quantify(opinions)
        
        assert result["mean_confidence"] > 0.8
        assert result["std_confidence"] < 0.1
        assert result["uncertainty_level"] == "low"
        assert result["reliable"] is True
    
    @pytest.mark.asyncio
    async def test_quantify_medium_confidence(self, quantifier):
        """Test quantification with medium confidence"""
        opinions = [
            {"confidence": 0.7},
            {"confidence": 0.65},
            {"confidence": 0.68}
        ]
        
        result = await quantifier.quantify(opinions)
        
        assert 0.6 < result["mean_confidence"] < 0.8
        assert result["std_confidence"] < 0.2
        assert result["uncertainty_level"] == "medium"
        assert result["reliable"] is True
    
    @pytest.mark.asyncio
    async def test_quantify_high_uncertainty(self, quantifier):
        """Test quantification with high uncertainty"""
        opinions = [
            {"confidence": 0.3},
            {"confidence": 0.8},
            {"confidence": 0.1}
        ]
        
        result = await quantifier.quantify(opinions)
        
        assert result["std_confidence"] > 0.2
        assert result["uncertainty_level"] == "high"
        assert result["reliable"] is False
    
    @pytest.mark.asyncio
    async def test_quantify_empty_opinions(self, quantifier):
        """Test quantification with no opinions"""
        result = await quantifier.quantify([])
        
        assert result["mean_confidence"] == 0.0
        assert result["std_confidence"] == 0.0
        assert result["entropy"] == 1.0
        assert result["uncertainty_level"] == "high"
        assert result["reliable"] is False
    
    @pytest.mark.asyncio
    async def test_quantify_single_opinion(self, quantifier):
        """Test quantification with single opinion"""
        opinions = [{"confidence": 0.95}]
        
        result = await quantifier.quantify(opinions)
        
        assert result["mean_confidence"] == 0.95
        assert result["std_confidence"] == 0.0
    
    @pytest.mark.asyncio
    async def test_quantify_missing_confidence(self, quantifier):
        """Test quantification when opinions lack confidence scores"""
        opinions = [
            {},
            {"other_field": "value"}
        ]
        
        result = await quantifier.quantify(opinions)
        
        # Should use default confidence of 0.5
        assert result["mean_confidence"] > 0
    
    @pytest.mark.asyncio
    async def test_entropy_calculation(self, quantifier):
        """Test entropy calculation"""
        opinions = [
            {"confidence": 0.5},
            {"confidence": 0.5}
        ]
        
        result = await quantifier.quantify(opinions)
        
        assert "entropy" in result
        assert isinstance(result["entropy"], float)
    
    @pytest.mark.asyncio
    async def test_analyze_disagreements(self, quantifier):
        """Test disagreement analysis"""
        opinions = [
            {"response": "Paris"},
            {"response": "London"}
        ]
        
        result = await quantifier.analyze_disagreements(opinions)
        
        # Currently returns empty list (TODO in implementation)
        assert isinstance(result, list)
    
    @pytest.mark.asyncio
    async def test_reliability_thresholds(self, quantifier):
        """Test different reliability thresholds"""
        test_cases = [
            # (confidences, expected_reliable)
            ([0.95, 0.96, 0.94], True),  # High confidence, low variance
            ([0.7, 0.68, 0.72], True),   # Medium confidence, low variance
            ([0.5, 0.9, 0.2], False),    # High variance
            ([0.3, 0.35, 0.28], False),  # Low confidence
        ]
        
        for confidences, expected_reliable in test_cases:
            opinions = [{"confidence": c} for c in confidences]
            result = await quantifier.quantify(opinions)
            
            assert result["reliable"] == expected_reliable, f"Failed for {confidences}"

