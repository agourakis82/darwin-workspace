"""
Tests for GraphRAG (Microsoft Research)

Test coverage:
- Entity extraction
- Relationship extraction
- Community detection
- Hierarchical summarization
- Local and global queries
- Comprehensiveness vs naive RAG
"""

import pytest
import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from darwin_core.app.services.graph_rag import (
    GraphRAG, GraphRAGConfig, QueryType, Entity, Relationship, Community
)

# Sample test documents
SAMPLE_DOCS = [
    "PCL scaffolds show good biocompatibility. They are commonly used in tissue engineering.",
    "Scaffold porosity affects cell proliferation. Higher porosity promotes better cell infiltration.",
    "3D printing enables precise control of pore size and distribution in biomaterial scaffolds.",
    "Cell proliferation rate increases with optimal pore size around 300-500 micrometers.",
    "Biomechanical properties of scaffolds depend on material composition and architecture."
]


class TestGraphRAG:
    """Test suite for GraphRAG"""
    
    @pytest.fixture
    def graphrag(self):
        """Create GraphRAG instance for testing"""
        config = GraphRAGConfig(
            llm_model="gpt-3.5-turbo",  # Use cheaper for tests
            enable_cache=False  # Disable for consistent tests
        )
        return GraphRAG(config=config)
    
    def test_initialization(self, graphrag):
        """Test GraphRAG initialization"""
        assert graphrag is not None
        assert graphrag.config is not None
        assert graphrag.llm is not None
        assert len(graphrag.entities) == 0
        assert len(graphrag.relationships) == 0
        assert len(graphrag.communities) == 0
    
    @pytest.mark.slow
    def test_entity_extraction(self, graphrag):
        """Test entity extraction from documents"""
        doc = SAMPLE_DOCS[0]
        entities = graphrag._extract_entities(doc, doc_id=0)
        
        assert len(entities) > 0
        for entity in entities:
            assert isinstance(entity, Entity)
            assert entity.name
            assert entity.type
            assert entity.description
            assert 0 in entity.mentions
    
    @pytest.mark.slow
    def test_relationship_extraction(self, graphrag):
        """Test relationship extraction between entities"""
        doc = SAMPLE_DOCS[0]
        entities = [
            Entity(name="PCL scaffolds", type="material", description="Test", mentions=[0]),
            Entity(name="tissue engineering", type="application", description="Test", mentions=[0])
        ]
        
        relationships = graphrag._extract_relationships(doc, entities)
        
        assert isinstance(relationships, list)
        # May or may not find relationships depending on LLM
        for rel in relationships:
            assert isinstance(rel, Relationship)
            assert rel.source in [e.name for e in entities]
            assert rel.target in [e.name for e in entities]
    
    @pytest.mark.slow
    def test_graph_building(self, graphrag):
        """Test building NetworkX graph from entities and relationships"""
        # Add test entities
        graphrag.entities = {
            "entity1": Entity(name="entity1", type="test", description="Test entity 1", mentions=[0]),
            "entity2": Entity(name="entity2", type="test", description="Test entity 2", mentions=[0])
        }
        
        # Add test relationship
        graphrag.relationships = [
            Relationship(
                source="entity1",
                target="entity2",
                relation_type="relates_to",
                description="Test relationship"
            )
        ]
        
        # Build graph
        graphrag._build_graph()
        
        assert graphrag.graph.number_of_nodes() == 2
        assert graphrag.graph.number_of_edges() == 1
        assert "entity1" in graphrag.graph
        assert "entity2" in graphrag.graph
    
    @pytest.mark.slow
    @pytest.mark.integration
    def test_full_ingestion(self, graphrag):
        """Test full document ingestion pipeline"""
        # Note: This is expensive (multiple LLM calls)
        # Use small document set
        docs = SAMPLE_DOCS[:2]  # Only 2 docs for testing
        
        stats = graphrag.ingest_documents(docs)
        
        assert stats["num_documents"] == 2
        assert stats["num_entities"] > 0
        assert stats["num_communities"] >= 0  # May be 0 for small graphs
        
        # Verify graph structure
        assert len(graphrag.entities) > 0
        assert graphrag.graph.number_of_nodes() > 0
    
    @pytest.mark.slow
    @pytest.mark.integration
    def test_local_query(self, graphrag):
        """Test local query (entity-specific)"""
        # Setup: ingest documents
        docs = SAMPLE_DOCS[:2]
        graphrag.ingest_documents(docs)
        
        # Query
        result = graphrag.query(
            "What is scaffold porosity?",
            query_type=QueryType.LOCAL
        )
        
        assert "answer" in result
        assert "entities" in result
        assert "relationships" in result
        assert result["query_type"] == "local"
        assert len(result["answer"]) > 0
    
    @pytest.mark.slow
    @pytest.mark.integration
    def test_global_query(self, graphrag):
        """Test global query (high-level themes)"""
        # Setup: ingest documents
        docs = SAMPLE_DOCS[:3]
        graphrag.ingest_documents(docs)
        
        # Query
        result = graphrag.query(
            "What are the main themes?",
            query_type=QueryType.GLOBAL
        )
        
        assert "answer" in result
        assert "communities" in result
        assert result["query_type"] == "global"
        assert len(result["answer"]) > 0
    
    @pytest.mark.slow
    @pytest.mark.integration
    def test_comprehensiveness_vs_naive(self, graphrag):
        """
        Test comprehensiveness vs naive RAG
        
        Expected: GraphRAG should provide more comprehensive answers
        for "global sensemaking" queries
        """
        # This is a qualitative test - would need human evaluation
        # or automated metrics (ROUGE, BLEU) for proper benchmarking
        
        docs = SAMPLE_DOCS
        graphrag.ingest_documents(docs)
        
        # Global query
        result = graphrag.query(
            "Summarize the key factors affecting scaffold performance",
            query_type=QueryType.GLOBAL
        )
        
        # Check that answer is comprehensive (long enough, mentions multiple concepts)
        answer = result["answer"]
        assert len(answer.split()) > 20  # At least 20 words
        
        # Should mention multiple key terms
        key_terms = ["porosity", "cell", "scaffold"]
        mentioned = sum(1 for term in key_terms if term.lower() in answer.lower())
        assert mentioned >= 2  # At least 2 key terms
    
    def test_get_stats(self, graphrag):
        """Test statistics retrieval"""
        # Add some test data
        graphrag.documents = ["doc1", "doc2"]
        graphrag.entities = {
            "e1": Entity("e1", "type", "desc", [0]),
            "e2": Entity("e2", "type", "desc", [1])
        }
        
        stats = graphrag.get_stats()
        
        assert stats["num_documents"] == 2
        assert stats["num_entities"] == 2
        assert "graph_nodes" in stats
        assert "graph_edges" in stats


