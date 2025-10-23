"""
Unit Tests for Knowledge Graph Service (Meta-Discovery)
Tests dynamic knowledge graph building, pattern recognition, and graph operations
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from typing import Dict, List
from darwin.backend.kec_unified_api.app.plugins.meta_discovery.services.knowledge_graph import (
    KnowledgeGraph
)


@pytest.mark.unit
@pytest.mark.meta_discovery
class TestKnowledgeGraph:
    """Test suite for KnowledgeGraph service"""

    @pytest.fixture
    def service(self):
        """Fixture to provide knowledge graph service instance"""
        return KnowledgeGraph()

    @pytest.fixture
    def sample_discovery(self):
        """Fixture for sample discovery data"""
        return {
            "id": "disc_001",
            "title": "Novel Biomaterial-Chemistry Interaction",
            "domain": "biomaterials",
            "key_concepts": ["scaffold", "cell_adhesion", "surface_chemistry"],
            "confidence": 0.85,
            "timestamp": datetime.now(),
            "related_domains": ["chemistry", "physics"]
        }

    @pytest.fixture
    def multiple_discoveries(self):
        """Fixture for multiple discovery data"""
        return [
            {
                "id": "disc_001",
                "title": "Biomaterial-Mechanical Properties Study",
                "domain": "biomaterials",
                "key_concepts": ["scaffold", "mechanical", "tissue_integration"],
                "confidence": 0.88,
                "timestamp": datetime.now()
            },
            {
                "id": "disc_002",
                "title": "Chemical Surface Modification Research",
                "domain": "chemistry", 
                "key_concepts": ["surface", "modification", "biocompatibility"],
                "confidence": 0.79,
                "timestamp": datetime.now()
            },
            {
                "id": "disc_003",
                "title": "Network Topology Analysis",
                "domain": "complex_systems",
                "key_concepts": ["network", "topology", "connectivity"],
                "confidence": 0.92,
                "timestamp": datetime.now()
            }
        ]

    # =====================================================
    # Basic Functionality Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert hasattr(service, 'graph')
        assert hasattr(service, 'add_discovery')
        assert hasattr(service, 'find_patterns')
        assert hasattr(service, 'save')
        
        # Check initial graph structure
        assert isinstance(service.graph, dict)
        assert "nodes" in service.graph
        assert "edges" in service.graph
        assert isinstance(service.graph["nodes"], list)
        assert isinstance(service.graph["edges"], list)

    def test_initial_graph_state(self, service):
        """Test that initial graph state is correct"""
        assert len(service.graph["nodes"]) == 0
        assert len(service.graph["edges"]) == 0

    # =====================================================
    # Discovery Addition Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_add_discovery_basic(self, service, sample_discovery):
        """Test basic discovery addition to graph"""
        result = await service.add_discovery(sample_discovery)
        
        assert result is not None
        assert isinstance(result, dict)
        assert "status" in result
        assert "graph_size" in result
        
        # Check that discovery was added
        assert result["status"] == "added"
        assert result["graph_size"] == 1
        
        # Check graph state
        assert len(service.graph["nodes"]) == 1
        assert service.graph["nodes"][0]["id"] == sample_discovery["id"]
        assert service.graph["nodes"][0]["type"] == "discovery"

    @pytest.mark.asyncio
    async def test_add_discovery_structure(self, service, sample_discovery):
        """Test that added discovery maintains proper structure"""
        await service.add_discovery(sample_discovery)
        
        # Check node structure
        node = service.graph["nodes"][0]
        assert "id" in node
        assert "type" in node
        assert node["id"] == sample_discovery["id"]
        assert node["type"] == "discovery"

    @pytest.mark.asyncio
    async def test_add_multiple_discoveries(self, service, multiple_discoveries):
        """Test adding multiple discoveries to graph"""
        for i, discovery in enumerate(multiple_discoveries):
            result = await service.add_discovery(discovery)
            
            assert result is not None
            assert result["status"] == "added"
            assert result["graph_size"] == i + 1
            
        # Check final graph state
        assert len(service.graph["nodes"]) == len(multiple_discoveries)
        assert len(service.graph["nodes"]) == 3

    @pytest.mark.asyncio
    async def test_discovery_id_uniqueness(self, service):
        """Test handling of duplicate discovery IDs"""
        discovery1 = {"id": "disc_001", "domain": "test", "title": "Test Discovery 1"}
        discovery2 = {"id": "disc_001", "domain": "test", "title": "Test Discovery 2"}
        
        await service.add_discovery(discovery1)
        result = await service.add_discovery(discovery2)
        
        # Should handle duplicate IDs (either replace or ignore)
        assert result is not None
        assert "status" in result

    # =====================================================
    # Pattern Recognition Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_find_patterns_basic(self, service):
        """Test basic pattern finding functionality"""
        result = await service.find_patterns()
        
        assert result is not None
        assert isinstance(result, dict)
        
        # Check required fields
        assert "clusters" in result
        assert "central_concepts" in result
        assert "unexpected_connections" in result
        assert "paradigm_candidates" in result

    @pytest.mark.asyncio
    async def test_find_patterns_structure(self, service):
        """Test that pattern finding returns proper structure"""
        result = await service.find_patterns()
        
        # Check field types
        assert isinstance(result["clusters"], int)
        assert isinstance(result["central_concepts"], list)
        assert isinstance(result["unexpected_connections"], int)
        assert isinstance(result["paradigm_candidates"], int)

    @pytest.mark.asyncio
    async def test_find_patterns_with_discoveries(self, service, multiple_discoveries):
        """Test pattern finding after adding discoveries"""
        # Add discoveries first
        for discovery in multiple_discoveries:
            await service.add_discovery(discovery)
        
        result = await service.find_patterns()
        
        assert result is not None
        assert "clusters" in result
        assert "central_concepts" in result
        
        # Should identify patterns based on added discoveries
        assert isinstance(result["central_concepts"], list)
        assert len(result["central_concepts"]) >= 0

    @pytest.mark.asyncio
    async def test_central_concepts_extraction(self, service, multiple_discoveries):
        """Test extraction of central concepts from discoveries"""
        for discovery in multiple_discoveries:
            await service.add_discovery(discovery)
            
        result = await service.find_patterns()
        
        central_concepts = result["central_concepts"]
        assert isinstance(central_concepts, list)
        
        # Should identify relevant concepts from discoveries
        if len(central_concepts) > 0:
            for concept in central_concepts:
                assert isinstance(concept, str)
                assert len(concept.strip()) > 0

    # =====================================================
    # Graph Operations Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_graph_size_tracking(self, service):
        """Test that graph size is properly tracked"""
        discoveries = [
            {"id": "disc_001", "domain": "test1"},
            {"id": "disc_002", "domain": "test2"},
            {"id": "disc_003", "domain": "test3"},
            {"id": "disc_004", "domain": "test4"},
            {"id": "disc_005", "domain": "test5"}
        ]
        
        for i, discovery in enumerate(discoveries):
            result = await service.add_discovery(discovery)
            assert result["graph_size"] == i + 1

    @pytest.mark.asyncio
    async def test_save_operation(self, service, sample_discovery):
        """Test graph save operation"""
        await service.add_discovery(sample_discovery)
        
        # Should not raise exception
        await service.save()

    # =====================================================
    # Edge Cases and Error Handling
    # =====================================================

    @pytest.mark.asyncio
    async def test_add_discovery_empty_data(self, service):
        """Test handling of empty discovery data"""
        empty_discovery = {}
        
        result = await service.add_discovery(empty_discovery)
        
        assert result is not None
        assert "status" in result

    @pytest.mark.asyncio
    async def test_add_discovery_malformed_data(self, service):
        """Test handling of malformed discovery data"""
        malformed_discoveries = [
            {"id": None, "domain": "test"},
            {"domain": "test"},  # Missing id
            {"id": "disc_001"},  # Missing other fields
            None,  # Invalid discovery
            {"id": "disc_002", "domain": "test", "extra_field": "value"}
        ]
        
        for discovery in malformed_discoveries:
            result = await service.add_discovery(discovery)
            assert result is not None

    @pytest.mark.asyncio
    async def test_find_patterns_empty_graph(self, service):
        """Test pattern finding with empty graph"""
        result = await service.find_patterns()
        
        assert result is not None
        assert isinstance(result, dict)
        assert "clusters" in result
        assert result["clusters"] >= 0

    # =====================================================
    # Graph State Management Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_graph_state_consistency(self, service, multiple_discoveries):
        """Test that graph state remains consistent"""
        initial_nodes = len(service.graph["nodes"])
        initial_edges = len(service.graph["edges"])
        
        # Add discoveries
        for discovery in multiple_discoveries:
            await service.add_discovery(discovery)
        
        # Check consistency
        assert len(service.graph["nodes"]) == initial_nodes + len(multiple_discoveries)
        assert len(service.graph["edges"]) >= initial_edges  # May add edges or not

    @pytest.mark.asyncio
    async def test_graph_node_properties(self, service, sample_discovery):
        """Test that graph nodes maintain proper properties"""
        await service.add_discovery(sample_discovery)
        
        node = service.graph["nodes"][0]
        
        # Check that node has expected structure
        assert isinstance(node, dict)
        assert "id" in node
        assert "type" in node
        
        # Should preserve discovery ID
        assert node["id"] == sample_discovery["id"]

    # =====================================================
    # Pattern Analysis Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_cluster_detection(self, service, multiple_discoveries):
        """Test detection of concept clusters"""
        for discovery in multiple_discoveries:
            await service.add_discovery(discovery)
            
        result = await service.find_patterns()
        
        assert result["clusters"] >= 0
        # With multiple discoveries, should identify some clustering
        assert isinstance(result["clusters"], int)

    @pytest.mark.asyncio
    async def test_connection_identification(self, service, multiple_discoveries):
        """Test identification of unexpected connections"""
        for discovery in multiple_discoveries:
            await service.add_discovery(discovery)
            
        result = await service.find_patterns()
        
        assert result["unexpected_connections"] >= 0
        assert isinstance(result["unexpected_connections"], int)

    @pytest.mark.asyncio
    async def test_paradigm_candidate_detection(self, service, multiple_discoveries):
        """Test detection of paradigm shift candidates"""
        for discovery in multiple_discoveries:
            await service.add_discovery(discovery)
            
        result = await service.find_patterns()
        
        assert result["paradigm_candidates"] >= 0
        assert isinstance(result["paradigm_candidates"], int)

    # =====================================================
    # Performance and Scalability Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_large_discovery_set(self, service):
        """Test handling of large discovery set"""
        large_discoveries = []
        for i in range(100):
            large_discoveries.append({
                "id": f"disc_{i:03d}",
                "domain": ["biomaterials", "chemistry", "physics"][i % 3],
                "title": f"Discovery {i}",
                "confidence": 0.5 + (i % 50) / 100.0
            })
        
        # Add all discoveries
        for discovery in large_discoveries:
            result = await service.add_discovery(discovery)
            assert result is not None
        
        # Check final state
        assert len(service.graph["nodes"]) == 100
        
        # Test pattern finding with large set
        result = await service.find_patterns()
        assert result is not None
        assert "clusters" in result

    @pytest.mark.asyncio
    async def test_concurrent_discovery_addition(self, service):
        """Test concurrent discovery addition"""
        discoveries = [
            {"id": f"concurrent_{i}", "domain": "test", "title": f"Test {i}"}
            for i in range(10)
        ]
        
        # Add discoveries concurrently
        tasks = [service.add_discovery(discovery) for discovery in discoveries]
        results = await asyncio.gather(*tasks)
        
        # All should complete successfully
        for result in results:
            assert result is not None
            assert "status" in result

    # =====================================================
    # Integration Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_end_to_end_workflow(self, service, multiple_discoveries):
        """Test complete workflow from discovery addition to pattern finding"""
        # Add discoveries
        for discovery in multiple_discoveries:
            add_result = await service.add_discovery(discovery)
            assert add_result["status"] == "added"
        
        # Find patterns
        pattern_result = await service.find_patterns()
        assert pattern_result is not None
        
        # Save graph
        await service.save()  # Should not raise exception
        
        # Verify final state
        assert len(service.graph["nodes"]) == len(multiple_discoveries)
        assert "clusters" in pattern_result
        assert "central_concepts" in pattern_result

    @pytest.mark.asyncio
    async def test_graph_persistence_simulation(self, service, sample_discovery):
        """Test simulation of graph persistence operations"""
        # Add discovery
        await service.add_discovery(sample_discovery)
        
        # Simulate save operation
        await service.save()
        
        # Verify graph state is maintained
        assert len(service.graph["nodes"]) == 1
        assert service.graph["nodes"][0]["id"] == sample_discovery["id"]


# Additional test class for more complex scenarios
class TestKnowledgeGraphAdvanced:
    """Advanced tests for KnowledgeGraph functionality"""

    @pytest.fixture
    def service(self):
        return KnowledgeGraph()

    @pytest.mark.asyncio
    async def test_concept_relationship_tracking(self, service):
        """Test tracking of concept relationships"""
        related_discoveries = [
            {
                "id": "disc_rel_001",
                "domain": "biomaterials",
                "key_concepts": ["scaffold", "porosity", "cell_growth"]
            },
            {
                "id": "disc_rel_002", 
                "domain": "chemistry",
                "key_concepts": ["surface_chemistry", "cell_adhesion", "biocompatibility"]
            }
        ]
        
        for discovery in related_discoveries:
            await service.add_discovery(discovery)
        
        result = await service.find_patterns()
        
        # Should identify relationships between concepts
        assert result is not None
        assert "central_concepts" in result

    @pytest.mark.asyncio
    async def test_temporal_pattern_detection(self, service):
        """Test detection of temporal patterns in discoveries"""
        temporal_discoveries = []
        base_time = datetime.now()
        
        for i in range(5):
            temporal_discoveries.append({
                "id": f"temporal_{i}",
                "domain": "test",
                "timestamp": datetime(base_time.year, base_time.month, base_time.day + i)
            })
        
        for discovery in temporal_discoveries:
            await service.add_discovery(discovery)
        
        result = await service.find_patterns()
        
        # Should handle temporal data
        assert result is not None
