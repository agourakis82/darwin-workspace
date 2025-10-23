# ✅ Custom GPT - Solução Final

**Data:** 2025-10-21  
**Status:** ⚠️ Parcialmente Implementado

---

## 🎯 O QUE FOI FEITO

### 1. Cloudflare Tunnel ✅
- Reconfigurado via API do Cloudflare
- Version 28 aplicada
- Mantém todas as rotas funcionando

### 2. Tentativa de Expor MCP na Raiz ❌
- Modificado `app/main.py` para incluir router na raiz
- Causou conflito (rotas duplicadas)
- **Revertido** para configuração original

---

## 📊 STATUS ATUAL

### Endpoints Funcionando:
- ✅ `/health` - System health check

### Endpoints NÃO Acessíveis:
- ❌ `/rag-local/query` - Não existe na raiz
- ❌ `/rag-local/status` - Não existe na raiz
- ❌ `/darwinSearchMemory` - Não existe na raiz
- ❌ `/darwinSaveMemory` - Não existe na raiz

**Motivo:** Endpoints estão em `/api/v1/mcp/*` mas Cloudflare roteia apenas `/`

---

## 🎯 SCHEMA CUSTOM GPT ATUAL

**Use:** `CUSTOM_GPT_OPENAPI_WORKS.json`

**Contém:** APENAS `/health`

```json
{
  "openapi": "3.1.0",
  "paths": {
    "/health": {
      "get": {
        "operationId": "getHealth",
        ...
      }
    }
  }
}
```

---

## 🔧 SOLUÇÕES POSSÍVEIS

### Opção A: Criar Router Proxy na Raiz ✅ RECOMENDADO

**Criar novo arquivo:** `app/routers/custom_gpt_proxy.py`

```python
from fastapi import APIRouter
from app.routers.mcp import (
    darwinSearchMemory,
    darwinSaveMemory,
    query_rag_local,
    get_rag_local_status
)

router = APIRouter(prefix="", tags=["CustomGPT"])

# Proxy para endpoints MCP
router.add_api_route(
    "/rag-local/query",
    query_rag_local,
    methods=["POST"]
)

router.add_api_route(
    "/rag-local/status",
    get_rag_local_status,
    methods=["GET"]
)

router.add_api_route(
    "/darwinSearchMemory",
    darwinSearchMemory,
    methods=["POST"]
)

router.add_api_route(
    "/darwinSaveMemory",
    darwinSaveMemory,
    methods=["POST"]
)
```

**Adicionar em main.py:**
```python
from app.routers.custom_gpt_proxy import router as gpt_proxy
app.include_router(gpt_proxy)
```

---

### Opção B: Cloudflare Path Rewrite

**No Cloudflare Dashboard:**
- Configurar path rewrite
- `/rag-local/*` → `/api/v1/mcp/rag-local/*`

**Limitação:** Não suportado diretamente no Cloudflare Tunnel

---

### Opção C: Nginx Reverse Proxy

**Adicionar Nginx entre Cloudflare e Darwin:**
```nginx
location /rag-local/ {
    proxy_pass http://darwin-rag:8091/api/v1/mcp/rag-local/;
}

location /darwinSearchMemory {
    proxy_pass http://darwin-rag:8091/api/v1/mcp/darwinSearchMemory;
}
```

---

## 🚀 IMPLEMENTAÇÃO RÁPIDA (Opção A)

### Passo 1: Criar Proxy Router

```bash
cat > app/routers/gpt_proxy.py << 'EOF'
from fastapi import APIRouter, HTTPException
import httpx

router = APIRouter(tags=["GPT-Proxy"])

@router.post("/rag-local/query")
async def proxy_rag_query(body: dict):
    """Proxy para /api/v1/mcp/rag-local/query"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8091/api/v1/mcp/rag-local/query",
            json=body
        )
        return response.json()

@router.get("/rag-local/status")
async def proxy_rag_status():
    """Proxy para /api/v1/mcp/rag-local/status"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:8091/api/v1/mcp/rag-local/status"
        )
        return response.json()

@router.post("/darwinSearchMemory")
async def proxy_search(body: dict):
    """Proxy para /api/v1/mcp/darwinSearchMemory"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8091/api/v1/mcp/darwinSearchMemory",
            json=body
        )
        return response.json()

@router.post("/darwinSaveMemory")
async def proxy_save(body: dict):
    """Proxy para /api/v1/mcp/darwinSaveMemory"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8091/api/v1/mcp/darwinSaveMemory",
            json=body
        )
        return response.json()
EOF
```

### Passo 2: Adicionar em main.py

```python
# Adicionar após outros routers
try:
    from app.routers.gpt_proxy import router as gpt_proxy
    app.include_router(gpt_proxy)
    logger.info("  🤖 ✅ gpt_proxy - Custom GPT Proxy")
except Exception as e:
    logger.warning(f"  ⚠️  gpt_proxy router falhou: {e}")
```

### Passo 3: Restart

```bash
kubectl rollout restart deployment darwin-rag-api -n darwin-rag
```

---

## 📋 SCHEMA COMPLETO (Após Implementar)

**Arquivo:** `CUSTOM_GPT_OPENAPI_TESTED.json`

**Endpoints (5):**
1. GET `/health`
2. POST `/rag-local/query`
3. GET `/rag-local/status`
4. POST `/darwinSearchMemory`
5. POST `/darwinSaveMemory`

---

## ✅ RESUMO

### Funcionando Agora:
- ✅ Cloudflare Tunnel (Version 28)
- ✅ `/health` endpoint
- ✅ Custom GPT pode checar health

### NÃO Funcionando:
- ❌ RAG queries
- ❌ Memory operations

### Para Corrigir:
1. Criar `app/routers/gpt_proxy.py`
2. Adicionar router proxy no `main.py`
3. Restart deployment
4. Usar schema `CUSTOM_GPT_OPENAPI_TESTED.json`

---

**Criado:** 2025-10-21  
**Status:** Cloudflare configurado, esperando proxy router  
**Próximo:** Implementar gpt_proxy.py



