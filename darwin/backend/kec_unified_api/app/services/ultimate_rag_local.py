"""
Ultimate RAG 2025 LOCAL - 100% Modelos Locais (Ollama)

Versão do Ultimate RAG que funciona COMPLETAMENTE OFFLINE com Ollama.
Sem Vertex AI, sem dependências cloud, sem custos.

Modelos locais:
- Qwen2.5-Coder 7B (code/technical)
- Llama3.1 8B (general)
- sentence-transformers (embeddings)

Performance esperada (local):
- Accuracy: ~0.85 F1 (um pouco menor que cloud, mas grátis!)
- Latency: ~2-4s (depende da GPU)
- Hallucination: ~3-5% (razoável)
"""

import asyncio
import logging
import os
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

from .ollama_client import OllamaClient, OllamaModel
from ..models.rag_models import UnifiedRAGRequest, UnifiedRAGResponse, SearchMethod

# Try to import Qdrant Memory (novo vector store)
try:
    from .qdrant_memory import QdrantSemanticMemory
    QDRANT_AVAILABLE = True
except ImportError:
    QDRANT_AVAILABLE = False

# Try to import AutoRAG
try:
    from .auto_rag import get_auto_rag_optimizer, QueryFeedback, FeedbackType
    AUTO_RAG_AVAILABLE = True
except ImportError:
    AUTO_RAG_AVAILABLE = False

# Try to import Advanced RAG systems (2025)
try:
    from .agentic_rag_local import AgenticRAGAgentLocal, AgenticRAGConfig
    AGENTIC_RAG_AVAILABLE = True
except ImportError:
    AGENTIC_RAG_AVAILABLE = False

try:
    from .graph_rag_local import GraphRAGLocal, GraphRAGConfig
    GRAPH_RAG_AVAILABLE = True
except ImportError:
    GRAPH_RAG_AVAILABLE = False

try:
    from .hippo_rag import HippoRAGLocal, HippoRAGConfig
    HIPPO_RAG_AVAILABLE = True
except ImportError:
    HIPPO_RAG_AVAILABLE = False


@dataclass
class LocalRAGConfig:
    """Configuração do RAG Local"""
    # Ollama models
    generation_model: str = os.getenv("GENERATION_MODEL", "qwen2.5-coder:7b")  # Melhor para queries técnicas
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "nomic-ai/nomic-embed-text-v1.5")  # 768-dim, 8192 context
    # Alternative: "BAAI/bge-large-en-v1.5" for +10% precision (1024-dim)
    
    # Qdrant settings
    qdrant_url: str = os.getenv("QDRANT_URL", "localhost")
    qdrant_port: int = int(os.getenv("QDRANT_PORT", "6333"))
    
    # Performance tuning
    max_tokens: int = 512
    temperature: float = 0.2
    top_k: int = 5
    
    # Features
    enable_auto_rag: bool = True
    enable_hybrid_search: bool = True  # Qdrant hybrid (dense + sparse)
    enable_reranking: bool = True  # bge-reranker-v2-m3
    
    # Advanced RAG 2025 features
    enable_agentic_rag: bool = True  # Autonomous agent with THINK-DECIDE-ACT loop
    enable_graph_rag: bool = True  # Knowledge graph construction
    enable_hippo_rag: bool = True  # Neurobiological memory system


