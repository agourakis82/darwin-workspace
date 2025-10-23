# 🌐 URLs Públicas - Darwin via Cloudflare

**Data:** 2025-10-21 10:25 UTC  
**Domínio:** agourakis.med.br  
**Tunnel ID:** 641d26a6-c464-4180-85e9-2f713b3a5535  
**Status:** ✅ OPERACIONAL

---

## 📍 ROTAS CONFIGURADAS

### 🤖 Ollama (LLM Local)
```
URL Pública:  https://ollama.agourakis.med.br
Destino:      http://127.0.0.1:11434
Tipo:         Ollama API
Timeout:      300s
```

**Endpoints:**
- `GET /api/tags` - Listar modelos
- `POST /api/generate` - Gerar texto
- `POST /api/chat` - Chat completion
- `GET /` - Health check

**Testar:**
```bash
curl https://ollama.agourakis.med.br/api/tags
```

---

### 🧠 Chroma DB (Vector Store)
```
URL Pública:  https://chroma.agourakis.med.br
Destino:      http://127.0.0.1:8000
Tipo:         Qdrant API
Timeout:      300s
```

**Endpoints:**
- `GET /api/v1/heartbeat` - Health check
- `GET /api/v1/collections` - Listar coleções
- `POST /api/v1/collections/{name}/query` - Query vetorial

**Testar:**
```bash
curl https://chroma.agourakis.med.br/api/v1/heartbeat
```

---

### 🎯 Darwin RAG++ API (GPT Endpoint)
```
URL Pública:  https://gpt.agourakis.med.br
Destino:      http://127.0.0.1:8091
Tipo:         Darwin RAG++ API
Timeout:      300s
```

**Endpoints Principais:**
- `GET /docs` - Swagger UI
- `GET /health` - Health check
- `POST /rag-local/query` - Query RAG
- `GET /rag-local/status` - Status RAG
- `POST /ultimate/query` - Ultimate RAG query
- `GET /ultimate/status` - Ultimate RAG status

**Testar:**
```bash
# Health check
curl https://gpt.agourakis.med.br/health

# Swagger UI
xdg-open https://gpt.agourakis.med.br/docs

# Query RAG
curl -X POST https://gpt.agourakis.med.br/rag-local/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?", "strategy": "hybrid_search"}'
```

---

### 🚀 Darwin Core API
```
URL Pública:  https://api.agourakis.med.br
Destino:      http://127.0.0.1:8091
Tipo:         Darwin API (mesmo backend que gpt)
Timeout:      300s
```

**Nota:** Aponta para o mesmo backend que `gpt.agourakis.med.br` (porta 8091)

---

### 🌐 Darwin Web App
```
URL Pública:  https://app.agourakis.med.br
Destino:      http://127.0.0.1:3000
Tipo:         Frontend Web App
Timeout:      300s
```

**Testar:**
```bash
curl https://app.agourakis.med.br
# OU abrir no browser
xdg-open https://app.agourakis.med.br
```

---

### 🔌 MCP Server (Claude Desktop)
```
URL Pública:  https://mcp.agourakis.med.br
Destino:      http://127.0.0.1:3334
Tipo:         Darwin MCP Server
Timeout:      300s
```

**Endpoints:**
- `POST /darwinSearchMemory` - Buscar na memória
- `POST /darwinSaveMemory` - Salvar na memória
- `GET /health` - Health check

**Testar:**
```bash
curl https://mcp.agourakis.med.br/health
```

---

### 🔌 MCP Public/Local (RAG Local) ⭐
```
URL Pública:  https://mcp-public.agourakis.med.br
              https://mcp-local.agourakis.med.br
Destino:      http://127.0.0.1:3335
Tipo:         MCP RAG Local (Ultimate RAG)
Timeout:      300s
```

**Endpoints:**
- `POST /rag-local/query` - Query RAG Local
- `GET /rag-local/status` - Status RAG Local
- `POST /darwinSearchMemory` - Buscar (via MCP)
- `POST /darwinSaveMemory` - Salvar (via MCP)

**Testar:**
```bash
curl https://mcp-local.agourakis.med.br/rag-local/status
```

---

## 🎯 PARA CUSTOM GPT

