"""
DARWIN Plugin: Biomaterials

Independent microservice for biomaterials research
Exposes gRPC interface for Core communication
Includes KEC 2.0 analysis (H_spectral, k_forman, k_ollivier, sigma, phi, d_perc)
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI

from .grpc_service import start_biomaterials_grpc_server, stop_biomaterials_grpc_server

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("darwin.plugin.biomaterials")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management"""
    logger.info("=" * 60)
    logger.info("🧬 DARWIN Plugin: Biomaterials - Starting")
    logger.info("=" * 60)
    
    app.state.start_time = datetime.now(timezone.utc)
    
    # Start gRPC server
    try:
        grpc_server = await start_biomaterials_grpc_server(port=50052)
        app.state.grpc_server = grpc_server
        app.state.grpc_enabled = True
        logger.info("✅ gRPC server started on port 50052")
    except Exception as e:
        logger.error(f"❌ gRPC server failed: {e}")
        app.state.grpc_enabled = False
    
    logger.info("✅ Biomaterials plugin ready")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Biomaterials plugin")
    
    if app.state.grpc_enabled:
        await stop_biomaterials_grpc_server()
    
    logger.info("✅ Biomaterials plugin shutdown complete")


# FastAPI app (minimal, mainly for health checks)
app = FastAPI(
    title="DARWIN Biomaterials Plugin",
    description="Biomaterials Research - KEC 2.0 Analysis",
    version="2.0.0",
    lifespan=lifespan
)


@app.get("/health")
async def health():
    """Health check endpoint"""
    uptime = (datetime.now(timezone.utc) - app.state.start_time).total_seconds()
    
    return {
        "status": "healthy",
        "plugin": "biomaterials",
        "version": "2.0.0",
        "uptime_seconds": uptime,
        "grpc_enabled": app.state.grpc_enabled,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/metadata")
async def metadata():
    """Plugin metadata"""
    return {
        "name": "biomaterials",
        "version": "2.0.0",
        "proto_version": "darwin.kec.v1",
        "gpu_required": True,
        "gpu_memory_mb": 8192,
        "capabilities": [
            "kec_analysis",
            "microct_processing",
            "gnn_prediction",
            "percolation_analysis"
        ],
        "requirements": {
            "cuda": "11.8",
            "python": "3.11",
            "ram_gb": "16"
        },
        "endpoints": {
            "grpc": "0.0.0.0:50052",
            "http": "0.0.0.0:8001"
        }
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "DARWIN Biomaterials Plugin",
        "version": "2.0.0",
        "status": "operational"
    }

