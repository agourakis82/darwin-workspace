"""
Custom GPT Proxy Router
Expõe endpoints MCP na raiz para acesso via Cloudflare
"""
from typing import Dict, Any
from fastapi import APIRouter, HTTPException
import logging

logger = logging.getLogger(__name__)

# Router SEM prefix para expor na raiz
router = APIRouter(prefix="", tags=["Root-Proxy"])


@router.post("/rag-local/query")
async def proxy_rag_query(request: dict):
    """Proxy for RAG query with proper parameter mapping"""
    try:
        from app.routers.mcp import rag_local_query
        from app.models.mcp_models import SearchRequest
        
        # Map OpenAPI params to internal format
        search_req = SearchRequest(
            query=request.get("query", ""),
            domain=request.get("domain"),
            limit=request.get("top_k", 5)  # OpenAPI uses 'top_k', internal uses 'limit'
        )
        result = await rag_local_query(search_req)
        
        # Ensure response matches OpenAPI schema
        return {
            "answer": result.get("answer", ""),
            "sources": result.get("sources", []),
            "query_time_ms": result.get("performance_metrics", {}).get("total_time_ms", 0),
            "model": result.get("performance_metrics", {}).get("model", "qwen2.5-coder:7b")
        }
    except Exception as e:
        logger.error(f"RAG query error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rag-local/status")
async def proxy_rag_status():
    """Proxy para /api/v1/mcp/rag-local/status"""
    try:
        from app.routers.mcp import rag_local_status
        return await rag_local_status()
    except Exception as e:
        logger.error(f"Proxy RAG status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/darwinSearchMemory")
async def proxy_search_memory(request: dict):
    """Proxy para /api/v1/mcp/darwinSearchMemory"""
    try:
        from app.routers.mcp import darwin_search_memory
        from app.models.mcp_models import SearchRequest
        
        search_req = SearchRequest(
            query=request.get("query", ""),
            domain=request.get("domain"),
            limit=request.get("limit", 5)
        )
        return await darwin_search_memory(search_req)
    except Exception as e:
        logger.error(f"Proxy search memory error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/darwinSaveMemory")
async def proxy_save_memory(request: dict):
    """Proxy para /api/v1/mcp/darwinSaveMemory"""
    try:
        from app.routers.mcp import darwin_save_memory
        from app.models.mcp_models import MemoryItem
        
        memory = MemoryItem(
            key=request.get("key", ""),
            value=request.get("value", ""),
            metadata=request.get("metadata", {})
        )
        return await darwin_save_memory(memory)
    except Exception as e:
        logger.error(f"Proxy save memory error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/gpt-proxy/status")
async def gpt_proxy_status():
    """Status do proxy Custom GPT"""
    return {
        "status": "✅ Custom GPT Proxy Active",
        "endpoints": [
            "/rag-local/query",
            "/rag-local/status",
            "/darwinSearchMemory",
            "/darwinSaveMemory"
        ],
        "target": "/api/v1/mcp/*"
    }

