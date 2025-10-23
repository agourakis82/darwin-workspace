"""Semantic Memory API - store and retrieve contextual memories via Qdrant (upgraded from ChromaDB)."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import uuid4
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ConfigDict, model_validator

# Try Qdrant first (new), fallback to ChromaDB (legacy)
try:
    from ..services.qdrant_memory import (
        QdrantSemanticMemory,
        get_qdrant_memory_service,
        ConversationMetadata,
        Domain,
        Platform,
        SearchQuery,
        SearchResult,
    )
    USE_QDRANT = True
    logger = logging.getLogger(__name__)
    logger.info("✅ Using Qdrant for semantic memory (upgraded)")
except ImportError:
    from ..services.semantic_memory import (
        ConversationMetadata,
        Domain,
        Platform,
        SearchQuery,
        SearchResult,
        get_semantic_memory_service,
    )
    USE_QDRANT = False
    logger = logging.getLogger(__name__)
    logger.warning("⚠️  Using ChromaDB for semantic memory (legacy)")

from ..services.continuous_learning import (
    get_continuous_learning_engine,
    UserInteraction,
)

router = APIRouter(prefix="/api/v1/memory", tags=["Memory"])


class MemorySaveRequest(BaseModel):
    """Payload used to persist a memory entry into the semantic store."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    content: Optional[str] = Field(
        default=None,
        description="Raw textual content to index",
    )
    info: Optional[str] = Field(
        default=None,
        description="Legacy alias for content (for backward compatibility)",
    )
    title: Optional[str] = Field(
        None, description="Optional descriptive title for the memory"
    )
    platform: Platform = Field(
        default=Platform.OTHER,
        description="Source platform of the memory (chatgpt, claude, etc)",
    )
    domain: Domain = Field(
        default=Domain.GENERAL, description="Knowledge domain associated with content"
    )
    tags: List[str] = Field(
        default_factory=list, description="Optional list of tags for filtering"
    )
    summary: Optional[str] = Field(
        None, description="Optional high-level summary of the content"
    )
    user_id: Optional[str] = Field(
        None, description="Identifier of the end-user generating the memory"
    )
    session_id: Optional[str] = Field(
        None, description="External session identifier (conversation/chat id)"
    )
    message_count: Optional[int] = Field(
        None, ge=1, description="Total number of messages represented by the content"
    )
    conversation_id: Optional[str] = Field(
        None, description="Explicit memory identifier. Generated automatically if empty."
    )

    @model_validator(mode="after")
    def ensure_content(self):
        if not self.content and self.info:
            object.__setattr__(self, "content", self.info)
        if not self.content:
            raise ValueError("content field is required")
        return self


class MemorySaveResponse(BaseModel):
    """Response returned after memory persistence."""

    conversation_id: str
    status: str
    message: str
    indexed: bool
    stored_at: str


class MemorySearchRequest(BaseModel):
    """Parameters for semantic memory search."""

    query: str = Field(..., description="Free text query")
    top_k: int = Field(5, ge=1, le=50, description="Number of results to return")
    domain: Optional[Domain] = Field(
        None, description="Filter results by a specific knowledge domain"
    )
    platform: Optional[Platform] = Field(
        None, description="Filter results by originating platform"
    )
    tags: Optional[List[str]] = Field(
        None, description="Return only entries matching at least one of these tags"
    )
    date_from: Optional[datetime] = Field(
        None, description="Earliest creation timestamp to include"
    )
    date_to: Optional[datetime] = Field(
        None, description="Latest creation timestamp to include"
    )


class MemorySearchResponse(BaseModel):
    """Wrapper for semantic search results."""

    query: str
    total_results: int
    results: List[SearchResult]


@router.post("/save", response_model=MemorySaveResponse)
async def save_memory(payload: MemorySaveRequest) -> MemorySaveResponse:
    """Persist a new memory snapshot in the semantic store (Qdrant-powered)."""

    # Use Qdrant if available, fallback to ChromaDB
    if USE_QDRANT:
        service = get_qdrant_memory_service()
    else:
        service = get_semantic_memory_service()
    
    if not service.initialize():
        raise HTTPException(
            status_code=503, detail="Semantic memory service unavailable"
        )

    conversation_id = (
        payload.conversation_id or f"mem_{uuid4().hex[:12]}"
    )

    metadata = ConversationMetadata(
        conversation_id=conversation_id,
        title=payload.title or f"Memory entry {conversation_id}",
        platform=payload.platform,
        domain=payload.domain,
        tags=payload.tags or [],
        message_count=payload.message_count or 1,
        summary=payload.summary,
        user_id=payload.user_id,
        session_id=payload.session_id,
    )

    success, message = service.save_conversation(
        conversation_id=conversation_id,
        content=payload.content,
        metadata=metadata,
    )

    if not success:
        raise HTTPException(status_code=500, detail=message)

    # 🧠 CONTINUOUS LEARNING: Registra interação para treinar modelo
    try:
        learning_engine = get_continuous_learning_engine(service)
        interaction = UserInteraction(
            timestamp=datetime.now(),
            platform=payload.platform.value,
            domain=payload.domain.value,
            query=payload.content or "",
            memory_id=conversation_id,
            tags=payload.tags or [],
            memory_saved=True,
            search_performed=False,
        )
        await learning_engine.record_interaction(interaction)
    except Exception as e:
        # Não falha se continuous learning der erro
        import logging
        logging.getLogger(__name__).warning(f"Continuous learning error: {e}")

    return MemorySaveResponse(
        conversation_id=conversation_id,
        status="success",
        message=message,
        indexed=True,
        stored_at=datetime.utcnow().isoformat(),
    )


