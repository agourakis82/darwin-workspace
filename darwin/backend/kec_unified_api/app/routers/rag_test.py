"""RAG Test Router - Direct OllamaRAG testing endpoint

🧪 TEST ROUTER
Endpoint de teste direto que bypassa dependency injection
para diagnosticar problemas com OllamaRAGEngine.
"""

import logging
from typing import Any, Dict
from datetime import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..services.ollama_rag_engine import get_ollama_rag_engine, OllamaRAGEngine
from ..models.rag_models import UnifiedRAGRequest, SearchMethod

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/rag-test",
    tags=["RAG Test - Direct OllamaRAG"]
)


class TestQueryRequest(BaseModel):
    query: str
    top_k: int = 3


class TestDocumentRequest(BaseModel):
    title: str
    content: str
    domain: str = "test"


@router.get("/status")
async def test_status():
    """Test status - verifica se OllamaRAGEngine está disponível"""
    try:
        engine = await get_ollama_rag_engine()
        health = await engine.get_health_status()

        return {
            "status": "ok",
            "engine_type": type(engine).__name__,
            "health": health,
            "message": "✅ OllamaRAGEngine initialized successfully via direct call",
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Test status failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "message": "❌ Failed to initialize OllamaRAGEngine",
            "timestamp": datetime.now().isoformat()
        }


@router.post("/query")
async def test_query(request: TestQueryRequest):
    """Test query - executa query diretamente no OllamaRAGEngine"""
    try:
        logger.info(f"🧪 TEST: Direct OllamaRAG query: {request.query}")

        # Get engine directly (bypass dependency injection)
        engine = await get_ollama_rag_engine()

        # Create unified request
        unified_request = UnifiedRAGRequest(
            query=request.query,
            method=SearchMethod.SIMPLE,
            domain=None,
            top_k=request.top_k,
            include_sources=True
        )

        # Execute query
        result = await engine.unified_query(unified_request)

        return {
            "success": True,
            "engine_used": type(engine).__name__,
            "query": result.query,
            "answer": result.answer,
            "sources": result.sources,
            "performance": result.performance_metrics,
            "timestamp": result.timestamp.isoformat()
        }

    except Exception as e:
        logger.error(f"Test query failed: {e}")
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Test query failed: {str(e)}"
        )


@router.post("/add-document")
async def test_add_document(request: TestDocumentRequest):
    """Test document addition - adiciona documento diretamente"""
    try:
        logger.info(f"🧪 TEST: Adding document: {request.title}")

        # Get engine directly
        engine = await get_ollama_rag_engine()

        # Add document
        doc_id = await engine.index_document(
            content=request.content,
            metadata={
                "title": request.title,
                "domain": request.domain,
                "added_via": "test_endpoint"
            }
        )

        # Get updated health
        health = await engine.get_health_status()

        return {
            "success": True,
            "document_id": doc_id,
            "document_count": health.get("document_count", 0),
            "message": f"✅ Document '{request.title}' added successfully",
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Test add document failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add document: {str(e)}"
        )


@router.get("/documents/count")
async def test_document_count():
    """Get document count"""
    try:
        engine = await get_ollama_rag_engine()
        health = await engine.get_health_status()

        return {
            "document_count": health.get("document_count", 0),
            "metrics": health.get("metrics", {}),
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Test document count failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get document count: {str(e)}"
        )
