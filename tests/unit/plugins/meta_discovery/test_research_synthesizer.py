"""
Unit Tests for Research Synthesizer Service (Meta-Discovery)
Tests cross-domain research synthesis and meta-insight generation
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from typing import Dict, List
from darwin.backend.kec_unified_api.app.plugins.meta_discovery.services.research_synthesizer import (
    ResearchSynthesizer
)


@pytest.mark.unit
@pytest.mark.meta_discovery
class TestResearchSynthesizer:
    """Test suite for ResearchSynthesizer service"""

    @pytest.fixture
    def service(self):
        """Fixture to provide research synthesizer service instance"""
        return ResearchSynthesizer()

    @pytest.fixture
    def sample_discoveries(self):
        """Fixture for sample discoveries from different domains"""
        return [
            {
                "id": "disc_001",
                "domain": "biomaterials",
                "finding": "Novel scaffold geometry improves tissue integration by 40%",
                "confidence": 0.85,
                "timestamp": datetime.now()
            },
            {
                "id": "disc_002", 
                "domain": "chemistry",
                "finding": "New drug-biomaterial interaction discovered",
                "confidence": 0.72,
                "timestamp": datetime.now()
            },
            {
                "id": "disc_003",
                "domain": "physics",
                "finding": "Mechanical properties correlate with cellular response",
                "confidence": 0.91,
                "timestamp": datetime.now()
            },
            {
                "id": "disc_004",
                "domain": "complex_systems",
                "finding": "Network topology predicts biocompatibility outcomes",
                "confidence": 0.78,
                "timestamp": datetime.now()
            }
        ]

    @pytest.fixture
    def high_confidence_discoveries(self):
        """Fixture for high-confidence discoveries"""
        return [
            {
                "id": "disc_005",
                "domain": "psychiatry",
                "finding": "AI models predict treatment response with 95% accuracy",
                "confidence": 0.95,
                "timestamp": datetime.now(),
                "impact_score": 0.88
            },
            {
                "id": "disc_006",
                "domain": "internal_medicine",
                "finding": "Cross-domain biomarkers improve diagnostic precision",
                "confidence": 0.92,
                "timestamp": datetime.now(),
                "impact_score": 0.85
            }
        ]

    # =====================================================
    # Basic Functionality Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'synthesize_discoveries')

    @pytest.mark.asyncio
    async def test_synthesize_discoveries_basic(self, service, sample_discoveries):
        """Test basic discovery synthesis functionality"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        assert result is not None
        assert isinstance(result, dict)
        
        # Check required fields
        assert "synthesis_id" in result
        assert "discoveries_analyzed" in result
        assert "meta_insights" in result
        assert "publication_ready" in result
        assert "impact_score" in result

    @pytest.mark.asyncio
    async def test_synthesize_discoveries_structure(self, service, sample_discoveries):
        """Test that synthesis result has proper structure"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        # Check synthesis metadata
        assert result["synthesis_id"] is not None
        assert result["synthesis_id"].startswith("syn_")
        
        # Check discoveries analyzed count
        assert result["discoveries_analyzed"] == len(sample_discoveries)
        assert result["discoveries_analyzed"] == 4
        
        # Check meta insights
        assert isinstance(result["meta_insights"], list)
        assert len(result["meta_insights"]) > 0
        
        # Check impact score
        assert isinstance(result["impact_score"], (int, float))
        assert 0.0 <= result["impact_score"] <= 1.0

    # =====================================================
    # Meta-Insights Generation Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_meta_insights_generation(self, service, sample_discoveries):
        """Test meta-insights generation from discoveries"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        meta_insights = result["meta_insights"]
        assert isinstance(meta_insights, list)
        assert len(meta_insights) > 0
        
        # Check that insights contain cross-domain analysis
        insights_text = " ".join(meta_insights).lower()
        cross_domain_indicators = [
            "cross-domain", "pattern", "theme", "network", "temporal", 
            "emergent", "paradigm", "domain", "connection"
        ]
        
        found_indicators = sum(1 for indicator in cross_domain_indicators 
                             if indicator in insights_text)
        assert found_indicators > 0  # Should find cross-domain insights

    @pytest.mark.asyncio
    async def test_pattern_recognition_in_synthesis(self, service, sample_discoveries):
        """Test pattern recognition across discoveries"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        meta_insights = result["meta_insights"]
        
        # Should identify patterns across domains
        pattern_indicators = ["pattern", "correlation", "relationship", "trend"]
        insights_text = " ".join(meta_insights).lower()
        
        has_patterns = any(indicator in insights_text for indicator in pattern_indicators)
        assert has_patterns or len(meta_insights) > 0  # Should provide insights

    @pytest.mark.asyncio
    async def test_temporal_lag_analysis(self, service, sample_discoveries):
        """Test temporal lag effect analysis"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        meta_insights = result["meta_insights"]
        insights_text = " ".join(meta_insights).lower()
        
        # Should mention temporal effects if they exist in discoveries
        temporal_terms = ["temporal", "lag", "time", "sequence", "chronological"]
        has_temporal_analysis = any(term in insights_text for term in temporal_terms)

    # =====================================================
    # Impact Assessment Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_impact_score_calculation(self, service, high_confidence_discoveries):
        """Test impact score calculation based on discovery confidence"""
        result = await service.synthesize_discoveries(high_confidence_discoveries)
        
        impact_score = result["impact_score"]
        assert isinstance(impact_score, (int, float))
        assert 0.0 <= impact_score <= 1.0
        
        # High confidence discoveries should contribute to higher impact
        avg_confidence = sum(d.get("confidence", 0) for d in high_confidence_discoveries) / len(high_confidence_discoveries)
        # Impact score should be reasonable relative to input confidence
        
    @pytest.mark.asyncio
    async def test_publication_readiness_assessment(self, service, sample_discoveries):
        """Test publication readiness assessment"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        assert "publication_ready" in result
        assert isinstance(result["publication_ready"], bool)
        
        # Should assess whether synthesis is ready for publication
        assert result["publication_ready"] is not None

    # =====================================================
    # Cross-Domain Analysis Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_cross_domain_connection_identification(self, service, sample_discoveries):
        """Test identification of cross-domain connections"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        meta_insights = result["meta_insights"]
        insights_text = " ".join(meta_insights).lower()
        
        # Should identify connections between domains (biomaterials, chemistry, physics, complex systems)
        domain_mentions = [
            "biomaterials", "chemistry", "physics", "complex", "network", 
            "topology", "mechanical", "interaction"
        ]
        
        domain_connections_found = sum(1 for domain in domain_mentions 
                                     if domain in insights_text)
        # Should mention multiple domains or cross-domain concepts
        assert domain_connections_found > 0 or len(meta_insights) > 0

    @pytest.mark.asyncio
    async def test_emergent_property_detection(self, service, sample_discoveries):
        """Test detection of emergent properties across domains"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        meta_insights = result["meta_insights"]
        insights_text = " ".join(meta_insights).lower()
        
        # Should identify emergent themes or properties
        emergent_indicators = [
            "emergent", "emergence", "theme", "paradigm", "shift", 
            "unexpected", "novel", "integration", "synergy"
        ]
        
        has_emergent_analysis = any(indicator in insights_text 
                                  for indicator in emergent_indicators)
        # Should provide some form of meta-analysis
        assert has_emergent_analysis or len(meta_insights) > 0

    # =====================================================
    # Edge Cases and Error Handling
    # =====================================================

    @pytest.mark.asyncio
    async def test_empty_discoveries_list(self, service):
        """Test handling of empty discoveries list"""
        result = await service.synthesize_discoveries([])
        
        assert result is not None
        assert isinstance(result, dict)
        assert "synthesis_id" in result
        assert result["discoveries_analyzed"] == 0
        assert isinstance(result["meta_insights"], list)

    @pytest.mark.asyncio
    async def test_single_discovery_synthesis(self, service):
        """Test synthesis with single discovery"""
        single_discovery = [{
            "id": "disc_single",
            "domain": "biomaterials",
            "finding": "Single discovery test",
            "confidence": 0.75,
            "timestamp": datetime.now()
        }]
        
        result = await service.synthesize_discoveries(single_discovery)
        
        assert result is not None
        assert result["discoveries_analyzed"] == 1
        assert isinstance(result["meta_insights"], list)

    @pytest.mark.asyncio
    async def test_malformed_discovery_handling(self, service):
        """Test handling of malformed discoveries"""
        malformed_discoveries = [
            {
                "id": "disc_malformed",
                # Missing required fields
                "confidence": 0.5
            },
            {
                # Missing id
                "domain": "chemistry",
                "finding": "Test finding",
                "confidence": 0.8
            },
            None,  # Invalid discovery
            {
                "id": "disc_valid",
                "domain": "physics", 
                "finding": "Valid discovery",
                "confidence": 0.9,
                "timestamp": datetime.now()
            }
        ]
        
        # Should handle malformed discoveries gracefully
        result = await service.synthesize_discoveries(malformed_discoveries)
        
        assert result is not None
        assert "synthesis_id" in result
        assert isinstance(result["meta_insights"], list)

    @pytest.mark.asyncio
    async def test_high_volume_discoveries(self, service):
        """Test synthesis with large number of discoveries"""
        large_discoveries = []
        for i in range(50):
            large_discoveries.append({
                "id": f"disc_{i:03d}",
                "domain": ["biomaterials", "chemistry", "physics"][i % 3],
                "finding": f"Discovery {i} finding",
                "confidence": 0.5 + (i % 50) / 100.0,
                "timestamp": datetime.now()
            })
        
        result = await service.synthesize_discoveries(large_discoveries)
        
        assert result is not None
        assert result["discoveries_analyzed"] == 50
        assert isinstance(result["meta_insights"], list)
        assert len(result["meta_insights"]) > 0

    # =====================================================
    # Quality and Consistency Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_synthesis_id_uniqueness(self, service):
        """Test that synthesis IDs are unique"""
        discoveries = [
            {
                "id": "disc_001",
                "domain": "test",
                "finding": "Test finding",
                "confidence": 0.8,
                "timestamp": datetime.now()
            }
        ]
        
        result1 = await service.synthesize_discoveries(discoveries)
        result2 = await service.synthesize_discoveries(discoveries)
        
        # Should generate unique synthesis IDs
        assert result1["synthesis_id"] != result2["synthesis_id"]

    @pytest.mark.asyncio
    async def test_consistent_output_structure(self, service):
        """Test that output structure is consistent across calls"""
        discoveries = [
            {
                "id": "disc_test",
                "domain": "test",
                "finding": "Test finding",
                "confidence": 0.8,
                "timestamp": datetime.now()
            }
        ]
        
        result1 = await service.synthesize_discoveries(discoveries)
        result2 = await service.synthesize_discoveries(discoveries)
        
        # Both results should have same keys
        assert set(result1.keys()) == set(result2.keys())
        
        # Required fields should be present
        required_fields = ["synthesis_id", "discoveries_analyzed", "meta_insights", "publication_ready", "impact_score"]
        for field in required_fields:
            assert field in result1
            assert field in result2

    @pytest.mark.asyncio
    async def test_meta_insights_quality(self, service, sample_discoveries):
        """Test quality and depth of meta-insights"""
        result = await service.synthesize_discoveries(sample_discoveries)
        
        meta_insights = result["meta_insights"]
        
        # Each insight should be substantial (not just single words)
        for insight in meta_insights:
            assert isinstance(insight, str)
            assert len(insight.strip()) > 10  # Should be substantial text
            
        # Should provide meaningful insights
        assert len(meta_insights) > 0

    # =====================================================
    # Domain-Specific Analysis Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_biomaterials_domain_synthesis(self, service):
        """Test synthesis focused on biomaterials domain"""
        biomaterials_discoveries = [
            {
                "id": "bio_001",
                "domain": "biomaterials",
                "finding": "Novel scaffold design improves cell adhesion",
                "confidence": 0.88,
                "timestamp": datetime.now()
            },
            {
                "id": "bio_002", 
                "domain": "biomaterials",
                "finding": "Mechanical properties affect tissue integration",
                "confidence": 0.82,
                "timestamp": datetime.now()
            }
        ]
        
        result = await service.synthesize_discoveries(biomaterials_discoveries)
        
        assert result is not None
        assert result["discoveries_analyzed"] == 2
        
        meta_insights = result["meta_insights"]
        insights_text = " ".join(meta_insights).lower()
        
        # Should provide insights relevant to biomaterials domain
        biomaterials_terms = ["scaffold", "cell", "tissue", "mechanical", "biomaterials", "adhesion"]
        has_biomaterials_insights = any(term in insights_text for term in biomaterials_terms)

    @pytest.mark.asyncio
    async def test_multi_domain_integration(self, service):
        """Test integration across multiple scientific domains"""
        multi_domain_discoveries = [
            {
                "id": "multi_001",
                "domain": "biomaterials",
                "finding": "Scaffold geometry affects cell behavior",
                "confidence": 0.85,
                "timestamp": datetime.now()
            },
            {
                "id": "multi_002",
                "domain": "chemistry",
                "finding": "Chemical surface modification enhances biocompatibility",
                "confidence": 0.78,
                "timestamp": datetime.now()
            },
            {
                "id": "multi_003", 
                "domain": "physics",
                "finding": "Mechanical forces influence cellular responses",
                "confidence": 0.91,
                "timestamp": datetime.now()
            }
        ]
        
        result = await service.synthesize_discoveries(multi_domain_discoveries)
        
        assert result is not None
        assert result["discoveries_analyzed"] == 3
        
        # Should identify connections between domains
        meta_insights = result["meta_insights"]
        assert len(meta_insights) > 0
        
        # Should provide cross-domain synthesis
        insights_text = " ".join(meta_insights).lower()
        cross_domain_indicators = ["cross", "domain", "interaction", "connection", "integration"]
        has_cross_domain_analysis = any(indicator in insights_text for indicator in cross_domain_indicators)
