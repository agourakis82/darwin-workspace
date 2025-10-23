import numpy as np
import pytest

from app.models.rag_models import QueryDomain, SearchMethod, UnifiedRAGRequest
from app.services.simple_rag_engine import SimpleRAGEngine


@pytest.mark.asyncio
async def test_simple_rag_engine_unified_query_returns_answer():
    engine = SimpleRAGEngine()

    request = UnifiedRAGRequest(
        query="porous scaffold",
        top_k=3,
        include_sources=True,
        method=SearchMethod.SIMPLE,
    )

    response = await engine.unified_query(request)

    assert "porous" in response.answer.lower()
    assert response.sources
    assert response.performance_metrics["total_documents"] >= 1


@pytest.mark.asyncio
async def test_simple_rag_engine_domain_filtering():
    engine = SimpleRAGEngine()

    results_full = await engine.search_documents("quantum", top_k=5)
    results_filtered = await engine.search_documents(
        "quantum", top_k=5, domain=QueryDomain.BIOMATERIALS
    )

    assert results_full  # baseline search should return a document
    # Domain filtering excludes the quantum document
    assert not results_filtered


@pytest.mark.asyncio
async def test_simple_rag_engine_index_and_search_custom_document():
    engine = SimpleRAGEngine()
    await engine.index_document(
        "Custom biomaterial scaffold improves osteointegration.",
        metadata={"title": "Custom Scaffold Study", "domain": "biomaterials"},
    )

    results = await engine.search_documents("osteointegration", top_k=2)
    assert any("custom" in r.metadata.get("title", "").lower() for r in results)


@pytest.mark.asyncio
async def test_simple_rag_engine_with_custom_encoder():
    class DummyEncoder:
        def encode(self, text, convert_to_numpy=True):
            score = text.lower().count("osteointegration")
            vector = np.array([score, len(text) / 100.0], dtype=float)
            return vector

    engine = SimpleRAGEngine(encoder=DummyEncoder())
    await engine.index_document(
        "Osteointegration performance improves with scaffold roughness.",
        metadata={"title": "Osteointegration Study", "domain": "biomaterials"},
    )
    await engine.index_document(
        "Unrelated topic about quantum mechanics.",
        metadata={"title": "Quantum", "domain": "quantum"},
    )

    results = await engine.search_documents("osteointegration", top_k=1)
    assert results
    assert "osteointegration" in results[0].metadata.get("title", "").lower()
