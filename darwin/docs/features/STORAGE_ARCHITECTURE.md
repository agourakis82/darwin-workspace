# 🔌 Arquitetura de Storage - Darwin Knowledge Base

## 🎯 **Como Suas Conversas São Guardadas**

---

## 📊 **Diagrama de Fluxo:**

```
┌─────────────────────────────────────────────────────────────┐
│  FONTES (Suas Conversas AI)                                 │
├─────────────────────────────────────────────────────────────┤
│  ChatGPT  │  Claude  │  Grok  │  Gemini  │  PDFs  │  Notes │
└──────┬──────────┬───────┬────────┬──────────┬───────┬───────┘
       │          │       │        │          │       │
       └──────────┴───────┴────────┴──────────┴───────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  CAMADA 1: Import Scripts                                   │
├─────────────────────────────────────────────────────────────┤
│  • import_manual_research.py                                │
│  • ingest_knowledge.py                                      │
│  • Parsers específicos por plataforma                       │
└──────────────────────────┬──────────────────────────────────┘
                           │ (HTTP POST)
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  CAMADA 2: FastAPI Backend (Darwin)                         │
├─────────────────────────────────────────────────────────────┤
│  Router: /api/v1/rag-plus/documents                         │
│  ├─ Recebe: texto/PDF/JSON                                  │
│  └─ Valida: formato, tamanho, metadados                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  CAMADA 3: RAG++ Engine                                     │
├─────────────────────────────────────────────────────────────┤
│  app/services/rag_engine.py                                 │
│  ├─ Chunking (split texto em pedaços)                       │
│  ├─ Embeddings (texto → vetores)                            │
│  │   ├─ OpenAI text-embedding-3 (API)                       │
│  │   └─ SentenceTransformers (local)                        │
│  └─ Metadados (source, date, platform, domain)              │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  CAMADA 4: Vector Database (ChromaDB)                       │
├─────────────────────────────────────────────────────────────┤
│  Container: chromadb (porta 8000)                           │
│  ├─ Collections por domínio:                                │
│  │   ├─ biomaterials_papers                                 │
│  │   ├─ neuroscience_papers                                 │
│  │   ├─ research_notes                                      │
│  │   └─ ai_conversations                                    │
│  ├─ Storage: Vectors (embeddings) + Metadata                │
│  └─ Index: HNSW para busca rápida                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  CAMADA 5: Persistence (Opcional)                           │
├─────────────────────────────────────────────────────────────┤
│  Filesystem Backup:                                         │
│  ~/darwin_knowledge/                                        │
│  ├─ originals/        (textos originais)                    │
│  ├─ chromadb_backup/  (backup vetores)                      │
│  └─ metadata.json     (índice de documentos)                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 **Fluxo de Busca (Quando Você Usa o Darwin):**

```
┌─────────────────────────────────────────────────────────────┐
│  USUÁRIO: Query "optimal scaffold porosity"                 │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  FastAPI: POST /api/v1/rag-plus/search                      │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  RAG++ Engine: Converte query → embedding                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  ChromaDB: Busca vetorial (cosine similarity)               │
│  Retorna: Top-K documentos mais similares                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  RAG++ Engine: Re-ranking + contextualização                │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  RESULTADO: Lista de trechos relevantes + metadata          │
│  ├─ Texto do documento                                      │
│  ├─ Score de similaridade                                   │
│  ├─ Fonte (ChatGPT/Claude/Grok/PDF/etc)                     │
│  ├─ Data                                                    │
│  └─ Domain                                                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔌 **MCP (Model Context Protocol)**

### **O Que É:**
MCP é um protocolo criado pela Anthropic para **integração** entre:
- Aplicações (Darwin)
- LLMs (Claude, GPT-4)
- Ferramentas externas

### **No Darwin:**
MCP **NÃO é usado para storage** das conversas.

**MCP é usado para:**
1. **Exposição de ferramentas** Darwin para Claude Desktop/Code
2. **Context sharing** entre sessões
3. **Tool calling** padronizado

