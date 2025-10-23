import asyncio
import numpy as np
import pytest

from app.services.hf_rag_engine import LocalHFRagEngine
from app.models.rag_models import UnifiedRAGRequest, SearchMethod


class DummyEncoder:
    def encode(self, text, convert_to_numpy=True):
        score = text.lower().count("scaffold")
        return np.array([score, len(text) / 100.0], dtype=np.float32)


class DummyGenerator:
    def __call__(self, prompt, max_new_tokens=128, do_sample=False, num_return_sequences=1):
        return [{"generated_text": "Generated summary for " + prompt.splitlines()[0]}]


class DummyCrossEncoder:
    def predict(self, pairs):
        scores = []
        for _, passage in pairs:
            scores.append(1.0 if "osteogenesis" in passage.lower() else 0.1)
        return scores


@pytest.mark.asyncio
async def test_local_hf_rag_engine_unified_query():
    engine = LocalHFRagEngine(
        embedding_model=DummyEncoder(),
        generation_pipeline=DummyGenerator(),
        cross_encoder=DummyCrossEncoder(),
    )
    engine._evaluator = lambda query, answer, contexts: {"dummy_metric": 0.9}
    await engine.index_document(
        "Biomaterial scaffold improves osteogenesis and vascularization.",
        metadata={"title": "Osteogenesis Study", "domain": "biomaterials"},
    )
    await engine.index_document(
        "Quantum entanglement description.",
        metadata={"title": "Quantum", "domain": "quantum"},
    )

    request = UnifiedRAGRequest(
        query="How do scaffolds aid bone growth?",
        top_k=2,
        include_sources=True,
        method=SearchMethod.SIMPLE,
    )
    response = await engine.unified_query(request)

    assert "Generated summary" in response.answer
    assert response.sources and response.sources[0]["title"] == "Osteogenesis Study"
    top_source = response.sources[0]
    assert "dense_score" in top_source
    assert "bm25_score" in top_source
    assert top_source.get("cross_score") is not None
    assert engine._metrics["queries"] == 1
    assert engine._metrics["cross_reranked"] == 1
    assert engine._metrics["answer_tokens_avg"] > 0
    assert engine._metrics["retrieval_score_avg"] > 0
    assert engine._metrics["external"].get("dummy_metric") == 0.9
    health = await engine.get_health_status()
    assert health["healthy"] is True
