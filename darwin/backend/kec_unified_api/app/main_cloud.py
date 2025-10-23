"""
DARWIN META-RESEARCH BRAIN - Cloud Run Edition
Simplified version with only cloud-compatible features
"""
import os
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Core imports (minimal, always available)
from app.core.logging import setup_logging, get_logger
from app.config.settings import settings

# Setup logging
setup_logging()
logger = get_logger("darwin.cloud")

# Startup time
_start_time = datetime.now(timezone.utc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown"""
    logger.info("🚀 Darwin Cloud Starting...")

    # Initialize Multi-AI Hub if available
    try:
        from app.multi_ai import initialize_multi_ai_hub, shutdown_multi_ai_hub
        await initialize_multi_ai_hub()
        logger.info("✅ Multi-AI Hub initialized")
    except Exception as e:
        logger.warning(f"⚠️  Multi-AI Hub initialization failed: {e}")

    yield

    # Shutdown Multi-AI Hub if available
    try:
        from app.multi_ai import shutdown_multi_ai_hub
        await shutdown_multi_ai_hub()
        logger.info("✅ Multi-AI Hub shutdown")
    except Exception as e:
        logger.warning(f"⚠️  Multi-AI Hub shutdown failed: {e}")

    logger.info("👋 Darwin Cloud Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="Darwin - Cloud Edition",
    description="Meta-research brain (cloud-optimized)",
    version="1.0.0-cloud",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health endpoint
@app.get("/health")
async def health_check():
    """Cloud Run health check"""
    current_time = datetime.now(timezone.utc)
    uptime = (current_time - _start_time).total_seconds()

    return {
        "status": "healthy",
        "service": "darwin-cloud",
        "version": "1.0.0-cloud",
        "timestamp": current_time,
        "uptime_seconds": uptime,
        "environment": os.getenv("ENVIRONMENT", "production"),
        "hybrid_ai": {
            "ollama_url": os.getenv("OLLAMA_URL"),
            "chroma_url": os.getenv("CHROMA_URL"),
            "vertex_ai_enabled": os.getenv("VERTEX_AI_ENABLED", "false")
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Darwin Meta-Research Brain - Cloud Edition",
        "version": "1.0.0-cloud",
        "docs": "/docs"
    }

@app.get("/chatgpt-schema.json")
async def chatgpt_schema():
    """Clean OpenAPI schema for ChatGPT Custom GPT"""
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "DARWIN",
            "version": "1.0.0"
        },
        "servers": [
            {"url": "https://darwin-backend-862291807500.us-central1.run.app"}
        ],
        "paths": {
            "/api/v1/mcp/search-gcs": {
                "get": {
                    "operationId": "searchMemory",
                    "summary": "Search conversations",
                    "parameters": [
                        {"name": "query", "in": "query", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {
                        "200": {"description": "OK"}
                    }
                }
            },
            "/api/v1/mcp/save-gcs": {
                "post": {
                    "operationId": "saveMemory",
                    "summary": "Save conversation",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "content": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "OK"}
                    }
                }
            },
            "/api/v1/custom-gpt/chat": {
                "post": {
                    "operationId": "aiChat",
                    "summary": "General chat"
                }
            },
            "/api/v1/custom-gpt/chat/philosophy": {
                "post": {
                    "operationId": "aiChatPhilosophy",
                    "summary": "Philosophy chat"
                }
            },
            "/api/v1/custom-gpt/chat/mathematical": {
                "post": {
                    "operationId": "aiChatMath",
                    "summary": "Math chat"
                }
            },
            "/api/v1/custom-gpt/chat/research": {
                "post": {
                    "operationId": "aiChatResearch",
                    "summary": "Research chat"
                }
            },
            "/api/v1/custom-gpt/chat/cross-domain": {
                "post": {
                    "operationId": "aiChatCrossDomain",
                    "summary": "Cross-domain chat"
                }
            },
            "/api/v1/custom-gpt/chat/biomaterials": {
                "post": {
                    "operationId": "aiChatBiomaterials",
                    "summary": "Biomaterials chat"
                }
            },
            "/api/v1/custom-gpt/ai/status": {
                "get": {
                    "operationId": "getAIStatus",
                    "summary": "Get AI status"
                }
            },
            "/api/v1/discovery/run": {
                "post": {
                    "operationId": "runDiscovery",
                    "summary": "Run discovery",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "query": {"type": "string"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "OK"}
                    }
                }
            },
            "/api/v1/rag-plus/search": {
                "get": {
                    "operationId": "ragSearch",
                    "summary": "RAG search",
                    "parameters": [
                        {"name": "query", "in": "query", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {
                        "200": {"description": "OK"}
                    }
                }
            }
        }
    }

# Try to load auth router
try:
    from app.routers.auth import router as auth_router
    app.include_router(auth_router, prefix="/api/v1", tags=["authentication"])
    logger.info("✅ Auth router loaded")
except Exception as e:
    logger.warning(f"⚠️  Auth router failed: {e}")

# Try to load core router
try:
    from app.routers.core import router as core_router
    app.include_router(core_router, tags=["core"])
    logger.info("✅ Core router loaded")
except Exception as e:
    logger.warning(f"⚠️  Core router failed: {e}")

# Try to load custom GPT router
try:
    from app.routers.custom_gpt import router as custom_gpt_router
    app.include_router(custom_gpt_router, prefix="/api/v1", tags=["custom-gpt"])
    logger.info("✅ Custom GPT router loaded")
except Exception as e:
    logger.warning(f"⚠️  Custom GPT router failed: {e}")

# Try to load MCP router
try:
    from app.routers.mcp import router as mcp_router
    app.include_router(mcp_router, prefix="/api/v1/mcp", tags=["mcp"])
    logger.info("✅ MCP router loaded")
except Exception as e:
    logger.warning(f"⚠️  MCP router failed: {e}")

# Try to load Memory router (semantic memory API)
try:
    from app.routers.memory import router as memory_router
    app.include_router(memory_router, tags=["memory"])
    logger.info("✅ Memory router loaded")
except Exception as e:
    logger.warning(f"⚠️  Memory router failed: {e}")

# Try to load Multi-AI router
try:
    from app.multi_ai import router as multi_ai_router
    app.include_router(multi_ai_router, tags=["multi-ai"])
    logger.info("✅ Multi-AI router loaded")
except Exception as e:
    logger.warning(f"⚠️  Multi-AI router failed: {e}")

# Try to load Discovery router
try:
    from app.routers.discovery import router as discovery_router
    app.include_router(discovery_router, prefix="/api/v1", tags=["discovery"])
    logger.info("✅ Discovery router loaded")
except Exception as e:
    logger.warning(f"⚠️  Discovery router failed: {e}")

# Try to load RAG+ router
try:
    from app.routers.rag_plus import router as rag_plus_router
    app.include_router(rag_plus_router, prefix="/api/v1", tags=["rag-plus"])
    logger.info("✅ RAG+ router loaded")
except Exception as e:
    logger.warning(f"⚠️  RAG+ router failed: {e}")

logger.info("🎉 Darwin Cloud initialized!")