**Localização:**
- `app/mcp/server.py` - MCP server (stub)
- `app/mcp/tools.py` - Ferramentas expostas via MCP
- `app/mcp/resources.py` - Recursos compartilhados

### **Como Funciona (Exemplo):**

```python
# Claude Desktop/Code pode chamar Darwin via MCP:

# 1. Claude pede para buscar conhecimento
mcp_client.call_tool("darwin_search", {
    "query": "scaffold porosity",
    "domain": "biomaterials"
})

# 2. Darwin MCP Server recebe
# 3. Executa busca no ChromaDB
# 4. Retorna resultados para Claude
# 5. Claude usa contexto para responder
```

**Mas o storage real está em ChromaDB, não em MCP!**

---

## 💾 **Storage Layers Detalhadas:**

### **Layer 1: ChromaDB (Vector Store)** 🗄️

**Tecnologia:** ChromaDB (open-source vector database)

**O que guarda:**
```json
{
  "document_id": "uuid-123",
  "embedding": [0.123, -0.456, 0.789, ...],  // 1536 dims
  "text": "Scaffold with 85% porosity shows optimal...",
  "metadata": {
    "source": "chatgpt_conversation",
    "platform": "ChatGPT",
    "date": "2024-01-15",
    "domain": "biomaterials",
    "title": "Scaffold optimization discussion",
    "chunk_index": 0
  }
}
```

**Onde:**
- Container Docker: `chromadb:8000`
- Dados persistidos: Volume Docker ou `/chroma_data`

**Acesso:**
```python
import chromadb
client = chromadb.HttpClient(host="localhost", port=8000)
collection = client.get_collection("ai_conversations")
```

---

### **Layer 2: RAG++ Engine (Processing)** 🧠

**Código:** `app/services/rag_engine.py`

**Processo:**
1. **Input:** Texto bruto (conversa, PDF, note)
2. **Chunking:** Split em pedaços de ~500 tokens
3. **Embedding:** Converte cada chunk → vetor 1536-dim
4. **Metadata:** Adiciona source, date, platform, domain
5. **Store:** Envia para ChromaDB

**Embedding Models Suportados:**
- `text-embedding-3-small` (OpenAI API)
- `all-MiniLM-L6-v2` (local via SentenceTransformers)
- `text-embedding-ada-002` (OpenAI legacy)

**Configuração (.env):**
```bash
EMBEDDING_MODEL=text-embedding-3-small  # OpenAI
# OU
EMBEDDING_MODEL=all-MiniLM-L6-v2       # Local grátis
```

---

### **Layer 3: Filesystem Backup (Opcional)** 📁

**Por quê?**
- Auditoria (ver texto original)
- Disaster recovery (se ChromaDB corromper)
- Compliance (manter cópias brutas)

**Estrutura:**
```
~/darwin_knowledge/
├─ originals/
│  ├─ chatgpt/
│  │  ├─ conv_001.json
│  │  └─ conv_002.json
│  ├─ claude/
│  │  ├─ 2024-01-15_scaffolds.md
│  │  └─ 2024-01-20_neural.md
│  ├─ grok/
│  │  └─ philosophy_chat.txt
│  └─ papers/
│     └─ paper_123.pdf
├─ chromadb_backup/
│  └─ snapshot_2024-01-30.tar.gz
└─ metadata.json
```

**Backup ChromaDB:**
```bash
# Manual
docker exec chromadb tar -czf /backup/chroma_$(date +%Y%m%d).tar.gz /chroma/data

# Automático (cron)
# 0 2 * * * /home/user/darwin/scripts/backup_chromadb.sh
```

---

## 🚀 **Como Tudo se Conecta na Prática:**

### **Exemplo 1: Importar Conversa Grok**

