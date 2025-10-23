"""
MCP Router - Model Context Protocol

Este router implementa endpoints para integração com o Model Context Protocol,
permitindo a comunicação entre o DARWIN e modelos como Claude.
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
import os

# Configuração de logging
logger = logging.getLogger("DARWIN.MCP")

# Segurança
security = HTTPBearer()

# ChromaDB
try:
    import chromadb
    chroma_client = chromadb.HttpClient(
        host=os.getenv("CHROMA_HOST", "localhost"),
        port=int(os.getenv("CHROMA_PORT", 8001))
    )
    collection = chroma_client.get_or_create_collection(name="darwin_memories")
    CHROMADB_AVAILABLE = True
    logger.info("✅ MCP: ChromaDB conectado com sucesso")
except Exception as e:
    CHROMADB_AVAILABLE = False
    collection = None
    logger.error(f"❌ MCP: Falha na conexão com ChromaDB: {e}")

# Modelos
class MemoryItem(BaseModel):
    title: str
    content: str
    domain: str
    tags: List[str]
    platform: str

class MemoryResponse(BaseModel):
    id: str
    title: str
    domain: str
    created_at: datetime
    status: str

# Router
router = APIRouter()

# Funções auxiliares
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token != "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE":
        raise HTTPException(status_code=401, detail="Token inválido")
    return token

# Endpoints
@router.post("/save", response_model=MemoryResponse)
async def save_memory(
    memory: MemoryItem,
    token: str = Depends(verify_token)
):
    if not CHROMADB_AVAILABLE:
        raise HTTPException(status_code=503, detail="ChromaDB não disponível")
    
    try:
        # Gerar ID
        memory_id = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(memory.content) % 10000}"
        
        # Salvar no ChromaDB
        collection.add(
            documents=[memory.content],
            metadatas=[{
                "title": memory.title,
                "domain": memory.domain,
                "platform": memory.platform,
                "created_at": datetime.now().isoformat(),
                "tags": ",".join(memory.tags)
            }],
            ids=[memory_id]
        )
        
        logger.info(f"✅ MCP: Memória salva: {memory.title} (ID: {memory_id})")
        
        return MemoryResponse(
            id=memory_id,
            title=memory.title,
            domain=memory.domain,
            created_at=datetime.now(),
            status="saved"
        )
    except Exception as e:
        logger.error(f"❌ MCP: Falha ao salvar: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/memories")
async def list_memories(
    limit: int = 10,
    token: str = Depends(verify_token)
):
    if not CHROMADB_AVAILABLE:
        raise HTTPException(status_code=503, detail="ChromaDB não disponível")
    
    try:
        results = collection.get(limit=limit)
        memories = []
        
        if results and results.get('ids') and len(results['ids']) > 0:
            for i, doc in enumerate(results['documents']):
                meta = results['metadatas'][i]
                memories.append({
                    "id": results['ids'][i],
                    "title": meta.get('title', 'Sem título'),
                    "domain": meta.get('domain', 'geral'),
                    "created_at": meta.get('created_at', datetime.now().isoformat()),
                    "tags": meta.get('tags', '').split(',') if meta.get('tags') else []
                })
        
        return {"memories": memories, "total": len(memories)}
    except Exception as e:
        logger.error(f"❌ MCP: Falha ao listar memórias: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check(token: str = Depends(verify_token)):
    return {
        "status": "healthy",
        "service": "DARWIN MCP",
        "chromadb": "connected" if CHROMADB_AVAILABLE else "failed",
        "timestamp": datetime.now().isoformat(),
        "auth": "valid"
    }

@router.get("/status")
async def status():
    """Status público do MCP."""
    return {
        "status": "operational",
        "service": "DARWIN MCP",
        "chromadb": "connected" if CHROMADB_AVAILABLE else "failed",
        "timestamp": datetime.now().isoformat()
    }

# Endpoints para Custom GPT (sem autenticação para facilitar integração)
@router.post("/darwinSaveMemory")
async def darwin_save_memory(memory: MemoryItem):
    """Endpoint público para salvar memórias (para Custom GPT)."""
    if not CHROMADB_AVAILABLE:
        raise HTTPException(status_code=503, detail="ChromaDB não disponível")
    
    try:
        # Gerar ID
        memory_id = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(memory.content) % 10000}"
        
        # Salvar no ChromaDB
        collection.add(
            documents=[memory.content],
            metadatas=[{
                "title": memory.title,
                "domain": memory.domain,
                "platform": memory.platform,
                "created_at": datetime.now().isoformat(),
                "tags": ",".join(memory.tags)
            }],
            ids=[memory_id]
        )
        
        logger.info(f"✅ MCP: Memória salva (Custom GPT): {memory.title} (ID: {memory_id})")
        
        return {
            "success": True,
            "id": memory_id,
            "title": memory.title,
            "domain": memory.domain,
            "created_at": datetime.now().isoformat(),
            "status": "saved"
        }
    except Exception as e:
        logger.error(f"❌ MCP: Falha ao salvar (Custom GPT): {e}")
        raise HTTPException(status_code=500, detail=str(e))

class SearchRequest(BaseModel):
    query: str
    domain: Optional[str] = None
    limit: int = 5

@router.post("/darwinSearchMemory")
async def darwin_search_memory(request: SearchRequest):
    """Endpoint público para buscar memórias semanticamente (para Custom GPT)."""
    if not CHROMADB_AVAILABLE:
        raise HTTPException(status_code=503, detail="ChromaDB não disponível")
    
    try:
        # Buscar memórias semanticamente
        results = collection.query(
            query_texts=[request.query],
            n_results=request.limit,
            where={"domain": request.domain} if request.domain else None
        )
        
        memories = []
        
        if results and results.get('ids') and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                meta = results['metadatas'][0][i]
                memories.append({
                    "id": results['ids'][0][i],
                    "title": meta.get('title', 'Sem título'),
                    "content": results['documents'][0][i],
                    "domain": meta.get('domain', 'geral'),
                    "created_at": meta.get('created_at', datetime.now().isoformat()),
                    "tags": meta.get('tags', '').split(',') if meta.get('tags') else [],
                    "distance": results['distances'][0][i] if results.get('distances') else None
                })
        
        logger.info(f"✅ MCP: Busca realizada (Custom GPT): '{request.query}' - {len(memories)} resultados")
        
        return {
            "success": True,
            "query": request.query,
            "memories": memories,
            "total": len(memories)
        }
    except Exception as e:
        logger.error(f"❌ MCP: Falha na busca (Custom GPT): {e}")
        raise HTTPException(status_code=500, detail=str(e))