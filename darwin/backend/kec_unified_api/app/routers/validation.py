"""
Scientific Validation Router

Este router implementa endpoints para validação científica de dados.
"""

from fastapi import APIRouter, HTTPException, Depends, File, UploadFile, Body, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Union
import pandas as pd
import numpy as np
import logging
import io
import json

# Importar serviço de validação
try:
    from ..services.scientific_validation import scientific_validation_service, ValidationLevel
    VALIDATION_AVAILABLE = True
    logger = logging.getLogger("DARWIN.VALIDATION")
    logger.info("✅ Scientific Validation Service importado com sucesso")
except ImportError as e:
    VALIDATION_AVAILABLE = False
    logger = logging.getLogger("DARWIN.VALIDATION")
    logger.error(f"❌ Falha ao importar Scientific Validation Service: {e}")
    ValidationLevel = None

# Segurança
security = HTTPBearer()

# Modelos
class ValidationRequest(BaseModel):
    target_column: str
    group_column: Optional[str] = None
    numeric_columns: Optional[List[str]] = None
    categorical_columns: Optional[List[str]] = None
    level: str = "standard"

class CorrelationRequest(BaseModel):
    x_column: str
    y_column: str
    method: str = "pearson"

# Router
router = APIRouter()

# Funções auxiliares
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token != "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE":
        raise HTTPException(status_code=401, detail="Token inválido")
    return token

# Endpoints
@router.get("/validation/status")
async def validation_status():
    """Status público do serviço de validação."""
    return {
        "status": "operational" if VALIDATION_AVAILABLE else "unavailable",
        "service": "DARWIN Scientific Validation",
        "validation_available": VALIDATION_AVAILABLE
    }

@router.post("/validation/dataset")
async def validate_dataset(
    request: ValidationRequest,
    file: UploadFile = File(...),
    token: str = Depends(verify_token)
):
    """
    Valida um dataset científico.
    
    O dataset deve ser fornecido como um arquivo CSV ou Excel.
    """
    if not VALIDATION_AVAILABLE:
        raise HTTPException(status_code=503, detail="Scientific Validation Service não disponível")
    
    try:
        # Ler arquivo
        contents = await file.read()
        
        # Determinar formato do arquivo
        filename = file.filename.lower()
        if filename.endswith(".csv"):
            # Carregar CSV
            df = pd.read_csv(io.BytesIO(contents))
        elif filename.endswith((".xls", ".xlsx")):
            # Carregar Excel
            df = pd.read_excel(io.BytesIO(contents))
        else:
            raise HTTPException(status_code=400, detail="Formato de arquivo não suportado. Use CSV ou Excel.")
        
        # Validar colunas
        if request.target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Coluna alvo '{request.target_column}' não encontrada no dataset")
        
        if request.group_column and request.group_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Coluna de grupo '{request.group_column}' não encontrada no dataset")
        
        if request.numeric_columns:
            for col in request.numeric_columns:
                if col not in df.columns:
                    raise HTTPException(status_code=400, detail=f"Coluna numérica '{col}' não encontrada no dataset")
        
        if request.categorical_columns:
            for col in request.categorical_columns:
                if col not in df.columns:
                    raise HTTPException(status_code=400, detail=f"Coluna categórica '{col}' não encontrada no dataset")
        
        # Converter nível de validação
        try:
            level = ValidationLevel(request.level)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Nível de validação inválido: {request.level}")
        
        # Realizar validação
        result = scientific_validation_service.validate_dataset(
            data=df,
            target_column=request.target_column,
            group_column=request.group_column,
            numeric_columns=request.numeric_columns,
            categorical_columns=request.categorical_columns,
            level=level
        )
        
        return result
    except Exception as e:
        logger.error(f"❌ Erro na validação do dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validation/correlation")
async def analyze_correlation(
    request: CorrelationRequest,
    file: UploadFile = File(...),
    token: str = Depends(verify_token)
):
    """
    Analisa a correlação entre duas variáveis.
    
    O dataset deve ser fornecido como um arquivo CSV ou Excel.
    """
    if not VALIDATION_AVAILABLE:
        raise HTTPException(status_code=503, detail="Scientific Validation Service não disponível")
    
    try:
        # Ler arquivo
        contents = await file.read()
        
        # Determinar formato do arquivo
        filename = file.filename.lower()
        if filename.endswith(".csv"):
            # Carregar CSV
            df = pd.read_csv(io.BytesIO(contents))
        elif filename.endswith((".xls", ".xlsx")):
            # Carregar Excel
            df = pd.read_excel(io.BytesIO(contents))
        else:
            raise HTTPException(status_code=400, detail="Formato de arquivo não suportado. Use CSV ou Excel.")
        
        # Validar colunas
        if request.x_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Coluna X '{request.x_column}' não encontrada no dataset")
        
        if request.y_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Coluna Y '{request.y_column}' não encontrada no dataset")
        
        # Extrair dados
        x = df[request.x_column].dropna().values
        y = df[request.y_column].dropna().values
        
        # Usar apenas pares completos
        mask = ~np.isnan(x) & ~np.isnan(y)
        x = x[mask]
        y = y[mask]
        
        if len(x) == 0 or len(y) == 0:
            raise HTTPException(status_code=400, detail="Dados insuficientes após remoção de valores ausentes")
        
        # Realizar análise
        result = scientific_validation_service.correlation_analysis(x, y, method=request.method)
        
        # Adicionar informações
        result["x_column"] = request.x_column
        result["y_column"] = request.y_column
        result["n_observations"] = len(x)
        
        return result
    except Exception as e:
        logger.error(f"❌ Erro na análise de correlação: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validation/normality")
