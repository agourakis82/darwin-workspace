from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import chromadb
import os
from datetime import datetime
import logging
import json

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DARWIN_MCP")

# Modelos de dados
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

class SearchRequest(BaseModel):
    query: str
    domain: Optional[str] = None
    limit: int = 5

class QueryRequest(BaseModel):
    query: str
    context: Optional[str] = None

class BiomaterialsRequest(BaseModel):
    query: str
    scaffold_type: Optional[str] = None
    tissue_type: Optional[str] = None

# Aplicação FastAPI
app = FastAPI(
    title="DARWIN MCP Backend",
    description="Backend completo para DARWIN com MCP, KEC e validação científica",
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

# Segurança
security = HTTPBearer()

# Conexão com ChromaDB
try:
    chroma_client = chromadb.HttpClient(
        host=os.getenv("CHROMA_HOST", "localhost"),
        port=int(os.getenv("CHROMA_PORT", 8001))
    )
    collection = chroma_client.get_or_create_collection(name="darwin_memories")
    logger.info("✅ ChromaDB conectado com sucesso")
except Exception as e:
    logger.error(f"❌ Falha na conexão com ChromaDB: {e}")
    collection = None

# Validação de token
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token != "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE":
        raise HTTPException(status_code=401, detail="Token inválido")
    return token

# ===== ENDPOINTS PÚBLICOS =====

@app.get("/health")
async def health_check():
    """Endpoint de saúde (público)."""
    return {
        "status": "healthy",
        "service": "DARWIN MCP",
        "chromadb": "connected" if collection else "failed",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/custom-gpt-openapi.json")
async def get_custom_gpt_openapi():
    """Retorna o schema OpenAPI customizado para Custom GPT."""
    openapi_schema = {
        "openapi": "3.1.0",
        "info": {
            "title": "DARWIN Meta-Research Brain API",
            "description": "API para salvar e buscar memórias, realizar queries com IA e pesquisar em biomateriais. Sistema científico integrado com 15 plugins especializados.",
            "version": "1.0.0"
        },
        "servers": [
            {
                "url": "https://mcp-public.agourakis.med.br",
                "description": "DARWIN Backend Public"
            }
        ],
        "paths": {
            "/darwinSaveMemory": {
                "post": {
                    "operationId": "darwinSaveMemory",
                    "summary": "Salvar uma memória no DARWIN",
                    "description": "Salva informações importantes, contextos, insights ou descobertas para recuperação futura",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["title", "content", "domain", "tags", "platform"],
                                    "properties": {
                                        "title": {
                                            "type": "string",
                                            "description": "Título descritivo da memória"
                                        },
                                        "content": {
                                            "type": "string",
                                            "description": "Conteúdo detalhado da memória"
                                        },
                                        "domain": {
                                            "type": "string",
                                            "description": "Domínio científico",
                                            "enum": ["biomaterials", "chemistry", "pbpk", "psychiatry", "internal_medicine", "meta_discovery", "q1_scholar", "discovery", "heliobiology", "complex_systems", "physics", "philosophy", "quantum", "neuroscience", "general"]
                                        },
                                        "tags": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                            "description": "Tags para categorização"
                                        },
                                        "platform": {
                                            "type": "string",
                                            "description": "Plataforma de origem"
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Memória salva com sucesso",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "success": {"type": "boolean"},
                                            "id": {"type": "string"},
                                            "title": {"type": "string"},
                                            "domain": {"type": "string"},
                                            "created_at": {"type": "string"},
                                            "status": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/darwinSearchMemory": {
                "post": {
                    "operationId": "darwinSearchMemory",
                    "summary": "Buscar memórias semanticamente",
                    "description": "Busca memórias relevantes usando busca semântica",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["query"],
                                    "properties": {
                                        "query": {
                                            "type": "string",
                                            "description": "Texto de busca semântica"
                                        },
                                        "domain": {
                                            "type": "string",
                                            "description": "Filtrar por domínio específico (opcional)"
                                        },
                                        "limit": {
                                            "type": "integer",
                                            "description": "Número máximo de resultados",
                                            "default": 5
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Resultados da busca"
                        }
                    }
                }
            },
            "/darwinQueryAI": {
                "post": {
                    "operationId": "darwinQueryAI",
                    "summary": "Query com contexto de IA",
                    "description": "Processa uma pergunta e retorna contexto relevante",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["query"],
                                    "properties": {
                                        "query": {
                                            "type": "string",
                                            "description": "Pergunta ou query para processar"
                                        },
                                        "context": {
                                            "type": "string",
                                            "description": "Contexto adicional opcional"
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Resposta com contexto"
                        }
                    }
                }
            },
            "/darwinResearchBiomaterials": {
                "post": {
                    "operationId": "darwinResearchBiomaterials",
                    "summary": "Pesquisar em biomateriais",
                    "description": "Busca específica em biomateriais e scaffolds",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["query"],
                                    "properties": {
                                        "query": {
                                            "type": "string",
                                            "description": "Query de pesquisa"
                                        },
                                        "scaffold_type": {
                                            "type": "string",
                                            "description": "Tipo de scaffold (opcional)",
                                            "enum": ["porous", "fibrous", "hydrogel", "composite", "3d_printed"]
                                        },
                                        "tissue_type": {
                                            "type": "string",
                                            "description": "Tipo de tecido alvo (opcional)",
                                            "enum": ["bone", "cartilage", "skin", "nerve", "cardiac", "vascular"]
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Resultados da pesquisa"
                        }
                    }
                }
            }
        }
    }
    
    return JSONResponse(content=openapi_schema)

# ===== ENDPOINTS MCP AUTENTICADOS =====

@app.post("/api/v1/mcp/save", response_model=MemoryResponse)
async def save_memory(memory: MemoryItem, token: str = Depends(verify_token)):
    """Salvar memória (autenticado)."""
    if not collection:
        raise HTTPException(status_code=503, detail="ChromaDB não disponível")
    
    try:
        memory_id = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(memory.content) % 10000}"
        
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

@app.get("/api/v1/mcp/memories")
async def list_memories(limit: int = 10, token: str = Depends(verify_token)):
    """Listar memórias (autenticado)."""
    if not collection:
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

# ===== ENDPOINTS PÚBLICOS PARA CUSTOM GPT =====

@app.post("/api/v1/mcp/darwinSaveMemory")
@app.post("/darwinSaveMemory")
@app.post("/darwin_save_memory")
async def darwin_save_memory_public(memory: MemoryItem):
    """Salvar memória (público para Custom GPT)."""
    if not collection:
        raise HTTPException(status_code=503, detail="ChromaDB não disponível")
    
    try:
        memory_id = f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(memory.content) % 10000}"
        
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
        
        logger.info(f"✅ Memória salva (público): {memory.title} (ID: {memory_id})")
        
        return {
            "success": True,
            "id": memory_id,
            "title": memory.title,
            "domain": memory.domain,
            "created_at": datetime.now().isoformat(),
            "status": "saved"
        }
    except Exception as e:
        logger.error(f"❌ Falha ao salvar (público): {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/mcp/darwinSearchMemory")
@app.post("/darwinSearchMemory")
@app.post("/darwin_search_memory")
async def darwin_search_memory_public(request: SearchRequest):
    """Buscar memória (público para Custom GPT)."""
    if not collection:
        raise HTTPException(status_code=503, detail="ChromaDB não disponível")
    
    try:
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
        
        logger.info(f"✅ Busca realizada (público): '{request.query}' - {len(memories)} resultados")
        
        return {
            "success": True,
            "query": request.query,
            "memories": memories,
            "total": len(memories)
        }
    except Exception as e:
        logger.error(f"❌ Falha na busca (público): {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/darwinQueryAI")
@app.post("/darwin_query_ai")
async def darwin_query_ai(request: QueryRequest):
    """Query AI com contexto (público para Custom GPT)."""
    logger.info(f"✅ Query AI: {request.query[:100]}...")
    
    context_memories = []
    if collection:
        try:
            results = collection.query(
                query_texts=[request.query],
                n_results=3
            )
            
            if results and results.get('ids') and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    context_memories.append({
                        "content": results['documents'][0][i],
                        "relevance": 1 - results['distances'][0][i] if results.get('distances') else 0
                    })
        except Exception as e:
            logger.error(f"Erro na busca de contexto: {e}")
    
    return {
        "success": True,
        "query": request.query,
        "context": context_memories,
        "response": f"Query processada. Encontrados {len(context_memories)} contextos relevantes.",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/darwinResearchBiomaterials")
@app.post("/darwin_research_biomaterials")
async def darwin_research_biomaterials(request: BiomaterialsRequest):
    """Pesquisa em biomaterials (público para Custom GPT)."""
    logger.info(f"✅ Research Biomaterials: {request.query[:100]}...")
    
    memories = []
    if collection:
        try:
            results = collection.query(
                query_texts=[request.query],
                n_results=5,
                where={"domain": "biomaterials"}
            )
            
            if results and results.get('ids') and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    meta = results['metadatas'][0][i]
                    memories.append({
                        "id": results['ids'][0][i],
                        "title": meta.get('title', 'Sem título'),
                        "content": results['documents'][0][i],
                        "relevance": 1 - results['distances'][0][i] if results.get('distances') else 0
                    })
        except Exception as e:
            logger.error(f"Erro na pesquisa biomaterials: {e}")
    
    return {
        "success": True,
        "query": request.query,
        "scaffold_type": request.scaffold_type,
        "tissue_type": request.tissue_type,
        "results": memories,
        "total": len(memories),
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8090)