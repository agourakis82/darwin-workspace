# 🧠 DARWIN Semantic Memory System

**Status:** ✅ Implemented
**Version:** 1.0.0
**Date:** 2025-10-01

---

## 📋 Overview

O **Semantic Memory System** é o sistema de memória persistente e semântica do DARWIN, permitindo:

- ✅ **Multi-plataforma**: Suporte para ChatGPT, Claude, Gemini, Copilot, e outros
- ✅ **Busca semântica**: Vector search via ChromaDB
- ✅ **Metadados ricos**: Domínios, tags, plataformas, datas
- ✅ **Integração MCP**: Claude Desktop e VS Code
- ✅ **Integração Custom GPT**: ChatGPT Actions
- ✅ **Memória contínua**: Conversas acessíveis entre todas as AIs

---

## 🏗️ Arquitetura

### **Componentes**

1. **SemanticMemoryService** (`app/services/semantic_memory.py`)
   - Gerenciamento central de memória
   - Interface unificada para save/search/list
   - Integração com ChromaDB

2. **MCP Router** (`app/routers/mcp.py`)
   - Endpoints para Claude Desktop/VS Code
   - GET `/api/v1/mcp/search` - Buscar conversas
   - POST `/api/v1/mcp/save` - Salvar conversa
   - GET `/api/v1/mcp/conversations` - Listar conversas

3. **Custom GPT Router** (`app/routers/custom_gpt.py`)
   - Endpoints para ChatGPT Custom GPT
   - POST `/api/v1/custom-gpt/search` - Buscar conhecimento
   - POST `/api/v1/custom-gpt/conversation-history` - Histórico por tópico

4. **ChromaDB Client** (`app/services/chroma_client.py`)
   - Wrapper para ChromaDB HTTP API
   - Gerenciamento de collections
   - Vector operations

5. **Migration Script** (`scripts/migrate_conversations_to_semantic_memory.py`)
   - Migração de conversas existentes
   - Suporte para múltiplas fontes
   - Dry-run mode

---

## 🚀 Uso Rápido

### **1. Salvar uma Conversa (via MCP)**

```bash
curl -X POST "http://localhost:8091/api/v1/mcp/save" \
  -H "Authorization: Bearer darwin_YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Discussion about Neural Networks",
    "content": "USER: Explain backpropagation\nASSISTANT: Backpropagation is...",
    "domain": "research",
    "tags": ["neural networks", "deep learning"],
    "platform": "claude"
  }'
```

### **2. Buscar Conversas (via MCP)**

```bash
curl -X GET "http://localhost:8091/api/v1/mcp/search?query=neural+networks&top_k=5" \
  -H "Authorization: Bearer darwin_YOUR_TOKEN"
```

### **3. Buscar via Custom GPT**

```bash
curl -X POST "https://api.agourakis.med.br/api/v1/custom-gpt/search" \
  -H "Authorization: Bearer darwin_YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "biomaterials scaffold porosity",
    "top_k": 5
  }'
```

### **4. Migrar Conversas Existentes**

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin

# Dry run (não salva, apenas simula)
python3 scripts/migrate_conversations_to_semantic_memory.py sample --dry-run

# Migração real
python3 scripts/migrate_conversations_to_semantic_memory.py sample

# Migrar de arquivo JSON
python3 scripts/migrate_conversations_to_semantic_memory.py /path/to/conversations.json
```

---

## 📊 Data Models

### **Platform**
```python
class Platform(Enum):
    CHATGPT = "chatgpt"
    CLAUDE = "claude"
    CLAUDE_CODE = "claude-code"
    GEMINI = "gemini"
    COPILOT = "copilot"
    OTHER = "other"
```

### **Domain**
```python
class Domain(Enum):
    BIOMATERIALS = "biomaterials"
    NEUROSCIENCE = "neuroscience"
    CODE_GENERATION = "code_generation"
    RESEARCH = "research"
    PHILOSOPHY = "philosophy"
    QUANTUM = "quantum"
    GENERAL = "general"
