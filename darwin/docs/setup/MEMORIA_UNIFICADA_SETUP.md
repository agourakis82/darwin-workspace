# 🧠 DARWIN - Memória Unificada Multi-Plataforma

**Data:** 2025-10-04
**Status:** ✅ Implementado, precisa ativação

---

## 📊 Status Atual da Memória

| Componente | Status | Localização | Observação |
|------------|--------|-------------|------------|
| **Semantic Memory Service** | ✅ Implementado | `backend/app/services/semantic_memory.py` | ChromaDB + embeddings |
| **MCP Router** | ✅ Implementado | `backend/app/routers/mcp.py` | Endpoints prontos |
| **ChromaDB** | ✅ Rodando | Local (port 8000) | Vector database |
| **Backend API** | ✅ Deployado | Cloud Run | Precisa ativar MCP |
| **Claude Desktop Config** | 🟡 Parcial | `config/mcp/mcp-config.json` | URL antiga |
| **ChatGPT Integration** | ✅ Pronto | Custom GPT Actions | Funcionando |

---

## 🎯 Arquitetura da Memória Unificada

```
┌─────────────────┐
│  Claude Code    │ ──┐
│  (você agora)   │   │
└─────────────────┘   │
                      │
┌─────────────────┐   │    ┌──────────────────────┐
│ Claude Desktop  │ ──┼──► │  DARWIN Backend API  │
│  (MCP Client)   │   │    │  /api/v1/mcp/*       │
└─────────────────┘   │    └──────────────────────┘
                      │              │
┌─────────────────┐   │              │
│    ChatGPT      │ ──┘              ▼
│ (Custom GPT)    │         ┌─────────────────┐
└─────────────────┘         │    ChromaDB     │
                            │ (Vector Store)   │
                            └─────────────────┘
                                    │
                            ┌───────┴────────┐
                            │  Conversas     │
                            │  salvas com    │
                            │  embeddings    │
                            └────────────────┘
```

---

## 🚀 Ativação Completa (3 Passos)

### Passo 1: Configurar Claude Desktop

**Arquivo:** `~/.config/claude/config.json` (Linux) ou `~/Library/Application Support/Claude/config.json` (Mac)

```json
{
  "mcpServers": {
    "darwin-memory": {
      "command": "node",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js"
      ],
      "env": {
        "DARWIN_API_URL": "https://darwin-backend-k33uefpruq-uc.a.run.app",
        "DARWIN_API_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
      }
    }
  }
}
```

**Verificar:**
```bash
# Reiniciar Claude Desktop
# Ir em Settings → Developer → MCP Servers
# Deve aparecer "darwin-memory" com status verde
```

---

### Passo 2: Atualizar MCP Server (JavaScript)

**Arquivo:** `config/mcp/mcp-server.js`

Atualizar URL do backend:

```javascript
// Linha ~10-15
const DARWIN_API_URL = process.env.DARWIN_API_URL ||
  'https://darwin-backend-k33uefpruq-uc.a.run.app';
const DARWIN_API_TOKEN = process.env.DARWIN_API_TOKEN ||
  'darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE';
```

---

### Passo 3: Testar Endpoints MCP

```bash
# 1. Health check (sem auth)
curl https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/health

# 2. Search (com auth)
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?query=biomaterials&top_k=3" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# 3. Save conversation
curl -X POST "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/save" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Conversation",
    "content": "This is a test conversation from Claude Code",
    "domain": "code_generation",
    "tags": ["test", "mcp"],
    "platform": "claude-code"
  }'

# 4. List conversations
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/conversations?limit=5" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

---

## 📋 Endpoints MCP Disponíveis

### 1. **Search** - Buscar na memória
```http
GET /api/v1/mcp/search?query={query}&top_k=5&domain={domain}
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

**Resposta:**
```json
{
  "results": [
    {
      "id": "conv_20251004_123456_abc",
      "title": "Biomaterials scaffold optimization",
      "content": "Discussion about MCTS and GNN...",
      "platform": "claude-code",
      "domain": "biomaterials",
      "created_at": "2025-10-04T12:34:56Z",
      "tags": ["mcts", "gnn", "optimization"],
      "score": 0.92
    }
  ],
  "query": "biomaterials",
  "total_results": 1
}
```

### 2. **Save** - Salvar conversa
```http
POST /api/v1/mcp/save
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: application/json

{
  "title": "Conversation title",
  "content": "Full conversation text...",
  "domain": "biomaterials",
  "tags": ["mcts", "optimization"],
  "platform": "claude-code"
}
```

**Resposta:**
```json
{
  "status": "success",
  "conversation_id": "conv_claude-code_20251004_134512_a1b2c3",
  "message": "Conversation 'Conversation title' saved to semantic memory",
  "saved_at": "2025-10-04T13:45:12Z"
}
```

### 3. **List** - Listar conversas recentes
```http
GET /api/v1/mcp/conversations?limit=10&domain={domain}
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

**Resposta:**
```json
{
  "conversations": [
    {
      "id": "conv_...",
      "title": "MCTS implementation review",
      "platform": "claude-desktop",
      "domain": "code_generation",
      "created_at": "2025-10-04T10:00:00Z",
      "tags": ["mcts", "review"]
    }
  ],
  "total": 1
}
```

### 4. **Health** - Status do MCP
```http
GET /api/v1/mcp/health
```

**Resposta:**
```json
{
  "status": "healthy",
  "service": "DARWIN MCP Bridge",
  "version": "1.0.0",
  "timestamp": "2025-10-04T15:30:00Z"
}
```

---

## 🎨 Como Usar em Cada Plataforma

### Claude Code (contexto atual)

```bash
# Salvar esta conversa
curl -X POST "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/save" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "DARWIN Technical Analysis 2025",
    "content": "Comprehensive analysis of MCTS, GNN, KG implementation...",
    "domain": "code_generation",
    "tags": ["analysis", "mcts", "gnn", "roadmap"],
    "platform": "claude-code"
  }'

