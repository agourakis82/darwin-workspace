"""DARWIN META-RESEARCH BRAIN - Backend Unificado

Versão consolidada com bootstrap system e lifespan management.
Arquivo ÚNICO para desenvolvimento e produção.
"""

import asyncio
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional, List
from datetime import datetime, timezone

# FastAPI and ASGI
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse

# Core imports
import logging
import os

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DARWIN")

# Import bootstrap system
try:
    from app.bootstrap.routers import load_optional_routers
    from app.config.settings import settings
    BOOTSTRAP_AVAILABLE = True
    logger.info("✅ Bootstrap system disponível")
except ImportError as e:
    BOOTSTRAP_AVAILABLE = False
    logger.warning(f"⚠️  Bootstrap system não disponível: {e}")
    # Fallback settings
    class FallbackSettings:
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
    settings = FallbackSettings()

# ChromaDB connection check
try:
    import chromadb
    chroma_client = chromadb.HttpClient(
        host=os.getenv("CHROMA_HOST", "localhost"),
        port=int(os.getenv("CHROMA_PORT", 8001))
    )
    chroma_client.heartbeat()
    CHROMADB_AVAILABLE = True
    logger.info("✅ ChromaDB disponível")
except Exception as e:
    CHROMADB_AVAILABLE = False
    logger.warning(f"⚠️  ChromaDB indisponível: {e}")

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerenciador de ciclo de vida do aplicativo."""
    # Inicialização
    logger.info("🚀 Iniciando DARWIN META-RESEARCH BRAIN")
    
    # Armazenar timestamp de início
    app.state.start_time = datetime.now(timezone.utc)
    app.state.chromadb_available = CHROMADB_AVAILABLE
    
    # Carregar routers usando bootstrap (se disponível)
    if BOOTSTRAP_AVAILABLE:
        try:
            loaded_routers = load_optional_routers(settings)
            app.state.loaded_routers = loaded_routers
            
            logger.info(f"📦 Carregando routers via bootstrap...")
            for loaded_router in loaded_routers:
                if loaded_router.available and loaded_router.router is not None:
                    # Include router with its configured kwargs
                    app.include_router(
                        loaded_router.router,
                        **loaded_router.include_kwargs
                    )
                    emoji = loaded_router.emoji + " " if loaded_router.emoji else ""
                    logger.info(f"  {emoji}✅ {loaded_router.name} - {loaded_router.description}")
                    
                    # Call startup function if exists
                    if loaded_router.startup is not None:
                        try:
                            await loaded_router.startup()
                            logger.info(f"    ↳ Startup completo para {loaded_router.name}")
                        except Exception as e:
                            logger.warning(f"    ⚠️  Startup falhou para {loaded_router.name}: {e}")
                else:
                    logger.warning(f"  ⚠️  {loaded_router.name} - Indisponível")
            
            logger.info(f"✅ Bootstrap completo: {sum(1 for r in loaded_routers if r.available)}/{len(loaded_routers)} routers carregados")
        except Exception as e:
            logger.error(f"❌ Falha no bootstrap: {e}")
            app.state.loaded_routers = []
    else:
        # Fallback: carregar routers manualmente
        logger.info("📦 Carregando routers manualmente (fallback)...")
        app.state.loaded_routers = []
        
        # Memory router (CRÍTICO)
        try:
            from app.routers.memory import router as memory_router
            app.include_router(memory_router, tags=["Memory"])
            logger.info("  🧠 ✅ memory - Semantic Memory API")
        except Exception as e:
            logger.warning(f"  ⚠️  memory router falhou: {e}")
        
        # MCP router
        try:
            from app.routers.mcp import router as mcp_router
            app.include_router(mcp_router, prefix="/api/v1/mcp", tags=["MCP"])
            logger.info("  🔌 ✅ mcp - MCP Integration")
        except Exception as e:
            logger.warning(f"  ⚠️  mcp router falhou: {e}")
        
        # KEC Metrics
        try:
            from app.routers.kec_metrics import router as kec_router
            app.include_router(kec_router, prefix="/api/v1", tags=["KEC"])
            logger.info("  📊 ✅ kec_metrics - KEC Analysis")
        except Exception as e:
            logger.warning(f"  ⚠️  kec_metrics router falhou: {e}")
        
        # Custom GPT
        try:
            from app.routers.custom_gpt import router as custom_gpt_router
            app.include_router(custom_gpt_router, prefix="/api/v1", tags=["Custom GPT"])
            logger.info("  🤖 ✅ custom_gpt - Custom GPT Integration")
        except Exception as e:
            logger.warning(f"  ⚠️  custom_gpt router falhou: {e}")
    
    logger.info("🎉 DARWIN inicializado com sucesso!")
    
    # Yield para execução do aplicativo
    yield
    
    # Finalização
    logger.info("🛑 Finalizando DARWIN...")
    
    # Call shutdown functions
    if BOOTSTRAP_AVAILABLE and hasattr(app.state, 'loaded_routers'):
        for loaded_router in app.state.loaded_routers:
            if loaded_router.shutdown is not None:
                try:
                    await loaded_router.shutdown()
                    logger.info(f"  ✅ Shutdown completo para {loaded_router.name}")
                except Exception as e:
                    logger.warning(f"  ⚠️  Shutdown falhou para {loaded_router.name}: {e}")
    
    logger.info("👋 DARWIN finalizado")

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
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc) if settings.debug else "An internal error occurred",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

# Health endpoint (público)
@app.get("/health")
async def health_check():
    """Health check endpoint - verifica estado do sistema"""
    current_time = datetime.now(timezone.utc)
    uptime = (current_time - app.state.start_time).total_seconds() if hasattr(app.state, 'start_time') else 0
    
    # Count loaded routers
    loaded_count = 0
    total_count = 0
    if hasattr(app.state, 'loaded_routers'):
        total_count = len(app.state.loaded_routers)
        loaded_count = sum(1 for r in app.state.loaded_routers if r.available)
    
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": current_time.isoformat(),
        "uptime_seconds": uptime,
        "components": {
            "fastapi": "operational",
            "chromadb": "operational" if app.state.chromadb_available else "unavailable",
            "bootstrap": "enabled" if BOOTSTRAP_AVAILABLE else "disabled",
            "routers_loaded": f"{loaded_count}/{total_count}",
        }
    }

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint - informações básicas"""
    return {
        "message": "DARWIN META-RESEARCH BRAIN",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
        "openapi": "/openapi.json",
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level="info",
        reload=settings.debug,
    )
