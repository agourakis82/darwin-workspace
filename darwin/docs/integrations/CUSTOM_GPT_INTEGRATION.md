"""
Custom GPT Integration Router

Endpoints otimizados para Custom GPTs do ChatGPT.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..core.logging import get_logger
from ..services.rag_engine import get_rag_engine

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
        # Get RAG engine
        rag_engine = await get_rag_engine()

        # Build filters
        filters = {}
        if request.domains:
            filters["domain"] = {"$in": request.domains}
        if request.platforms:
            filters["platform"] = {"$in": request.platforms}
        if request.date_from:
            filters["date"] = {"$gte": request.date_from}

        # Search
        raw_results = await rag_engine.search(
            query=request.query,
            top_k=request.top_k,
            filters=filters
        )

        # Format results
        results = []
        for r in raw_results:
            results.append(SearchResult(
                text=r.get("text", ""),
                source=r.get("metadata", {}).get("source", "unknown"),
                platform=r.get("metadata", {}).get("platform"),
                date=r.get("metadata", {}).get("date"),
                title=r.get("metadata", {}).get("title"),
                score=r.get("score", 0.0)
            ))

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

        # Search
        filters = {}
        if request.platforms:
            filters["platform"] = {"$in": request.platforms}

        raw_results = await rag_engine.search(
            query=request.topic,
            top_k=request.limit,
            filters=filters
        )

        # Group by platform
        by_platform = {}
        for r in raw_results:
            platform = r.get("metadata", {}).get("platform", "unknown")
            if platform not in by_platform:
                by_platform[platform] = []

            by_platform[platform].append(SearchResult(
                text=r.get("text", ""),
                source=r.get("metadata", {}).get("source", "unknown"),
                platform=platform,
                date=r.get("metadata", {}).get("date"),
                title=r.get("metadata", {}).get("title"),
                score=r.get("score", 0.0)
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
        stats = await rag_engine.get_stats()

        return {
            "total_documents": stats.get("total_documents", 0),
            "by_source": stats.get("by_source", {}),
            "by_platform": stats.get("by_platform", {}),
            "by_domain": stats.get("by_domain", {}),
            "last_updated": stats.get("last_updated"),
        }

    except Exception as e:
        logger.error(f"Stats failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for Custom GPT."""
    return {
        "status": "healthy",
        "service": "Darwin Custom GPT Integration",
        "message": "Ready to serve Custom GPTs!"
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