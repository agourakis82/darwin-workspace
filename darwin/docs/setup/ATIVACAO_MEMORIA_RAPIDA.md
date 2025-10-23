# 🚀 Ativação Rápida da Memória Unificada DARWIN

## 🎯 Situação Atual

**Implementado:**
- ✅ MCP Router (`app/routers/mcp.py`)
- ✅ Semantic Memory Service (`app/services/semantic_memory.py`)
- ✅ ChromaDB client

**Problema:**
- ❌ ChromaDB está LOCAL (não no Cloud Run)
- ❌ MCP endpoints retornam 404 no backend deployado

**Causa:**
O backend no Cloud Run não tem acesso ao ChromaDB local (localhost:8000)

---

## ✅ Soluções (3 opções)

### Opção 1: ChromaDB Cloud (RECOMENDADO)

**Deploy ChromaDB no GCP:**

```bash
# 1. Criar Cloud Run para ChromaDB
gcloud run deploy darwin-chromadb \
  --image chromadb/chroma:latest \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --port 8000 \
  --memory 2Gi \
  --min-instances 1 \
  --max-instances 2

# 2. Pegar URL do ChromaDB
CHROMA_URL=$(gcloud run services describe darwin-chromadb --region us-central1 --format 'value(status.url)')

# 3. Atualizar backend env var
gcloud run services update darwin-backend \
  --region us-central1 \
  --set-env-vars CHROMA_URL=$CHROMA_URL
```

**Custo:** ~$15/mês (always-on instance)

---

### Opção 2: Cloud Storage Fallback (RÁPIDO)

**Usar GCS para armazenar conversas:**

```python
# backend/app/services/semantic_memory_gcs.py
from google.cloud import storage

class SemanticMemoryGCS:
    """Fallback usando Google Cloud Storage"""

    def __init__(self):
        self.client = storage.Client()
        self.bucket = self.client.bucket('darwin-memory')

    def save_conversation(self, conv_id, content, metadata):
        """Salva como JSON no GCS"""
        blob = self.bucket.blob(f'conversations/{conv_id}.json')
        blob.upload_from_string(json.dumps({
            'content': content,
            'metadata': metadata
        }))

    def search_conversations(self, query, top_k=5):
        """Busca simples (sem embeddings)"""
        # Lista todos os blobs
        # Filtra por palavra-chave
        # Retorna top_k
        pass
```

**Vantagem:** Funciona imediatamente
**Desvantagem:** Busca menos inteligente (sem embeddings semânticos)

---

### Opção 3: Hybrid (MELHOR)

**Local + Cloud:**

```
Claude Desktop (MCP)
    ↓
ChromaDB Local (http://localhost:8000)
    ↓
Sync periodicamente → GCS Backup

ChatGPT + Cloud Run
    ↓
GCS Storage (fallback mode)
```

---

## 🔥 Ativação IMEDIATA (Opção 3 - Hybrid)

### 1. Configurar Claude Desktop AGORA

```bash
# Arquivo: ~/.config/claude/config.json
{
  "mcpServers": {
    "darwin-local": {
      "command": "node",
      "args": ["/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js"],
      "env": {
        "DARWIN_API_URL": "http://localhost:8091",
        "DARWIN_API_TOKEN": "darwin_local_dev"
      }
    }
  }
}
```

**Requer:** Backend rodando localmente

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main
```

### 2. Atualizar ChatGPT para usar GCS Fallback

**Custom GPT Actions:**

```yaml
servers:
  - url: https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1

paths:
  /mcp/search-gcs:
    get:
      operationId: searchMemoryGCS
      summary: Search in DARWIN memory (GCS fallback)
      parameters:
        - name: query
          in: query
          required: true
          schema:
            type: string
```

### 3. Criar Endpoint GCS Fallback

```python
# backend/app/routers/mcp.py (adicionar)