class UltimateRAGLocal:
    """
    Ultimate RAG 2025 - Versão 100% LOCAL com Ollama + Qdrant.
    
    Funciona completamente offline:
    - Embeddings: nomic-embed-text-v1.5 (768-dim, 8192 context)
    - Generation: Ollama (qwen2.5-coder ou llama3.1)
    - Vector store: Qdrant (50x faster than ChromaDB, Rust-based)
    - Hybrid search: Dense + Sparse (BM25)
    - AutoRAG: Auto-otimização local
    
    Sem custos, sem cloud, sem dependências externas!
    """
    
    def __init__(self, config: Optional[LocalRAGConfig] = None):
        self.config = config or LocalRAGConfig()
        
        # Ollama client
        self.ollama_client: Optional[OllamaClient] = None
        
        # Qdrant semantic memory (novo vector store)
        self.qdrant_memory: Optional[QdrantSemanticMemory] = None
        
        # AutoRAG optimizer
        self.auto_optimizer = None
        if AUTO_RAG_AVAILABLE and self.config.enable_auto_rag:
            self.auto_optimizer = get_auto_rag_optimizer()
        
        # Advanced RAG 2025 systems
        self.agentic_rag: Optional[AgenticRAGAgentLocal] = None
        self.graph_rag: Optional[GraphRAGLocal] = None
        self.hippo_rag: Optional[HippoRAGLocal] = None
        
        # Stats
        self.stats = {
            "total_queries": 0,
            "avg_latency_ms": 0.0,
            "avg_confidence": 0.0,
            "mode": "local_qdrant",
            "vector_store": "qdrant",
            "embedding_dim": 768
        }
    
    async def initialize(self):
        """Inicializa componentes locais"""
        logger.info("🚀 Initializing Ultimate RAG LOCAL (Qdrant + Ollama)...")
        
        # 1. Ollama client
        self.ollama_client = OllamaClient()
        
        # Test Ollama connection
        try:
            available = await self.ollama_client.list_models()
            logger.info(f"✅ Ollama connected: {len(available)} models available")
        except Exception as e:
            logger.error(f"❌ Ollama connection failed: {e}")
            raise RuntimeError("Ollama not available. Start with: ollama serve")
        
        # 2. Qdrant semantic memory (vector store)
        if not QDRANT_AVAILABLE:
            raise RuntimeError("Qdrant not available. Install: pip install qdrant-client sentence-transformers")
        
        self.qdrant_memory = QdrantSemanticMemory(
            qdrant_url=self.config.qdrant_url,
            qdrant_port=self.config.qdrant_port
        )
        
        # Force CPU to avoid CUDA errors
        import os
        os.environ['CUDA_VISIBLE_DEVICES'] = ''
        
        # Initialize (sync method)
        if not self.qdrant_memory.initialize():
            raise RuntimeError("Failed to initialize Qdrant memory")
        logger.info("✅ Qdrant Memory initialized (768-dim nomic-embed-text-v1.5)")
        
        # 3. Initialize Advanced RAG 2025 systems
        if AGENTIC_RAG_AVAILABLE and self.config.enable_agentic_rag:
            self.agentic_rag = AgenticRAGAgentLocal(
                ollama_client=self.ollama_client,
                retriever=self.qdrant_memory,
                config=AgenticRAGConfig()
            )
            logger.info("✅ Agentic RAG initialized (autonomous agent)")
        
        if GRAPH_RAG_AVAILABLE and self.config.enable_graph_rag:
            self.graph_rag = GraphRAGLocal(
                ollama_client=self.ollama_client,
                config=GraphRAGConfig()
            )
            logger.info("✅ GraphRAG initialized (knowledge graph)")
        
        if HIPPO_RAG_AVAILABLE and self.config.enable_hippo_rag:
            # Create embedding function from Qdrant
            def embedding_fn(text: str):
                return self.qdrant_memory._encode_text(text)
            
            self.hippo_rag = HippoRAGLocal(
                ollama_client=self.ollama_client,
                embedding_function=embedding_fn,
                config=HippoRAGConfig()
            )
            logger.info("✅ HippoRAG initialized (neurobiological memory)")
        
        logger.info("🎉 Ultimate RAG LOCAL ready! (Qdrant + Ollama + Advanced 2025)")
    
    async def unified_query(self, request: UnifiedRAGRequest) -> UnifiedRAGResponse:
        """
        Query unificado com modelo local.
        """
        start_time = time.time()
        
        # 1. AutoRAG optimization (if enabled)
        if self.auto_optimizer:
            optimal_config = self.auto_optimizer.get_optimal_config(request.query)
            request.top_k = optimal_config.get("top_k", request.top_k or 5)
        
        # 2. Classify query complexity (local)
        complexity = await self._classify_complexity_local(request.query)
        
        # 3. Retrieve documents (Qdrant with hybrid search)
        search_mode = "hybrid" if self.config.enable_hybrid_search else "dense"
        
        results = await self.qdrant_memory.search(
            query=request.query,
            top_k=request.top_k or 5,
            filter_domain=request.domain,
            use_reranker=self.config.enable_reranking,
            search_mode=search_mode
        )
        
        # 4. Generate answer with Ollama
        answer = await self._generate_answer_local(request.query, results, complexity)
        
        # 5. Compute confidence (simple heuristic)
        confidence = self._compute_confidence_local(results, answer)
        
        # 6. Format sources
        sources = []
        if request.include_sources:
            for res in results:
                metadata = res.get("metadata", {})
                sources.append({
                    "doc_id": res.get("id", ""),
                    "title": metadata.get("title", ""),
                    "score": res.get("score", 0.0),
                    "content_preview": res.get("content", "")[:200] + "...",
                    "domain": metadata.get("domain", "general"),
                    "created_at": metadata.get("created_at", "")
                })
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        # 7. Create response
        response = UnifiedRAGResponse(
            query=request.query,
            method=SearchMethod.ITERATIVE if complexity == "complex" else SearchMethod.SIMPLE,
            domain=request.domain,
            answer=answer,
            confidence_score=confidence,
            sources=sources,
            performance_metrics={
                "total_time_ms": elapsed_ms,
                "documents_retrieved": len(results),
                "complexity": complexity,
                "mode": "local",
                "model": self.config.generation_model,
                "auto_optimized": self.auto_optimizer is not None
            },
            timestamp=datetime.now()
        )
        
        # 8. Record feedback for AutoRAG
        if self.auto_optimizer:
            feedback = QueryFeedback(
                query=request.query,
                query_hash=self.auto_optimizer._hash_query(request.query),
                feedback_type=FeedbackType.POSITIVE if confidence > 0.8 else FeedbackType.IMPLICIT,
                confidence_score=confidence,
                latency_ms=elapsed_ms,
                mode_used="local",
                top_k_used=request.top_k,
                timestamp=datetime.now()
            )
            self.auto_optimizer.record_feedback(feedback)
        
        # 9. Update stats
        self._update_stats(elapsed_ms, confidence)
        
        return response
    
    async def _classify_complexity_local(self, query: str) -> str:
        """Classifica complexidade da query (local, sem LLM)"""
        query_lower = query.lower()
        
        # Simple patterns
        simple_patterns = ["what is", "define", "who is", "when", "where"]
        if any(p in query_lower for p in simple_patterns):
            return "simple"
        
        # Complex patterns
        complex_patterns = ["how", "why", "compare", "relationship", "mechanism", "explain"]
        if any(p in query_lower for p in complex_patterns):
            return "complex"
        
        # Multi-hop indicators
        multihop_patterns = ["and", "then", "after", "because", "therefore"]
        if len([p for p in multihop_patterns if p in query_lower]) >= 2:
            return "multi_hop"
        
        return "moderate"
    
    async def _generate_answer_local(
        self,
        query: str,
        results: List[Dict[str, Any]],
        complexity: str
    ) -> str:
        """Gera resposta usando Ollama local"""
        
        if not results:
            return "I don't have relevant information to answer this question."
        
        # Prepara contexto dos documentos
        context_parts = []
        for idx, res in enumerate(results[:5], 1):
            content = res.get("content", "")[:400]
            metadata = res.get("metadata", {})
            title = metadata.get("title", f"Document {idx}")
            
            context_parts.append(f"[{idx}] {title}:\n{content}")
        
        context = "\n\n".join(context_parts)
        
        # Prompt adaptado à complexidade
        if complexity == "simple":
            prompt = f"""Answer this question concisely using the provided context.

Question: {query}

Context:
{context}

Answer (be brief and factual):"""
        
        else:  # complex or multi_hop
            prompt = f"""You are DARWIN, a scientific research assistant. Provide a detailed, well-structured answer.

Question: {query}

Context from documents:
{context}

Provide a comprehensive answer:
- Use information from the context
- Cite sources as [1], [2], etc.
- Be precise and technical

Answer:"""
        
        # Generate with Ollama
        try:
            answer = await self.ollama_client.generate_async(
                prompt=prompt,
                model=self.config.generation_model,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            
            return answer.strip()
            
        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            # Fallback: return first document content
            return f"Based on available information: {results[0].get('metadata', {}).get('content', '')[:200]}..."
    
    def _compute_confidence_local(self, results: List[Dict], answer: str) -> float:
        """Calcula confidence score (heurística simples)"""
        if not results:
            return 0.0
        
        # Base score: média dos scores de retrieval
        avg_score = sum(r.get("score", 0.0) for r in results) / len(results)
        
        # Boost se resposta tem citações [1], [2]
        citation_boost = 0.1 if any(f"[{i}]" in answer for i in range(1, 6)) else 0.0
        
        # Boost se resposta tem tamanho razoável
        length_boost = 0.05 if 100 < len(answer) < 1000 else 0.0
        
        # Penalty se resposta é muito genérica
        generic_penalty = -0.1 if "I don't have" in answer or "Unable to" in answer else 0.0
        
        confidence = avg_score + citation_boost + length_boost + generic_penalty
        
        return max(0.0, min(1.0, confidence))
    
    def _update_stats(self, latency_ms: float, confidence: float):
        """Atualiza estatísticas"""
        n = self.stats["total_queries"] + 1
        
        self.stats["avg_latency_ms"] = (
            self.stats["avg_latency_ms"] * (n - 1) + latency_ms
        ) / n
        
        self.stats["avg_confidence"] = (
            self.stats["avg_confidence"] * (n - 1) + confidence
        ) / n
        
        self.stats["total_queries"] = n
    
    async def index_document(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """
        Indexa documento no Qdrant (local).
        
        Também indexa nos sistemas avançados se habilitados.
        """
        if not self.qdrant_memory:
            raise RuntimeError("Qdrant memory not initialized")
        
        # Index in Qdrant
        doc_id = await self.qdrant_memory.add_memory(
            content=content,
            metadata=metadata or {}
        )
        
        # Index in advanced systems
        if self.graph_rag:
            try:
                await self.graph_rag.index_document(doc_id, content)
            except Exception as e:
                logger.warning(f"GraphRAG indexing failed: {e}")
        
        if self.hippo_rag:
            try:
                await self.hippo_rag.memory.add_episode(content, doc_id)
            except Exception as e:
                logger.warning(f"HippoRAG indexing failed: {e}")
        
        logger.info(f"Document indexed in Qdrant + advanced systems: {doc_id}")
        return doc_id
    
    async def query_with_agentic_rag(self, query: str) -> Dict[str, Any]:
        """
        Query usando Agentic RAG (agente autônomo).
        
        O agente itera até ter confiança suficiente.
        """
        if not self.agentic_rag:
            return {"error": "Agentic RAG not enabled"}
        
        try:
            result = await self.agentic_rag.query(query)
            return result
        except Exception as e:
            logger.error(f"Agentic RAG query failed: {e}")
            return {"error": str(e)}
    
    async def query_with_graph_rag(
        self,
        query: str,
        mode: str = "auto"
    ) -> Dict[str, Any]:
        """
        Query usando GraphRAG (knowledge graph).
        
        Modes:
        - auto: Detecta se é query global ou local
        - global: Usa resumos de comunidades (síntese)
        - local: Usa traversal no grafo (relações)
        """
        if not self.graph_rag:
            return {"error": "GraphRAG not enabled"}
        
        try:
            result = await self.graph_rag.query(query, mode=mode)
            return result
        except Exception as e:
            logger.error(f"GraphRAG query failed: {e}")
            return {"error": str(e)}
    
    async def query_with_hippo_rag(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Query usando HippoRAG (memória neurobiológica).
        
        Usa PageRank personalizado para propagar ativação conceitual.
        """
        if not self.hippo_rag:
            return {"error": "HippoRAG not enabled"}
        
        try:
            results = await self.hippo_rag.query(query, top_k=top_k)
            return {
                "results": results,
                "mode": "hippo_rag",
                "count": len(results)
            }
        except Exception as e:
            logger.error(f"HippoRAG query failed: {e}")
            return {"error": str(e)}
    
    async def query_advanced(
        self,
        query: str,
        strategy: str = "auto"
    ) -> Dict[str, Any]:
        """
        Query com seleção automática de estratégia avançada.
        
        Strategies:
        - auto: Detecta melhor estratégia baseado na query
        - agentic: Usa agente autônomo (multi-hop, complexo)
        - graph_global: Usa GraphRAG global (síntese, overview)
        - graph_local: Usa GraphRAG local (relações específicas)
        - hippo: Usa HippoRAG (memória associativa)
        - hybrid: Combina múltiplas estratégias
        """
        if strategy == "auto":
            # Detect best strategy
            query_lower = query.lower()
            
            # Global synthesis queries
            if any(kw in query_lower for kw in ["all", "overall", "summary", "compare all"]):
                strategy = "graph_global"
            
            # Multi-hop complex queries
            elif any(kw in query_lower for kw in ["how does", "why", "explain", "mechanism"]):
                strategy = "agentic"
            
            # Specific relation queries
            elif any(kw in query_lower for kw in ["relationship", "interact", "affect"]):
                strategy = "graph_local"
            
            # Memory recall queries
            else:
                strategy = "hippo"
        
        logger.info(f"Using strategy: {strategy}")
        
        if strategy == "agentic":
            return await self.query_with_agentic_rag(query)
        
        elif strategy == "graph_global":
            return await self.query_with_graph_rag(query, mode="global")
        
        elif strategy == "graph_local":
            return await self.query_with_graph_rag(query, mode="local")
        
        elif strategy == "hippo":
            return await self.query_with_hippo_rag(query)
        
        elif strategy == "hybrid":
            # Combine multiple strategies
            results = {}
            
            if self.agentic_rag:
                results["agentic"] = await self.query_with_agentic_rag(query)
            
            if self.graph_rag:
                results["graph"] = await self.query_with_graph_rag(query)
            
            if self.hippo_rag:
                results["hippo"] = await self.query_with_hippo_rag(query)
            
            return {
                "mode": "hybrid",
                "results": results
            }
        
        else:
            return {"error": f"Unknown strategy: {strategy}"}
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Status de saúde"""
        ollama_healthy = False
        try:
            import httpx
            ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{ollama_url}/api/version")
                ollama_healthy = response.status_code == 200
        except Exception as e:
            logger.debug(f"Ollama health check failed: {e}")
        
        qdrant_healthy = False
        qdrant_stats = {}
        try:
            import httpx
            qdrant_url = os.getenv("QDRANT_URL", "localhost")
            qdrant_port = os.getenv("QDRANT_PORT", "6333")
            collection_url = f"http://{qdrant_url}:{qdrant_port}/collections/darwin_semantic_memory_v2"
            
            logger.info(f"🔍 Checking Qdrant at: {collection_url}")
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                # Get specific collection info to retrieve actual points_count
                response = await client.get(collection_url)
                
                logger.info(f"🔍 Qdrant response status: {response.status_code}")
                logger.info(f"🔍 Qdrant response body: {response.text[:500]}")
                
                if response.status_code == 200:
                    collection_info = response.json()
                    qdrant_stats["vectors_count"] = collection_info["result"]["points_count"]
                    qdrant_healthy = True
                    logger.info(f"✅ Qdrant collection found with {qdrant_stats['vectors_count']} vectors")
                else:
                    qdrant_stats["vectors_count"] = 0
                    logger.warning(f"⚠️  Qdrant returned status {response.status_code}, setting vectors_count to 0")
        except Exception as e:
            logger.error(f"❌ Qdrant health check failed: {e}", exc_info=True)
            qdrant_stats["vectors_count"] = 0
        
        # Check advanced RAG systems
        advanced_systems = {
            "agentic_rag": self.agentic_rag is not None,
            "graph_rag": self.graph_rag is not None,
            "hippo_rag": self.hippo_rag is not None
        }
        
        # Get stats from advanced systems
        advanced_stats = {}
        if self.graph_rag:
            try:
                advanced_stats["graph_rag"] = self.graph_rag.get_stats()
            except:
                pass
        
        if self.hippo_rag:
            try:
                advanced_stats["hippo_rag"] = self.hippo_rag.get_stats()
            except:
                pass
        
        if self.agentic_rag:
            try:
                advanced_stats["agentic_rag"] = self.agentic_rag.get_stats()
            except:
                pass
        
        return {
            "healthy": ollama_healthy and qdrant_healthy,
            "version": "ultimate_local_qdrant_2025_v2_advanced",
            "mode": "local_qdrant_advanced",
            "components": {
                "ollama": {
                    "healthy": ollama_healthy,
                    "url": os.getenv("OLLAMA_URL", "http://localhost:11434")
                },
                "qdrant": {
                    "healthy": qdrant_healthy,
                    "url": f"{self.config.qdrant_url}:{self.config.qdrant_port}",
                    "vectors_count": qdrant_stats.get("vectors_count", 0),
                    "collection": "darwin_semantic_memory_v2"
                },
                "auto_rag": self.auto_optimizer is not None,
                "advanced_2025": advanced_systems
            },
            "stats": self.stats,
            "advanced_stats": advanced_stats,
            "config": {
                "generation_model": self.config.generation_model,
                "embedding_model": self.config.embedding_model,
                "embedding_dim": 768,
                "context_window": 8192,
                "hybrid_search": self.config.enable_hybrid_search,
                "reranking": self.config.enable_reranking,
                "agentic_rag": self.config.enable_agentic_rag,
                "graph_rag": self.config.enable_graph_rag,
                "hippo_rag": self.config.enable_hippo_rag
            }
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Resumo de performance"""
        summary = {
            "total_queries": self.stats["total_queries"],
            "avg_latency_ms": self.stats["avg_latency_ms"],
            "avg_confidence": self.stats["avg_confidence"],
            "mode": "local",
            "cost": 0.0  # FREE! 🎉
        }
        
        # Add AutoRAG summary if available
        if self.auto_optimizer:
            learning = self.auto_optimizer.get_learning_summary()
            summary["auto_rag"] = {
                "total_feedback": learning["total_queries"],
                "optimizations": learning["learning_stats"]["optimizations_made"],
                "improvement": learning["learning_stats"]["avg_improvement"]
            }
        
        return summary


# Singleton
_ultimate_rag_local: Optional[UltimateRAGLocal] = None


async def get_ultimate_rag_local() -> UltimateRAGLocal:
    """Obtém instância global do Ultimate RAG LOCAL"""
    global _ultimate_rag_local
    
    if _ultimate_rag_local is None:
        _ultimate_rag_local = UltimateRAGLocal()
        await _ultimate_rag_local.initialize()
    
    return _ultimate_rag_local