async def test_normality(
    column: str = Query(..., description="Nome da coluna a ser testada"),
    file: UploadFile = File(...),
    token: str = Depends(verify_token)
):
    """
    Testa a normalidade de uma variável.
    
    O dataset deve ser fornecido como um arquivo CSV ou Excel.
    """
    if not VALIDATION_AVAILABLE:
        raise HTTPException(status_code=503, detail="Scientific Validation Service não disponível")
    
    try:
        # Ler arquivo
        contents = await file.read()
        
        # Determinar formato do arquivo
        filename = file.filename.lower()
        if filename.endswith(".csv"):
            # Carregar CSV
            df = pd.read_csv(io.BytesIO(contents))
        elif filename.endswith((".xls", ".xlsx")):
            # Carregar Excel
            df = pd.read_excel(io.BytesIO(contents))
        else:
            raise HTTPException(status_code=400, detail="Formato de arquivo não suportado. Use CSV ou Excel.")
        
        # Validar coluna
        if column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Coluna '{column}' não encontrada no dataset")
        
        # Extrair dados
        data = df[column].dropna().values
        
        if len(data) < 3:
            raise HTTPException(status_code=400, detail="Dados insuficientes para teste de normalidade (mínimo 3 observações)")
        
        # Realizar teste
        result = scientific_validation_service.test_normality(data)
        
        # Adicionar informações
        result["column"] = column
        result["n_observations"] = len(data)
        
        return result
    except Exception as e:
        logger.error(f"❌ Erro no teste de normalidade: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validation/compare")
async def compare_groups(
    column: str = Query(..., description="Nome da coluna a ser comparada"),
    group_column: str = Query(..., description="Nome da coluna de agrupamento"),
    test_type: str = Query("auto", description="Tipo de teste (ttest, mannwhitney, auto)"),
    file: UploadFile = File(...),
    token: str = Depends(verify_token)
):
    """
    Compara grupos em relação a uma variável.
    
    O dataset deve ser fornecido como um arquivo CSV ou Excel.
    """
    if not VALIDATION_AVAILABLE:
        raise HTTPException(status_code=503, detail="Scientific Validation Service não disponível")
    
    try:
        # Ler arquivo
        contents = await file.read()
        
        # Determinar formato do arquivo
        filename = file.filename.lower()
        if filename.endswith(".csv"):
            # Carregar CSV
            df = pd.read_csv(io.BytesIO(contents))
        elif filename.endswith((".xls", ".xlsx")):
            # Carregar Excel
            df = pd.read_excel(io.BytesIO(contents))
        else:
            raise HTTPException(status_code=400, detail="Formato de arquivo não suportado. Use CSV ou Excel.")
        
        # Validar colunas
        if column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Coluna '{column}' não encontrada no dataset")
        
        if group_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Coluna de grupo '{group_column}' não encontrada no dataset")
        
        # Verificar grupos
        groups = df[group_column].unique()
        if len(groups) != 2:
            raise HTTPException(status_code=400, detail=f"A coluna de grupo deve ter exatamente 2 grupos (encontrados {len(groups)})")
        
        # Extrair dados
        group1_data = df[df[group_column] == groups[0]][column].dropna().values
        group2_data = df[df[group_column] == groups[1]][column].dropna().values
        
        if len(group1_data) == 0 or len(group2_data) == 0:
            raise HTTPException(status_code=400, detail="Dados insuficientes em um ou ambos os grupos")
        
        # Determinar tipo de teste
        if test_type == "auto":
            # Testar normalidade
            group1_normal = scientific_validation_service.test_normality(group1_data).get("is_normal", False)
            group2_normal = scientific_validation_service.test_normality(group2_data).get("is_normal", False)
            
            # Testar homogeneidade
            homogeneity_result = scientific_validation_service.test_homogeneity(group1_data, group2_data)
            homogeneous = homogeneity_result.get("is_homogeneous", False)
            
            # Escolher teste apropriado
            if group1_normal and group2_normal and homogeneous:
                test_type = "ttest"
                equal_var = True
            elif group1_normal and group2_normal:
                test_type = "ttest"
                equal_var = False
            else:
                test_type = "mannwhitney"
                equal_var = True
        elif test_type == "ttest":
            equal_var = True
        elif test_type == "mannwhitney":
            equal_var = True
        else:
            raise HTTPException(status_code=400, detail=f"Tipo de teste inválido: {test_type}")
        
        # Realizar teste
        from ..services.scientific_validation import TestType
        result = scientific_validation_service.compare_means(
            group1_data, group2_data,
            test_type=TestType(test_type),
            equal_var=equal_var
        )
        
        # Adicionar informações
        result["column"] = column
        result["group_column"] = group_column
        result["groups"] = [str(groups[0]), str(groups[1])]
        
        return result
    except Exception as e:
        logger.error(f"❌ Erro na comparação de grupos: {e}")
        raise HTTPException(status_code=500, detail=str(e))



