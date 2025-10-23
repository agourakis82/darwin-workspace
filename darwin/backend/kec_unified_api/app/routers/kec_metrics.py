"""
KEC Metrics Router

Este router implementa endpoints para análise de scaffolds usando KEC 2.0.
"""

from fastapi import APIRouter, HTTPException, Depends, File, UploadFile, Body
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Tuple
import numpy as np
import networkx as nx
import logging
import io

# Importar serviço KEC
try:
    from ..services.kec_integration import kec_integration_service
    KEC_AVAILABLE = True
    logger = logging.getLogger("DARWIN.KEC")
    logger.info("✅ KEC Integration Service importado com sucesso")
except ImportError as e:
    KEC_AVAILABLE = False
    logger = logging.getLogger("DARWIN.KEC")
    logger.error(f"❌ Falha ao importar KEC Integration Service: {e}")

# Segurança
security = HTTPBearer()

# Modelos
class KecAnalysisRequest(BaseModel):
    include_ricci: bool = False
    include_quantum: bool = False

class SyntheticScaffoldRequest(BaseModel):
    size: Tuple[int, int, int] = (100, 100, 100)
    porosity: float = 0.7
    structure_type: str = "blobs"

# Router
router = APIRouter()

# Funções auxiliares
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token != "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE":
        raise HTTPException(status_code=401, detail="Token inválido")
    return token

# Endpoints
@router.get("/kec/status")
async def kec_status():
    """Status público do KEC."""
    return {
        "status": "operational" if KEC_AVAILABLE else "unavailable",
        "service": "DARWIN KEC 2.0",
        "kec_available": KEC_AVAILABLE,
        "microct_available": kec_integration_service.is_microct_available() if KEC_AVAILABLE else False
    }

@router.post("/kec/analyze")
async def analyze_scaffold(
    request: KecAnalysisRequest,
    graph_data: Dict[str, Any] = Body(...),
    token: str = Depends(verify_token)
):
    """
    Analisa um scaffold usando KEC 2.0.
    
    O grafo deve ser fornecido no formato NetworkX JSON.
    """
    if not KEC_AVAILABLE:
        raise HTTPException(status_code=503, detail="KEC 2.0 não disponível")
    
    try:
        # Converter dados JSON para grafo NetworkX
        graph = nx.node_link_graph(graph_data)
        
        # Analisar scaffold
        result = await kec_integration_service.analyze_scaffold_kec_v2(
            graph,
            include_ricci=request.include_ricci,
            include_quantum=request.include_quantum
        )
        
        return result
    except Exception as e:
        logger.error(f"❌ Erro na análise KEC: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/kec/microct/process")
async def process_microct(
    file: UploadFile = File(...),
    token: str = Depends(verify_token)
):
    """
    Processa uma imagem MicroCT e extrai métricas KEC.
    
    A imagem deve ser fornecida como um arquivo binário NumPy (.npy).
    """
    if not KEC_AVAILABLE or not kec_integration_service.is_microct_available():
        raise HTTPException(status_code=503, detail="MicroCT Processor não disponível")
    
    try:
        # Ler arquivo
        contents = await file.read()
        
        # Carregar array NumPy
        image = np.load(io.BytesIO(contents))
        
        # Processar imagem
        result = await kec_integration_service.process_microct_image(image)
        
        return result
    except Exception as e:
        logger.error(f"❌ Erro no processamento MicroCT: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/kec/synthetic")
async def generate_synthetic(
    request: SyntheticScaffoldRequest,
    token: str = Depends(verify_token)
):
    """
    Gera um scaffold sintético e calcula suas métricas KEC.
    """
    if not KEC_AVAILABLE or not kec_integration_service.is_microct_available():
        raise HTTPException(status_code=503, detail="MicroCT Processor não disponível")
    
    try:
        # Gerar scaffold
        result = await kec_integration_service.generate_synthetic_scaffold(
            size=request.size,
            porosity=request.porosity,
            structure_type=request.structure_type
        )
        
        return result
    except Exception as e:
        logger.error(f"❌ Erro na geração de scaffold sintético: {e}")
        raise HTTPException(status_code=500, detail=str(e))