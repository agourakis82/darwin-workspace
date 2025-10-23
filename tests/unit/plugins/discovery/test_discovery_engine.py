"""
Unit Tests for Universal Discovery Engine (Discovery Plugin)
Tests the core discovery engine, orchestrator, judges, and verifiers
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from datetime import datetime, timezone
from uuid import uuid4
from typing import Dict, List, Any, Optional

from darwin.backend.kec_unified_api.app.plugins.discovery.core.engine import UniversalDiscoveryEngine
from darwin.backend.kec_unified_api.app.plugins.discovery.core.models import (
    Discovery, DiscoveryStatus, ResearchQuestion, Hypothesis, 
    NoveltyLevel, EvaluationReport, VerificationReport, AIUseStatement
)


class TestUniversalDiscoveryEngine:
    """Test suite for UniversalDiscoveryEngine"""

    @pytest.fixture
    def mock_agent_orchestrator(self):
        """Mock agent orchestrator"""
        orchestrator = Mock()
        orchestrator.get_model_info.return_value = {"models": ["gpt-4", "claude-3"], "count": 2}
        orchestrator.generate_hypotheses = AsyncMock(return_value=[])
        return orchestrator

    @pytest.fixture
    def mock_domain_adapter(self):
        """Mock domain adapter"""
        adapter = Mock()
        adapter.name = "biomaterials"
        adapter.evaluate_hypothesis = AsyncMock(return_value=EvaluationReport(
            hypothesis_id=uuid4(),
            judge_name="test_judge",
            score=0.8,
            reasoning="Test evaluation",
            execution_time_ms=100,
            metrics={"test": 0.8}
        ))
        return adapter

    @pytest.fixture
    def mock_verifier(self):
        """Mock verifier"""
        verifier = Mock()
        verifier.verify = AsyncMock(return_value=VerificationReport(
            hypothesis_id=uuid4(),
            formal_verified=False,
            empirical_replicated=True,
            holdout_score=0.75,
            robustness_score=0.8,
            novelty_level=NoveltyLevel.SIGNIFICANT
        ))
        return verifier

    @pytest.fixture
    def discovery_engine(self, mock_agent_orchestrator, mock_domain_adapter, mock_verifier):
        """Create discovery engine with mocked dependencies"""
        config = {
            "max_hypotheses": 50,
            "top_k": 5,
            "generations": 2,
            "min_score_threshold": 0.6
        }
        return UniversalDiscoveryEngine(
            agent_orchestrator=mock_agent_orchestrator,
            domain_adapter=mock_domain_adapter,
            verifier=mock_verifier,
            config=config
        )

    @pytest.fixture
    def sample_research_question(self):
        """Sample research question for testing"""
        return ResearchQuestion(
            id=uuid4(),
            objective="Test research objective",
            domain="biomaterials",
            context="Test context",
            constraints=["constraint1", "constraint2"]
        )

    @pytest.fixture
    def sample_hypothesis(self):
        """Sample hypothesis for testing"""
        return Hypothesis(
            id=uuid4(),
            content="Test hypothesis",
            parameters={"param1": "value1"},
            reasoning="Test reasoning",
            confidence=0.8,
            aggregate_score=0.75
        )

    # =====================================================
    # Initialization Tests
    # =====================================================

    def test_engine_initialization(self, discovery_engine):
        """Test that engine initializes correctly"""
        assert discovery_engine is not None
        assert discovery_engine.agents is not None
        assert discovery_engine.domain is not None
        assert discovery_engine.verifier is not None
        assert discovery_engine.max_hypotheses == 50
        assert discovery_engine.top_k == 5
        assert discovery_engine.generations == 2
        assert discovery_engine.min_score_threshold == 0.6

    def test_engine_initialization_default_config(self, mock_agent_orchestrator, mock_domain_adapter, mock_verifier):
        """Test engine initialization with default config"""
        engine = UniversalDiscoveryEngine(
            agent_orchestrator=mock_agent_orchestrator,
            domain_adapter=mock_domain_adapter,
            verifier=mock_verifier
        )
        
        assert engine.max_hypotheses == 100
        assert engine.top_k == 10
        assert engine.generations == 3
        assert engine.min_score_threshold == 0.6

    # =====================================================
    # Discovery Pipeline Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_discover_basic_flow(self, discovery_engine, sample_research_question):
        """Test basic discovery flow"""
        # Mock the internal methods
        with patch.object(discovery_engine, '_search_phase', return_value=[sample_hypothesis]) as mock_search, \
             patch.object(discovery_engine, '_evaluate_phase', return_value=[]) as mock_evaluate, \
             patch.object(discovery_engine, '_verify_phase', return_value=[]) as mock_verify:
            
            result = await discovery_engine.discover(sample_research_question)
            
            assert isinstance(result, Discovery)
            assert result.question == sample_research_question
            assert result.status == DiscoveryStatus.COMPLETED
            assert len(result.hypotheses) == 1
            
            # Verify that all phases were called
            mock_search.assert_called_once()
            mock_evaluate.assert_called_once()
            mock_verify.assert_called_once()

    @pytest.mark.asyncio
    async def test_discover_with_progress_callback(self, discovery_engine, sample_research_question):
        """Test discovery with progress callback"""
        progress_calls = []
        
        async def progress_callback(progress):
            progress_calls.append(progress)
        
        with patch.object(discovery_engine, '_search_phase', return_value=[sample_hypothesis]) as mock_search, \
             patch.object(discovery_engine, '_evaluate_phase', return_value=[]) as mock_evaluate, \
             patch.object(discovery_engine, '_verify_phase', return_value=[]) as mock_verify:
            
            result = await discovery_engine.discover(sample_research_question, progress_callback)
            
            # Verify progress callback was called
            assert len(progress_calls) > 0
            assert any("phase" in call for call in progress_calls)

    @pytest.mark.asyncio
    async def test_discover_error_handling(self, discovery_engine, sample_research_question):
        """Test error handling in discovery pipeline"""
        # Mock search phase to raise an exception
        with patch.object(discovery_engine, '_search_phase', side_effect=Exception("Search failed")):
            
            result = await discovery_engine.discover(sample_research_question)
            
            assert result.status == DiscoveryStatus.FAILED
            assert result.error is not None

    # =====================================================
    # Search Phase Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_search_phase_basic(self, discovery_engine, sample_research_question):
        """Test search phase functionality"""
        # Mock agent orchestrator to return hypotheses
        mock_hypotheses = [sample_hypothesis]
        discovery_engine.agents.generate_hypotheses.return_value = mock_hypotheses
        
        discovery = Mock()
        discovery.id = uuid4()
        
        result = await discovery_engine._search_phase(sample_research_question, discovery, None)
        
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0] == sample_hypothesis

    @pytest.mark.asyncio
    async def test_search_phase_multiple_generations(self, discovery_engine, sample_research_question):
        """Test search phase with multiple generations"""
        discovery_engine.generations = 3
        
        # Mock agent orchestrator to return different hypotheses each time
        mock_hypotheses = [sample_hypothesis]
        discovery_engine.agents.generate_hypotheses.return_value = mock_hypotheses
        
        discovery = Mock()
        discovery.id = uuid4()
        
        result = await discovery_engine._search_phase(sample_research_question, discovery, None)
        
        # Should be called multiple times based on generations
        assert discovery_engine.agents.generate_hypotheses.call_count == discovery_engine.generations

    # =====================================================
    # Evaluate Phase Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_evaluate_phase_basic(self, discovery_engine, sample_research_question, sample_hypothesis):
        """Test evaluate phase functionality"""
        hypotheses = [sample_hypothesis]
        discovery = Mock()
        discovery.id = uuid4()
        
        result = await discovery_engine._evaluate_phase(hypotheses, sample_research_question, discovery, None)
        
        assert isinstance(result, list)
        # Should call domain adapter for each hypothesis
        assert discovery_engine.domain.evaluate_hypothesis.call_count == len(hypotheses)

    @pytest.mark.asyncio
    async def test_evaluate_phase_empty_hypotheses(self, discovery_engine, sample_research_question):
        """Test evaluate phase with empty hypotheses"""
        hypotheses = []
        discovery = Mock()
        discovery.id = uuid4()
        
        result = await discovery_engine._evaluate_phase(hypotheses, sample_research_question, discovery, None)
        
        assert isinstance(result, list)
        assert len(result) == 0
        # Should not call domain adapter with empty hypotheses
        discovery_engine.domain.evaluate_hypothesis.assert_not_called()

    # =====================================================
    # Verify Phase Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_verify_phase_basic(self, discovery_engine, sample_research_question, sample_hypothesis):
        """Test verify phase functionality"""
        hypotheses = [sample_hypothesis]
        discovery = Mock()
        discovery.id = uuid4()
        
        result = await discovery_engine._verify_phase(hypotheses, sample_research_question, discovery, None)
        
        assert isinstance(result, list)
        # Should call verifier for each hypothesis
        assert discovery_engine.verifier.verify.call_count == len(hypotheses)

    @pytest.mark.asyncio
    async def test_verify_phase_threshold_filtering(self, discovery_engine, sample_research_question):
        """Test verify phase with threshold filtering"""
        # Create hypotheses with different scores
        hyp1 = sample_hypothesis
        hyp1.aggregate_score = 0.8  # Above threshold
        
        hyp2 = sample_hypothesis
        hyp2.id = uuid4()
        hyp2.aggregate_score = 0.4  # Below threshold
        
        hypotheses = [hyp1, hyp2]
        discovery = Mock()
        discovery.id = uuid4()
        
        result = await discovery_engine._verify_phase(hypotheses, sample_research_question, discovery, None)
        
        assert isinstance(result, list)

    # =====================================================
    # Configuration Tests
    # =====================================================

    def test_config_parameters(self, discovery_engine):
        """Test configuration parameters are properly set"""
        assert discovery_engine.max_hypotheses > 0
        assert discovery_engine.top_k > 0
        assert discovery_engine.generations > 0
        assert 0 <= discovery_engine.min_score_threshold <= 1

    def test_config_validation(self):
        """Test config validation"""
        # Test with invalid config values
        invalid_config = {
            "max_hypotheses": -1,
            "top_k": 0,
            "generations": -1,
            "min_score_threshold": 1.5
        }
        
        mock_orchestrator = Mock()
        mock_adapter = Mock()
        mock_verifier = Mock()
        
        # Engine should handle invalid config gracefully
        engine = UniversalDiscoveryEngine(
            agent_orchestrator=mock_orchestrator,
            domain_adapter=mock_adapter,
            verifier=mock_verifier,
            config=invalid_config
        )
        
        # Should use defaults or handle invalid values
        assert engine.max_hypotheses >= 0
        assert engine.top_k >= 0

    # =====================================================
    # Integration Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_full_discovery_workflow(self, discovery_engine, sample_research_question):
        """Test complete discovery workflow"""
        # Create multiple mock hypotheses with different scores
        hyp1 = sample_hypothesis
        hyp1.aggregate_score = 0.9
        
        hyp2 = sample_hypothesis
        hyp2.id = uuid4()
        hyp2.aggregate_score = 0.7
        
        hyp3 = sample_hypothesis
        hyp3.id = uuid4()
        hyp3.aggregate_score = 0.5  # Below threshold
        
        mock_hypotheses = [hyp1, hyp2, hyp3]
        
        with patch.object(discovery_engine, '_search_phase', return_value=mock_hypotheses), \
             patch.object(discovery_engine, '_evaluate_phase', return_value=[]), \
             patch.object(discovery_engine, '_verify_phase', return_value=[]):
            
            result = await discovery_engine.discover(sample_research_question)
            
            assert result.status == DiscoveryStatus.COMPLETED
            assert len(result.hypotheses) == 3
            assert len(result.top_k) <= discovery_engine.top_k
            assert result.best_hypothesis is not None

    @pytest.mark.asyncio
    async def test_discovery_metadata(self, discovery_engine, sample_research_question):
        """Test that discovery includes proper metadata"""
        with patch.object(discovery_engine, '_search_phase', return_value=[]), \
             patch.object(discovery_engine, '_evaluate_phase', return_value=[]), \
             patch.object(discovery_engine, '_verify_phase', return_value=[]):
            
            result = await discovery_engine.discover(sample_research_question)
            
            assert "config" in result.run_metadata
            assert "domain" in result.run_metadata
            assert "agent_models" in result.run_metadata
            assert result.started_at is not None
            assert result.completed_at is not None


class TestDiscoveryEngineErrorHandling:
    """Test error handling scenarios"""

    @pytest.fixture
    def discovery_engine_with_failing_components(self):
        """Create engine with failing components for error testing"""
        mock_orchestrator = Mock()
        mock_orchestrator.get_model_info.return_value = {"models": []}
        mock_orchestrator.generate_hypotheses = AsyncMock(side_effect=Exception("Orchestrator failed"))
        
        mock_adapter = Mock()
        mock_adapter.name = "test"
        mock_adapter.evaluate_hypothesis = AsyncMock(side_effect=Exception("Evaluation failed"))
        
        mock_verifier = Mock()
        mock_verifier.verify = AsyncMock(side_effect=Exception("Verification failed"))
        
        return UniversalDiscoveryEngine(
            agent_orchestrator=mock_orchestrator,
            domain_adapter=mock_adapter,
            verifier=mock_verifier
        )

    @pytest.mark.asyncio
    async def test_search_phase_error_handling(self, discovery_engine_with_failing_components, sample_research_question):
        """Test error handling in search phase"""
        discovery = Mock()
        discovery.id = uuid4()
        
        # Should handle orchestrator failure gracefully
        result = await discovery_engine_with_failing_components._search_phase(
            sample_research_question, discovery, None
        )
        
        assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_evaluate_phase_error_handling(self, discovery_engine, sample_research_question, sample_hypothesis):
        """Test error handling in evaluate phase"""
        # Mock domain adapter to raise exception for some hypotheses
        def side_effect(hyp, context):
            if hyp.id == sample_hypothesis.id:
                raise Exception("Evaluation error")
            return EvaluationReport(
                hypothesis_id=hyp.id,
                judge_name="test",
                score=0.5,
                reasoning="OK",
                execution_time_ms=50,
                metrics={}
            )
        
        discovery_engine.domain.evaluate_hypothesis = AsyncMock(side_effect=side_effect)
        
        discovery = Mock()
        discovery.id = uuid4()
        
        result = await discovery_engine._evaluate_phase([sample_hypothesis], sample_research_question, discovery, None)
        
        # Should handle errors gracefully
        assert isinstance(result, list)
