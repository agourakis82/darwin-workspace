# 💬 Salvando Conversas no DARWIN

**Data:** 2025-09-30
**Status:** ✅ Configurado e Funcionando

---

## 🎯 **O Que Foi Criado**

Sistema completo para salvar conversas de IA (Claude Code, ChatGPT, etc) no DARWIN e indexá-las no RAG++ para busca semântica futura.

### **Arquivos Criados:**

1. **`backend/.../routers/conversations.py`** - Endpoint REST API
2. **`scripts/save_conversation.py`** - Script CLI para importação
3. **`GUIA_CLAUDE_CODE_MCP.md`** - Guia de uso MCP
4. **`CONVERSAS_NO_DARWIN.md`** - Este guia

---

## 📡 **API Endpoints**

### **1. Salvar Conversa**

```bash
POST /api/v1/conversations/save
```

**Payload:**
```json
{
  "messages": [
    {"role": "user", "content": "What is scaffold porosity?"},
    {"role": "assistant", "content": "Scaffold porosity is..."}
  ],
  "title": "Discussion about scaffold porosity",
  "domain": "biomaterials",
  "tags": ["scaffold", "porosity", "tissue-engineering"]
}
```

**Response:**
```json
{
  "conversation_id": "conv_20250930_212624_eff883195a39",
  "indexed": true,
  "chunks_created": 3,
  "message": "Conversation saved and indexed with 3 chunks"
}
```

**Exemplo curl:**
```bash
curl -X POST http://localhost:8091/api/v1/conversations/save \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "What is porosity?"},
      {"role": "assistant", "content": "Porosity is..."}
    ],
    "domain": "biomaterials",
    "tags": ["porosity"]
  }'
```

---

### **2. Buscar Conversas (Semantic Search)**

```bash
POST /api/v1/conversations/search
```

**Payload:**
```json
{
  "query": "How to optimize scaffold porosity?",
  "domain": "biomaterials",
  "limit": 5
}
```

**Response:**
```json
{
  "query": "How to optimize scaffold porosity?",
  "results_count": 3,
  "results": [
    {
      "conversation_id": "conv_20250930_212624_abc123",
      "distance": 0.23,
      "metadata": {
        "title": "Discussion about scaffold porosity",
        "domain": "biomaterials",
        "tags": "scaffold,porosity"
      },
      "preview": "USER: What is scaffold porosity?..."
    }
  ]
}
```

---

### **3. Listar Conversas**

```bash
GET /api/v1/conversations/?domain=biomaterials&limit=20
```

**Filtros:**
- `domain` - Filtrar por domínio
- `tag` - Filtrar por tag
- `limit` - Número máximo de resultados (padrão: 20)

---

### **4. Obter Conversa Específica**

```bash
GET /api/v1/conversations/{conversation_id}
```

---

### **5. Deletar Conversa**

```bash
DELETE /api/v1/conversations/{conversation_id}
```

---

### **6. Estatísticas**

```bash
GET /api/v1/conversations/stats/summary
```

**Response:**
```json
{
  "total_conversations": 42,
  "indexed_conversations": 40,
  "domains": {
    "biomaterials": 25,
    "neuroscience": 10,
    "philosophy": 7
  },
  "top_tags": [
    ["scaffold", 15],
    ["porosity", 12],
    ["tissue-engineering", 10]
  ]
}
```

---

## 🛠️ **Script CLI**

### **Importar de arquivo Markdown**

```bash
python scripts/save_conversation.py import conversation.md biomaterials "porosity,scaffold"
```

**Formato do arquivo:**
```markdown
# User
What is scaffold porosity?

# Assistant
Scaffold porosity refers to...

# User
How do I optimize it?

# Assistant
To optimize porosity...
```

---

### **Salvar via JSON**

```bash
python scripts/save_conversation.py save "My Title" "biomaterials" "tag1,tag2"
```

Depois cola o JSON:
```json
[
  {"role": "user", "content": "..."},
  {"role": "assistant", "content": "..."}
]
```

---

### **Buscar conversas**

```bash
python scripts/save_conversation.py search "scaffold porosity" biomaterials
```

---

### **Listar conversas**

```bash
python scripts/save_conversation.py list biomaterials
```

---

### **Ver estatísticas**

```bash
python scripts/save_conversation.py stats
```

---

## 🤖 **Automação com Claude Code**

Esta conversa pode ser salva automaticamente no DARWIN!

### **Opção 1: Manual via API**

```bash
# Exportar esta conversa e salvar
curl -X POST http://localhost:8091/api/v1/conversations/save \
  -H "Content-Type: application/json" \
  -d @this_conversation.json
```

### **Opção 2: Via MCP Tool**

Futuramente, posso criar um MCP tool `darwin_save_conversation` que salva automaticamente:

