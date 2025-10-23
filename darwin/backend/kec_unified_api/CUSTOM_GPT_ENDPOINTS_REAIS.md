# 🎯 Custom GPT - Endpoints Que FUNCIONAM

**Data:** 2025-10-21  
**Problema:** Endpoint `/rag-local/status` retorna 404

---

## ❌ PROBLEMA IDENTIFICADO

### O que está acontecendo:
1. Custom GPT chama `/rag-local/status` → **404 Not Found**
2. Endpoint existe no código em `app/routers/mcp.py` linha 326
3. MAS está no prefix `/api/v1/mcp/`
4. Caminho real: `/api/v1/mcp/rag-local/status`
5. Cloudflare só roteia `/` (root paths)

---

## ✅ ENDPOINTS QUE FUNCIONAM

### 1. `/health` ✅
```bash
curl https://gpt.agourakis.med.br/health
```
**Status:** ✅ 200 OK

**Retorna:**
```json
{
  "status": "healthy",
  "service": "DARWIN Meta-Research Brain",
  "version": "1.0.0"
}
```

---

### 2. Endpoints MCP não acessíveis via Cloudflare ❌

**Motivo:** Cloudflare não roteia `/api/v1/mcp/*`

**Endpoints no código:**
- `/api/v1/mcp/rag-local/query` - Existe mas não acessível
- `/api/v1/mcp/rag-local/status` - Existe mas não acessível  
- `/api/v1/mcp/darwinSearchMemory` - Existe mas não acessível
- `/api/v1/mcp/darwinSaveMemory` - Existe mas não acessível

---

## 🔍 POR QUE NÃO FUNCIONA?

### Roteamento Cloudflare:
```
https://gpt.agourakis.med.br → http://192.168.3.207:8091
```

**O que funciona:**
- `/health` → `http://192.168.3.207:8091/health` ✅
- `/docs` → `http://192.168.3.207:8091/docs` ✅

**O que NÃO funciona:**
- `/rag-local/status` → Não existe na raiz
- `/api/v1/mcp/rag-local/status` → Cloudflare não roteia

---

## 🛠️ SOLUÇÕES

### Opção 1: Usar Apenas /health (ATUAL)

**Schema minimalista:**
- GET `/health` - Funciona ✅

**Limitações:**
- Sem RAG queries
- Sem memory search/save
- Só health check

---

### Opção 2: Adicionar Proxy na Raiz

**Modificar main.py para expor endpoints na raiz:**

```python
# app/main.py
from app.routers import mcp

# Expor endpoints MCP também na raiz para Cloudflare
app.include_router(mcp.router, prefix="", tags=["MCP-Root"])
app.include_router(mcp.router, prefix="/api/v1/mcp", tags=["MCP"])
```

**Resultado:**
- `/rag-local/query` funcionaria ✅
- `/rag-local/status` funcionaria ✅
- `/darwinSearchMemory` funcionaria ✅

---

### Opção 3: Configurar Cloudflare para Rotear /api/*

**No Cloudflare Tunnel config:**
```yaml
ingress:
  - hostname: gpt.agourakis.med.br
    service: http://192.168.3.207:8091
    path: /api/*  # Adicionar suporte a subpaths
```

---

## 📋 SCHEMA RECOMENDADO (ATUAL)

Use apenas o que funciona:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Darwin API",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://gpt.agourakis.med.br"
    }
  ],
  "paths": {
    "/health": {
      "get": {
        "operationId": "getHealth",
        "summary": "Check system health",
        "responses": {
          "200": {
            "description": "Health status"
          }
        }
      }
    }
  }
}
```

---

## 🎯 RECOMENDAÇÃO IMEDIATA

### Para Custom GPT funcionar AGORA:

**Use:** Apenas `/health`

**Arquivo:** `CUSTOM_GPT_OPENAPI_MINIMAL.json` (já existe)

**O que funciona:**
- ✅ Health check
- ❌ RAG queries (precisa expor na raiz)
- ❌ Memory ops (precisa expor na raiz)

---

### Para ter TUDO funcionando:

**Opção mais rápida:** Expor MCP router na raiz também

**Passos:**
1. Editar `app/main.py`
2. Adicionar: `app.include_router(mcp.router, prefix="", tags=["Root"])`
3. Restart Darwin API
4. Atualizar schema Custom GPT

---

## 📝 RESUMO

### Funcionam:
- `/health` ✅
- `/docs` ✅

### NÃO funcionam (404):
- `/rag-local/*` (não existe na raiz)
- `/api/v1/mcp/*` (Cloudflare não roteia)

### Solução:
1. **Temporário:** Use só `/health`
2. **Permanente:** Expor routers MCP na raiz (`prefix=""`)

---

**Status:** ❌ Custom GPT limitado a health check  
**Para corrigir:** Expor endpoints MCP na raiz do app