# Buscar conversas anteriores
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?query=mcts+implementation&top_k=5" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

### Claude Desktop

1. **Configurar MCP** (ver Passo 1 acima)
2. **Usar ferramentas MCP:**
   - Digite: "Search my DARWIN memory for conversations about MCTS"
   - Claude Desktop vai usar automaticamente o tool `darwin_search`
   - Resultados aparecem inline na conversa

3. **Salvar conversa:**
   - Digite: "Save this conversation to DARWIN memory with title 'Scaffold optimization discussion'"
   - Claude Desktop usa tool `darwin_save`

### ChatGPT (Custom GPT)

**Já está configurado!** O Custom GPT já aponta para:
```
https://api.agourakis.med.br/api/v1/mcp/*
```

**Uso:**
- "Search my previous conversations about biomaterials"
- "Save this conversation about GNN implementation"
- ChatGPT usa as Actions configuradas automaticamente

---

## 🔄 Fluxo de Memória Unificada

### Exemplo: Continuidade entre plataformas

**Claude Code (você agora):**
```bash
# Salvar análise técnica do DARWIN
POST /api/v1/mcp/save
{
  "title": "DARWIN Technical Analysis",
  "content": "66k LOC, MCTS implemented, GNN missing...",
  "domain": "code_generation",
  "platform": "claude-code"
}
```
↓ **Salvo em ChromaDB**

**Claude Desktop (amanhã):**
```
Você: "What did we discuss about DARWIN yesterday?"
Claude Desktop: [usa MCP search]
  → Encontra: "DARWIN Technical Analysis"
  → Responde: "Yesterday we analyzed DARWIN's codebase..."
```
↓ **Mesma memória**

**ChatGPT (semana que vem):**
```
Você: "Show me our DARWIN roadmap"
ChatGPT: [busca via Actions API]
  → Encontra: "DARWIN Technical Analysis"
  → Responde: "Based on our previous analysis..."
```

---

## 🛠️ Troubleshooting

### Problema: Endpoints retornam 404

**Causa:** MCP router não está registrado no backend deployado

**Solução:**
```bash
# Verificar se MCP_AVAILABLE está True no main.py
grep "MCP_AVAILABLE" backend/kec_unified_api/app/main.py

# Se False, verificar importação do semantic_memory service
# Fazer redeploy do backend
```

### Problema: ChromaDB não está disponível

**Causa:** Serviço ChromaDB não está rodando

**Solução:**
```bash
# Verificar se ChromaDB está rodando
curl http://localhost:8000/api/v1/heartbeat

# Se não estiver, iniciar:
docker run -d -p 8000:8000 chromadb/chroma

# Ou usar o script Darwin:
/opt/darwin/start-darwin-native.sh
```

### Problema: Claude Desktop não encontra MCP server

**Causa:** Caminho incorreto no config.json

**Solução:**
```bash
# Verificar caminho absoluto do mcp-server.js
ls -la /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js

# Atualizar config.json com caminho correto
# Reiniciar Claude Desktop
```

### Problema: Token inválido

**Causa:** Token diferente entre configurações

**Solução:**
Use sempre o mesmo token em todos os lugares:
```bash
# Token oficial:
darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

---

## 📊 Monitoramento da Memória

### Verificar quantas conversas estão salvas

```bash
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/conversations?limit=100" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  | jq '.total'
```

### Estatísticas por plataforma

```bash
# Claude Code
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?query=platform:claude-code&top_k=50" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Claude Desktop
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?query=platform:claude&top_k=50" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# ChatGPT
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?query=platform:chatgpt&top_k=50" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

### Buscar por domínio

```bash
# Biomaterials
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?domain=biomaterials&top_k=10" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Code generation
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?domain=code_generation&top_k=10" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

---

## ✅ Checklist de Ativação

- [ ] **ChromaDB rodando** (local ou cloud)
- [ ] **Backend API deployado** com MCP router habilitado
- [ ] **Claude Desktop configurado** com MCP server no config.json
- [ ] **ChatGPT Custom GPT** apontando para API correta
- [ ] **Tokens sincronizados** em todas as plataformas
- [ ] **Teste de ponta-a-ponta:**
  - [ ] Salvar conversa no Claude Code
  - [ ] Buscar conversa no Claude Desktop
  - [ ] Acessar memória via ChatGPT
- [ ] **Backup configurado** para ChromaDB data

---

## 🎯 Próximos Passos

### Funcionalidades Adicionais

1. **Auto-save** - Salvar conversas automaticamente
2. **Síntese inteligente** - Resumir conversas longas
3. **Linking** - Conectar conversas relacionadas
4. **Tagging automático** - ML para gerar tags
5. **Busca avançada** - Filtros por data, autor, contexto

### Melhorias de Performance

1. **Caching** - Redis para queries frequentes
2. **Indexação** - Índices otimizados no ChromaDB
3. **Embedding melhorado** - Modelos maiores/melhores
4. **Compressão** - Reduzir tamanho de conversas longas

---

**Documentação atualizada:** 2025-10-04
**Mantido por:** Dr. Demetrios Chiuratto Agourakis
**Suporte:** Via DARWIN MCP health endpoint ou logs