```python
# Em darwin-mcp-server.py
{
  "name": "darwin_save_conversation",
  "description": "Save current Claude Code conversation to DARWIN knowledge base",
  "input_schema": {
    "type": "object",
    "properties": {
      "title": {"type": "string"},
      "domain": {"type": "string"},
      "tags": {"type": "array", "items": {"type": "string"}}
    }
  }
}
```

---

## 💡 **Como Funciona**

### **1. Salvamento**

1. Conversa recebida via POST
2. Gera ID único: `conv_{timestamp}_{hash}`
3. Salva em memória (ou Redis/PostgreSQL)
4. **Indexa no RAG++:**
   - Cria embedding com Vertex AI
   - Armazena no ChromaDB
   - Divide em chunks de 3 mensagens

### **2. Busca Semântica**

1. Query recebida
2. Gera embedding da query com Vertex AI
3. Busca no ChromaDB por similaridade vetorial
4. Retorna conversas mais relevantes

### **3. Organização**

- **Domínios:** biomaterials, neuroscience, philosophy, etc
- **Tags:** Múltiplas tags por conversa
- **Chunks:** Grupos de 3 mensagens para melhor retrieval
- **Metadata:** Título, timestamps, contagem de mensagens

---

## 🎯 **Use Cases**

### **1. Knowledge Base Pessoal**

Salvar todas as conversas sobre um projeto:
```bash
curl -X POST .../save -d '{
  "messages": [...],
  "domain": "darwin-development",
  "tags": ["bug-fix", "rag++", "vertex-ai"]
}'
```

### **2. Research History**

Buscar conversas anteriores sobre um tópico:
```bash
curl -X POST .../search -d '{
  "query": "How did we fix the Vertex AI initialization?",
  "domain": "darwin-development"
}'
```

### **3. Documentation**

Conversas viram documentação searchable:
```bash
# Todas as conversas sobre RAG++
curl ".../conversations/?tag=rag++"
```

### **4. Training Data**

Exportar conversas para treinar modelos:
```bash
# Get all biomaterials conversations
curl ".../conversations/?domain=biomaterials&limit=1000"
```

---

## 📊 **Exemplos de Domínios**

```python
domains = [
    "biomaterials",
    "neuroscience",
    "philosophy",
    "quantum-mechanics",
    "clinical-psychiatry",
    "tissue-engineering",
    "darwin-development",  # Conversas sobre desenvolvimento do DARWIN
    "general"
]
```

---

## 🔧 **Próximas Melhorias**

### **1. Persistência**

Substituir `_conversations_store` dict por:
- Redis (cache rápido)
- PostgreSQL (persistência)

### **2. Auto-save no Claude Code**

Criar hook para salvar automaticamente:
```python
# Ao final de cada conversa
save_to_darwin(conversation, domain="auto-detected")
```

###  **3. RAG++ Integration Completa**

Quando ChromaDB client estiver disponível:
- Indexação automática
- Busca semântica full
- Re-ranking de resultados

### **4. Analytics**

Dashboard para visualizar:
- Conversas por domínio
- Tags mais usadas
- Timeline de conversas
- Network graph de tópicos relacionados

---

## ✅ **Status Atual**

| Feature | Status |
|---------|--------|
| Endpoint `/save` | ✅ Funcionando |
| Endpoint `/search` | ⚠️ Precisa ChromaDB client |
| Endpoint `/list` | ✅ Funcionando |
| Endpoint `/get` | ✅ Funcionando |
| Endpoint `/delete` | ⚠️ Precisa ChromaDB client |
| Endpoint `/stats` | ✅ Funcionando |
| Script CLI | ✅ Funcionando |
| RAG++ Indexing | ⚠️ Aguardando ChromaDB |
| Semantic Search | ⚠️ Aguardando Vertex AI + ChromaDB |

---

## 🚀 **Começando**

### **Teste Rápido:**

```bash
# 1. Backend deve estar rodando
curl http://localhost:8091/health

# 2. Salvar uma conversa teste
curl -X POST http://localhost:8091/api/v1/conversations/save \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Teste"},
      {"role": "assistant", "content": "Resposta teste"}
    ],
    "domain": "general"
  }'

# 3. Listar conversas
curl http://localhost:8091/api/v1/conversations/

# 4. Ver estatísticas
curl http://localhost:8091/api/v1/conversations/stats/summary
```

---

## 📚 **Documentação Relacionada**

- `GUIA_CLAUDE_CODE_MCP.md` - Como usar DARWIN no Claude Code
- `INTEGRACAO_CLAUDE_CHATGPT.md` - Integrações com AIs
- `backend/routers/conversations.py` - Código do endpoint
- `scripts/save_conversation.py` - Script CLI

---

**Criado por:** Claude Code
**Data:** 2025-09-30
**Status:** ✅ Sistema funcionando, aguardando ChromaDB para busca semântica completa
