"""
Custom GPT Integration Router

Endpoints otimizados para Custom GPTs do ChatGPT.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..core.logging import get_logger
from ..services.rag_engine import get_rag_engine
from ..services.semantic_memory import (
    get_semantic_memory_service,
    SearchQuery,
    Domain,
    Platform
)
from ..providers.hybrid_ai import get_hybrid_ai_provider

logger = get_logger("darwin.custom_gpt")

router = APIRouter(prefix="/custom-gpt", tags=["Custom GPT"])


# ===== REQUEST/RESPONSE MODELS =====

class SearchRequest(BaseModel):
    """Search request from Custom GPT."""
    query: str = Field(..., description="Search query", example="sentido da vida filosofia")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of results")
    domains: Optional[List[str]] = Field(default=None, description="Filter by domains")
    platforms: Optional[List[str]] = Field(default=None, description="Filter by AI platforms")
    date_from: Optional[str] = Field(default=None, description="Filter from date (YYYY-MM-DD)")


class SearchResult(BaseModel):
    """Single search result."""
    text: str = Field(..., description="Relevant text chunk")
    source: str = Field(..., description="Source type (chatgpt_conversation, paper, etc)")
    platform: Optional[str] = Field(None, description="AI platform if applicable")
    date: Optional[str] = Field(None, description="Date of conversation/document")
    title: Optional[str] = Field(None, description="Title if available")
    score: float = Field(..., description="Relevance score")


class SearchResponse(BaseModel):
    """Search response for Custom GPT."""
    results: List[SearchResult]
    total_found: int
    query: str
    summary: str = Field(..., description="Brief summary of findings")


class ConversationHistoryRequest(BaseModel):
    """Get conversation history about a topic."""
    topic: str = Field(..., description="Topic to search", example="consciousness")
    platforms: Optional[List[str]] = Field(default=None, description="Filter by platforms")
    limit: int = Field(default=10, ge=1, le=50)


class ConversationHistoryResponse(BaseModel):
    """Conversation history grouped by platform."""
    topic: str
    by_platform: Dict[str, List[SearchResult]]
    summary: str


# ===== ENDPOINTS =====

@router.post("/search", response_model=SearchResponse)
async def search_knowledge_base(request: SearchRequest):
    """
    Search Darwin knowledge base.

    Custom GPT can call this to retrieve context from:
    - Past conversations (ChatGPT, Claude, Grok, Gemini, etc)
    - Papers and documents
    - Research notes

    Example:
        User asks Custom GPT: "How does consciousness relate to free will?"
        Custom GPT calls: search_knowledge_base(query="consciousness free will")
        Darwin returns: Past conversations + papers about both topics
        Custom GPT uses context to give informed answer
    """
    try:
        # Try semantic memory service first
        memory_service = get_semantic_memory_service()

        # Build search query
        domain = None
        if request.domains and len(request.domains) > 0:
            try:
                domain = Domain(request.domains[0])
            except ValueError:
                pass

        search_query = SearchQuery(
            query=request.query,
            top_k=request.top_k,
            domain=domain
        )

        # Search semantic memory
        semantic_results = memory_service.search_conversations(search_query)

        # Format results
        results = []
        for r in semantic_results:
            results.append(SearchResult(
                text=r.content,
                source="conversation",
                platform=r.platform,
                date=r.created_at,
                title=r.title,
                score=r.score
            ))

        # If not enough results, try RAG engine as fallback
        if len(results) < request.top_k:
            try:
                rag_engine = await get_rag_engine()

                # Use search_documents method (not search)
                rag_results = await rag_engine.search_documents(
                    query=request.query,
                    top_k=request.top_k - len(results),
                    domain=None  # QueryDomain conversion would be needed
                )

                for r in rag_results:
                    results.append(SearchResult(
                        text=r.metadata.get("content", ""),
                        source=r.metadata.get("source", "unknown"),
                        platform=r.metadata.get("platform"),
                        date=r.metadata.get("created_at"),
                        title=r.metadata.get("title"),
                        score=r.score
                    ))
            except Exception as rag_error:
                logger.warning(f"RAG engine fallback failed: {rag_error}")

        # Generate summary
        summary = _generate_summary(results, request.query)

        return SearchResponse(
            results=results,
            total_found=len(results),
            query=request.query,
            summary=summary
        )

    except Exception as e:
        logger.error(f"Search failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/conversation-history", response_model=ConversationHistoryResponse)
async def get_conversation_history(request: ConversationHistoryRequest):
    """
    Get conversation history about a topic across platforms.

    Useful when Custom GPT wants to see how you discussed a topic
    with different AIs (ChatGPT, Claude, Grok, etc).

    Example:
        "Show me what I discussed about 'meaning of life' across all platforms"
    """
    try:
        rag_engine = await get_rag_engine()

        # Use search_documents method
        raw_results = await rag_engine.search_documents(
            query=request.topic,
            top_k=request.limit,
            domain=None
        )

        # Group by platform
        by_platform = {}
        for r in raw_results:
            platform = r.metadata.get("platform", "unknown")
            if platform not in by_platform:
                by_platform[platform] = []

            by_platform[platform].append(SearchResult(
                text=r.metadata.get("content", ""),
                source=r.metadata.get("source", "unknown"),
                platform=platform,
                date=r.metadata.get("created_at"),
                title=r.metadata.get("title"),
                score=r.score
            ))

        # Generate summary
        summary = f"Found conversations about '{request.topic}' across {len(by_platform)} platforms: {', '.join(by_platform.keys())}"

        return ConversationHistoryResponse(
            topic=request.topic,
            by_platform=by_platform,
            summary=summary
        )

    except Exception as e:
        logger.error(f"Conversation history failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_knowledge_base_stats():
    """
    Get statistics about knowledge base.

    Useful for Custom GPT to know what's available.
    """
    try:
        rag_engine = await get_rag_engine()
        health = rag_engine.get_health_status()

        return {
            "total_documents": health.get("document_count", 0),
            "healthy": health.get("healthy", False),
            "components": health.get("components", {}),
            "metrics": health.get("metrics", {}),
        }

    except Exception as e:
        logger.error(f"Stats failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for Custom GPT."""
    try:
        # Check semantic memory service
        memory_service = get_semantic_memory_service()
        memory_status = "healthy" if memory_service else "degraded"

        # Check RAG engine
        try:
            rag_engine = await get_rag_engine()
            rag_health = await rag_engine.get_health_status()
            rag_status = "healthy" if rag_health.get("healthy") else "degraded"
        except Exception as e:
            logger.warning(f"RAG engine health check failed: {e}")
            rag_status = "degraded"
            rag_health = {"error": str(e)}

        overall_status = "healthy" if memory_status == "healthy" else "degraded"

        return {
            "status": overall_status,
            "service": "Darwin Custom GPT Integration",
            "message": "Ready to serve Custom GPTs!" if overall_status == "healthy" else "Running with limited functionality",
            "components": {
                "semantic_memory": memory_status,
                "rag_engine": rag_status
            },
            "rag_health": rag_health
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "degraded",
            "service": "Darwin Custom GPT Integration",
            "message": f"Error: {str(e)}"
        }