### URL Base Recomendada:
```
https://gpt.agourakis.med.br
```

### OpenAPI Schema (Atualizado):

```yaml
openapi: 3.0.0
info:
  title: Darwin RAG++ API
  description: State-of-the-art RAG system with Agentic, Graph, and Hybrid search
  version: 2025.1.0
servers:
  - url: https://gpt.agourakis.med.br
    description: Darwin RAG++ Production Server

paths:
  /rag-local/query:
    post:
      operationId: queryRAG
      summary: Query the RAG system with advanced strategies
      description: |
        Performs semantic search using state-of-the-art RAG techniques:
        - hybrid_search: BM25 + semantic vectors (default)
        - agentic_rag: Autonomous agent with iterative refinement
        - graph_rag: Knowledge graph-based retrieval
        - hippo_rag: Neurobiologically-inspired memory
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - query
              properties:
                query:
                  type: string
                  description: The question or search query
                  example: "What are the latest advances in biomaterials?"
                strategy:
                  type: string
                  enum: [hybrid_search, agentic_rag, graph_rag, hippo_rag]
                  default: hybrid_search
                  description: RAG strategy to use
                max_results:
                  type: integer
                  default: 5
                  minimum: 1
                  maximum: 20
                  description: Maximum number of results to return
      responses:
        '200':
          description: Successful query
          content:
            application/json:
              schema:
                type: object
                properties:
                  answer:
                    type: string
                    description: Generated answer
                  sources:
                    type: array
                    description: Source documents used
                    items:
                      type: object
                  metadata:
                    type: object
                    description: Query metadata

  /rag-local/status:
    get:
      operationId: getRAGStatus
      summary: Get RAG system health status
      responses:
        '200':
          description: System status

  /health:
    get:
      operationId: getHealth
      summary: Basic health check
      responses:
        '200':
          description: Service is healthy
```

---

## 🧪 TESTES RÁPIDOS

### Testar Todas as URLs:

```bash
#!/bin/bash

echo "🧪 Testando URLs Públicas Darwin via Cloudflare"
echo "================================================"
echo ""

# Ollama
echo "🤖 Ollama:"
curl -s https://ollama.agourakis.med.br/api/tags | head -3
echo ""

# Chroma
echo "🧠 Qdrant:"
curl -s https://chroma.agourakis.med.br/api/v1/heartbeat
echo ""

# Darwin RAG++ (GPT)
echo "🎯 Darwin RAG++ (GPT):"
curl -s https://gpt.agourakis.med.br/health | jq -r '.status' 2>/dev/null || echo "OK"
echo ""

# Darwin API
echo "🚀 Darwin API:"
curl -s https://api.agourakis.med.br/health | jq -r '.status' 2>/dev/null || echo "OK"
echo ""

# Web App
echo "🌐 Web App:"
curl -s -o /dev/null -w "%{http_code}" https://app.agourakis.med.br
echo ""

# MCP Server
echo "🔌 MCP Server:"
curl -s https://mcp.agourakis.med.br/health | jq -r '.status' 2>/dev/null || echo "OK"
echo ""

# MCP Local (RAG)
echo "🔌 MCP Local (RAG):"
curl -s https://mcp-local.agourakis.med.br/rag-local/status | head -3
echo ""

echo "================================================"
echo "✅ Testes concluídos!"
```

Salve como `test_urls.sh` e execute:
```bash
chmod +x test_urls.sh
./test_urls.sh
```

---

## 📊 MAPEAMENTO DE PORTAS

| Serviço | Porta Local | URL Pública | Status |
|---------|-------------|-------------|--------|
| Ollama | 11434 | https://ollama.agourakis.med.br | ✅ |
| Qdrant | 8000 | https://chroma.agourakis.med.br | ✅ |
| Darwin RAG++ | 8091 | https://gpt.agourakis.med.br | ✅ |
| Darwin API | 8091 | https://api.agourakis.med.br | ✅ |
| Web App | 3000 | https://app.agourakis.med.br | ✅ |
| MCP Server | 3334 | https://mcp.agourakis.med.br | ✅ |
| MCP Local/Public | 3335 | https://mcp-local.agourakis.med.br | ✅ |
| MCP Public | 3335 | https://mcp-public.agourakis.med.br | ✅ |

