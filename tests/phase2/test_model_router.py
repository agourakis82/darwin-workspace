"""
Tests for Model Router

Test coverage:
- Route selection by capability
- Cost optimization
- Latency-aware routing
- Fallback mechanisms
- Multi-provider support
"""

import pytest
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from darwin_core.app.services.model_router import (
    ModelRouter, ModelRouterConfig, ModelRoute, LLMProvider
)


class TestModelRouter:
    """Test suite for Model Router"""
    
    @pytest.fixture
    def router_config(self):
        """Standard router configuration for testing"""
        routes = [
            ModelRoute(
                model_name="gpt-3.5-turbo",
                provider=LLMProvider.OPENAI,
                cost_per_token_input=0.0000005,
                cost_per_token_output=0.0000015,
                latency_ms=500,
                capabilities=["general", "fast"]
            ),
            ModelRoute(
                model_name="gpt-4-turbo",
                provider=LLMProvider.OPENAI,
                cost_per_token_input=0.00001,
                cost_per_token_output=0.00003,
                latency_ms=1500,
                capabilities=["general", "scientific", "complex", "coding"]
            ),
            ModelRoute(
                model_name="llama-3-8b",
                provider=LLMProvider.VLLM,
                cost_per_token_input=0.00000001,
                cost_per_token_output=0.00000002,
                latency_ms=100,
                capabilities=["general", "fast", "local"]
            )
        ]
        
        return ModelRouterConfig(
            routes=routes,
            default_route_name="gpt-3.5-turbo"
        )
    
    @pytest.fixture
    def router(self, router_config):
        """Model router instance"""
        return ModelRouter(config=router_config)
    
    def test_initialization(self, router):
        """Test router initialization"""
        assert router is not None
        assert len(router.config.routes) == 3
    
    def test_select_by_capability_general(self, router):
        """Test route selection for general queries"""
        # Should select cheapest general-capable model
        route = router._select_route(capabilities_needed=["general"])
        
        # Should be llama-3-8b (cheapest general)
        assert route.model_name == "llama-3-8b"
        assert route.cost_per_token_input < 0.0000001
    
    def test_select_by_capability_scientific(self, router):
        """Test route selection for scientific queries"""
        route = router._select_route(capabilities_needed=["scientific"])
        
        # Should be gpt-4-turbo (only scientific-capable)
        assert route.model_name == "gpt-4-turbo"
        assert "scientific" in route.capabilities
    
    def test_select_by_capability_fast(self, router):
        """Test route selection for fast queries"""
        route = router._select_route(capabilities_needed=["fast"])
        
        # Should be llama-3-8b (lowest latency)
        assert route.model_name in ["llama-3-8b", "gpt-3.5-turbo"]
        assert route.latency_ms < 1000
    
    def test_select_by_multiple_capabilities(self, router):
        """Test route selection with multiple capability requirements"""
        route = router._select_route(capabilities_needed=["scientific", "coding"])
        
        # Only gpt-4-turbo has both
        assert route.model_name == "gpt-4-turbo"
    
    def test_fallback_to_default(self, router):
        """Test fallback to default when no matching route"""
        # Request impossible capability
        route = router._select_route(capabilities_needed=["quantum_computing"])
        
        # Should fallback to default
        assert route.model_name == "gpt-3.5-turbo"
    
    def test_cost_based_selection(self, router):
        """Test cost-based route selection"""
        # When multiple routes match, should select cheapest
        route = router._select_route(
            capabilities_needed=["general"],
            optimize_for="cost"
        )
        
        # Should be llama-3-8b (cheapest)
        assert route.model_name == "llama-3-8b"
        assert route.cost_per_token_input == min(
            r.cost_per_token_input for r in router.config.routes
        )
    
    def test_latency_based_selection(self, router):
        """Test latency-based route selection"""
        route = router._select_route(
            capabilities_needed=["general"],
            optimize_for="latency"
        )
        
        # Should be llama-3-8b (lowest latency)
        assert route.model_name == "llama-3-8b"
        assert route.latency_ms == min(
            r.latency_ms for r in router.config.routes
        )
    
    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_route_and_generate_mock(self, router):
        """Test route_and_generate with mock LLM"""
        # Mock LLM clients
        async def mock_generate(prompt, **kwargs):
            return f"Mock response to: {prompt}"
        
        # Inject mock
        for model_name in router.llm_clients.keys():
            router.llm_clients[model_name].generate = mock_generate
        
        response = await router.route_and_generate(
            "What is 2+2?",
            capabilities_needed=["fast"]
        )
        
        assert "Mock response" in response
    
    def test_get_route_info(self, router):
        """Test getting route information"""
        info = router.get_route_info("gpt-4-turbo")
        
        assert info["model_name"] == "gpt-4-turbo"
        assert info["provider"] == LLMProvider.OPENAI
        assert "scientific" in info["capabilities"]
    
    def test_get_all_routes(self, router):
        """Test listing all routes"""
        routes = router.get_all_routes()
        
        assert len(routes) == 3
        assert any(r["model_name"] == "gpt-4-turbo" for r in routes)
    
    def test_estimate_cost(self, router):
        """Test cost estimation"""
        route = router.config.routes[0]  # gpt-3.5-turbo
        
        cost = router.estimate_cost(
            route=route,
            input_tokens=1000,
            output_tokens=500
        )
        
        # Should be positive
        assert cost > 0
        
        # Verify calculation
        expected = (
            1000 * route.cost_per_token_input +
            500 * route.cost_per_token_output
        )
        assert abs(cost - expected) < 0.0001


class TestModelRouterOptimization:
    """Test cost optimization scenarios"""
    
    def test_cost_savings_vs_always_premium(self):
        """Test cost savings vs always using premium model"""
        routes = [
            ModelRoute(
                model_name="premium",
                provider=LLMProvider.OPENAI,
                cost_per_token_input=0.00001,
                cost_per_token_output=0.00003,
                latency_ms=1000,
                capabilities=["general", "scientific", "complex"]
            ),
            ModelRoute(
                model_name="cheap",
                provider=LLMProvider.VLLM,
                cost_per_token_input=0.00000001,
                cost_per_token_output=0.00000002,
                latency_ms=100,
                capabilities=["general", "fast"]
            )
        ]
        
        config = ModelRouterConfig(routes=routes, default_route_name="premium")
        router = ModelRouter(config=config)
        
        # Simulate 100 queries: 80 general, 20 complex
        queries = (
            [("general query", ["general"])] * 80 +
            [("complex query", ["scientific"])] * 20
        )
        
        # With router (smart)
        smart_cost = 0
        for _, caps in queries:
            route = router._select_route(capabilities_needed=caps)
            smart_cost += router.estimate_cost(route, 100, 50)
        
        # Always premium (naive)
        premium_route = routes[0]
        naive_cost = len(queries) * router.estimate_cost(premium_route, 100, 50)
        
        # Smart should be significantly cheaper
        savings = (naive_cost - smart_cost) / naive_cost
        print(f"\nCost savings: {savings:.1%}")
        
        assert savings > 0.50  # At least 50% savings


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])

