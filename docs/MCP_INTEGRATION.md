# Darwin MCP Integration Guide

**Model Context Protocol (MCP)** - Integração Darwin com Claude, ChatGPT e outros LLMs.

---

## 📋 O Que é MCP?

MCP (Model Context Protocol) é um protocolo para expor ferramentas (tools) que LLMs podem usar para executar ações, buscar dados e interagir com sistemas externos.

**Darwin MCP Server** expõe 6 tools especializados para análise científica.

---

## 🛠️ Tools Disponíveis

### 1. `darwin_rag_query`
**Query RAG++ com hybrid search**

Busca semântica estado da arte usando:
- Dense vectors (embeddings SOTA: nomic, jina, gte-Qwen2)
- Sparse vectors (BM25)
- Reciprocal Rank Fusion (RRF)
- Qdrant vector database

**Exemplo**:
```json
{
  "tool": "darwin_rag_query",
  "arguments": {
    "query": "What are the latest advances in bone scaffolds?",
    "top_k": 5,
    "domain": "biomaterials",
    "use_hybrid": true
  }
}
```

### 2. `darwin_kec_analysis`
**Análise topológica KEC 3.0**

Computa métricas topológicas de grafos:
- Kinetic analysis
- Entropy computation
- Curvature (Ricci, Ollivier)
- Persistent homology

**Exemplo**:
```json
{
  "tool": "darwin_kec_analysis",
  "arguments": {
    "graph_data": {
      "nodes": [...],
      "edges": [...]
    },
    "metrics": ["all"],
    "use_gpu": true
  }
}
```

### 3. `darwin_eeg_predict`
**Predição EEG com BrainBERT**

Análise de sinais EEG usando transformers.

### 4. `darwin_helio_correlate`
**Correlações heliobiologia**

Analisa correlações entre atividade solar e métricas de saúde.

### 5. `darwin_save_memory`
**Salvar na semantic memory**

Persiste informações no Qdrant para recall futuro.

### 6. `darwin_search_memory`
**Buscar na semantic memory**

Busca semântica em memórias salvas.

---

## 🌐 Endpoints MCP (HTTP)

### GET `/mcp/tools`
Lista todos os tools disponíveis com schemas.

### POST `/mcp/call`
Executa um tool.

**Request**:
```json
{
  "tool": "darwin_rag_query",
  "arguments": {
    "query": "biomaterials",
    "top_k": 5
  }
}
```

**Response**:
```json
{
  "success": true,
  "tool": "darwin_rag_query",
  "result": {
    "query": "biomaterials",
    "results": [...],
    "total_found": 5
  }
}
```

### GET `/mcp/health`
Health check do MCP server.

---

## 🔧 Como Usar

### Via curl
```bash
# Listar tools
curl http://darwin.agourakis.med.br/mcp/tools

# Executar tool
curl -X POST http://darwin.agourakis.med.br/mcp/call \
  -H "Content-Type: application/json" \
  -d '{"tool":"darwin_rag_query","arguments":{"query":"scaffolds"}}'
```

### Via Python
```python
import requests

# Call MCP tool
response = requests.post(
    "http://darwin.agourakis.med.br/mcp/call",
    json={
        "tool": "darwin_rag_query",
        "arguments": {
            "query": "bone tissue engineering",
            "top_k": 10,
            "use_hybrid": True
        }
    }
)

result = response.json()
print(result["result"])
```

### Via Claude Desktop
Adicione no `~/.config/Claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "darwin": {
      "url": "http://darwin.agourakis.med.br/mcp",
      "transport": "http"
    }
  }
}
```

---

## 📚 Schemas Completos

Ver `darwin-core/app/api/mcp_tools.py` para schemas detalhados de cada tool.

---

**Darwin MCP** - Poderosas ferramentas científicas para LLMs 🧠

