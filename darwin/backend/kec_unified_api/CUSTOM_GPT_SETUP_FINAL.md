# 🤖 Custom GPT Setup - Darwin 2025 (FINAL)

**Data:** 2025-10-21  
**OpenAPI:** 3.1.0  
**Base URL:** https://gpt.agourakis.med.br  
**Status:** ✅ Endpoints verificados

---

## 📋 ENDPOINTS REAIS DISPONÍVEIS

### ✅ **System** (Health & Status)
- `GET /health` - System health check
- `GET /rag-local/status` - RAG system status  
- `GET /ultimate/status` - Ultimate RAG status

### 🧠 **RAG++ (Retrieval-Augmented Generation)**
- `POST /rag-local/query` - Query RAG with Qdrant + Ollama
- `POST /ultimate/query` - Advanced RAG (Agentic, Graph, Hippo)

### 💾 **Memory (MCP Integration)**
- `POST /darwinSearchMemory` - Search semantic memory (Qdrant)
- `POST /darwinSaveMemory` - Save to semantic memory

### 🔬 **Complex Systems**
- `POST /complex-systems/network/analyze` - Network analysis
- `POST /complex-systems/information/entropy` - Information theory
- `POST /complex-systems/fractal/analyze` - Fractal analysis

---

## ⚡ SETUP RÁPIDO (3 PASSOS)

### 1️⃣ Criar Custom GPT

```
URL: https://chat.openai.com/gpts/editor

Nome: Darwin Research Assistant

Descrição:
AI research assistant powered by Darwin Meta-Research Brain. 
Access to RAG++, semantic memory (Qdrant), and complex systems analysis.

Instructions:
You are an advanced AI research assistant with access to Darwin Meta-Research Brain.

Capabilities:
- System Health: Use getHealth to check Darwin's status
- RAG Search: Use queryRAGLocal for semantic research queries  
- Memory Search: Use searchMemory to find relevant information
- Save Information: Use saveMemory to store new knowledge
- Advanced RAG: Use queryUltimateRAG for complex queries
- Network Analysis: Use analyzeNetwork for complex systems

When users ask research questions:
1. Check system health if needed (getHealth)
2. Use queryRAGLocal for standard queries
3. Use searchMemory to retrieve stored knowledge
4. Explain results clearly and cite sources

Always be helpful, accurate, and explain what actions you're taking.
```

---

### 2️⃣ Adicionar Action

**Actions → Create new action**

Cole o conteúdo de: **`CUSTOM_GPT_OPENAPI_3.1_COMPLETO.json`**

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Darwin Meta-Research Brain API",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://gpt.agourakis.med.br"
    }
  ],
  "paths": {
    "/health": { ... },
    "/rag-local/query": { ... },
    "/darwinSearchMemory": { ... },
    ...
  }
}
```

**Configurações:**
- Authentication: **None**
- Privacy policy: (deixar vazio)

---

### 3️⃣ Testar

**Perguntas de teste:**

```
1. "Check Darwin's system health"
   ✅ Deve chamar: getHealth
   
2. "Search for information about protein folding"
   ✅ Deve chamar: queryRAGLocal ou searchMemory
   
3. "What is the status of the RAG system?"
   ✅ Deve chamar: getRAGLocalStatus
   
4. "Save this information: Recent advances in AI safety"
   ✅ Deve chamar: saveMemory
```

---

## 📝 OPENAPI SCHEMA COMPLETO

**Arquivo:** `CUSTOM_GPT_OPENAPI_3.1_COMPLETO.json`

### Principais Endpoints:

#### 1. System Health
```yaml
GET /health
  Returns: System status, components (FastAPI, Qdrant, routers)
  
Response:
{
  "status": "healthy",
  "service": "DARWIN Meta-Research Brain",
  "components": {
    "fastapi": "operational",
    "qdrant": "operational",
    "routers_loaded": "19/23"
  }
}
```

#### 2. RAG Local Query
```yaml
POST /rag-local/query
  Body: {
    "query": "What is...",
    "strategy": "hybrid_search|agentic_rag|graph_rag|hippo_rag",
    "max_results": 5
  }
  
Response:
{
  "answer": "...",
  "sources": [...],
  "metadata": {...}
}
```

#### 3. Search Memory
```yaml
POST /darwinSearchMemory
  Body: {
    "query": "protein structure",
    "limit": 5
  }
  
Response:
{
  "results": [...]
}
```

#### 4. Save Memory
```yaml
POST /darwinSaveMemory
  Body: {
    "content": "Information to store",
    "metadata": {...}
  }
