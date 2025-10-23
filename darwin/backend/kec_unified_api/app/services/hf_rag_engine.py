"""
Local HuggingFace-backed RAG engine.

Provides embeddings via sentence-transformers and local text generation
through HuggingFace transformers. Designed for fully offline deployments.
"""

from __future__ import annotations

import asyncio
import importlib
import logging
import os
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from rank_bm25 import BM25Okapi

from app.models.rag_models import (
    PerformanceMetrics,
    QueryDomain,
    SearchMethod,
    UnifiedRAGRequest,
    UnifiedRAGResponse,
)
from .rag_evaluation import is_ragas_enabled, ragas_evaluator

logger = logging.getLogger(__name__)

TRUE_VALUES = {"1", "true", "yes", "on"}

try:  # Optional dependency
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:  # pragma: no cover - optional path
    SentenceTransformer = None
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:  # Optional dependency
    from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:  # pragma: no cover - optional path
    AutoTokenizer = AutoModelForCausalLM = pipeline = None
    TRANSFORMERS_AVAILABLE = False


def _env_flag(name: str, default: str = "false") -> bool:
    value = os.getenv(name)
    if value is None:
        value = default
    return value.strip().lower() in TRUE_VALUES


@dataclass
class HFRAGDocument:
    doc_id: str
    embedding: np.ndarray
    metadata: Dict[str, Any]


class BM25Retriever:
    def __init__(self):
        self._documents: List[List[str]] = []
        self._doc_ids: List[str] = []
        self._metadata: Dict[str, Dict[str, Any]] = {}
        self._bm25: Optional[BM25Okapi] = None

    def _tokenize(self, text: str) -> List[str]:
        return [tok for tok in text.lower().split() if tok]

    def add_document(self, doc_id: str, content: str, metadata: Dict[str, Any]) -> None:
        tokens = self._tokenize(content)
        self._documents.append(tokens)
        self._doc_ids.append(doc_id)
        self._metadata[doc_id] = metadata
        self._bm25 = BM25Okapi(self._documents) if self._documents else None

    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float, Dict[str, Any]]]:
        if not self._bm25:
            return []
        tokens = self._tokenize(query)
        scores = self._bm25.get_scores(tokens)
        indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for idx in indices:
            score = float(scores[idx])
            if score <= 0:
                continue
            doc_id = self._doc_ids[idx]
            results.append((doc_id, score, self._metadata[doc_id]))
        return results


