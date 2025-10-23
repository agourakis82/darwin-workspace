"""Optional RAG evaluation helpers (ragas integration)."""

from __future__ import annotations

import os
import logging
from typing import Any, Dict, Iterable

logger = logging.getLogger(__name__)

TRUE_VALUES = {"1", "true", "yes", "on"}


def is_ragas_enabled() -> bool:
    return os.getenv("HF_RAG_USE_RAGAS", "0").strip().lower() in TRUE_VALUES


def ragas_evaluator(query: str, answer: str, contexts: Iterable[Dict[str, Any]]):
    """Compute answer relevancy using ragas if available.

    Falls back to an empty dict when dependencies are missing. Designed to run in
    offline/local setups using HuggingFace models.
    """
    try:
        from datasets import Dataset
        from ragas.metrics import answer_relevancy
        from ragas.embeddings import HuggingFaceEmbeddings
        from ragas.llms import LangchainLLMWrapper
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline
        from langchain_community.llms import HuggingFacePipeline
    except Exception as exc:  # pragma: no cover - ragas optional
        logger.warning("ragas evaluator unavailable: %s", exc)
        return {}

    try:
        llm_model = os.getenv("HF_RAG_RAGAS_LLM", "google/flan-t5-small")
        tokenizer = AutoTokenizer.from_pretrained(llm_model)
        model = AutoModelForSeq2SeqLM.from_pretrained(llm_model)
        generator = pipeline("text2text-generation", model=model, tokenizer=tokenizer, device=-1)
        ragas_llm = LangchainLLMWrapper(HuggingFacePipeline(pipeline=generator))

        embed_model = os.getenv("HF_RAG_RAGAS_EMBED", "sentence-transformers/all-MiniLM-L6-v2")
        embeddings = HuggingFaceEmbeddings(model_name=embed_model)

        metric = answer_relevancy(llm=ragas_llm, embeddings=embeddings)

        context_texts = []
        for ctx in contexts:
            if not ctx:
                continue
            text = ctx.get("content") or ctx.get("title") or ""
            if text:
                context_texts.append(text)

        dataset = Dataset.from_dict(
            {
                "question": [query],
                "contexts": [context_texts],
                "response": [answer],
            }
        )

        result = metric.compute(dataset)
        score = float(result.get("result", [None])[0]) if result else None
        return {"answer_relevancy": score}
    except Exception as exc:  # pragma: no cover - ragas optional
        logger.warning("ragas evaluation failed: %s", exc)
        return {}
