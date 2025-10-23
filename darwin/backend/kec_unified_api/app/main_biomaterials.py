"""
DARWIN Biomaterials API - Standalone
=====================================

FastAPI standalone APENAS para biomaterials
SEM ChromaDB, SEM dependências pesadas

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BiomaterialsAPI")

# Create app
app = FastAPI(
    title="DARWIN Biomaterials API",
    description="API para análise de scaffolds MicroCT",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import router
try:
    from app.plugins.biomaterials.routers import mestrado_api
    
    app.include_router(
        mestrado_api.router,
        prefix="/api/v1/biomaterials",
        tags=["Biomaterials"]
    )
    logger.info("✅ Biomaterials router registered")
except ImportError as e:
    logger.error(f"❌ Failed to import biomaterials router: {e}")
    raise

# Health check
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "DARWIN Biomaterials API",
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    return {
        "message": "DARWIN Biomaterials API",
        "docs": "/docs",
        "health": "/health",
        "biomaterials_api": "/api/v1/biomaterials"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting Biomaterials API on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)