class TestGraphRAGPerformance:
    """Performance tests for GraphRAG"""
    
    @pytest.mark.slow
    @pytest.mark.performance
    def test_ingestion_speed(self):
        """Test ingestion speed for small corpus"""
        import time
        
        config = GraphRAGConfig(
            llm_model="gpt-3.5-turbo",
            enable_cache=False
        )
        graphrag = GraphRAG(config=config)
        
        docs = SAMPLE_DOCS[:3]  # 3 documents
        
        start = time.time()
        graphrag.ingest_documents(docs)
        duration = time.time() - start
        
        # Should complete in reasonable time
        # (Depends on LLM latency, but shouldn't be too slow)
        assert duration < 60  # Less than 1 minute for 3 docs
        
        print(f"\nIngestion time for 3 docs: {duration:.2f}s")
    
    @pytest.mark.slow
    @pytest.mark.performance
    def test_query_speed(self):
        """Test query speed"""
        import time
        
        config = GraphRAGConfig(llm_model="gpt-3.5-turbo")
        graphrag = GraphRAG(config=config)
        
        # Setup
        docs = SAMPLE_DOCS[:3]
        graphrag.ingest_documents(docs)
        
        # Test query speed
        start = time.time()
        graphrag.query("What is scaffold porosity?", QueryType.LOCAL)
        duration = time.time() - start
        
        # Should be fast (just retrieval + LLM call)
        assert duration < 10  # Less than 10 seconds
        
        print(f"\nQuery time: {duration:.2f}s")


# Fixtures and utilities

@pytest.fixture(scope="session")
def sample_corpus():
    """Larger sample corpus for integration tests"""
    return SAMPLE_DOCS


@pytest.mark.skip(reason="Requires API key and is expensive")
def test_benchmark_comprehensiveness():
    """
    Benchmark GraphRAG comprehensiveness vs naive RAG
    
    Target: 70-80% win rate on comprehensiveness
    
    This would require:
    1. Ground truth answers
    2. Multiple evaluators (human or LLM-as-judge)
    3. Statistical analysis
    
    Skip by default as it's expensive
    """
    pass


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "-s"])

