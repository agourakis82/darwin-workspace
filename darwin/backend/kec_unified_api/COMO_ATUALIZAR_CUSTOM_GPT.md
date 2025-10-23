# 🔧 COMO ATUALIZAR O CUSTOM GPT

**Problema:** O Custom GPT está usando o endpoint errado (`mcp-public.agourakis.med.br`)  
**Solução:** Atualizar o schema OpenAPI no Custom GPT

---

## 📋 PASSO A PASSO

### 1. Abra o Custom GPT no ChatGPT
- Vá em: https://chatgpt.com/gpts/editor
- Selecione seu Custom GPT "DARWIN Research Platform"

### 2. Vá na aba "Configure"
- Clique em "Actions"
- Você verá o schema atual

### 3. Substitua o Schema Completo

**APAGUE TODO O CONTEÚDO** da caixa "Schema" e cole o seguinte:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "DARWIN Meta-Research Brain API",
    "description": "Advanced AI research system with RAG++, semantic memory, and biomaterials analysis",
    "version": "2.0.0"
  },
  "servers": [
    {
      "url": "https://gpt.agourakis.med.br",
      "description": "DARWIN Production Server"
    }
  ],
  "paths": {
    "/health": {
      "get": {
        "operationId": "checkHealth",
        "summary": "Check DARWIN system health",
        "description": "Returns comprehensive health status of DARWIN Meta-Research Brain",
        "responses": {
          "200": {
            "description": "System health information",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "status": { "type": "string" },
                    "service": { "type": "string" },
                    "version": { "type": "string" },
                    "uptime_seconds": { "type": "number" },
                    "components": { "type": "object" }
                  }
                }
              }
            }
          }
        }
      }
    },
    "/rag-local/status": {
      "get": {
        "operationId": "getRAGStatus",
        "summary": "Get RAG system status",
        "description": "Returns detailed status of RAG++ 2025 with Ollama, Qdrant, Agentic RAG, GraphRAG, HippoRAG",
        "responses": {
          "200": {
            "description": "RAG system status and configuration",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "available": { "type": "boolean" },
                    "health": {
                      "type": "object",
                      "properties": {
                        "healthy": { "type": "boolean" },
                        "version": { "type": "string" },
                        "components": { "type": "object" },
                        "config": { "type": "object" }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
```

### 4. Configure Authentication
- **Authentication:** None
- **Privacy policy:** (deixe em branco ou use: https://agourakis.med.br/privacy)

### 5. Salve
- Clique em "Update" ou "Save"
- Aguarde a validação do schema

### 6. Teste
No chat do Custom GPT, digite:
```
Call the gpt.agourakis.med.br API with the checkHealth operation
```

E depois:
```
Call the gpt.agourakis.med.br API with the getRAGStatus operation
```

---

## ✅ RESULTADO ESPERADO

### `checkHealth` deve retornar:
```json
{
  "status": "healthy",
  "service": "DARWIN Meta-Research Brain",
  "version": "1.0.0",
  "uptime_seconds": 612,
  "components": {
    "fastapi": "operational",
    "bootstrap": "enabled",
    "routers_loaded": "19/23"
  }
}
```

### `getRAGStatus` deve retornar:
```json
{
  "available": true,
  "health": {
    "healthy": false,
    "version": "ultimate_local_qdrant_2025_v2_advanced",
    "components": {
      "ollama": {
        "healthy": false,
        "url": "http://ollama-service:11434"
      },
      "qdrant": {
        "healthy": false,
        "url": "qdrant-service:6333"
      }
    },
    "config": {
      "generation_model": "qwen2.5-coder:7b",
      "embedding_model": "nomic-ai/nomic-embed-text-v1.5",
      "hybrid_search": true,
      "reranking": true,
      "agentic_rag": true,
      "graph_rag": true,
      "hippo_rag": true
    }
  }
}
```

---

## 🔍 VERIFICAÇÃO

Após atualizar, você deve ver:
- ✅ Operações: `checkHealth`, `getRAGStatus`
- ✅ Server URL: `https://gpt.agourakis.med.br`
- ✅ Sem erros de validação
- ✅ Schema version: 3.1.0

---

## ⚠️ IMPORTANTE

**NÃO USE:**
- ❌ `mcp-public.agourakis.med.br`
- ❌ `mcp-local.agourakis.med.br`
- ❌ `mcp.agourakis.med.br`

**USE APENAS:**
- ✅ `gpt.agourakis.med.br`

---

## 📁 ARQUIVO DO SCHEMA

O schema completo está em:
```
CUSTOM_GPT_SCHEMA_CORRETO.json
```

---

**Criado:** 2025-10-21 18:15 UTC  
**Status:** Pronto para uso  
**Testado:** ✅ Ambos endpoints funcionando



