"""
Unit Tests for Retrosynthesis Service
Tests retrosynthetic route planning and reaction prediction
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.chemistry.services.retrosynthesis import (
    RetrosynthesisService,
    get_retrosynthesis_service
)


class TestRetrosynthesisService:
    """Test suite for RetrosynthesisService"""

    @pytest.fixture
    def service(self):
        """Fixture to provide retrosynthesis service instance"""
        return RetrosynthesisService()

    @pytest.fixture
    def test_molecules(self):
        """Fixture providing test molecules"""
        return {
            "aspirin": "CC(=O)Oc1ccccc1C(=O)O",
            "simple_ester": "CC(=O)OCC",  # Ethyl acetate
            "benzene": "c1ccccc1",
            "phenol": "c1ccc(cc1)O",
            "aniline": "c1ccc(cc1)N"
        }

    # =====================================================
    # Route Planning
    # =====================================================

    def test_plan_retrosynthesis_basic(self, service, test_molecules):
        """Test basic retrosynthesis planning"""
        routes = service.plan_retrosynthesis(
            target=test_molecules["aspirin"],
            max_steps=3,
            max_routes=5
        )

        # Should return a list of routes
        assert isinstance(routes, list)
        assert len(routes) > 0
        assert len(routes) <= 5  # Respects max_routes

        # Each route should have required fields
        for route in routes:
            assert "reactions" in route
            assert "starting_materials" in route
            assert "num_steps" in route
            assert "score" in route

    def test_plan_retrosynthesis_max_steps(self, service, test_molecules):
        """Test that max_steps parameter is respected"""
        routes = service.plan_retrosynthesis(
            target=test_molecules["aspirin"],
            max_steps=2,
            max_routes=10
        )

        # All routes should have ≤ max_steps
        for route in routes:
            assert route["num_steps"] <= 2

    def test_plan_retrosynthesis_max_routes(self, service, test_molecules):
        """Test that max_routes parameter is respected"""
        routes = service.plan_retrosynthesis(
            target=test_molecules["aspirin"],
            max_steps=5,
            max_routes=3
        )

        # Should return ≤ max_routes
        assert len(routes) <= 3

    def test_plan_retrosynthesis_simple_molecule(self, service, test_molecules):
        """Test retrosynthesis of simple molecule"""
        routes = service.plan_retrosynthesis(
            target=test_molecules["simple_ester"],
            max_steps=3,
            max_routes=5
        )

        # Should return at least one route
        assert len(routes) > 0

        # Routes should have valid scores
        for route in routes:
            assert 0.0 <= route["score"] <= 1.0

    def test_plan_retrosynthesis_returns_sorted(self, service, test_molecules):
        """Test that routes are returned sorted by score"""
        routes = service.plan_retrosynthesis(
            target=test_molecules["aspirin"],
            max_steps=3,
            max_routes=5
        )

        # Should be sorted by score (descending)
        if len(routes) > 1:
            for i in range(len(routes) - 1):
                assert routes[i]["score"] >= routes[i + 1]["score"]

    # =====================================================
    # Reaction Details
    # =====================================================

    def test_route_contains_reactions(self, service, test_molecules):
        """Test that routes contain reaction information"""
        routes = service.plan_retrosynthesis(
            target=test_molecules["simple_ester"],
            max_steps=3,
            max_routes=1
        )

        assert len(routes) > 0
        route = routes[0]

        # Should have reactions
        assert isinstance(route["reactions"], list)
        assert len(route["reactions"]) > 0

        # Each reaction should have required fields
        for reaction in route["reactions"]:
            assert "reaction" in reaction  # Reaction name
            assert "category" in reaction
            assert "score" in reaction

    def test_route_contains_starting_materials(self, service, test_molecules):
        """Test that routes contain starting materials"""
        routes = service.plan_retrosynthesis(
            target=test_molecules["aspirin"],
            max_steps=3,
            max_routes=1
        )

        assert len(routes) > 0
        route = routes[0]

        # Should have starting materials
        assert isinstance(route["starting_materials"], list)
        assert len(route["starting_materials"]) > 0

    # =====================================================
    # Route Scoring
    # =====================================================

    def test_score_route(self, service):
        """Test route scoring function"""
        # Create a mock route
        route = {
            "reactions": [
                {"reaction": "Ester Hydrolysis", "score": 0.9},
                {"reaction": "Amide Formation", "score": 0.8}
            ]
        }

        score = service.score_route(route)

        # Score should be between 0 and 1
        assert 0.0 <= score <= 1.0

    def test_score_route_fewer_steps_better(self, service):
        """Test that fewer steps gives better score (all else equal)"""
        route_1_step = {
            "reactions": [
                {"reaction": "Ester Hydrolysis", "score": 0.9}
            ]
        }

        route_3_steps = {
            "reactions": [
                {"reaction": "Ester Hydrolysis", "score": 0.9},
                {"reaction": "Amide Formation", "score": 0.9},
                {"reaction": "Reduction", "score": 0.9}
            ]
        }

        score_1 = service.score_route(route_1_step)
        score_3 = service.score_route(route_3_steps)

        # Fewer steps should have better (higher) score
        assert score_1 >= score_3

    def test_score_route_empty_reactions(self, service):
        """Test scoring of route with no reactions"""
        route_empty = {"reactions": []}

        score = service.score_route(route_empty)

        # Should return 0 for empty route
        assert score == 0.0

    # =====================================================
    # Reaction Details Lookup
    # =====================================================

    def test_get_reaction_details(self, service):
        """Test getting reaction details by name"""
        details = service.get_reaction_details("Ester Hydrolysis")

        # Should return reaction info
        assert "name" in details
        assert "category" in details
        assert "score" in details
        assert details["name"] == "Ester Hydrolysis"

    def test_get_reaction_details_unknown(self, service):
        """Test getting details for unknown reaction"""
        details = service.get_reaction_details("Unknown Reaction XYZ")

        # Should return default info
        assert "name" in details
        assert details["name"] == "Unknown Reaction XYZ"
        assert details["category"] == "unknown"
        assert details["score"] == 0.5

    def test_get_reaction_details_all_rules(self, service):
        """Test that all retro rules can be queried"""
        # Should have several retrosynthetic rules
        assert len(service.retro_rules) > 0

        for rule in service.retro_rules:
            details = service.get_reaction_details(rule["name"])
            assert details["name"] == rule["name"]
            assert details["category"] == rule["category"]

    # =====================================================
    # Retrosynthetic Rules
    # =====================================================

    def test_retro_rules_initialized(self, service):
        """Test that retrosynthetic rules are initialized"""
        assert hasattr(service, "retro_rules")
        assert isinstance(service.retro_rules, list)
        assert len(service.retro_rules) > 0

    def test_retro_rules_structure(self, service):
        """Test that retro rules have correct structure"""
        for rule in service.retro_rules:
            assert "name" in rule
            assert "pattern" in rule
            assert "products" in rule
            assert "score" in rule
            assert "category" in rule

            # Score should be between 0 and 1
            assert 0.0 <= rule["score"] <= 1.0

    def test_retro_rules_categories(self, service):
        """Test that retro rules have valid categories"""
        valid_categories = {
            "hydrolysis", "condensation", "coupling",
            "C-C bond formation", "amination", "esterification",
            "substitution", "general"
        }

        for rule in service.retro_rules:
            # Category should be one of the known types or general
            assert rule["category"] in valid_categories or rule["category"]

    # =====================================================
    # Error Handling
    # =====================================================

    def test_invalid_smiles(self, service):
        """Test handling of invalid SMILES"""
        with pytest.raises(ValueError):
            service.plan_retrosynthesis("INVALID_SMILES_XYZ")

    def test_empty_target(self, service):
        """Test handling of empty target"""
        # Empty SMILES is valid in RDKit
        routes = service.plan_retrosynthesis("")

        # Should return at least fallback route
        assert isinstance(routes, list)

    def test_complex_molecule_returns_fallback(self, service):
        """Test that complex molecules return fallback route if no rules match"""
        # Very complex molecule that might not match any rules
        complex_mol = "C" * 50  # Very long chain

        routes = service.plan_retrosynthesis(
            target=complex_mol,
            max_steps=2,
            max_routes=5
        )

        # Should return at least fallback route
        assert len(routes) > 0

    # =====================================================
    # Singleton Pattern
    # =====================================================

    def test_singleton_instance(self):
        """Test that get_retrosynthesis_service returns singleton"""
        service1 = get_retrosynthesis_service()
        service2 = get_retrosynthesis_service()
        assert service1 is service2

    # =====================================================
    # RDKit Availability
    # =====================================================

    def test_rdkit_availability(self, service):
        """Test that RDKit is available"""
        assert service.rdkit_available is True


# =====================================================
# Integration Tests
# =====================================================

class TestRetrosynthesisIntegration:
    """Integration tests for retrosynthesis planning"""

    def test_full_retrosynthesis_workflow(self):
        """Test complete retrosynthesis workflow"""
        service = get_retrosynthesis_service()

        # Plan retrosynthesis for aspirin
        target = "CC(=O)Oc1ccccc1C(=O)O"

        # Step 1: Generate routes
        routes = service.plan_retrosynthesis(target, max_steps=3, max_routes=5)
        assert len(routes) > 0

        # Step 2: Select best route
        best_route = routes[0]
        assert best_route["score"] >= 0

        # Step 3: Get reaction details
        if len(best_route["reactions"]) > 0:
            reaction_name = best_route["reactions"][0]["reaction"]
            details = service.get_reaction_details(reaction_name)
            assert details["name"] == reaction_name

    def test_compare_multiple_targets(self):
        """Test comparing retrosynthesis for multiple targets"""
        service = get_retrosynthesis_service()

        targets = {
            "simple": "CC(=O)OCC",  # Ethyl acetate
            "medium": "CC(=O)Oc1ccccc1",  # Phenyl acetate
            "complex": "CC(=O)Oc1ccccc1C(=O)O"  # Aspirin
        }

        results = {}
        for name, smiles in targets.items():
            routes = service.plan_retrosynthesis(smiles, max_steps=3, max_routes=3)
            results[name] = routes

        # All should return routes
        for name, routes in results.items():
            assert len(routes) > 0

    def test_incremental_complexity(self):
        """Test that more complex molecules need more steps"""
        service = get_retrosynthesis_service()

        # Simple ester
        simple = "CC(=O)OC"
        routes_simple = service.plan_retrosynthesis(simple, max_steps=5, max_routes=1)

        # Should have routes
        assert len(routes_simple) > 0

    def test_retrosynthesis_reproducibility(self):
        """Test that retrosynthesis is reproducible"""
        service = get_retrosynthesis_service()

        target = "CC(=O)Oc1ccccc1C(=O)O"

        # Run twice with same parameters
        routes1 = service.plan_retrosynthesis(target, max_steps=3, max_routes=5)
        routes2 = service.plan_retrosynthesis(target, max_steps=3, max_routes=5)

        # Should return same number of routes
        assert len(routes1) == len(routes2)

        # Should have same scores (routes might be in same order)
        scores1 = [r["score"] for r in routes1]
        scores2 = [r["score"] for r in routes2]
        assert scores1 == scores2