```

---

## 🎯 ESTRATÉGIAS RAG DISPONÍVEIS

Quando usar `/rag-local/query`:

1. **`hybrid_search`** (padrão)
   - BM25 + semantic search
   - Rápido e eficiente
   - Melhor para queries diretas

2. **`agentic_rag`**
   - Autonomous reasoning
   - Iterative refinement
   - Melhor para queries complexas

3. **`graph_rag`**
   - Knowledge graph-based
   - Contextual relationships
   - Melhor para queries relacionais

4. **`hippo_rag`**
   - Neurobiological memory
   - Associative recall
   - Melhor para discovery

---

## 🧪 EXEMPLOS DE USO

### Exemplo 1: Health Check
```
User: "Is Darwin operational?"

GPT: [Calls getHealth]
Response: "Darwin is healthy and operational! All components are running:
- FastAPI: Operational
- Qdrant: Operational  
- Routers: 19/23 loaded
System uptime: 3 hours"
```

### Exemplo 2: Research Query
```
User: "What are the latest advances in quantum computing?"

GPT: [Calls queryRAGLocal with strategy="hybrid_search"]
Response: "Based on Darwin's knowledge base:
1. [Source info]
2. [Source info]
..."
```

### Exemplo 3: Memory Search
```
User: "What do we know about protein folding?"

GPT: [Calls searchMemory with query="protein folding"]
Response: "Found 3 relevant memories in Darwin:
1. [Memory 1]
2. [Memory 2]
..."
```

### Exemplo 4: Save Knowledge
```
User: "Remember that AlphaFold3 was released in 2024"

GPT: [Calls saveMemory with content="AlphaFold3 was released in 2024"]
Response: "I've saved that information to Darwin's memory!"
```

---

## 🔧 CONVERSATION STARTERS

Adicione no GPT Builder:

```
- Check Darwin's system health
- Search for information about [topic]
- What is the status of the RAG system?
- Remember this: [information to save]
- Analyze this network structure
```

---

## 📊 COMPONENTES DO SISTEMA

### Vector Database
- **Qdrant** (não ChromaDB!)
- 50x mais rápido
- 6333 (HTTP), 6334 (gRPC)
- Storage: PVC 20GB

### LLM
- **Ollama** (local)
- Models: llama2, mistral, etc.
- Porta: 11434

### RAG Strategies
- Hybrid Search (BM25 + semantic)
- Agentic RAG (autonomous)
- GraphRAG (knowledge graph)
- HippoRAG (neurobiological)

---

## ⚠️ TROUBLESHOOTING

### Action Failed
**Causa:** Endpoint não disponível  
**Solução:**
```bash
curl https://gpt.agourakis.med.br/health
kubectl get pods -n darwin-rag
```

### Invalid Schema
**Causa:** OpenAPI syntax error  
**Solução:** Valide em https://editor.swagger.io/

### Qdrant Unavailable
**Causa:** Pod não rodando  
**Solução:**
```bash
kubectl get pods -n darwin-rag -l app=qdrant
kubectl logs -n darwin-rag -l app=qdrant
```

---

## 📚 ARQUIVOS

| Arquivo | Descrição |
|---------|-----------|
| `CUSTOM_GPT_OPENAPI_3.1_COMPLETO.json` | ✅ Schema completo (USAR ESTE) |
| `CUSTOM_GPT_SETUP_FINAL.md` | Este guia |
| `CORRECAO_QDRANT.txt` | Correções ChromaDB→Qdrant |

---

## ✅ CHECKLIST

Antes de publicar:

- [ ] Schema OpenAPI 3.1.0 copiado
- [ ] Base URL: https://gpt.agourakis.med.br
- [ ] Authentication: None
- [ ] Testado getHealth ✅
- [ ] Testado queryRAGLocal ✅
- [ ] Testado searchMemory ✅
- [ ] Instructions completas
- [ ] Conversation starters adicionados

---

## 🎉 PRONTO!

Seu Custom GPT agora tem acesso a:

✅ System health monitoring  
✅ RAG++ queries (4 strategies)  
✅ Semantic memory (Qdrant)  
✅ Complex systems analysis  
✅ Knowledge saving/retrieval

**URL Base:** https://gpt.agourakis.med.br  
**Docs:** https://gpt.agourakis.med.br/docs  
**Schema:** CUSTOM_GPT_OPENAPI_3.1_COMPLETO.json

---

**Criado:** 2025-10-21  
**Versão:** Final  
**Status:** ✅ Endpoints verificados no código