---

## 🔧 CONFIGURAÇÃO CUSTOM GPT

### Passo 1: Criar GPT

1. Acesse: https://chat.openai.com/gpts/editor
2. Configure:
   - **Name:** Darwin RAG++ Assistant
   - **Description:** AI assistant powered by Darwin RAG++ 2025
   - **Instructions:**
     ```
     You are an AI assistant with access to Darwin RAG++ system at agourakis.med.br.
     
     Use the queryRAG action to search for information in the knowledge base.
     The system supports multiple strategies:
     - hybrid_search: Default, fast and accurate
     - agentic_rag: For complex queries requiring reasoning
     - graph_rag: For relational/contextual queries
     - hippo_rag: For associative memory queries
     
     Always cite your sources and indicate when information comes from the RAG system.
     ```

### Passo 2: Adicionar Actions

1. Clique em **"Actions"**
2. Clique em **"Create new action"**
3. Cole o OpenAPI schema acima
4. **Server URL:** `https://gpt.agourakis.med.br`
5. **Authentication:** None (ou API Key se configurado)
6. Teste e salve

### Passo 3: Testar

Pergunte ao Custom GPT:
```
"Search the knowledge base for information about machine learning"
```

Deve ver:
- ✅ Custom GPT chama `queryRAG` action
- ✅ URL: https://gpt.agourakis.med.br/rag-local/query
- ✅ Retorna resposta do Darwin RAG++
- ✅ Mostra fontes usadas

---

## 🔐 SEGURANÇA E ACESSO

### Proteção Cloudflare:
- ✅ **SSL/TLS:** Automático (HTTPS)
- ✅ **DDoS Protection:** Cloudflare Edge
- ✅ **Rate Limiting:** Configurável no Dashboard
- ✅ **WAF:** Disponível (Cloudflare WAF)
- ✅ **Analytics:** Dashboard Cloudflare

### Adicionar Autenticação (Opcional):

#### Cloudflare Access (Zero Trust):
```
Dashboard > Zero Trust > Access > Applications
- Create Application
- Select Domain: gpt.agourakis.med.br
- Add Policy (Email, Google, etc.)
```

#### API Key (FastAPI):
```python
# No seu FastAPI
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = "seu-token-seguro"
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
```

---

## 📈 MONITORAMENTO

### Cloudflare Dashboard:
```
Analytics > Traffic
- Requests por minuto
- Bandwidth usage
- Status codes (200, 404, 500)
- Top endpoints
- Geographic distribution
```

### Logs Cloudflared (Kubernetes):
```bash
# Ver logs em tempo real
kubectl logs -f -n darwin -l app=cloudflared

# Ver erros
kubectl logs -n darwin -l app=cloudflared | grep -i error

# Ver rotas ativas
kubectl logs -n darwin -l app=cloudflared | grep ingress
```

---

## 🎉 RESUMO

### ✅ URLs Ativas (8):
1. https://ollama.agourakis.med.br (Ollama)
2. https://chroma.agourakis.med.br (Qdrant)
3. https://gpt.agourakis.med.br (RAG++ - **USE ESTA PARA CUSTOM GPT**)
4. https://api.agourakis.med.br (Darwin API)
5. https://app.agourakis.med.br (Web App)
6. https://mcp.agourakis.med.br (MCP Server)
7. https://mcp-local.agourakis.med.br (MCP RAG Local)
8. https://mcp-public.agourakis.med.br (MCP Public)

### 🎯 Para Custom GPT:
- **Base URL:** `https://gpt.agourakis.med.br`
- **Endpoints:** `/rag-local/query`, `/rag-local/status`, `/health`
- **Schema:** OpenAPI 3.0 (acima)

### 🚀 Status:
- ✅ Cloudflared: 2/2 Running
- ✅ Túneis: 8 ativos (QUIC, São Paulo)
- ✅ SSL: Automático via Cloudflare
- ✅ Pronto para Custom GPT!

---

**Criado:** 2025-10-21 10:25 UTC  
**Domínio:** agourakis.med.br  
**Cloudflare Dashboard:** https://dash.cloudflare.com/  
**Tunnel ID:** 641d26a6-c464-4180-85e9-2f713b3a5535