class LocalHFRagEngine:
    """
    RAG implementation backed by HuggingFace embeddings and local generation.

    The engine keeps an in-memory vector store using cosine similarity.
    """

    def __init__(
        self,
        embedding_model: Optional[Any] = None,
        generation_pipeline: Optional[Any] = None,
        cross_encoder: Optional[Any] = None,
    ) -> None:
        self.embedding_model = embedding_model or self._init_embedding_model()
        self.generation_pipeline = generation_pipeline or self._init_generation_pipeline()
        self.documents: List[HFRAGDocument] = []
        self.performance = PerformanceMetrics()
        self._document_count = 0
        self._query_count = 0
        self._lexical = BM25Retriever()
        self._dense_top_k = int(os.getenv("HF_RAG_DENSE_TOPK", "8"))
        self._lexical_top_k = int(os.getenv("HF_RAG_BM25_TOPK", "12"))
        self._alpha = float(os.getenv("HF_RAG_SCORE_ALPHA", "0.6"))
        self._beta = float(os.getenv("HF_RAG_SCORE_BETA", "0.4"))
        self._cross_encoder = cross_encoder or self._init_cross_encoder()
        self._cross_top_k = int(os.getenv("HF_RAG_CROSS_TOPK", "8"))
        self._evaluator = self._init_evaluator()
        self._metrics = {
            "queries": 0,
            "lexical_hits": 0,
            "dense_hits": 0,
            "hybrid_hits": 0,
            "cross_reranked": 0,
            "retrieval_score_sum": 0.0,
            "retrieval_score_avg": 0.0,
            "answer_tokens_sum": 0,
            "answer_tokens_avg": 0.0,
            "retrieval_failures": 0,
            "coverage_hits": 0,
            "external": {},
        }

    def _init_cross_encoder(self):
        model_name = os.getenv("HF_RAG_CROSS_ENCODER")
        if not model_name:
            return None
        try:
            from sentence_transformers import CrossEncoder
            logger.info("Loading cross-encoder model: %s", model_name)
            return CrossEncoder(model_name)
        except ImportError:  # pragma: no cover - optional dependency
            logger.warning("sentence-transformers CrossEncoder not available.")
            return None
        except Exception as exc:  # pragma: no cover
            logger.warning("Failed to load cross-encoder (%s). Continuing without it.", exc)
            return None

    def _init_evaluator(self):
        hook = os.getenv("HF_RAG_EVAL_HOOK")
        if not hook:
            if is_ragas_enabled():
                return ragas_evaluator
            return None
        try:
            module_name, func_name = hook.split(":")
            module = importlib.import_module(module_name)
            evaluator = getattr(module, func_name)
            logger.info("Loaded evaluation hook: %s", hook)
            return evaluator
        except Exception as exc:  # pragma: no cover
            logger.warning("Failed to load evaluation hook %s (%s). Ignoring.", hook, exc)
            return None

    async def initialize(self) -> None:
        logger.info("HuggingFace RAG engine ready (documents=%s)", len(self.documents))

    # ------------------------------------------------------------------ Embeddings
    def _init_embedding_model(self):
        model_name = os.getenv(
            "HF_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
        )
        if not SENTENCE_TRANSFORMERS_AVAILABLE:  # pragma: no cover - optional branch
            raise RuntimeError(
                "sentence-transformers not installed. Install it or disable USE_HF_RAG."
            )
        logger.info("Loading sentence-transformer model: %s", model_name)
        return SentenceTransformer(model_name)

    def _encode(self, text: str) -> np.ndarray:
        embedding = self.embedding_model.encode(text, convert_to_numpy=True)
        if not isinstance(embedding, np.ndarray):
            embedding = np.asarray(embedding)
        return embedding.astype(np.float32)

    # ------------------------------------------------------------------ Generation
    def _init_generation_pipeline(self):
        generator_name = os.getenv("HF_GENERATION_MODEL", "distilgpt2")
        if not TRANSFORMERS_AVAILABLE:  # pragma: no cover - optional branch
            logger.warning(
                "transformers not available. Responses will be templated only."
            )
            return None
        logger.info("Loading generation model: %s", generator_name)
        try:
            return pipeline(
                "text-generation",
                model=generator_name,
                tokenizer=AutoTokenizer.from_pretrained(generator_name),
                device=-1,
            )
        except Exception as exc:  # pragma: no cover - optional branch
            logger.warning(
                "Failed to initialize text-generation pipeline (%s). Falling back to templated answers.",
                exc,
            )
            return None

    # ------------------------------------------------------------------ Document index/search
    async def index_document(
        self, content: str, metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        metadata = metadata or {}
        metadata.setdefault("content", content)
        embedding = self._encode(content)
        doc_id = metadata.get("doc_id") or metadata.get("title") or f"doc-{len(self.documents)+1}"
        self.documents = [d for d in self.documents if d.doc_id != doc_id]
        self.documents.append(HFRAGDocument(doc_id, embedding, metadata))
        self._document_count = len(self.documents)
        self._lexical.add_document(doc_id, content, metadata)
        logger.debug("Indexed document %s", doc_id)
        return doc_id

    async def search_documents(
        self, query: str, top_k: int = 5, domain: Optional[QueryDomain] = None
    ) -> List[Dict[str, Any]]:
        if not self.documents:
            return []
        query_emb = self._encode(query)
        query_norm = np.linalg.norm(query_emb) or 1.0

        dense_candidates: Dict[str, Dict[str, Any]] = {}
        dense_limit = max(top_k, self._dense_top_k)
        for doc in self.documents:
            if domain and doc.metadata.get("domain") != domain.value:
                continue
            dot = float(np.dot(query_emb, doc.embedding))
            denom = query_norm * (np.linalg.norm(doc.embedding) or 1.0)
            score = dot / denom
            dense_candidates[doc.doc_id] = {
                "doc_id": doc.doc_id,
                "dense_score": score,
                "metadata": doc.metadata,
            }

        dense_sorted = sorted(dense_candidates.values(), key=lambda x: x["dense_score"], reverse=True)[
            :dense_limit
        ]

        lexical_candidates = {}
        lexical_results = self._lexical.search(query, max(top_k, self._lexical_top_k))
        for doc_id, score, metadata in lexical_results:
            if domain and metadata.get("domain") != (domain.value if domain else None):
                continue
            lexical_candidates[doc_id] = {
                "doc_id": doc_id,
                "bm25_score": score,
                "metadata": metadata,
            }

        combined: Dict[str, Dict[str, Any]] = {}
        for item in dense_sorted:
            combined[item["doc_id"]] = item
        for doc_id, item in lexical_candidates.items():
            if doc_id in combined:
                combined[doc_id]["bm25_score"] = item["bm25_score"]
            else:
                combined[doc_id] = item

        results: List[Dict[str, Any]] = []
        for doc_id, item in combined.items():
            dense_score = item.get("dense_score", 0.0)
            lexical_score = item.get("bm25_score", 0.0)
            score = self._alpha * dense_score + self._beta * lexical_score
            metadata = item["metadata"]
            results.append(
                {
                    "doc_id": doc_id,
                    "score": score,
                    "dense_score": dense_score,
                    "bm25_score": lexical_score,
                    "metadata": metadata,
                }
            )

        results.sort(key=lambda item: item["score"], reverse=True)

        dense_ids = {item["doc_id"] for item in dense_sorted}
        lexical_ids = set(lexical_candidates.keys())
        if dense_ids:
            self._metrics["dense_hits"] += 1
        if lexical_ids:
            self._metrics["lexical_hits"] += 1
        if dense_ids and lexical_ids:
            self._metrics["hybrid_hits"] += 1
        self._metrics["queries"] += 1

        if self._cross_encoder and results:
            try:
                rerank_limit = min(len(results), self._cross_top_k)
                pairs = [
                    (query, item["metadata"].get("content", ""))
                    for item in results[:rerank_limit]
                ]
                scores = self._cross_encoder.predict(pairs)
                for item, cross_score in zip(results[:rerank_limit], scores):
                    item["cross_score"] = float(cross_score)
                results.sort(key=lambda item: item.get("cross_score", item["score"]), reverse=True)
                self._metrics["cross_reranked"] += 1
            except Exception as exc:  # pragma: no cover
                logger.warning("Cross-encoder re-ranking failed: %s", exc)

        return results[:top_k]

    # ------------------------------------------------------------------ Answer generation
    def _generate_text(self, prompt: str, max_new_tokens: int = 128) -> str:
        if not self.generation_pipeline:
            # Deterministic fallback
            return prompt.split("Context:")[-1].strip().split("\n")[0]

        outputs = self.generation_pipeline(
            prompt,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            num_return_sequences=1,
        )
        if not outputs:
            return "Unable to generate answer."
        text = outputs[0].get("generated_text", "")
        return text.strip() or "Unable to generate answer."

    # ------------------------------------------------------------------ Unified query
    async def unified_query(self, request: UnifiedRAGRequest) -> UnifiedRAGResponse:
        start = time.time()
        results = await self.search_documents(request.query, request.top_k, request.domain)

        context_blocks = []
        for idx, res in enumerate(results, 1):
            metadata = res["metadata"]
            block = f"Source {idx} [{metadata.get('title', 'Unknown')}]: {metadata.get('content', '')[:400]}"
            context_blocks.append(block)
        context = "\n\n".join(context_blocks) if context_blocks else "No relevant context."

        prompt = (
            f"Question: {request.query}\n"
            f"Context: {context}\n"
            "Answer with a concise summary based on the context above."
        )
        answer = self._generate_text(prompt)

        elapsed = (time.time() - start) * 1000
        self._query_count += 1
        self.performance.query_time_ms = elapsed
        self.performance.retrieval_time_ms = elapsed
        self.performance.documents_processed = len(results)
        self.performance.api_calls = self._query_count
        self.performance.tokens_generated = len(answer.split())

        sources = []
        if request.include_sources:
            for res in results:
                meta = res["metadata"]
                sources.append(
                    {
                        "doc_id": res["doc_id"],
                        "title": meta.get("title", ""),
                        "score": res["score"],
                        "dense_score": res.get("dense_score"),
                        "bm25_score": res.get("bm25_score"),
                        "cross_score": res.get("cross_score"),
                        "url": meta.get("url", ""),
                        "domain": meta.get("domain", ""),
                        "source": meta.get("source", "local"),
                    }
                )

        self._update_metrics(request.query, results, answer)

        return UnifiedRAGResponse(
            query=request.query,
            method=request.method,
            domain=request.domain,
            answer=answer,
            confidence_score=float(results[0]["score"]) if results else 0.0,
            sources=sources,
            cross_domain_connections=[],
            scientific_validation={},
            reasoning_trace=[],
            knowledge_graph=None,
            discovery_insights=[],
            performance_metrics=self.performance.model_dump(),
            timestamp=datetime.now(),
        )

    def _update_metrics(self, query: str, results: List[Dict[str, Any]], answer: str) -> None:
        if not results:
            self._metrics["retrieval_failures"] += 1
        else:
            combined_scores = [item.get("score", 0.0) for item in results]
            self._metrics["retrieval_score_sum"] += sum(combined_scores)
            total_queries = max(self._metrics["queries"], 1)
            self._metrics["retrieval_score_avg"] = (
                self._metrics["retrieval_score_sum"] / total_queries
            )
            top_metadata = results[0].get("metadata", {})
            title = top_metadata.get("title", "").lower()
            if title and title in answer.lower():
                self._metrics["coverage_hits"] += 1

        tokens = len(answer.split())
        self._metrics["answer_tokens_sum"] += tokens
        total_queries = max(self._metrics["queries"], 1)
        self._metrics["answer_tokens_avg"] = (
            self._metrics["answer_tokens_sum"] / total_queries
        )

        if self._evaluator:
            try:  # pragma: no cover
                contexts = [res.get("metadata", {}) for res in results]
                evaluation = self._evaluator(query=query, answer=answer, contexts=contexts)
                if evaluation:
                    self._metrics["external"] = evaluation
            except Exception as exc:
                logger.warning("External evaluator failed: %s", exc)

    async def get_health_status(self) -> Dict[str, Any]:
        return {
            "healthy": True,
            "components": {
                "hf_embeddings": self.embedding_model is not None,
                "hf_generation": self.generation_pipeline is not None,
            },
            "document_count": self._document_count,
            "metrics": self._metrics,
        }


_local_hf_rag_engine: Optional[LocalHFRagEngine] = None


async def get_local_hf_rag_engine() -> LocalHFRagEngine:
    global _local_hf_rag_engine
    if _local_hf_rag_engine is None:
        engine = LocalHFRagEngine()
        await engine.initialize()
        _local_hf_rag_engine = engine
    return _local_hf_rag_engine