# ===== HELPERS =====

def _generate_summary(results: List[SearchResult], query: str) -> str:
    """Generate brief summary of search results."""
    if not results:
        return f"No results found for '{query}'"

    platforms = set(r.platform for r in results if r.platform)
    sources = set(r.source for r in results)

    summary_parts = [
        f"Found {len(results)} relevant results for '{query}'",
    ]

    if platforms:
        summary_parts.append(f"across platforms: {', '.join(platforms)}")

    if sources:
        source_types = []
        for s in sources:
            if "conversation" in s:
                source_types.append("conversations")
            elif "paper" in s:
                source_types.append("papers")
            elif "note" in s:
                source_types.append("notes")
        if source_types:
            summary_parts.append(f"including {', '.join(set(source_types))}")

    return ". ".join(summary_parts) + "."


# ===== AI CHAT ENDPOINTS =====

class ChatRequest(BaseModel):
    """Chat request from Custom GPT."""
    message: str = Field(..., description="User message", example="What is consciousness?")
    model: Optional[str] = Field(default=None, description="Specific model to use")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=1, le=8192)


class ChatResponse(BaseModel):
    """Chat response for Custom GPT."""
    response: str
    provider: str
    model: str
    usage: Dict[str, int]


@router.post("/chat", response_model=ChatResponse)
async def chat_general(request: ChatRequest):
    """
    General AI chat endpoint.

    Uses hybrid AI provider (Ollama local → Vertex AI fallback).
    """
    try:
        provider = get_hybrid_ai_provider()
        result = await provider.generate(
            prompt=request.message,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return ChatResponse(
            response=result["text"],
            provider=result["provider"],
            model=result["model"],
            usage=result["usage"]
        )
    except Exception as e:
        logger.error(f"Chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/philosophy", response_model=ChatResponse)
async def chat_philosophy(request: ChatRequest):
    """
    Philosophy-focused AI chat.

    Specialized for philosophical discussions and analysis.
    """
    try:
        provider = get_hybrid_ai_provider()

        # Enhance prompt for philosophy
        enhanced_prompt = f"""You are a philosophy specialist AI. Approach this with deep philosophical insight.

User question: {request.message}

Please provide a thoughtful philosophical analysis."""

        # Use request model or None to let provider choose
        result = await provider.generate(
            prompt=enhanced_prompt,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return ChatResponse(
            response=result["text"],
            provider=result["provider"],
            model=result["model"],
            usage=result["usage"]
        )
    except Exception as e:
        logger.error(f"Philosophy chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/mathematical", response_model=ChatResponse)
async def chat_mathematical(request: ChatRequest):
    """
    Mathematics-focused AI chat.

    Specialized for math, logic, and computational topics.
    """
    try:
        provider = get_hybrid_ai_provider()

        # Enhance prompt for mathematics
        enhanced_prompt = f"""You are a mathematics specialist AI. Approach this with rigorous mathematical reasoning.

User question: {request.message}

Please provide a detailed mathematical analysis."""

        result = await provider.generate(
            prompt=enhanced_prompt,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return ChatResponse(
            response=result["text"],
            provider=result["provider"],
            model=result["model"],
            usage=result["usage"]
        )
    except Exception as e:
        logger.error(f"Mathematical chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/research", response_model=ChatResponse)
async def chat_research(request: ChatRequest):
    """
    Research-focused AI chat.

    Specialized for scientific research and methodology.
    """
    try:
        provider = get_hybrid_ai_provider()

        # Enhance prompt for research
        enhanced_prompt = f"""You are a research specialist AI. Approach this with scientific rigor and methodology.

User question: {request.message}

Please provide a research-oriented analysis."""

        result = await provider.generate(
            prompt=enhanced_prompt,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return ChatResponse(
            response=result["text"],
            provider=result["provider"],
            model=result["model"],
            usage=result["usage"]
        )
    except Exception as e:
        logger.error(f"Research chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/cross-domain", response_model=ChatResponse)
async def chat_cross_domain(request: ChatRequest):
    """
    Cross-domain AI chat.

    Specialized for interdisciplinary connections and synthesis.
    """
    try:
        provider = get_hybrid_ai_provider()

        # Enhance prompt for cross-domain
        enhanced_prompt = f"""You are a cross-domain specialist AI. Approach this by finding connections across multiple disciplines.

User question: {request.message}

Please provide an interdisciplinary analysis."""

        result = await provider.generate(
            prompt=enhanced_prompt,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return ChatResponse(
            response=result["text"],
            provider=result["provider"],
            model=result["model"],
            usage=result["usage"]
        )
    except Exception as e:
        logger.error(f"Cross-domain chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/biomaterials", response_model=ChatResponse)
async def chat_biomaterials(request: ChatRequest):
    """
    Biomaterials-focused AI chat.

    Specialized for materials science and bioengineering.
    """
    try:
        provider = get_hybrid_ai_provider()

        # Enhance prompt for biomaterials
        enhanced_prompt = f"""You are a biomaterials specialist AI. Approach this with materials science and bioengineering expertise.

User question: {request.message}

Please provide a biomaterials-focused analysis."""

        result = await provider.generate(
            prompt=enhanced_prompt,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return ChatResponse(
            response=result["text"],
            provider=result["provider"],
            model=result["model"],
            usage=result["usage"]
        )
    except Exception as e:
        logger.error(f"Biomaterials chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ai/status")
async def get_ai_status():
    """Get AI provider status."""
    try:
        provider = get_hybrid_ai_provider()
        return await provider.get_status()
    except Exception as e:
        logger.error(f"AI status failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))