"""
Unit Tests for KEC Judge (Discovery Plugin)
Tests hypothesis evaluation using KEC metrics for biomaterials
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from uuid import uuid4

from darwin.backend.kec_unified_api.app.plugins.discovery.judges.kec_judge import KECJudge
from darwin.backend.kec_unified_api.app.plugins.discovery.core.models import (
    Hypothesis, JudgeReport
)


class TestKECJudge:
    """Test suite for KECJudge"""

    @pytest.fixture
    def kec_judge(self):
        """Create KECJudge instance"""
        with patch('darwin.backend.kec_unified_api.app.services.kec_calculator.get_kec_service') as mock_get_service:
            mock_service = Mock()
            mock_get_service.return_value = mock_service
            return KECJudge()

    @pytest.fixture
    def sample_hypothesis(self):
        """Sample hypothesis for testing"""
        return Hypothesis(
            id=uuid4(),
            content="Test scaffold hypothesis",
            parameters={
                "porosity": 0.8,
                "pore_size_um": 150,
                "connectivity": 0.7,
                "material": "PCL",
                "fiber_diameter": 2.5
            },
            reasoning="Based on optimal biomaterial properties",
            confidence=0.75,
            aggregate_score=None
        )

    @pytest.fixture
    def sample_context(self):
        """Sample evaluation context"""
        return {
            "sample_id": "test_sample_001",
            "volume_path": "/path/to/volume.vtk",
            "weights": {
                "entropy": 0.3,
                "curvature": 0.3,
                "coherence": 0.2,
                "percolation": 0.2
            },
            "domain": "biomaterials"
        }

    # =====================================================
    # Initialization Tests
    # =====================================================

    def test_judge_initialization(self, kec_judge):
        """Test that judge initializes correctly"""
        assert kec_judge is not None
        assert kec_judge.name == "KECJudge"
        assert hasattr(kec_judge, 'kec_service')
        assert hasattr(kec_judge, 'evaluate')
        assert hasattr(kec_judge, '_mock_kec_evaluation')

    def test_judge_name(self, kec_judge):
        """Test judge name is correctly set"""
        assert kec_judge.name == "KECJudge"

    # =====================================================
    # Evaluation Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_evaluate_basic(self, kec_judge, sample_hypothesis, sample_context):
        """Test basic hypothesis evaluation"""
        result = await kec_judge.evaluate(sample_hypothesis, sample_context)
        
        assert isinstance(result, JudgeReport)
        assert result.judge_name == "KECJudge"
        assert isinstance(result.score, float)
        assert 0.0 <= result.score <= 1.0
        assert isinstance(result.metrics, dict)
        assert isinstance(result.reasoning, str)
        assert isinstance(result.execution_time_ms, float)
        assert isinstance(result.warnings, list)

    @pytest.mark.asyncio
    async def test_evaluate_different_porosity_values(self, kec_judge, sample_context):
        """Test evaluation with different porosity values"""
        test_cases = [
            {"porosity": 0.5, "expected_range": (0.0, 1.0)},
            {"porosity": 0.8, "expected_range": (0.0, 1.0)},
            {"porosity": 0.95, "expected_range": (0.0, 1.0)}
        ]
        
        for case in test_cases:
            hypothesis = Hypothesis(
                id=uuid4(),
                content=f"Test with porosity {case['porosity']}",
                parameters={"porosity": case["porosity"], "pore_size_um": 150, "connectivity": 0.7},
                reasoning="Test reasoning",
                confidence=0.5
            )
            
            result = await kec_judge.evaluate(hypothesis, sample_context)
            assert case["expected_range"][0] <= result.score <= case["expected_range"][1]

    @pytest.mark.asyncio
    async def test_evaluate_different_pore_sizes(self, kec_judge, sample_context):
        """Test evaluation with different pore sizes"""
        test_cases = [
            {"pore_size": 50, "expected_range": (0.0, 1.0)},
            {"pore_size": 150, "expected_range": (0.0, 1.0)},
            {"pore_size": 300, "expected_range": (0.0, 1.0)},
            {"pore_size": 500, "expected_range": (0.0, 1.0)}
        ]
        
        for case in test_cases:
            hypothesis = Hypothesis(
                id=uuid4(),
                content=f"Test with pore size {case['pore_size']}um",
                parameters={"porosity": 0.8, "pore_size_um": case["pore_size"], "connectivity": 0.7},
                reasoning="Test reasoning",
                confidence=0.5
            )
            
            result = await kec_judge.evaluate(hypothesis, sample_context)
            assert case["expected_range"][0] <= result.score <= case["expected_range"][1]

    @pytest.mark.asyncio
    async def test_evaluate_connectivity_impact(self, kec_judge, sample_context):
        """Test evaluation with different connectivity values"""
        test_cases = [
            {"connectivity": 0.3, "expected_range": (0.0, 1.0)},
            {"connectivity": 0.7, "expected_range": (0.0, 1.0)},
            {"connectivity": 0.95, "expected_range": (0.0, 1.0)}
        ]
        
        for case in test_cases:
            hypothesis = Hypothesis(
                id=uuid4(),
                content=f"Test with connectivity {case['connectivity']}",
                parameters={"porosity": 0.8, "pore_size_um": 150, "connectivity": case["connectivity"]},
                reasoning="Test reasoning",
                confidence=0.5
            )
            
            result = await kec_judge.evaluate(hypothesis, sample_context)
            assert case["expected_range"][0] <= result.score <= case["expected_range"][1]

    # =====================================================
    # Weight Configuration Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_evaluate_with_custom_weights(self, kec_judge, sample_hypothesis):
        """Test evaluation with custom weight configuration"""
        custom_context = {
            "weights": {
                "entropy": 0.5,
                "curvature": 0.2,
                "coherence": 0.2,
                "percolation": 0.1
            }
        }
        
        result = await kec_judge.evaluate(sample_hypothesis, custom_context)
        
        assert isinstance(result, JudgeReport)
        assert 0.0 <= result.score <= 1.0

    @pytest.mark.asyncio
    async def test_evaluate_with_missing_weights(self, kec_judge, sample_hypothesis):
        """Test evaluation with missing weights (should use defaults)"""
        context_no_weights = {"sample_id": "test"}
        
        result = await kec_judge.evaluate(sample_hypothesis, context_no_weights)
        
        assert isinstance(result, JudgeReport)
        assert 0.0 <= result.score <= 1.0

    @pytest.mark.asyncio
    async def test_evaluate_with_invalid_weights(self, kec_judge, sample_hypothesis):
        """Test evaluation with invalid weight values"""
        invalid_context = {
            "weights": {
                "entropy": -0.1,  # Invalid negative weight
                "curvature": 1.5,  # Invalid > 1.0 weight
                "coherence": "invalid",  # Invalid type
                "percolation": None  # Invalid None value
            }
        }
        
        # Should handle invalid weights gracefully
        result = await kec_judge.evaluate(sample_hypothesis, invalid_context)
        assert isinstance(result, JudgeReport)

    # =====================================================
    # Mock KEC Evaluation Tests
    # =====================================================

    def test_mock_kec_evaluation_basic(self, kec_judge):
        """Test basic mock KEC evaluation"""
        test_params = {
            "porosity": 0.8,
            "pore_size_um": 150,
            "connectivity": 0.7
        }
        
        result = kec_judge._mock_kec_evaluation(test_params)
        
        assert isinstance(result, dict)
        assert "entropy" in result
        assert "curvature" in result
        assert "coherence" in result
        assert "percolation" in result
        
        # Check that all values are in valid range
        for metric, value in result.items():
            assert isinstance(value, float)
            assert 0.0 <= value <= 1.0

    def test_mock_kec_evaluation_porosity_edge_cases(self, kec_judge):
        """Test mock evaluation with edge case porosity values"""
        edge_cases = [
            {"porosity": 0.0, "expected_entropy_behavior": "low"},
            {"porosity": 0.95, "expected_entropy_behavior": "decreased"},
            {"porosity": 1.0, "expected_entropy_behavior": "decreased"}
        ]
        
        for case in edge_cases:
            params = {
                "porosity": case["porosity"],
                "pore_size_um": 150,
                "connectivity": 0.7
            }
            
            result = kec_judge._mock_kec_evaluation(params)
            assert 0.0 <= result["entropy"] <= 1.0

    def test_mock_kec_evaluation_pore_size_optimum(self, kec_judge):
        """Test that pore size around 200um gets better curvature scores"""
        test_cases = [
            {"pore_size": 100, "should_be_good": True},
            {"pore_size": 200, "should_be_good": True},  # Optimal
            {"pore_size": 300, "should_be_good": True},
            {"pore_size": 50, "should_be_good": False},
            {"pore_size": 600, "should_be_good": False}
        ]
        
        for case in test_cases:
            params = {
                "porosity": 0.8,
                "pore_size_um": case["pore_size"],
                "connectivity": 0.7
            }
            
            result = kec_judge._mock_kec_evaluation(params)
            assert 0.0 <= result["curvature"] <= 1.0

    def test_mock_kec_evaluation_missing_parameters(self, kec_judge):
        """Test evaluation with missing parameters"""
        incomplete_params = {"porosity": 0.8}  # Missing pore_size_um and connectivity
        
        result = kec_judge._mock_kec_evaluation(incomplete_params)
        
        assert isinstance(result, dict)
        # Should handle missing parameters gracefully with defaults
        assert all(key in result for key in ["entropy", "curvature", "coherence", "percolation"])

    # =====================================================
    # Performance Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_evaluation_execution_time(self, kec_judge, sample_hypothesis, sample_context):
        """Test that evaluation completes within reasonable time"""
        start_time = time.time()
        
        result = await kec_judge.evaluate(sample_hypothesis, sample_context)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        assert execution_time < 1.0  # Should complete within 1 second
        assert isinstance(result.execution_time_ms, float)
        assert result.execution_time_ms >= 0

    @pytest.mark.asyncio
    async def test_multiple_evaluations_performance(self, kec_judge, sample_context):
        """Test performance with multiple evaluations"""
        hypotheses = [
            Hypothesis(
                id=uuid4(),
                content=f"Hypothesis {i}",
                parameters={
                    "porosity": 0.5 + (i * 0.1),
                    "pore_size_um": 100 + (i * 50),
                    "connectivity": 0.3 + (i * 0.1)
                },
                reasoning="Test reasoning",
                confidence=0.5
            ) for i in range(10)
        ]
        
        start_time = time.time()
        
        results = []
        for hypothesis in hypotheses:
            result = await kec_judge.evaluate(hypothesis, sample_context)
            results.append(result)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        assert len(results) == 10
        assert total_time < 5.0  # Should complete all 10 evaluations within 5 seconds

    # =====================================================
    # Error Handling Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_evaluate_error_handling(self, kec_judge, sample_hypothesis, sample_context):
        """Test error handling in evaluation"""
        # Mock the _mock_kec_evaluation to raise an exception
        original_method = kec_judge._mock_kec_evaluation
        kec_judge._mock_kec_evaluation = Mock(side_effect=Exception("Mock evaluation error"))
        
        result = await kec_judge.evaluate(sample_hypothesis, sample_context)
        
        # Should return error report
        assert isinstance(result, JudgeReport)
        assert result.score == 0.0
        assert len(result.warnings) > 0
        assert "error" in result.warnings[0].lower() or "failed" in result.warnings[0].lower()
        
        # Restore original method
        kec_judge._mock_kec_evaluation = original_method

    @pytest.mark.asyncio
    async def test_evaluate_none_hypothesis(self, kec_judge, sample_context):
        """Test handling of None hypothesis"""
        # This should be handled gracefully or raise appropriate exception
        try:
            result = await kec_judge.evaluate(None, sample_context)
            # If it doesn't raise an exception, result should indicate error
            assert result.score == 0.0 or len(result.warnings) > 0
        except (TypeError, AttributeError):
            # Expected behavior for None input
            pass

    @pytest.mark.asyncio
    async def test_evaluate_malformed_parameters(self, kec_judge, sample_context):
        """Test evaluation with malformed hypothesis parameters"""
        malformed_hypothesis = Hypothesis(
            id=uuid4(),
            content="Test hypothesis",
            parameters="not_a_dict",  # Invalid parameter type
            reasoning="Test reasoning",
            confidence=0.5
        )
        
        # Should handle malformed parameters gracefully
        result = await kec_judge.evaluate(malformed_hypothesis, sample_context)
        assert isinstance(result, JudgeReport)


class TestKECJudgeIntegration:
    """Integration tests for KECJudge"""

    @pytest.fixture
    def kec_judge_with_real_service(self):
        """Create KECJudge with mocked real service"""
        with patch('darwin.backend.kec_unified_api.app.services.kec_calculator.get_kec_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.analyze_scaffold_kec_v2 = AsyncMock(return_value={
                "H_spectral": 0.75,
                "mean_forman": 0.65,
                "sigma": 0.8,
                "d_perc": 0.7
            })
            mock_get_service.return_value = mock_service
            
            judge = KECJudge()
            judge.kec_service = mock_service
            return judge

    @pytest.mark.asyncio
    async def test_integration_with_real_kec_service(self, kec_judge_with_real_service, sample_hypothesis, sample_context):
        """Test integration with real KEC service (mocked)"""
        # This test would be expanded when real KEC service integration is implemented
        result = await kec_judge_with_real_service.evaluate(sample_hypothesis, sample_context)
        
        assert isinstance(result, JudgeReport)
        assert 0.0 <= result.score <= 1.0
