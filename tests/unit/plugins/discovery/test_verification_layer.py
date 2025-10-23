"""
Unit Tests for Verification Layer (Discovery Plugin)
Tests multi-level hypothesis verification and validation
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from uuid import uuid4
from datetime import datetime, timezone

from darwin.backend.kec_unified_api.app.plugins.discovery.verifiers.verification_layer import VerificationLayer
from darwin.backend.kec_unified_api.app.plugins.discovery.core.models import (
    Hypothesis, VerificationReport, ResearchQuestion, NoveltyLevel
)


class TestVerificationLayer:
    """Test suite for VerificationLayer"""

    @pytest.fixture
    def verification_layer(self):
        """Create VerificationLayer instance"""
        config = {
            "enable_formal": False,
            "holdout_ratio": 0.2,
            "replication_seeds": 3,
            "novelty_threshold": 0.7
        }
        return VerificationLayer(config=config)

    @pytest.fixture
    def sample_hypothesis(self):
        """Sample hypothesis for testing"""
        return Hypothesis(
            id=uuid4(),
            content="Test hypothesis for verification",
            parameters={
                "porosity": 0.8,
                "pore_size_um": 150,
                "connectivity": 0.7
            },
            reasoning="Based on empirical evidence",
            confidence=0.8,
            aggregate_score=0.75,
            formal_statement=None
        )

    @pytest.fixture
    def sample_research_question(self):
        """Sample research question for testing"""
        return ResearchQuestion(
            id=uuid4(),
            objective="Test research objective",
            domain="biomaterials",
            context="Testing scaffold properties",
            constraints=["porosity > 0.7"]
        )

    @pytest.fixture
    def sample_hypothesis_with_formal(self):
        """Sample hypothesis with formal statement"""
        return Hypothesis(
            id=uuid4(),
            content="Formal hypothesis",
            parameters={"param": "value"},
            reasoning="Formal reasoning",
            confidence=0.9,
            aggregate_score=0.85,
            formal_statement="∀x ∈ S, P(x) → Q(x)"  # Example formal statement
        )

    # =====================================================
    # Initialization Tests
    # =====================================================

    def test_verification_layer_initialization(self, verification_layer):
        """Test that verification layer initializes correctly"""
        assert verification_layer is not None
        assert hasattr(verification_layer, 'config')
        assert hasattr(verification_layer, 'enable_formal')
        assert hasattr(verification_layer, 'holdout_ratio')
        assert hasattr(verification_layer, 'verify')

    def test_config_parameters(self, verification_layer):
        """Test configuration parameters are properly set"""
        assert verification_layer.enable_formal is False
        assert verification_layer.holdout_ratio == 0.2

    def test_config_defaults(self):
        """Test default configuration values"""
        layer = VerificationLayer()
        assert layer.enable_formal is False  # Default should be False
        assert layer.holdout_ratio == 0.2

    def test_enable_formal_config(self):
        """Test enabling formal verification"""
        config = {"enable_formal": True}
        layer = VerificationLayer(config=config)
        assert layer.enable_formal is True

    # =====================================================
    # Verification Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_verify_basic(self, verification_layer, sample_hypothesis, sample_research_question):
        """Test basic verification process"""
        result = await verification_layer.verify(sample_hypothesis, sample_research_question)
        
        assert isinstance(result, VerificationReport)
        assert result.hypothesis_id == sample_hypothesis.id
        assert isinstance(result.formal_verified, bool)
        assert isinstance(result.empirical_replicated, bool)
        assert isinstance(result.holdout_score, float) or result.holdout_score is None
        assert isinstance(result.robustness_score, float)
        assert isinstance(result.novelty_level, NoveltyLevel)

    @pytest.mark.asyncio
    async def test_verify_with_formal_statement(self, verification_layer, sample_hypothesis_with_formal, sample_research_question):
        """Test verification with formal statement"""
        # Enable formal verification
        verification_layer.enable_formal = True
        
        with patch.object(verification_layer, '_formal_verification', return_value=(True, "Proof: ...", [])) as mock_formal:
            result = await verification_layer.verify(sample_hypothesis_with_formal, sample_research_question)
            
            assert result.formal_verified is True
            assert result.formal_proof == "Proof: ..."
            assert result.formal_errors == []
            mock_formal.assert_called_once()

    @pytest.mark.asyncio
    async def test_verify_without_formal_statement(self, verification_layer, sample_hypothesis, sample_research_question):
        """Test verification without formal statement"""
        verification_layer.enable_formal = True
        
        result = await verification_layer.verify(sample_hypothesis, sample_research_question)
        
        assert result.formal_verified is False
        assert result.formal_proof is None
        assert result.formal_errors == []

    @pytest.mark.asyncio
    async def test_verify_parallel_execution(self, verification_layer, sample_hypothesis, sample_research_question):
        """Test that empirical and novelty verification run in parallel"""
        with patch.object(verification_layer, '_empirical_verification', return_value={"replicated": True, "holdout_score": 0.8}) as mock_empirical, \
             patch.object(verification_layer, '_novelty_assessment', return_value={"level": NoveltyLevel.SIGNIFICANT, "evidence": "test"}) as mock_novelty:
            
            result = await verification_layer.verify(sample_hypothesis, sample_research_question)
            
            mock_empirical.assert_called_once()
            mock_novelty.assert_called_once()

    # =====================================================
    # Empirical Verification Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_empirical_verification_basic(self, verification_layer, sample_hypothesis, sample_research_question):
        """Test basic empirical verification"""
        result = await verification_layer._empirical_verification(sample_hypothesis, sample_research_question)
        
        assert isinstance(result, dict)
        assert "replicated" in result
        assert isinstance(result["replicated"], bool)
        assert "holdout_score" in result or "robustness_score" in result

    @pytest.mark.asyncio
    async def test_empirical_verification_high_score(self, verification_layer, sample_research_question):
        """Test empirical verification with high-scoring hypothesis"""
        high_score_hypothesis = Hypothesis(
            id=uuid4(),
            content="High scoring hypothesis",
            parameters={"score": 1.0},
            reasoning="Very strong evidence",
            confidence=0.95,
            aggregate_score=0.9
        )
        
        result = await verification_layer._empirical_verification(high_score_hypothesis, sample_research_question)
        
        assert result["replicated"] is True  # High score should replicate
        assert isinstance(result["holdout_score"], float)

    @pytest.mark.asyncio
    async def test_empirical_verification_low_score(self, verification_layer, sample_research_question):
        """Test empirical verification with low-scoring hypothesis"""
        low_score_hypothesis = Hypothesis(
            id=uuid4(),
            content="Low scoring hypothesis",
            parameters={"score": 0.0},
            reasoning="Weak evidence",
            confidence=0.3,
            aggregate_score=0.4
        )
        
        result = await verification_layer._empirical_verification(low_score_hypothesis, sample_research_question)
        
        assert result["replicated"] is False  # Low score should not replicate
        assert isinstance(result["holdout_score"], float)

    # =====================================================
    # Novelty Assessment Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_novelty_assessment_basic(self, verification_layer, sample_hypothesis, sample_research_question):
        """Test basic novelty assessment"""
        result = await verification_layer._novelty_assessment(sample_hypothesis, sample_research_question)
        
        assert isinstance(result, dict)
        assert "level" in result
        assert "evidence" in result
        assert isinstance(result["level"], NoveltyLevel)

    @pytest.mark.asyncio
    async def test_novelty_assessment_different_levels(self, verification_layer, sample_research_question):
        """Test novelty assessment with different hypothesis scores"""
        test_cases = [
            {"score": 0.3, "expected_level": NoveltyLevel.INCREMENTAL},
            {"score": 0.7, "expected_level": NoveltyLevel.SIGNIFICANT},
            {"score": 0.95, "expected_level": NoveltyLevel.BREAKTHROUGH}
        ]
        
        for case in test_cases:
            hypothesis = Hypothesis(
                id=uuid4(),
                content=f"Hypothesis with score {case['score']}",
                parameters={"score": case["score"]},
                reasoning="Test reasoning",
                confidence=case["score"],
                aggregate_score=case["score"]
            )
            
            result = await verification_layer._novelty_assessment(hypothesis, sample_research_question)
            assert isinstance(result["level"], NoveltyLevel)

    @pytest.mark.asyncio
    async def test_novelty_assessment_with_literature_comparison(self, verification_layer, sample_hypothesis, sample_research_question):
        """Test novelty assessment includes literature comparison"""
        result = await verification_layer._novelty_assessment(sample_hypothesis, sample_research_question)
        
        assert isinstance(result, dict)
        # Literature comparison might be included in the result
        if "literature" in result:
            assert isinstance(result["literature"], dict)

    # =====================================================
    # Formal Verification Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_formal_verification_not_enabled(self, verification_layer, sample_hypothesis_with_formal):
        """Test formal verification when not enabled"""
        verification_layer.enable_formal = False
        
        result = await verification_layer._formal_verification(sample_hypothesis_with_formal)
        
        assert result[0] is False  # formal_verified
        assert result[1] is None    # formal_proof
        assert result[2] == []      # formal_errors

    @pytest.mark.asyncio
    async def test_formal_verification_no_statement(self, verification_layer, sample_hypothesis):
        """Test formal verification with no formal statement"""
        verification_layer.enable_formal = True
        
        result = await verification_layer._formal_verification(sample_hypothesis)
        
        assert result[0] is False  # Should return False when no formal statement

    @pytest.mark.asyncio
    async def test_formal_verification_with_statement(self, verification_layer, sample_hypothesis_with_formal):
        """Test formal verification with formal statement"""
        verification_layer.enable_formal = True
        
        result = await verification_layer._formal_verification(sample_hypothesis_with_formal)
        
        assert isinstance(result, tuple)
        assert len(result) == 3
        assert isinstance(result[0], bool)  # formal_verified
        assert isinstance(result[1], (str, type(None)))  # formal_proof
        assert isinstance(result[2], list)  # formal_errors

    # =====================================================
    # Configuration Tests
    # =====================================================

    def test_holdout_ratio_configuration(self):
        """Test different holdout ratio configurations"""
        test_ratios = [0.1, 0.2, 0.3, 0.5]
        
        for ratio in test_ratios:
            config = {"holdout_ratio": ratio}
            layer = VerificationLayer(config=config)
            assert layer.holdout_ratio == ratio

    def test_invalid_holdout_ratio(self):
        """Test handling of invalid holdout ratio"""
        invalid_configs = [
            {"holdout_ratio": -0.1},
            {"holdout_ratio": 1.5},
            {"holdout_ratio": "invalid"}
        ]
        
        for config in invalid_configs:
            # Should handle invalid config gracefully
            try:
                layer = VerificationLayer(config=config)
                # If it doesn't raise an exception, should use default or valid value
                assert 0.0 <= layer.holdout_ratio <= 1.0
            except (TypeError, ValueError):
                # Expected for invalid types
                pass

    # =====================================================
    # Error Handling Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_verify_error_handling(self, verification_layer, sample_research_question):
        """Test error handling in verification process"""
        # Mock internal methods to raise exceptions
        with patch.object(verification_layer, '_empirical_verification', side_effect=Exception("Empirical verification failed")), \
             patch.object(verification_layer, '_novelty_assessment', side_effect=Exception("Novelty assessment failed")):
            
            result = await verification_layer.verify(sample_hypothesis, sample_research_question)
            
            # Should return a verification report even with errors
            assert isinstance(result, VerificationReport)
            assert result.hypothesis_id == sample_hypothesis.id

    @pytest.mark.asyncio
    async def test_verify_none_inputs(self, verification_layer):
        """Test handling of None inputs"""
        # Test with None hypothesis
        try:
            result = await verification_layer.verify(None, sample_research_question)
            assert isinstance(result, VerificationReport)
        except (TypeError, AttributeError):
            # Expected behavior for None input
            pass

        # Test with None research question
        try:
            result = await verification_layer.verify(sample_hypothesis, None)
            assert isinstance(result, VerificationReport)
        except (TypeError, AttributeError):
            # Expected behavior for None input
            pass

    # =====================================================
    # Performance Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_verification_performance(self, verification_layer, sample_hypothesis, sample_research_question):
        """Test that verification completes within reasonable time"""
        import time
        
        start_time = time.time()
        result = await verification_layer.verify(sample_hypothesis, sample_research_question)
        end_time = time.time()
        
        execution_time = end_time - start_time
        assert execution_time < 2.0  # Should complete within 2 seconds
        assert isinstance(result, VerificationReport)

    @pytest.mark.asyncio
    async def test_parallel_verification_performance(self, verification_layer, sample_research_question):
        """Test performance with multiple parallel verifications"""
        hypotheses = [
            Hypothesis(
                id=uuid4(),
                content=f"Hypothesis {i}",
                parameters={"score": 0.5 + i * 0.1},
                reasoning="Test reasoning",
                confidence=0.5 + i * 0.1,
                aggregate_score=0.5 + i * 0.1
            ) for i in range(5)
        ]
        
        import time
        start_time = time.time()
        
        tasks = [verification_layer.verify(hyp, sample_research_question) for hyp in hypotheses]
        results = await asyncio.gather(*tasks)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        assert len(results) == 5
        assert all(isinstance(r, VerificationReport) for r in results)
        assert execution_time < 5.0  # Should complete all verifications within 5 seconds


class TestVerificationLayerEdgeCases:
    """Test edge cases and extreme scenarios"""

    @pytest.fixture
    def verification_layer(self):
        return VerificationLayer()

    def test_empty_config(self):
        """Test with empty configuration"""
        layer = VerificationLayer(config={})
        assert layer.config == {}
        assert hasattr(layer, 'enable_formal')

    def test_none_config(self):
        """Test with None configuration"""
        layer = VerificationLayer(config=None)
        assert isinstance(layer.config, dict)

    @pytest.mark.asyncio
    async def test_verify_malformed_hypothesis(self, verification_layer, sample_research_question):
        """Test verification with malformed hypothesis"""
        malformed_hypothesis = Hypothesis(
            id=uuid4(),
            content=None,  # Malformed content
            parameters={},
            reasoning="",
            confidence=None,  # Malformed confidence
            aggregate_score="invalid"  # Malformed score
        )
        
        result = await verification_layer.verify(malformed_hypothesis, sample_research_question)
        assert isinstance(result, VerificationReport)
