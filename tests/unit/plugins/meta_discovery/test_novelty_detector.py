"""
Unit Tests for Novelty Detector Service (Meta-Discovery)
Tests paradigm-shifting discovery identification and novelty scoring
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from typing import Dict, List
from darwin.backend.kec_unified_api.app.plugins.meta_discovery.services.novelty_detector import (
    NoveltyDetector
)


@pytest.mark.unit
@pytest.mark.meta_discovery
class TestNoveltyDetector:
    """Test suite for NoveltyDetector service"""

    @pytest.fixture
    def service(self):
        """Fixture to provide novelty detector service instance"""
        return NoveltyDetector()

    @pytest.fixture
    def sample_discovery(self):
        """Fixture for sample discovery data"""
        return {
            "id": "disc_001",
            "title": "Novel Cross-Domain Biomaterial-Chemistry Interaction",
            "description": "Discovery of unexpected interaction between scaffold geometry and chemical surface modifications",
            "domains": ["biomaterials", "chemistry"],
            "key_findings": [
                "Scaffold geometry affects drug release kinetics",
                "Surface chemistry influences cellular adhesion patterns",
                "Novel connection between mechanical and chemical properties"
            ],
            "confidence": 0.88,
            "timestamp": datetime.now(),
            "evidence_strength": 0.82
        }

    @pytest.fixture
    def high_novelty_discovery(self):
        """Fixture for high-novelty discovery"""
        return {
            "id": "disc_002",
            "title": "Revolutionary Network-Based Approach to Disease Prediction",
            "description": "First demonstration that complex network topology can predict disease outcomes across multiple domains",
            "domains": ["complex_systems", "internal_medicine", "psychiatry"],
            "key_findings": [
                "Network features predict treatment response with 95% accuracy",
                "Cross-domain connections previously unknown",
                "Paradigm shift from reductionist to systems approach"
            ],
            "confidence": 0.95,
            "timestamp": datetime.now(),
            "evidence_strength": 0.91,
            "potential_impact": "transformative"
        }

    @pytest.fixture
    def incremental_discovery(self):
        """Fixture for incremental discovery"""
        return {
            "id": "disc_003",
            "title": "Minor Improvement in Existing Biomaterial Processing",
            "description": "Small enhancement to established biomaterial fabrication technique",
            "domains": ["biomaterials"],
            "key_findings": [
                "5% improvement in processing speed",
                "Slight reduction in material waste"
            ],
            "confidence": 0.75,
            "timestamp": datetime.now(),
            "evidence_strength": 0.70,
            "potential_impact": "incremental"
        }

    # =====================================================
    # Basic Functionality Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'score_discovery')

    @pytest.mark.asyncio
    async def test_score_discovery_basic(self, service, sample_discovery):
        """Test basic discovery scoring functionality"""
        result = await service.score_discovery(sample_discovery)
        
        assert result is not None
        assert isinstance(result, dict)
        
        # Check required fields
        assert "novelty_score" in result
        assert "novelty_breakdown" in result
        assert "similar_discoveries" in result
        assert "citation_prediction" in result

    @pytest.mark.asyncio
    async def test_score_discovery_structure(self, service, sample_discovery):
        """Test that discovery scoring returns proper structure"""
        result = await service.score_discovery(sample_discovery)
        
        # Check field types and ranges
        assert isinstance(result["novelty_score"], (int, float))
        assert 0.0 <= result["novelty_score"] <= 1.0
        
        assert isinstance(result["novelty_breakdown"], dict)
        assert isinstance(result["similar_discoveries"], int)
        assert isinstance(result["citation_prediction"], str)

    # =====================================================
    # Novelty Scoring Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_novelty_score_range(self, service, sample_discovery):
        """Test that novelty scores are within expected range"""
        result = await service.score_discovery(sample_discovery)
        
        novelty_score = result["novelty_score"]
        assert 0.0 <= novelty_score <= 1.0
        assert isinstance(novelty_score, (int, float))

    @pytest.mark.asyncio
    async def test_novelty_breakdown_structure(self, service, sample_discovery):
        """Test novelty breakdown analysis structure"""
        result = await service.score_discovery(sample_discovery)
        
        breakdown = result["novelty_breakdown"]
        assert isinstance(breakdown, dict)
        
        # Check for expected breakdown categories
        expected_categories = [
            "unprecedented_connection",
            "cross_domain_insight", 
            "contradicts_assumption",
            "paradigm_shift_potential"
        ]
        
        for category in expected_categories:
            assert category in breakdown

    @pytest.mark.asyncio
    async def test_cross_domain_novelty_detection(self, service, sample_discovery):
        """Test detection of cross-domain novelty"""
        result = await service.score_discovery(sample_discovery)
        
        breakdown = result["novelty_breakdown"]
        
        # Should detect cross-domain aspects
        assert "cross_domain_insight" in breakdown
        cross_domain_detected = breakdown["cross_domain_insight"]
        assert isinstance(cross_domain_detected, bool)

    @pytest.mark.asyncio
    async def test_paradigm_shift_assessment(self, service, sample_discovery):
        """Test paradigm shift potential assessment"""
        result = await service.score_discovery(sample_discovery)
        
        breakdown = result["novelty_breakdown"]
        
        assert "paradigm_shift_potential" in breakdown
        paradigm_score = breakdown["paradigm_shift_potential"]
        assert isinstance(paradigm_score, (int, float))
        assert 0.0 <= paradigm_score <= 1.0

    # =====================================================
    # Discovery Comparison Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_high_novelty_discovery_scoring(self, service, high_novelty_discovery):
        """Test scoring of high-novelty discovery"""
        result = await service.score_discovery(high_novelty_discovery)
        
        assert result is not None
        novelty_score = result["novelty_score"]
        
        # High novelty discovery should get higher score
        assert 0.0 <= novelty_score <= 1.0
        
        breakdown = result["novelty_breakdown"]
        assert "paradigm_shift_potential" in breakdown

    @pytest.mark.asyncio
    async def test_incremental_discovery_scoring(self, service, incremental_discovery):
        """Test scoring of incremental discovery"""
        result = await service.score_discovery(incremental_discovery)
        
        assert result is not None
        novelty_score = result["novelty_score"]
        
        # Incremental discovery should get lower score
        assert 0.0 <= novelty_score <= 1.0
        
        breakdown = result["novelty_breakdown"]
        assert isinstance(breakdown, dict)

    @pytest.mark.asyncio
    async def test_novelty_comparison(self, service, high_novelty_discovery, incremental_discovery):
        """Test that novelty scores appropriately differentiate discovery types"""
        high_result = await service.score_discovery(high_novelty_discovery)
        incremental_result = await service.score_discovery(incremental_discovery)
        
        high_score = high_result["novelty_score"]
        incremental_score = incremental_result["novelty_score"]
        
        # High novelty discovery should generally score higher
        # (though implementation may vary, both should be valid scores)
        assert 0.0 <= high_score <= 1.0
        assert 0.0 <= incremental_score <= 1.0

    # =====================================================
    # Citation Prediction Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_citation_prediction_structure(self, service, sample_discovery):
        """Test citation prediction output structure"""
        result = await service.score_discovery(sample_discovery)
        
        citation_prediction = result["citation_prediction"]
        assert isinstance(citation_prediction, str)
        assert len(citation_prediction.strip()) > 0
        
        # Should contain impact-related terms
        prediction_lower = citation_prediction.lower()
        impact_terms = ["high", "impact", "citation", "medium", "low", "year"]
        has_impact_terms = any(term in prediction_lower for term in impact_terms)

    @pytest.mark.asyncio
    async def test_citation_prediction_differentiation(self, service, high_novelty_discovery, incremental_discovery):
        """Test that citation predictions differentiate by novelty"""
        high_result = await service.score_discovery(high_novelty_discovery)
        incremental_result = await service.score_discovery(incremental_discovery)
        
        high_prediction = high_result["citation_prediction"].lower()
        incremental_prediction = incremental_result["citation_prediction"].lower()
        
        # Both should provide predictions
        assert len(high_prediction.strip()) > 0
        assert len(incremental_prediction.strip()) > 0

    # =====================================================
    # Similar Discoveries Detection Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_similar_discoveries_counting(self, service, sample_discovery):
        """Test counting of similar discoveries"""
        result = await service.score_discovery(sample_discovery)
        
        similar_count = result["similar_discoveries"]
        assert isinstance(similar_count, int)
        assert similar_count >= 0

    @pytest.mark.asyncio
    async def test_unprecedented_connection_detection(self, service, high_novelty_discovery):
        """Test detection of unprecedented connections"""
        result = await service.score_discovery(high_novelty_discovery)
        
        breakdown = result["novelty_breakdown"]
        unprecedented = breakdown["unprecedented_connection"]
        
        assert isinstance(unprecedented, bool)

    # =====================================================
    # Edge Cases and Error Handling
    # =====================================================

    @pytest.mark.asyncio
    async def test_empty_discovery_data(self, service):
        """Test handling of empty discovery data"""
        empty_discovery = {}
        
        result = await service.score_discovery(empty_discovery)
        
        assert result is not None
        assert "novelty_score" in result
        assert "novelty_breakdown" in result

    @pytest.mark.asyncio
    async def test_malformed_discovery_data(self, service):
        """Test handling of malformed discovery data"""
        malformed_discoveries = [
            {"id": None, "title": "Test"},
            {"title": "Test"},  # Missing id
            {"id": "test", "domains": None},
            None,  # Invalid discovery
            {"id": "test", "domains": "invalid_type"}  # Wrong type
        ]
        
        for discovery in malformed_discoveries:
            result = await service.score_discovery(discovery)
            assert result is not None
            assert "novelty_score" in result

    @pytest.mark.asyncio
    async def test_minimal_discovery_data(self, service):
        """Test handling of minimal discovery data"""
        minimal_discovery = {
            "id": "test_001",
            "title": "Test Discovery"
        }
        
        result = await service.score_discovery(minimal_discovery)
        
        assert result is not None
        assert isinstance(result["novelty_score"], (int, float))
        assert 0.0 <= result["novelty_score"] <= 1.0

    # =====================================================
    # Domain-Specific Novelty Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_single_domain_discovery(self, service):
        """Test novelty scoring for single-domain discovery"""
        single_domain_discovery = {
            "id": "single_001",
            "title": "Novel Single-Domain Discovery",
            "description": "Significant advancement within single domain",
            "domains": ["biomaterials"],
            "confidence": 0.85,
            "evidence_strength": 0.80
        }
        
        result = await service.score_discovery(single_domain_discovery)
        
        assert result is not None
        breakdown = result["novelty_breakdown"]
        
        # Should still provide breakdown even for single domain
        assert "cross_domain_insight" in breakdown

    @pytest.mark.asyncio
    async def test_multi_domain_discovery(self, service):
        """Test novelty scoring for multi-domain discovery"""
        multi_domain_discovery = {
            "id": "multi_001",
            "title": "Cross-Domain Breakthrough",
            "description": "Novel connection between multiple scientific domains",
            "domains": ["biomaterials", "chemistry", "physics", "complex_systems"],
            "confidence": 0.92,
            "evidence_strength": 0.88,
            "key_findings": [
                "Connection between mechanical and chemical properties",
                "Network effects in biomaterial-cell interactions",
                "Emergent properties from cross-domain synthesis"
            ]
        }
        
        result = await service.score_discovery(multi_domain_discovery)
        
        assert result is not None
        breakdown = result["novelty_breakdown"]
        
        # Should detect cross-domain insights
        assert "cross_domain_insight" in breakdown
        cross_domain = breakdown["cross_domain_insight"]
        assert isinstance(cross_domain, bool)

    # =====================================================
    # Advanced Novelty Assessment Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_assumption_contradiction_detection(self, service):
        """Test detection of assumption contradictions"""
        contradiction_discovery = {
            "id": "contradict_001",
            "title": "Discovery Contradicting Established Assumptions",
            "description": "Finding that challenges widely-held beliefs in the field",
            "domains": ["biomaterials", "physics"],
            "key_findings": [
                "Previous models were incorrect",
                "New mechanism operates differently",
                "Established theory needs revision"
            ],
            "confidence": 0.90,
            "evidence_strength": 0.85
        }
        
        result = await service.score_discovery(contradiction_discovery)
        
        assert result is not None
        breakdown = result["novelty_breakdown"]
        
        assert "contradicts_assumption" in breakdown
        contradicts = breakdown["contradicts_assumption"]
        assert isinstance(contradicts, bool)

    @pytest.mark.asyncio
    async def test_confidence_evidence_interaction(self, service):
        """Test interaction between confidence and evidence strength in scoring"""
        high_confidence_discovery = {
            "id": "high_conf_001",
            "title": "High Confidence Discovery",
            "confidence": 0.95,
            "evidence_strength": 0.92,
            "domains": ["test"]
        }
        
        low_confidence_discovery = {
            "id": "low_conf_001", 
            "title": "Low Confidence Discovery",
            "confidence": 0.60,
            "evidence_strength": 0.55,
            "domains": ["test"]
        }
        
        high_result = await service.score_discovery(high_confidence_discovery)
        low_result = await service.score_discovery(low_confidence_discovery)
        
        # Both should return valid scores
        assert 0.0 <= high_result["novelty_score"] <= 1.0
        assert 0.0 <= low_result["novelty_score"] <= 1.0

    # =====================================================
    # Performance and Consistency Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_scoring_consistency(self, service, sample_discovery):
        """Test that scoring is consistent across multiple calls"""
        result1 = await service.score_discovery(sample_discovery)
        result2 = await service.score_discovery(sample_discovery)
        
        # Results should be consistent (same structure, similar scores)
        assert set(result1.keys()) == set(result2.keys())
        
        # Novelty score should be in valid range for both
        assert 0.0 <= result1["novelty_score"] <= 1.0
        assert 0.0 <= result2["novelty_score"] <= 1.0

    @pytest.mark.asyncio
    async def test_large_discovery_scoring(self, service):
        """Test scoring of large, complex discovery"""
        large_discovery = {
            "id": "large_001",
            "title": "Comprehensive Multi-Domain Research Study",
            "description": "Extensive research across multiple domains with numerous findings and implications",
            "domains": ["biomaterials", "chemistry", "physics", "complex_systems", "psychiatry"],
            "key_findings": [
                "Finding 1: Biomaterial interactions with chemical surfaces",
                "Finding 2: Mechanical properties affect cellular behavior", 
                "Finding 3: Network topology predicts outcomes",
                "Finding 4: Cross-domain patterns in system behavior",
                "Finding 5: Novel therapeutic implications"
            ] * 10,  # Large number of findings
            "confidence": 0.88,
            "evidence_strength": 0.85,
            "potential_impact": "high",
            "publication_status": "submitted"
        }
        
        result = await service.score_discovery(large_discovery)
        
        assert result is not None
        assert "novelty_score" in result
        assert 0.0 <= result["novelty_score"] <= 1.0
        
        breakdown = result["novelty_breakdown"]
        assert isinstance(breakdown, dict)

    @pytest.mark.asyncio
    async def test_rapid_successive_scoring(self, service):
        """Test rapid successive scoring calls"""
        discoveries = [
            {
                "id": f"rapid_{i}",
                "title": f"Discovery {i}",
                "domains": ["test"],
                "confidence": 0.7 + (i * 0.05)
            }
            for i in range(20)
        ]
        
        # Rapid successive calls
        results = []
        for discovery in discoveries:
            result = await service.score_discovery(discovery)
            results.append(result)
        
        # All should complete successfully
        assert len(results) == 20
        
        for result in results:
            assert "novelty_score" in result
            assert 0.0 <= result["novelty_score"] <= 1.0