```bash
# 1. Você: Copy-paste conversa Grok para grok_chat.txt
# 2. Rodar script:
python import_manual_research.py grok grok_chat.txt

# O que acontece:
# ├─ Script lê grok_chat.txt
# ├─ POST para /api/v1/rag-plus/documents
# ├─ RAG++ Engine:
# │  ├─ Split em chunks (500 tokens cada)
# │  ├─ Gera embeddings (OpenAI ou local)
# │  └─ Adiciona metadata (source=grok, platform=Grok, date=today)
# └─ ChromaDB:
#    └─ Armazena vetores + texto + metadata
#
# Resultado: Conversa indexada e buscável!
```

### **Exemplo 2: Buscar em TODAS Conversas**

```bash
# Você:
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -d '{"query": "consciousness mechanisms"}'

# O que acontece:
# ├─ RAG++ Engine converte query → embedding
# ├─ ChromaDB busca vetorial:
# │  ├─ Compara com TODOS documentos (ChatGPT, Claude, Grok, Papers)
# │  └─ Retorna Top-10 mais similares
# └─ Resultado inclui:
#    ├─ Trecho do ChatGPT (score: 0.92)
#    ├─ Trecho do Grok (score: 0.89)
#    ├─ Trecho do paper (score: 0.87)
#    └─ ...
```

### **Exemplo 3: Discovery Usa Knowledge Base**

```bash
# Você roda discovery:
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -d '{"objective": "Find optimal scaffold"}'

# Darwin Discovery Engine:
# ├─ Gera hipóteses via Multi-Agent (GPT-4, Claude, Ollama)
# ├─ Para cada hipótese:
# │  ├─ Busca contexto no RAG++ (suas conversas + papers)
# │  ├─ LLMs leem contexto relevante
# │  └─ Refinam hipótese com conhecimento encontrado
# └─ Resultado: Hipóteses informadas por TODO seu histórico!
```

---

## ✅ **Resumo: Onde Tudo Fica Guardado**

| Tipo de Dado | Storage | Tecnologia | Localização |
|-------------|---------|------------|-------------|
| **Embeddings (vetores)** | ChromaDB | Vector DB | Container Docker |
| **Texto original** | ChromaDB + Filesystem | Text + Metadata | ChromaDB + ~/darwin_knowledge/ |
| **Metadados** | ChromaDB | JSON | Embedded com vectors |
| **Backup** | Filesystem | .tar.gz | ~/darwin_knowledge/chromadb_backup/ |
| **MCP Context** | RAM (temporário) | MCP Protocol | Não persistido |

---

## 🔌 **MCP vs. RAG++ Storage:**

| Feature | MCP | RAG++ |
|---------|-----|-------|
| **Purpose** | Tool calling & context sharing | Knowledge storage & retrieval |
| **Persistence** | ❌ Não (session-based) | ✅ Sim (permanente) |
| **Used for** | Claude↔Darwin integration | Conversas, papers, notes |
| **Storage** | RAM (ephemeral) | ChromaDB (persistent) |
| **Query** | Tool calls | Semantic search |

---

## 💡 **Resposta Final:**

**Suas conversas são guardadas via:**

1. ✅ **ChromaDB** (vector database) - storage principal
2. ✅ **RAG++ Engine** (middleware) - processamento
3. ✅ **Filesystem** (opcional) - backup
4. ❌ **MCP** (não usado para storage, só para tool calling)

**MCP é um conector/protocolo, não um sistema de storage!**

---

## 🚀 **Próximo Passo:**

Comece a alimentar sua base agora:

```bash
# 1. Subir Darwin (ChromaDB já vem junto)
cd darwin/backend/kec_unified_api
python -m app.main

# 2. Importar suas conversas
cd darwin/scripts
python import_manual_research.py chatgpt ~/Downloads/conversations.json
python import_manual_research.py grok ~/grok_chat.txt

# 3. Buscar
curl -X POST http://localhost:8091/api/v1/rag-plus/search \
  -d '{"query": "seu primeiro teste"}'
```

**Sua memória digital está pronta!** 🧠💾🚀