```

### **ConversationMetadata**
```python
{
    "conversation_id": "conv_chatgpt_20250101_abc123",
    "title": "Understanding Consciousness",
    "platform": "chatgpt",
    "domain": "neuroscience",
    "tags": ["consciousness", "philosophy of mind"],
    "created_at": "2025-01-01T10:30:00Z",
    "message_count": 8,
    "user_id": "user123"
}
```

---

## 🔌 Integrações

### **Claude Desktop (MCP)**

1. Editar `~/.config/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "darwin": {
      "command": "node",
      "args": ["/path/to/darwin/config/mcp/mcp-server.js"],
      "env": {
        "DARWIN_API_URL": "https://api.agourakis.med.br",
        "DARWIN_API_KEY": "darwin_YOUR_TOKEN"
      }
    }
  }
}
```

2. Reiniciar Claude Desktop

3. Usar no chat:
   - "Search for conversations about biomaterials"
   - "Save this conversation with tags: scaffold, porosity"

### **Custom GPT (ChatGPT)**

1. Criar Custom GPT: https://chat.openai.com/gpts/editor

2. Adicionar Action com schema:

```json
{
  "openapi": "3.1.0",
  "info": {"title": "DARWIN API", "version": "1.0.0"},
  "servers": [{"url": "https://api.agourakis.med.br/api/v1"}],
  "paths": {
    "/custom-gpt/search": {
      "post": {
        "operationId": "searchContext",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "query": {"type": "string"},
                  "top_k": {"type": "integer", "default": 5}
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

3. Configurar Authentication:
   - Type: API Key
   - Header: `Authorization`
   - Value: `Bearer darwin_YOUR_TOKEN`

---

## 🧪 Testing

### **Teste de Migração (Dry Run)**

```bash
python3 scripts/migrate_conversations_to_semantic_memory.py sample --dry-run
```

### **Teste de MCP Endpoints**

```bash
./darwin/test-mcp-integration.sh
```

### **Teste de Custom GPT Endpoints**

```bash
./darwin/test-custom-gpt.sh
```

---

## 🔧 Configuração

### **ChromaDB**

O sistema requer ChromaDB rodando:

```bash
docker run -d --name chromadb -p 8000:8000 chromadb/chroma:latest
```

Ou via docker-compose (já incluído no DARWIN):

```bash
cd darwin/infra/compose/local
docker-compose up chromadb -d
```

### **Environment Variables**

```bash
# Backend
CHROMA_HOST=localhost
CHROMA_PORT=8000

# MCP Server
DARWIN_API_URL=https://api.agourakis.med.br
DARWIN_API_KEY=darwin_YOUR_TOKEN
```

---

## 📈 Performance

### **Capacidade**

- **Vector storage**: Ilimitado (ChromaDB escalável)
- **Search latency**: ~50-200ms para 10k documentos
- **Throughput**: ~100 req/s (depende de ChromaDB)

### **Otimizações**

- ✅ Singleton service instance
- ✅ Connection pooling
- ✅ Lazy initialization
- ✅ Fallback para RAG engine quando necessário

---

## 🐛 Troubleshooting

### **"Semantic memory not available"**

```bash
# Verificar se ChromaDB está rodando
curl http://localhost:8000/api/v1/heartbeat

# Reiniciar ChromaDB
docker restart chromadb
```

### **"Failed to initialize"**

```bash
# Verificar logs
tail -f /opt/darwin/logs/backend/stderr.log

# Reinstalar ChromaDB client
pip install chromadb --upgrade
```

### **"No results found"**

Certifique-se de que há conversas salvas:

```bash
python3 scripts/migrate_conversations_to_semantic_memory.py sample
```

---

## 🔄 Migration from Old System

O DARWIN tinha um sistema de conversas anterior. Para migrar:

```bash
# 1. Backup do sistema antigo (se existir)
python3 scripts/backup_old_conversations.py

# 2. Migrar conversas de exemplo
python3 scripts/migrate_conversations_to_semantic_memory.py sample

# 3. Migrar de Supabase (quando implementado)
python3 scripts/migrate_conversations_to_semantic_memory.py supabase

# 4. Verificar migração
curl "http://localhost:8091/api/v1/mcp/conversations?limit=20" \
  -H "Authorization: Bearer darwin_YOUR_TOKEN"
```

---

## 📚 API Reference

### **SemanticMemoryService**

#### `save_conversation(conversation_id, content, metadata) -> (success, message)`
Salva uma conversa na memória semântica.

#### `search_conversations(query: SearchQuery) -> List[SearchResult]`
Busca conversas semanticamente.

#### `list_recent_conversations(limit, domain, platform) -> List[Dict]`
Lista conversas recentes.

#### `get_conversation(conversation_id) -> Optional[Dict]`
Recupera uma conversa específica.

#### `delete_conversation(conversation_id) -> bool`
Deleta uma conversa.

#### `get_stats() -> Dict`
Retorna estatísticas da memória.

---

## 🎯 Roadmap

### **v1.1 (Próxima versão)**
- [ ] Suporte a embeddings customizados (Vertex AI)
- [ ] Clustering de conversas similares
- [ ] Summary automático de conversas
- [ ] Export para Markdown/PDF

### **v1.2 (Futuro)**
- [ ] Integração com Notion/Obsidian
- [ ] Graph visualization de conhecimento
- [ ] Recommendations de conversas relacionadas
- [ ] Multi-user support

---

## 📝 Changelog

### **v1.0.0 (2025-10-01)**
- ✅ Semantic Memory Service implementado
- ✅ Integração MCP completa
- ✅ Integração Custom GPT completa
- ✅ Migration script funcional
- ✅ Suporte multi-plataforma
- ✅ ChromaDB integration
- ✅ Documentação completa

---

## 🤝 Contributing

Para contribuir com melhorias:

1. Adicionar novos domínios em `semantic_memory.Domain`
2. Adicionar novas plataformas em `semantic_memory.Platform`
3. Estender filtros de busca
4. Melhorar embeddings

---

## 📧 Support

- **Issues**: GitHub Issues
- **Email**: agourakis@med.br
- **Docs**: `/darwin/docs/`

---

**Developed with ❤️ by DARWIN Team**
*Powered by ChromaDB, FastAPI, and Claude Code*