@router.get("/search-gcs")
async def search_gcs_fallback(
    query: str = Query(...),
    top_k: int = Query(5)
):
    """
    Busca usando GCS (fallback quando ChromaDB não disponível)
    """
    try:
        from google.cloud import storage
        client = storage.Client()
        bucket = client.bucket('darwin-conversations')

        # Lista todos os arquivos
        blobs = bucket.list_blobs(prefix='conversations/')

        results = []
        for blob in blobs:
            content = blob.download_as_text()
            data = json.loads(content)

            # Busca simples por keyword
            if query.lower() in content.lower():
                results.append({
                    'id': blob.name,
                    'title': data.get('title', 'Untitled'),
                    'content': data.get('content', '')[:500],
                    'score': 1.0
                })

        return {
            'results': results[:top_k],
            'query': query,
            'mode': 'gcs-fallback'
        }

    except Exception as e:
        return {'results': [], 'error': str(e)}
```

---

## 📝 Resumo das 3 Configurações

| Plataforma | Backend | Storage | Status |
|------------|---------|---------|--------|
| **Claude Code** | Local (8091) | ChromaDB Local | ✅ Pode usar agora |
| **Claude Desktop** | Local (8091) | ChromaDB Local | 🟡 Precisa backend local rodando |
| **ChatGPT** | Cloud Run | GCS Fallback | 🟡 Precisa criar endpoint GCS |

---

## ⚡ Teste Rápido AGORA

### Teste 1: Salvar Conversa (Claude Code)

```bash
# Certifique-se que backend local está rodando
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main &

# Aguardar inicialização...
sleep 10

# Testar MCP local
curl -X POST "http://localhost:8091/api/v1/mcp/save" \
  -H "Authorization: Bearer darwin_local_dev" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "DARWIN Memory Test",
    "content": "Testing unified memory from Claude Code",
    "domain": "code_generation",
    "tags": ["test", "memory"],
    "platform": "claude-code"
  }'
```

### Teste 2: Buscar Conversa

```bash
curl "http://localhost:8091/api/v1/mcp/search?query=memory&top_k=5" \
  -H "Authorization: Bearer darwin_local_dev"
```

### Teste 3: Listar Conversas

```bash
curl "http://localhost:8091/api/v1/mcp/conversations?limit=10" \
  -H "Authorization: Bearer darwin_local_dev"
```

---

## 🎯 Próximo Passo (Escolha 1)

### A) Usar LOCAL agora (Claude Code + Claude Desktop)

```bash
# 1. Iniciar backend local
cd backend/kec_unified_api
python -m app.main

# 2. Configurar Claude Desktop (config.json acima)
# 3. Reiniciar Claude Desktop
# 4. Testar: "Search my DARWIN memory for conversations about MCTS"
```

**Vantagem:** Funciona imediatamente
**Desvantagem:** Precisa backend local rodando

---

### B) Deploy ChromaDB no Cloud (Produção)

```bash
# Deploy ChromaDB
./deploy-chroma-cloud.sh

# Atualizar backend
gcloud run services update darwin-backend \
  --set-env-vars CHROMA_URL=https://darwin-chromadb-xxx.run.app

# Redeploy backend
gcloud run deploy darwin-backend --source ./backend
```

**Vantagem:** Funciona em qualquer lugar
**Desvantagem:** 1 hora de configuração

---

### C) Criar GCS Fallback (Meio termo)

```bash
# 1. Criar bucket GCS
gsutil mb gs://darwin-conversations

# 2. Adicionar endpoint GCS no mcp.py (código acima)

# 3. Redeploy backend
cd backend
gcloud run deploy darwin-backend --source .

# 4. Testar
curl "https://darwin-backend-xxx.run.app/api/v1/mcp/search-gcs?query=test"
```

**Vantagem:** Balanceamento local/cloud
**Desvantagem:** Busca menos inteligente

---

## 💡 Recomendação

**Para USAR AGORA:**
→ Opção A (Local)

**Para PRODUÇÃO:**
→ Opção B (ChromaDB Cloud)

**Para TESTE RÁPIDO:**
→ Opção C (GCS Fallback)

---

Qual você quer ativar primeiro?
