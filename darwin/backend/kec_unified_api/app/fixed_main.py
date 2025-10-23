"""DARWIN META-RESEARCH BRAIN - Backend Corrigido

Versão corrigida do backend com padrão lifespan implementado corretamente.
"""

import asyncio
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional, List
from datetime import datetime, timezone

# FastAPI and ASGI
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.responses import JSONResponse
from pydantic import BaseModel

# Core imports
import logging
import os

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DARWIN")

# Configurações
class Settings:
    app_name = "DARWIN Backend"
    app_description = "Backend para o DARWIN META-RESEARCH BRAIN"
    app_version = "1.0.0"
    host = "0.0.0.0"
    port = 8090
    debug = True
    cors_enabled = True
    cors_origins = ["*"]
    cors_methods = ["*"]
    cors_headers = ["*"]
    plugins_auto_load = []

settings = Settings()

# Security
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
    logger.info("✅ ChromaDB conectado com sucesso")
except Exception as e:
    CHROMADB_AVAILABLE = False
    collection = None
    logger.error(f"❌ Falha na conexão com ChromaDB: {e}")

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

# Funções auxiliares
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token != "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE":
        raise HTTPException(status_code=401, detail="Token inválido")
    return token

# Funções de inicialização e finalização
async def startup():
    """Inicialização assíncrona do sistema."""
    logger.info("🚀 Iniciando DARWIN META-RESEARCH BRAIN")
    
    # Inicializar recursos assíncronos
    # ...
    
    return {"status": "initialized"}

async def shutdown():
    """Finalização assíncrona do sistema."""
    logger.info("🛑 Finalizando DARWIN META-RESEARCH BRAIN")
    
    # Finalizar recursos assíncronos
    # ...
    
    return {"status": "shutdown"}

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerenciador de ciclo de vida do aplicativo."""
    # Inicialização
    logger.info("🚀 Iniciando aplicação...")
    
    # Armazenar timestamp de início
    app.state.start_time = datetime.now(timezone.utc)
    
    # Inicializar recursos
    init_status = await startup()
    app.state.init_status = init_status
    
    # Yield para execução do aplicativo
    yield
    
    # Finalização
    logger.info("🛑 Finalizando aplicação...")
    
    # Finalizar recursos
    shutdown_status = await shutdown()
    app.state.shutdown_status = shutdown_status

# Criação do aplicativo FastAPI
app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    lifespan=lifespan,
)

# CORS
if settings.cors_enabled:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=settings.cors_methods,
        allow_headers=settings.cors_headers,
    )
    logger.info("🌐 CORS middleware configurado")

# Incluir routers
try:
    from app.routers import mcp, kec_metrics, validation
    
    app.include_router(mcp.router, prefix="/api/v1/mcp", tags=["MCP"])
    logger.info("✅ MCP router incluído")
    
    app.include_router(kec_metrics.router, prefix="/api/v1", tags=["KEC"])
    logger.info("✅ KEC router incluído")
    
    app.include_router(validation.router, prefix="/api/v1", tags=["Validation"])
    logger.info("✅ Validation router incluído")
except ImportError as e:
    logger.warning(f"⚠️ Alguns routers não puderam ser carregados: {e}")

# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "detail": exc.errors(),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc) if settings.debug else "An internal error occurred",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

# Endpoint de saúde (público)
@app.get("/health")
async def health_check():
    current_time = datetime.now(timezone.utc)
    uptime = (current_time - app.state.start_time).total_seconds()
    
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": current_time.isoformat(),
        "uptime_seconds": uptime,
        "components": {
            "fastapi": "operational",
            "chromadb": "operational" if CHROMADB_AVAILABLE else "unavailable",
        }
    }

# Endpoint de saúde (autenticado)
@app.get("/health/secure")
async def health_check_secure(token: str = Depends(verify_token)):
    current_time = datetime.now(timezone.utc)
    uptime = (current_time - app.state.start_time).total_seconds()
    
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": current_time.isoformat(),
        "uptime_seconds": uptime,
        "components": {
            "fastapi": "operational",
            "chromadb": "operational" if CHROMADB_AVAILABLE else "unavailable",
        },
        "auth": "valid"
    }

# Endpoint MCP
@app.post("/api/v1/mcp/save", response_model=MemoryResponse)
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
        
        logger.info(f"✅ Memória salva: {memory.title} (ID: {memory_id})")
        
        return MemoryResponse(
            id=memory_id,
            title=memory.title,
            domain=memory.domain,
            created_at=datetime.now(),
            status="saved"
        )
    except Exception as e:
        logger.error(f"❌ Falha ao salvar: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint para listar memórias
@app.get("/api/v1/mcp/memories")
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
        logger.error(f"❌ Falha ao listar memórias: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level="info",
        reload=settings.debug,
    )
