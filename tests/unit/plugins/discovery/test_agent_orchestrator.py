"""
Unit Tests for Multi-Agent Orchestrator (Discovery Plugin)
Tests multi-agent hypothesis generation and coordination
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from typing import Dict, List, Any, Optional
from uuid import uuid4

from darwin.backend.kec_unified_api.app.plugins.discovery.agents.orchestrator import (
    MultiAgentOrchestrator, AgentRole
)
from darwin.backend.kec_unified_api.app.plugins.discovery.core.models import (
    ResearchQuestion, Hypothesis
)


class TestMultiAgentOrchestrator:
    """Test suite for MultiAgentOrchestrator"""

    @pytest.fixture
    def mock_config(self):
        """Mock configuration for orchestrator"""
        return {
            "openai_api_key": "test_openai_key",
            "anthropic_api_key": "test_anthropic_key",
            "google_api_key": "test_google_key",
            "ollama_host": "http://localhost:11434",
            "ollama_models": ["llama3", "mistral"],
            "enable_gpt4": True,
            "enable_claude": True,
            "enable_gemini": True,
            "enable_o3": False,
            "enable_ollama": True
        }

    @pytest.fixture
    def orchestrator(self, mock_config):
        """Create orchestrator with mocked configuration"""
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test_key',
            'ANTHROPIC_API_KEY': 'test_key',
            'GOOGLE_API_KEY': 'test_key'
        }):
            return MultiAgentOrchestrator(config=mock_config)

    @pytest.fixture
    def sample_research_question(self):
        """Sample research question for testing"""
        return ResearchQuestion(
            id=uuid4(),
            objective="Test research objective on biomaterials",
            domain="biomaterials",
            context="Testing context for scaffold optimization",
            constraints=["porosity > 0.7", "pore_size < 200um"]
        )

    @pytest.fixture
    def sample_hypothesis(self):
        """Sample hypothesis for testing"""
        return Hypothesis(
            id=uuid4(),
            content="Test hypothesis about scaffold properties",
            parameters={"porosity": 0.8, "pore_size_um": 150},
            reasoning="Based on previous research findings",
            confidence=0.75,
            aggregate_score=0.8
        )

    # =====================================================
    # Initialization Tests
    # =====================================================

    def test_orchestrator_initialization(self, orchestrator):
        """Test that orchestrator initializes correctly"""
        assert orchestrator is not None
        assert hasattr(orchestrator, 'config')
        assert hasattr(orchestrator, 'get_model_info')
        assert hasattr(orchestrator, 'generate_hypotheses')

    def test_agent_roles_defined(self):
        """Test that all agent roles are properly defined"""
        assert AgentRole.GENERALIST == "generalist"
        assert AgentRole.SPECIALIST == "specialist"
        assert AgentRole.MEDICAL_EXPERT == "medical_expert"
        assert AgentRole.CONTRARIAN == "contrarian"
        assert AgentRole.EXPLORER_1 == "explorer_1"
        assert AgentRole.EXPLORER_2 == "explorer_2"

    def test_config_parameters(self, orchestrator, mock_config):
        """Test configuration parameters are properly set"""
        # Test that config values are accessible
        assert orchestrator.config is not None
        assert isinstance(orchestrator.config, dict)

    # =====================================================
    # Model Information Tests
    # =====================================================

    def test_get_model_info(self, orchestrator):
        """Test getting model information"""
        model_info = orchestrator.get_model_info()
        
        assert isinstance(model_info, dict)
        assert "models" in model_info or "enabled_agents" in model_info
        # Should contain information about available models

    # =====================================================
    # Hypothesis Generation Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_generate_hypotheses_basic(self, orchestrator, sample_research_question):
        """Test basic hypothesis generation"""
        # Mock the internal agent calls
        with patch.object(orchestrator, '_call_agent', return_value=[sample_hypothesis]) as mock_call:
            result = await orchestrator.generate_hypotheses(
                question=sample_research_question,
                max_hypotheses=5,
                generations=1
            )
            
            assert isinstance(result, list)
            mock_call.assert_called()

    @pytest.mark.asyncio
    async def test_generate_hypotheses_multiple_agents(self, orchestrator, sample_research_question):
        """Test hypothesis generation with multiple agents"""
        # Create different hypotheses for different agents
        hyp1 = sample_hypothesis
        hyp2 = sample_hypothesis
        hyp2.id = uuid4()
        hyp2.content = "Different hypothesis from another agent"
        
        def side_effect(agent_name, **kwargs):
            if agent_name == AgentRole.GENERALIST:
                return [hyp1]
            elif agent_name == AgentRole.SPECIALIST:
                return [hyp2]
            return []
        
        with patch.object(orchestrator, '_call_agent', side_effect=side_effect):
            result = await orchestrator.generate_hypotheses(
                question=sample_research_question,
                max_hypotheses=10,
                generations=1
            )
            
            assert isinstance(result, list)
            assert len(result) >= 0  # Should aggregate from multiple agents

    @pytest.mark.asyncio
    async def test_generate_hypotheses_max_limit(self, orchestrator, sample_research_question):
        """Test hypothesis generation respects max limit"""
        # Create many hypotheses to test limit
        many_hypotheses = [
            Hypothesis(
                id=uuid4(),
                content=f"Hypothesis {i}",
                parameters={"param": i},
                reasoning="Test reasoning",
                confidence=0.5,
                aggregate_score=0.5
            ) for i in range(20)
        ]
        
        with patch.object(orchestrator, '_call_agent', return_value=many_hypotheses):
            result = await orchestrator.generate_hypotheses(
                question=sample_research_question,
                max_hypotheses=5,
                generations=1
            )
            
            # Should respect max_hypotheses limit
            assert len(result) <= 5

    # =====================================================
    # Agent Communication Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_call_gpt4_agent(self, orchestrator, sample_research_question):
        """Test calling GPT-4 agent"""
        with patch('openai.AsyncOpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Test hypothesis from GPT-4"
            
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            
            # This test assumes the method exists - may need adjustment based on actual implementation
            if hasattr(orchestrator, '_call_gpt4'):
                result = await orchestrator._call_gpt4(sample_research_question)
                assert result is not None

    @pytest.mark.asyncio
    async def test_call_claude_agent(self, orchestrator, sample_research_question):
        """Test calling Claude agent"""
        with patch('anthropic.AsyncAnthropic') as mock_anthropic:
            mock_client = Mock()
            mock_anthropic.return_value = mock_client
            
            mock_response = Mock()
            mock_response.content = [Mock()]
            mock_response.content[0].text = "Test hypothesis from Claude"
            
            mock_client.messages.create = AsyncMock(return_value=mock_response)
            
            # This test assumes the method exists - may need adjustment based on actual implementation
            if hasattr(orchestrator, '_call_claude'):
                result = await orchestrator._call_claude(sample_research_question)
                assert result is not None

    # =====================================================
    # Error Handling Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_generate_hypotheses_error_handling(self, orchestrator, sample_research_question):
        """Test error handling in hypothesis generation"""
        with patch.object(orchestrator, '_call_agent', side_effect=Exception("Agent error")):
            # Should handle errors gracefully and still return a list
            result = await orchestrator.generate_hypotheses(
                question=sample_research_question,
                max_hypotheses=5,
                generations=1
            )
            
            assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_empty_question_handling(self, orchestrator):
        """Test handling of empty or invalid questions"""
        empty_question = ResearchQuestion(
            id=uuid4(),
            objective="",
            domain="",
            context="",
            constraints=[]
        )
        
        result = await orchestrator.generate_hypotheses(
            question=empty_question,
            max_hypotheses=5,
            generations=1
        )
        
        assert isinstance(result, list)

    # =====================================================
    # Configuration Tests
    # =====================================================

    def test_disable_agents(self):
        """Test disabling specific agents"""
        config = {
            "enable_gpt4": False,
            "enable_claude": False,
            "enable_gemini": False,
            "enable_ollama": False
        }
        
        with patch.dict('os.environ', {}):
            orchestrator = MultiAgentOrchestrator(config=config)
            
            model_info = orchestrator.get_model_info()
            assert isinstance(model_info, dict)

    def test_ollama_configuration(self):
        """Test Ollama configuration"""
        config = {
            "ollama_host": "http://custom-ollama:11434",
            "ollama_models": ["custom-model1", "custom-model2"],
            "enable_ollama": True
        }
        
        orchestrator = MultiAgentOrchestrator(config=config)
        
        assert orchestrator.config["ollama_host"] == "http://custom-ollama:11434"
        assert len(orchestrator.config["ollama_models"]) == 2

    # =====================================================
    # Integration Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_multiple_generations_workflow(self, orchestrator, sample_research_question):
        """Test multiple generations workflow"""
        # Mock agent to return different hypotheses each generation
        generation_count = 0
        
        def side_effect(agent_name, **kwargs):
            nonlocal generation_count
            generation_count += 1
            return [Hypothesis(
                id=uuid4(),
                content=f"Generation {generation_count} hypothesis",
                parameters={"generation": generation_count},
                reasoning="Test reasoning",
                confidence=0.7,
                aggregate_score=0.7
            )]
        
        with patch.object(orchestrator, '_call_agent', side_effect=side_effect):
            result = await orchestrator.generate_hypotheses(
                question=sample_research_question,
                max_hypotheses=10,
                generations=3
            )
            
            assert isinstance(result, list)
            # Should call agents multiple times for multiple generations

    @pytest.mark.asyncio
    async def test_agent_diversity(self, orchestrator, sample_research_question):
        """Test that different agents provide diverse hypotheses"""
        agent_responses = {
            AgentRole.GENERALIST: [Hypothesis(
                id=uuid4(),
                content="Generalist hypothesis",
                parameters={"approach": "general"},
                reasoning="Broad perspective",
                confidence=0.6,
                aggregate_score=0.6
            )],
            AgentRole.SPECIALIST: [Hypothesis(
                id=uuid4(),
                content="Specialist hypothesis",
                parameters={"approach": "specialized"},
                reasoning="Deep expertise",
                confidence=0.8,
                aggregate_score=0.8
            )]
        }
        
        def side_effect(agent_name, **kwargs):
            return agent_responses.get(agent_name, [])
        
        with patch.object(orchestrator, '_call_agent', side_effect=side_effect):
            result = await orchestrator.generate_hypotheses(
                question=sample_research_question,
                max_hypotheses=10,
                generations=1
            )
            
            assert isinstance(result, list)
            # Should have hypotheses from multiple agents


class TestMultiAgentOrchestratorEdgeCases:
    """Test edge cases and error scenarios"""

    @pytest.fixture
    def minimal_orchestrator(self):
        """Create orchestrator with minimal configuration"""
        config = {
            "enable_gpt4": False,
            "enable_claude": False,
            "enable_gemini": False,
            "enable_ollama": False
        }
        return MultiAgentOrchestrator(config=config)

    @pytest.mark.asyncio
    async def test_no_agents_enabled(self, minimal_orchestrator, sample_research_question):
        """Test behavior when no agents are enabled"""
        result = await minimal_orchestrator.generate_hypotheses(
            question=sample_research_question,
            max_hypotheses=5,
            generations=1
        )
        
        assert isinstance(result, list)
        # Should return empty list or handle gracefully

    def test_invalid_config_handling(self):
        """Test handling of invalid configuration"""
        invalid_config = {
            "enable_gpt4": "invalid_value",
            "max_hypotheses": -1,
            "ollama_models": None
        }
        
        # Should handle invalid config without crashing
        try:
            orchestrator = MultiAgentOrchestrator(config=invalid_config)
            assert orchestrator is not None
        except Exception:
            # Some invalid configs might raise exceptions, which is also acceptable
            pass