# ========== CONTINUOUS LEARNING ENDPOINTS ==========

@router.get("/profile")
async def get_user_profile():
    """
    🧠 Retorna SEU perfil de aprendizado
    
    Mostra:
    - Domínios de interesse
    - Áreas de expertise vs áreas que está aprendendo
    - Plataformas favoritas
    - Conexões cross-domain que você faz
    - Métricas de uso
    """
    try:
        service = get_semantic_memory_service()
        learning_engine = get_continuous_learning_engine(service)
        profile = await learning_engine.export_profile()
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/suggestions")
async def get_proactive_suggestions(context: Optional[str] = None):
    """
    💡 Sugestões proativas baseadas em seus padrões
    
    Ex: "Você geralmente pesquisa biomaterials às 14h, quer ver atualizações?"
    """
    try:
        service = get_semantic_memory_service()
        learning_engine = get_continuous_learning_engine(service)
        suggestions = await learning_engine.get_proactive_suggestions(context)
        return {"suggestions": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/feedback")
async def record_feedback(
    query: str,
    result_position: int,
    helpful: bool,
    copied: bool = False
):
    """
    📊 Registra feedback sobre resultados de busca
    
    Isso ajuda o modelo a aprender o que é relevante para VOCÊ!
    """
    try:
        service = get_semantic_memory_service()
        learning_engine = get_continuous_learning_engine(service)
        
        # Cria interação com feedback
        interaction = UserInteraction(
            timestamp=datetime.now(),
            platform="feedback",
            domain="general",
            query=query,
            result_clicked=result_position if helpful else None,
            copied_content=copied,
            search_performed=True,
        )
        
        await learning_engine.record_interaction(interaction)
        
        return {"status": "success", "message": "Feedback registrado. Obrigado!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=MemorySearchResponse)
async def search_memory(payload: MemorySearchRequest) -> MemorySearchResponse:
    """Execute a semantic search across stored memories (Qdrant-powered)."""

    # Use Qdrant if available, fallback to ChromaDB
    if USE_QDRANT:
        service = get_qdrant_memory_service()
    else:
        service = get_semantic_memory_service()
    
    if not service.initialize():
        raise HTTPException(
            status_code=503, detail="Semantic memory service unavailable"
        )

    query = SearchQuery(
        query=payload.query,
        top_k=payload.top_k,
        domain=payload.domain,
        platform=payload.platform,
        tags=payload.tags,
        date_from=payload.date_from,
        date_to=payload.date_to,
    )

    results = service.search_conversations(query)
    
    # 🧠 CONTINUOUS LEARNING: Registra busca e personaliza resultados
    try:
        learning_engine = get_continuous_learning_engine(service)
        
        # Registra interação de busca
        interaction = UserInteraction(
            timestamp=datetime.now(),
            platform=payload.platform.value if payload.platform else "other",
            domain=payload.domain.value if payload.domain else "general",
            query=payload.query,
            search_performed=True,
            memory_saved=False,
        )
        await learning_engine.record_interaction(interaction)
        
        # Personaliza ranking dos resultados baseado em SEU perfil!
        results = await learning_engine.personalize_search_results(
            results,
            payload.query,
            payload.domain.value if payload.domain else "general"
        )
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Continuous learning error: {e}")
    
    return MemorySearchResponse(
        query=payload.query,
        total_results=len(results),
        results=results,
    )


@router.post("/search/hybrid", response_model=MemorySearchResponse)
async def search_memory_hybrid(payload: MemorySearchRequest) -> MemorySearchResponse:
    """
    Execute a HYBRID search across stored memories (Qdrant-powered).
    
    Hybrid search combines:
    - Dense vectors (semantic/contextual similarity via nomic-embed-text-v1.5)
    - Sparse vectors (lexical/keyword matching via BM25)
    
    This provides better recall than pure semantic search, especially for:
    - Technical terms and acronyms
    - Proper nouns
    - Exact keyword matches
    - Domain-specific jargon
    """

    # Use Qdrant if available (hybrid search requires Qdrant)
    if USE_QDRANT:
        service = get_qdrant_memory_service()
    else:
        # Fallback to regular search if ChromaDB
        return await search_memory(payload)
    
    if not service.initialize():
        raise HTTPException(
            status_code=503, detail="Semantic memory service unavailable"
        )

    query = SearchQuery(
        query=payload.query,
        top_k=payload.top_k,
        domain=payload.domain,
        platform=payload.platform,
        tags=payload.tags,
        date_from=payload.date_from,
        date_to=payload.date_to,
    )

    # Use hybrid search
    results = service.search_hybrid(query)
    
    # 🧠 CONTINUOUS LEARNING: Registra busca e personaliza resultados
    try:
        learning_engine = get_continuous_learning_engine(service)
        
        # Registra interação de busca
        interaction = UserInteraction(
            timestamp=datetime.now(),
            platform=payload.platform.value if payload.platform else "other",
            domain=payload.domain.value if payload.domain else "general",
            query=payload.query,
            search_performed=True,
            memory_saved=False,
        )
        await learning_engine.record_interaction(interaction)
        
        # Personaliza ranking dos resultados baseado em SEU perfil!
        results = await learning_engine.personalize_search_results(
            results,
            payload.query,
            payload.domain.value if payload.domain else "general"
        )
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Continuous learning error: {e}")
    
    return MemorySearchResponse(
        query=payload.query,
        total_results=len(results),
        results=results,
    )
