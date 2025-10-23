"""Ollama RAG Engine - Local RAG with Ollama + ChromaDB

🚀 OLLAMA RAG ENGINE
RAG Engine 100% local usando:
- Ollama para embeddings (nomic-embed-text)
- Ollama para answer generation (llama3.1)
- ChromaDB para vector storage
- Zero custo, 100% privado
"""

import asyncio
import hashlib
import logging
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

from .ollama_client import OllamaClient, OllamaModel, get_ollama_client
from .chroma_client import ChromaClient, get_chroma_client
from ..models.rag_models import (
    UnifiedRAGRequest, UnifiedRAGResponse, SearchMethod,
    QueryDomain
)

logger = logging.getLogger(__name__)


class OllamaQueryResult:
    """Resultado de busca Ollama"""

    def __init__(self, doc_id: str, score: float, metadata: Dict[str, Any]):
        self.doc_id = doc_id
        self.score = score
        self.metadata = metadata


class OllamaRAGEngine:
    """
    🚀 OLLAMA RAG ENGINE

    RAG Engine 100% local com:
    - Ollama embeddings (nomic-embed-text)
    - Ollama generation (llama3.1)
    - ChromaDB vector storage
    - Busca semântica real
    - Zero custo, 100% privado
    """

    def __init__(
        self,
        ollama_client: Optional[OllamaClient] = None,
        chroma_client: Optional[ChromaClient] = None,
        collection_name: str = "darwin_rag",
        embedding_model: str = "nomic-embed-text"
    ):
        self.ollama_client = ollama_client
        self.chroma_client = chroma_client
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        self.collection = None
        self.is_initialized = False

        self.performance_metrics = {
            "total_queries": 0,
            "total_documents": 0,
            "avg_response_time": 0.0,
            "embeddings_generated": 0
        }

        logger.info(f"🚀 Ollama RAG Engine created (collection: {collection_name})")

    async def initialize(self):
        """Inicializa Ollama RAG Engine"""
        try:
            logger.info("🚀 Initializing Ollama RAG Engine...")

            # Initialize Ollama client
            if self.ollama_client is None:
                self.ollama_client = get_ollama_client()
                if not self.ollama_client.is_initialized:
                    await self.ollama_client.initialize()

            # Initialize ChromaDB client
            if self.chroma_client is None:
                self.chroma_client = get_chroma_client()
                if self.chroma_client is None:
                    raise RuntimeError("ChromaDB not available")

            # Get or create collection
            self.collection = self.chroma_client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "DARWIN RAG++ Knowledge Base"}
            )

            # Check embedding model availability
            await self._verify_embedding_model()

            self.is_initialized = True
            doc_count = self.collection.count()
            logger.info(f"✅ Ollama RAG Engine initialized ({doc_count} documents)")

        except Exception as e:
            logger.error(f"Failed to initialize Ollama RAG Engine: {e}")
            raise

    async def _verify_embedding_model(self):
        """Verifica disponibilidade do modelo de embeddings"""
        try:
            # Try to pull embedding model if not available
            models = await self.ollama_client.get_available_models()
            if self.embedding_model not in models.get("available_models", {}):
                logger.info(f"📥 Pulling embedding model: {self.embedding_model}")
                await self.ollama_client.pull_model(self.embedding_model)
            else:
                logger.info(f"✅ Embedding model available: {self.embedding_model}")
        except Exception as e:
            logger.warning(f"Could not verify embedding model: {e}")

    async def _generate_embedding(self, text: str) -> List[float]:
        """Gera embedding usando Ollama"""
        try:
            # Use Ollama embeddings API
            import httpx

            response = await self.ollama_client.http_client.post(
                "/api/embeddings",
                json={
                    "model": self.embedding_model,
                    "prompt": text
                }
            )

            if response.status_code != 200:
                raise RuntimeError(f"Embedding generation failed: {response.status_code}")

            data = response.json()
            embedding = data.get("embedding", [])

            if not embedding:
                raise ValueError("Empty embedding returned")

            self.performance_metrics["embeddings_generated"] += 1
            return embedding

        except Exception as e:
            logger.error(f"Embedding generation error: {e}")
            # Fallback: return zero vector if embeddings fail
            return [0.0] * 768  # Default embedding size

    async def index_document(
        self,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Indexa documento no ChromaDB"""
        if not self.is_initialized:
            raise RuntimeError("Ollama RAG Engine not initialized")

        try:
            metadata = metadata or {}
            doc_id = metadata.get("doc_id", hashlib.md5(content.encode()).hexdigest())

            # Generate embedding
            embedding = await self._generate_embedding(content)

            # Prepare metadata - ChromaDB only accepts str, int, float, bool, None
            full_metadata = {
                "content": content[:500],  # Store preview
                "indexed_at": datetime.now().isoformat(),
            }

            # Convert metadata values to ChromaDB-compatible types
            for key, value in metadata.items():
                if isinstance(value, (list, tuple)):
                    # Convert lists/tuples to comma-separated strings
                    full_metadata[key] = ", ".join(str(v) for v in value)
                elif isinstance(value, dict):
                    # Convert dicts to JSON strings
                    import json
                    full_metadata[key] = json.dumps(value)
                elif isinstance(value, (str, int, float, bool)) or value is None:
                    # Already compatible
                    full_metadata[key] = value
                else:
                    # Convert other types to string
                    full_metadata[key] = str(value)

            # Add to ChromaDB
            self.chroma_client.add_documents(
                collection_name=self.collection_name,
                documents=[content],
                ids=[doc_id],
                metadatas=[full_metadata],
                embeddings=[embedding]
            )

            self.performance_metrics["total_documents"] = self.collection.count()
            logger.info(f"✅ Document indexed: {doc_id}")

            return doc_id

        except Exception as e:
            logger.error(f"Document indexing error: {e}")
            raise

    async def search_documents(
        self,
        query: str,
        top_k: int = 5,
        domain: Optional[QueryDomain] = None
    ) -> List[OllamaQueryResult]:
        """Busca documentos usando semantic search"""
        if not self.is_initialized:
            raise RuntimeError("Ollama RAG Engine not initialized")

        try:
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)

            # Prepare filter
            where_filter = None
            if domain:
                where_filter = {"domain": domain.value}

            # Search in ChromaDB
            results = self.chroma_client.query(
                collection_name=self.collection_name,
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_filter,
                include=["documents", "metadatas", "distances"]
            )

            # Convert to OllamaQueryResult objects
            query_results = []

            if results and results.get("ids"):
                ids = results["ids"][0]
                documents = results.get("documents", [[]])[0]
                metadatas = results.get("metadatas", [[]])[0]
                distances = results.get("distances", [[]])[0]

                for i, doc_id in enumerate(ids):
                    # Convert distance to similarity score (1 - distance)
                    score = 1.0 - min(distances[i] if i < len(distances) else 1.0, 1.0)

                    metadata = metadatas[i] if i < len(metadatas) else {}
                    metadata["content"] = documents[i] if i < len(documents) else ""

                    query_results.append(
                        OllamaQueryResult(doc_id, score, metadata)
                    )

            logger.info(f"✅ Search found {len(query_results)} results")
            return query_results

        except Exception as e:
            logger.error(f"Search error: {e}")
            return []

    async def generate_answer(
        self,
        query: str,
        context_results: List[OllamaQueryResult]
    ) -> str:
        """Gera resposta usando Ollama com contexto"""
        if not self.is_initialized:
            raise RuntimeError("Ollama RAG Engine not initialized")

        try:
            if not context_results:
                return f"I don't have specific information about '{query}' in my knowledge base."

            # Build context from results
            context_parts = []
            for i, result in enumerate(context_results[:3], 1):
                title = result.metadata.get("title", f"Document {i}")
                content = result.metadata.get("content", "")[:300]
                source = result.metadata.get("source", "unknown")

                context_parts.append(
                    f"[Source {i}: {title} ({source})]\n{content}"
                )

            context = "\n\n".join(context_parts)

            # Generate answer using Ollama
            prompt = f"""Based on the following context, answer the question concisely and accurately.

Context:
{context}

Question: {query}

Answer:"""

            response = await self.ollama_client.generate_text(
                prompt=prompt,
                model=OllamaModel.LLAMA3_1_8B,
                temperature=0.3,
                max_tokens=500
            )

            return response.content

        except Exception as e:
            logger.error(f"Answer generation error: {e}")
            return f"Error generating answer: {str(e)}"

    async def unified_query(
        self,
        request: UnifiedRAGRequest
    ) -> UnifiedRAGResponse:
        """Query unificado com Ollama + ChromaDB"""
        start_time = time.time()

        try:
            # Search documents
            results = await self.search_documents(
                request.query,
                request.top_k,
                request.domain
            )

            # Generate answer
            answer = await self.generate_answer(request.query, results)

            # Prepare sources
            sources = []
            if request.include_sources:
                sources = [
                    {
                        "doc_id": r.doc_id,
                        "title": r.metadata.get("title", ""),
                        "score": r.score,
                        "url": r.metadata.get("url", ""),
                        "domain": r.metadata.get("domain", ""),
                        "source": r.metadata.get("source", ""),
                        "abstract": r.metadata.get("content", "")[:200]
                    }
                    for r in results
                ]

            elapsed_time = (time.time() - start_time) * 1000
            self.performance_metrics["total_queries"] += 1

            # Update average response time
            total = self.performance_metrics["total_queries"]
            current_avg = self.performance_metrics["avg_response_time"]
            self.performance_metrics["avg_response_time"] = (
                (current_avg * (total - 1) + elapsed_time) / total
            )

            return UnifiedRAGResponse(
                query=request.query,
                method=request.method,
                domain=request.domain,
                answer=answer,
                confidence_score=results[0].score if results else 0.0,
                sources=sources,
                cross_domain_connections=[],
                scientific_validation={},
                reasoning_trace=[],
                knowledge_graph=None,
                discovery_insights=[],
                performance_metrics={
                    "query_time_ms": elapsed_time,
                    "documents_found": len(results),
                    "total_documents": self.collection.count(),
                    "embeddings_used": True,
                    "model": "ollama_llama3.1"
                },
                timestamp=datetime.now()
            )

        except Exception as e:
            logger.error(f"Unified query error: {e}")
            return UnifiedRAGResponse(
                query=request.query,
                method=request.method,
                domain=request.domain,
                answer=f"Error processing query: {str(e)}",
                confidence_score=0.0,
                sources=[],
                cross_domain_connections=[],
                scientific_validation={},
                reasoning_trace=[],
                knowledge_graph=None,
                discovery_insights=[],
                performance_metrics={"error": True, "message": str(e)},
                timestamp=datetime.now()
            )

    async def get_health_status(self) -> Dict[str, Any]:
        """Status de saúde do engine"""
        try:
            doc_count = self.collection.count() if self.collection else 0

            return {
                "healthy": self.is_initialized,
                "components": {
                    "ollama_client": self.ollama_client.is_initialized if self.ollama_client else False,
                    "chroma_client": self.chroma_client is not None,
                    "collection": self.collection is not None
                },
                "metrics": self.performance_metrics,
                "document_count": doc_count,
                "embedding_model": self.embedding_model,
                "generation_model": "llama3.1:8b-instruct-q4_0"
            }
        except Exception as e:
            logger.error(f"Health status error: {e}")
            return {
                "healthy": False,
                "error": str(e)
            }


# Singleton instance
_ollama_rag_engine: Optional[OllamaRAGEngine] = None


async def get_ollama_rag_engine() -> OllamaRAGEngine:
    """Obtém instância singleton do Ollama RAG Engine"""
    global _ollama_rag_engine

    if _ollama_rag_engine is None:
        _ollama_rag_engine = OllamaRAGEngine()
        await _ollama_rag_engine.initialize()

    return _ollama_rag_engine
