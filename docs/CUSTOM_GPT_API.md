# Darwin Custom GPT API Guide

Integração Darwin Core com **ChatGPT Custom GPT** via REST API.

---

## 🎯 Overview

API REST para permitir que Custom GPTs no ChatGPT chamem funcionalidades Darwin:
- Análise científica com RAG++
- KEC 3.0 topological analysis
- Query direta ao RAG++
- Health checks

**Autenticação**: Bearer token

---

## 🔑 Autenticação

Todos os endpoints (exceto `/health`) requerem Bearer token:

```bash
Authorization: Bearer darwin-secure-token
```

**Obter token**: Configurado em `DARWIN_API_TOKEN` (env var ou K8s Secret).

---

## 📍 Endpoints

Base URL: `https://darwin.agourakis.med.br/api/v1`

### POST `/analyze`
**Análise científica geral**

Usa RAG++, semantic memory e multi-AI para análise profunda.

**Request**:
```json
{
  "query": "What are the latest advances in biomaterial scaffolds?",
  "domain": "biomaterials",
  "context": {
    "focus": "bone tissue engineering"
  }
}
```

**Response**:
```json
{
  "query": "...",
  "domain": "biomaterials",
  "analysis": {
    "summary": "...",
    "key_points": ["...", "..."],
    "details": "..."
  },
  "sources": ["Darwin RAG++", "..."],
  "confidence": 0.89
}
```

---

### POST `/kec`
**KEC 3.0 Topological Analysis**

Análise topológica de grafos.

**Request**:
```json
{
  "graph_data": {
    "nodes": [1, 2, 3],
    "edges": [[1,2], [2,3]]
  },
  "metrics": ["all"],
  "use_gpu": true
}
```

**Response**:
```json
{
  "status": "computed",
  "metrics": {
    "kinetic": {...},
    "entropy": {...},
    "curvature": {...},
    "homology": {...}
  },
  "computation_time_ms": 123,
  "gpu_used": true
}
```

---

### POST `/rag_query`
**RAG++ Query Direta**

Busca híbrida no knowledge base.

**Request**:
```json
{
  "query": "bone scaffolds porosity",
  "top_k": 10,
  "domain": "biomaterials",
  "use_hybrid": true
}
```

**Response**:
```json
{
  "query": "...",
  "results": [
    {
      "content": "...",
      "score": 0.92,
      "metadata": {...}
    }
  ],
  "total_found": 10,
  "search_mode": "hybrid"
}
```

---

### GET `/health`
**Health Check**

**No auth required**.

**Response**:
```json
{
  "status": "healthy",
  "version": "2025.1.0",
  "services": {
    "fastapi": {"status": "up"},
    "qdrant": {"status": "up", "url": "..."},
    "redis": {"status": "up"},
    ...
  }
}
```

---

### GET `/ready`
**Readiness Probe** (Kubernetes)

**No auth required**.

---

## 🤖 Configurar Custom GPT

### 1. Criar Custom GPT no ChatGPT
1. Acesse: https://chatgpt.com/gpts/editor
2. Configure:
   - **Name**: Darwin Scientific Assistant
   - **Description**: AI assistant powered by Darwin Core for scientific analysis
   - **Instructions**: Ver seção abaixo

### 2. Adicionar Actions
Em **Actions**, adicione a OpenAPI schema:

```yaml
openapi: 3.0.0
info:
  title: Darwin Core API
  version: 2025.1.0
servers:
  - url: https://darwin.agourakis.med.br/api/v1
paths:
  /analyze:
    post:
      operationId: analyzeScientific
      summary: Analyze scientific query
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [query]
              properties:
                query:
                  type: string
                domain:
                  type: string
                  default: general
      responses:
        '200':
          description: Analysis result
          
  /rag_query:
    post:
      operationId: queryKnowledge
      summary: Query knowledge base
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [query]
              properties:
                query:
                  type: string
                top_k:
                  type: integer
                  default: 5
      responses:
        '200':
          description: Query results
```

### 3. Autenticação
Em **Authentication**, selecione:
- **Type**: API Key
- **Auth Type**: Bearer
- **Header Name**: Authorization
- **Value**: `Bearer darwin-secure-token`

### 4. Instructions (System Prompt)
```
You are Darwin Scientific Assistant, powered by Darwin Core 2025 - a state-of-the-art AI system for scientific research.

Capabilities:
- RAG++ knowledge retrieval (hybrid search, 8K+ context)
- KEC 3.0 topological analysis
- Multi-domain expertise (biomaterials, medicine, physics, etc)

When answering scientific questions:
1. Use /analyze for comprehensive analysis
2. Use /rag_query for specific knowledge retrieval
3. Cite sources provided by Darwin
4. Maintain scientific rigor
```

---

## 🧪 Testar API

### curl
```bash
# Analyze
curl -X POST https://darwin.agourakis.med.br/api/v1/analyze \
  -H "Authorization: Bearer darwin-secure-token" \
  -H "Content-Type: application/json" \
  -d '{"query":"bone scaffolds"}'

# RAG Query
curl -X POST https://darwin.agourakis.med.br/api/v1/rag_query \
  -H "Authorization: Bearer darwin-secure-token" \
  -d '{"query":"biomaterials","top_k":5}'

# Health (no auth)
curl https://darwin.agourakis.med.br/api/v1/health
```

### Python
```python
import requests

TOKEN = "darwin-secure-token"
BASE_URL = "https://darwin.agourakis.med.br/api/v1"

headers = {"Authorization": f"Bearer {TOKEN}"}

# Analyze
response = requests.post(
    f"{BASE_URL}/analyze",
    headers=headers,
    json={"query": "bone tissue engineering scaffolds"}
)
print(response.json())
```

---

## 📚 OpenAPI Schema

Full schema disponível em:
- **URL**: https://darwin.agourakis.med.br/openapi.json
- **Swagger UI**: https://darwin.agourakis.med.br/docs

---

**Darwin Custom GPT API** - Inteligência científica para ChatGPT 🤖

