"""
DARWIN Plugin: Frontend

Serves React/Vue frontend and provides API proxy to Core
Includes dashboards for:
- KEC visualization
- Training monitoring
- Model management
- Corpus ingestion UI
"""

import logging
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("darwin.plugin.frontend")

app = FastAPI(
    title="DARWIN Frontend Plugin",
    description="Web UI for DARWIN 2.0",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (React build)
static_path = Path(__file__).parent.parent / "frontend" / "build"

if static_path.exists():
    app.mount("/static", StaticFiles(directory=static_path / "static"), name="static")
    logger.info(f"✅ Serving static files from {static_path}")
else:
    logger.warning(f"⚠️ Frontend build not found at {static_path}")

# Health check
@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "plugin": "frontend",
        "version": "2.0.0"
    }

# Serve React app for all routes
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """Serve frontend for all routes (SPA)"""
    index_path = static_path / "index.html"
    
    if index_path.exists():
        return FileResponse(index_path)
    else:
        return {"message": "Frontend not built. Run: cd frontend && npm run build"}

