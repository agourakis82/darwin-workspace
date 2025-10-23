import hashlib
from dataclasses import dataclass

import pytest

from app.models.rag_models import QueryDomain, SearchMethod, UnifiedRAGRequest
from app.services import rag_engine as rag_engine_module
from app.services.rag_engine import QueryResult, RAGEngine, RAGEngineConfig


class FakeVertexClient:
    def __init__(self):
        self.prompt_history = []
        self.stored_documents = []

    async def get_embedding(self, text: str):
        base = float(len(text) + 1)
        digest = hashlib.md5(text.encode("utf-8")).digest()
        # Generate a small deterministic embedding with non-zero norm
        return [
            base,
            base / 2.0 + (digest[0] % 5),
            1.0 + (digest[1] % 3),
        ]

    async def generate_text(self, prompt: str):
        self.prompt_history.append(prompt)
        return "generated-response"

    async def store_document(self, metadata, dataset, table):
        self.stored_documents.append((metadata["doc_id"], dataset, table))

    async def health_check(self):
        return {"healthy": True}


@dataclass
class FakeReasoner:
    iterations: int = 0

    async def reason(self, query, context_retriever, max_iterations):
        await context_retriever(query)
        self.iterations += 1
        return {
            "iterations": [
                {"query": f"{query} refined", "thought": "Refined reasoning"}
            ]
        }


async def _build_engine(monkeypatch):
    fake_vertex = FakeVertexClient()
    monkeypatch.setattr(
        rag_engine_module, "get_vertex_client", lambda: fake_vertex, raising=False
    )
    engine = RAGEngine(RAGEngineConfig(vector_backend="memory"))
    await engine.initialize()
    return engine, fake_vertex


@pytest.mark.asyncio
async def test_rag_engine_index_and_search(monkeypatch):
    engine, fake_vertex = await _build_engine(monkeypatch)

    await engine.index_document(
        "Bioactive scaffold improves healing rates.",
        metadata={
            "title": "Scaffold Study",
            "domain": QueryDomain.BIOMATERIALS.value,
            "doi": "10.1234/demo",
            "peer_reviewed": True,
            "impact_factor": 4.2,
        },
    )

    results = await engine.search_documents(
        "bioactive scaffold healing", top_k=1, domain=QueryDomain.BIOMATERIALS
    )
    assert results
    assert results[0].metadata["domain"] == QueryDomain.BIOMATERIALS.value
    assert engine.vector_store.get_document_count() == 1
    assert fake_vertex.prompt_history == []


@pytest.mark.asyncio
async def test_rag_engine_generate_answer_prompts(monkeypatch):
    engine, fake_vertex = await _build_engine(monkeypatch)

    result = QueryResult(
        doc_id="doc-1",
        score=0.9,
        metadata={
            "title": "Analysis",
            "source": "UnitTest",
            "content": "Detailed content about biomaterials.",
        },
    )

    await engine.generate_answer("standard question", [result], SearchMethod.SIMPLE)
    assert "Answer:" in fake_vertex.prompt_history[-1]

    await engine.generate_answer("science question", [result], SearchMethod.SCIENTIFIC)
    assert "Scientific Analysis" in fake_vertex.prompt_history[-1]

    await engine.generate_answer("cross question", [result], SearchMethod.CROSS_DOMAIN)
    assert "Interdisciplinary Analysis" in fake_vertex.prompt_history[-1]


@pytest.mark.asyncio
async def test_rag_engine_simple_and_scientific_queries(monkeypatch):
    engine, fake_vertex = await _build_engine(monkeypatch)

    await engine.index_document(
        "Mineralized scaffold increases osteogenesis.",
        metadata={
            "title": "Osteogenesis Study",
            "domain": QueryDomain.BIOMATERIALS.value,
            "doi": "10.5678/demo",
            "impact_factor": 5.0,
            "peer_reviewed": True,
        },
    )

    simple_request = UnifiedRAGRequest(
        query="How do mineralized scaffolds help bone growth?",
        method=SearchMethod.SIMPLE,
        domain=QueryDomain.BIOMATERIALS,
        top_k=1,
        include_sources=True,
        cross_domain=False,
        scientific_validation=False,
        real_time_discovery=False,
        max_iterations=None,
    )
    simple_response = await engine.unified_query(simple_request)
    assert simple_response.answer == "generated-response"
    assert simple_response.sources
    assert simple_response.confidence_score > 0

    sci_request = UnifiedRAGRequest(
        query="Provide scientific evidence for mineralized scaffolds.",
        method=SearchMethod.SCIENTIFIC,
        domain=QueryDomain.BIOMATERIALS,
        top_k=1,
        include_sources=True,
        cross_domain=False,
        scientific_validation=True,
        real_time_discovery=False,
        max_iterations=None,
    )
    sci_response = await engine.unified_query(sci_request)
    assert sci_response.answer == "generated-response"
    assert sci_response.scientific_validation["peer_reviewed_sources"] >= 1
    assert "Scientific Analysis" in fake_vertex.prompt_history[-1]


@pytest.mark.asyncio
async def test_rag_engine_iterative_and_cross_domain(monkeypatch):
    engine, fake_vertex = await _build_engine(monkeypatch)

    # Seed documents across domains
    await engine.index_document(
        "Composite scaffold supports tissue engineering strategies.",
        metadata={
            "title": "Composite Scaffold",
            "domain": QueryDomain.BIOMATERIALS.value,
        },
    )
    await engine.index_document(
        "Neural scaffold guides axonal regeneration.",
        metadata={
            "title": "Neuroscience Scaffold",
            "domain": QueryDomain.NEUROSCIENCE.value,
        },
    )
    await engine.index_document(
        "Quantum materials inspire new scaffold designs.",
        metadata={
            "title": "Quantum Inspiration",
            "domain": QueryDomain.QUANTUM.value,
        },
    )

    engine.react_reasoner = FakeReasoner()

    iterative_request = UnifiedRAGRequest(
        query="Iteratively refine scaffold strategies.",
        method=SearchMethod.ITERATIVE,
        domain=QueryDomain.BIOMATERIALS,
        top_k=1,
        include_sources=True,
        cross_domain=False,
        scientific_validation=False,
        real_time_discovery=False,
        max_iterations=2,
    )
    iterative_response = await engine.unified_query(iterative_request)
    assert iterative_response.reasoning_trace
    assert engine.react_reasoner.iterations == 1

    cross_request = UnifiedRAGRequest(
        query="Relate scaffold innovations across domains.",
        method=SearchMethod.CROSS_DOMAIN,
        domain=QueryDomain.BIOMATERIALS,
        top_k=2,
        include_sources=True,
        cross_domain=True,
        scientific_validation=False,
        real_time_discovery=False,
        max_iterations=None,
    )
    cross_response = await engine.unified_query(cross_request)
    assert cross_response.cross_domain_connections
    assert any(
        conn["domain"] == QueryDomain.NEUROSCIENCE.value
        for conn in cross_response.cross_domain_connections
    )
    assert "Interdisciplinary Analysis" in fake_vertex.prompt_history[-1]


@pytest.mark.asyncio
async def test_rag_engine_health_status(monkeypatch):
    engine, fake_vertex = await _build_engine(monkeypatch)
    status = await engine.get_health_status()
    assert status["healthy"] is True
    assert status["components"]["vertex_ai"] is True
    assert status["metrics"]["document_count"] == 0
