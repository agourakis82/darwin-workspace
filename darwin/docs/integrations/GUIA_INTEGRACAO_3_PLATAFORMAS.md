# 🚀 Guia de Integração - Memória Unificada DARWIN (3 Plataformas)

**Data:** 2025-10-04
**Status:** ✅ Testado e Funcionando

---

## 📋 Índice

1. [Claude Code (Este Terminal)](#1-claude-code)
2. [Claude Desktop](#2-claude-desktop)
3. [ChatGPT (Custom GPT)](#3-chatgpt)
4. [Teste Cross-Platform](#4-teste-cross-platform)

---

## 1. Claude Code

### ✅ Status: FUNCIONANDO

### 🎯 Como Usar

#### Salvar Conversa

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin

# Uso básico
./scripts/save_conversation.sh "Título" "Conteúdo" tag1 tag2 tag3

# Exemplo prático
./scripts/save_conversation.sh \
  "Implementação da Memória Unificada" \
  "Hoje implementamos a memória cross-platform do DARWIN com GCS fallback" \
  memoria darwin codigo
```

**Resposta:**
```
✅ Conversa salva com sucesso!
ID: conv_claude-code_20251004_120033_66a61b65145c

Agora você pode buscar esta conversa em:
  • Claude Code (este terminal)
  • Claude Desktop (após configurar MCP)
  • ChatGPT (após configurar Actions)
```

#### Buscar Conversas

```bash
# Buscar por palavra-chave
./scripts/search_memory.sh "integração"

# Buscar com limite de resultados
./scripts/search_memory.sh "memoria" 10
```

**Resposta:**
```
🔍 Buscando na memória DARWIN...
Query: integração
Top K: 5

✅ Encontradas 1 conversa(s):

────────────────────────────────────────────────────────────
📝 Conversa 1: Teste de Integração Claude Code
ID: conv_claude-code_20251004_120033_66a61b65145c
Platform: claude-code | Domain: code_generation
Score: 0.80
Tags: teste, integracao, memoria

Conteúdo (preview):
Esta conversa está sendo salva automaticamente...
────────────────────────────────────────────────────────────
```

#### API Direta (cURL)

Se preferir usar cURL diretamente:

```bash
# Salvar
curl -X POST https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/save-gcs \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Minha Conversa",
    "content": "Conteúdo aqui...",
    "domain": "code_generation",
    "platform": "claude-code",
    "tags": ["tag1", "tag2"]
  }'

# Buscar
curl "https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/search-gcs?query=memoria" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Listar
curl "https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/conversations-gcs?limit=10" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

---

## 2. Claude Desktop

### 🟡 Status: Configuração Manual Necessária

### 📝 Passo 1: Copiar Configuração

```bash
# Linux
mkdir -p ~/.config/claude
cp /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/claude-desktop-config.json ~/.config/claude/config.json

# macOS
mkdir -p ~/Library/Application\ Support/Claude
cp /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/claude-desktop-config.json ~/Library/Application\ Support/Claude/config.json
```

### 📝 Passo 2: Verificar Configuração

Edite `~/.config/claude/config.json` (ou Mac equivalente):

```json
{
  "mcpServers": {
    "darwin-memory": {
      "command": "node",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js"
      ],
      "env": {
        "DARWIN_API_URL": "https://darwin-backend-862291807500.us-central1.run.app",
        "DARWIN_API_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE",
        "DEBUG": "false",
        "LOG_LEVEL": "info"
      }
    }
  }
}
```

**⚠️ IMPORTANTE:** Ajuste o caminho absoluto do `mcp-server.js` se necessário!

### 📝 Passo 3: Verificar Node.js

```bash
# Verificar se Node.js está instalado
node --version

# Se não estiver, instalar:
# Ubuntu/Debian
sudo apt install nodejs npm

# macOS
brew install node
```

### 📝 Passo 4: Reiniciar Claude Desktop

1. Feche completamente o Claude Desktop
2. Abra novamente
3. Verifique em Settings → Developer → MCP Servers
4. Deve aparecer "darwin-memory" com status verde ✅

### 🎯 Como Usar no Claude Desktop

Depois de configurado, você pode usar naturalmente:

**Buscar:**
```
"Search my DARWIN memory for conversations about memoria"
"Find what we discussed about integration"
```

**Salvar:**
```
"Save this conversation to DARWIN with title 'Planning Session'"
```

**Listar:**
```
"List my recent DARWIN conversations"
"Show me conversations about biomaterials"
```

Claude Desktop irá automaticamente usar as ferramentas MCP!

---

## 3. ChatGPT (Custom GPT)

### 🟡 Status: Configuração Manual Necessária

### 📝 Passo 1: Criar Custom GPT

1. Vá para: https://chat.openai.com/gpts/editor
2. Clique em "Create a GPT"
3. Nome: **DARWIN Memory**
4. Descrição:
```
Your unified conversation memory across all AI platforms.
Search, save, and retrieve conversations from Claude Code, Claude Desktop, and ChatGPT.
```

### 📝 Passo 2: Configurar Actions

Na aba "Configure" → "Actions":

1. Clique em "Create new action"
2. **Import from file:** Selecione `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/chatgpt-openapi.yaml`

**OU copie manualmente:**

```yaml
openapi: 3.1.0
info:
  title: DARWIN Memory API
  version: 1.0.0

servers:
  - url: https://darwin-backend-862291807500.us-central1.run.app/api/v1

paths:
  /mcp/search-gcs:
    get:
      operationId: searchDarwinMemory
      summary: Search conversations in DARWIN memory
      parameters:
        - name: query
          in: query
          required: true
          schema:
            type: string
        - name: top_k
          in: query
          schema:
            type: integer
            default: 5
      security:
        - BearerAuth: []

  /mcp/save-gcs:
    post:
      operationId: saveToDarwinMemory
      summary: Save conversation to DARWIN
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [title, content]
              properties:
                title:
                  type: string
                content:
                  type: string
                domain:
                  type: string
                  default: "general"
                platform:
                  type: string
                  default: "chatgpt"
                tags:
                  type: array
                  items:
                    type: string
      security:
        - BearerAuth: []

  /mcp/conversations-gcs:
    get:
      operationId: listDarwinConversations
      summary: List recent conversations
      parameters:
        - name: limit
          in: query
          schema:
            type: integer
            default: 10
      security:
        - BearerAuth: []

components:
  securitySchemes:
    BearerAuth:
      type: http
      scheme: bearer
```

### 📝 Passo 3: Configurar Autenticação

Em "Authentication":

1. **Authentication Type:** API Key
2. **Auth Type:** Bearer
3. **API Key:** `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`

### 📝 Passo 4: Instruções do GPT

Na aba "Configure" → "Instructions":

```
You are DARWIN Memory, a unified conversation memory system.

**Your capabilities:**
- Search through all saved conversations across platforms (Claude Code, Claude Desktop, ChatGPT)
- Save new conversations for future reference
- List recent conversations with filters

**How to help users:**

When user asks to search memory:
- Use searchDarwinMemory with their query
- Present results clearly with titles, platforms, and content previews
- Mention the score to indicate relevance

When user asks to save current conversation:
- Use saveToDarwinMemory with a descriptive title
- Extract key topics as tags
- Confirm successful save with conversation ID

When user asks to list conversations:
- Use listDarwinConversations with appropriate filters
- Show recent conversations organized by date
- Allow filtering by domain or platform

**Important:**
- Always mention which platform the conversation was saved from
- Explain that saved conversations are searchable across all platforms
- Be proactive in suggesting relevant past conversations when discussing topics
```

### 📝 Passo 5: Testar

1. Clique em "Save" no GPT Editor
2. No chat, teste:

```
"Search my memory for conversations about memoria"
"Save this conversation with title 'ChatGPT Integration Test'"
"List my recent conversations"
```

### 🎯 Como Usar no ChatGPT

Depois de configurado:

**Buscar:**
```
"What did we discuss about integration?"
"Search my memory for biomaterials conversations"
```

**Salvar:**
```
"Save this conversation about machine learning"
"Remember this discussion for later"
```

**Listar:**
```
"Show me my recent conversations"
"List conversations from Claude Code"
```

---

## 4. Teste Cross-Platform

### 🧪 Cenário Completo: Claude Code → Claude Desktop → ChatGPT

#### Passo 1: Salvar no Claude Code

```bash
./scripts/save_conversation.sh \
  "Teste Cross-Platform Completo" \
  "Esta conversa foi salva no Claude Code e deve aparecer em todas as plataformas: Claude Desktop e ChatGPT" \
  cross-platform teste memoria
```

#### Passo 2: Buscar no Claude Desktop

No Claude Desktop, digite:
```
"Search my DARWIN memory for 'cross-platform'"
```

**Resultado esperado:**
- Claude Desktop encontra a conversa
- Mostra título, conteúdo, tags
- Indica que foi salva do "claude-code"

#### Passo 3: Listar no ChatGPT

No ChatGPT (Custom GPT DARWIN Memory):
```
"List my recent conversations"
```

**Resultado esperado:**
- ChatGPT lista todas as conversas
- Inclui a conversa salva no Claude Code
- Mostra todas as plataformas de origem

#### Passo 4: Salvar no ChatGPT

No ChatGPT:
```
"Save this conversation with title 'Response from ChatGPT'"
```

#### Passo 5: Buscar no Claude Code

```bash
./scripts/search_memory.sh "ChatGPT"
```

**Resultado esperado:**
- Encontra a conversa salva pelo ChatGPT
- Mostra platform: "chatgpt"
- Conteúdo completo acessível

### ✅ Validação Cross-Platform

Se todos os passos funcionaram, você tem:

- ✅ Claude Code → Claude Desktop ← → ChatGPT
- ✅ Memória unificada em GCS
- ✅ Busca funcionando em todas as plataformas
- ✅ Histórico compartilhado

---

## 📊 Resumo de URLs e Tokens

### Backend API
```
URL: https://darwin-backend-862291807500.us-central1.run.app
Token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

### Endpoints
```
Health:  /api/v1/mcp/health
Search:  /api/v1/mcp/search-gcs
Save:    /api/v1/mcp/save-gcs
List:    /api/v1/mcp/conversations-gcs
```

### Arquivos de Configuração
```
Claude Desktop: /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/claude-desktop-config.json
ChatGPT:        /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/chatgpt-openapi.yaml
Scripts:        /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/scripts/
```

---

## 🛠️ Troubleshooting

### Claude Code: Script não funciona

```bash
# Verificar se scripts são executáveis
chmod +x ./scripts/save_conversation.sh
chmod +x ./scripts/search_memory.sh

# Testar manualmente
./scripts/save_conversation.sh "Test" "Content" tag1
```

### Claude Desktop: MCP não aparece

1. Verificar caminho do mcp-server.js está correto
2. Verificar Node.js instalado: `node --version`
3. Ver logs: Claude Desktop → Settings → Developer → View Logs
4. Reiniciar Claude Desktop completamente

### ChatGPT: Authentication failed

1. Verificar token está correto (sem espaços)
2. Token: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`
3. Type: Bearer
4. Testar endpoint manualmente com curl

### Busca retorna vazio

1. Certifique-se que há conversas salvas
2. Use keywords que existem no conteúdo
3. Teste com query simples: `./scripts/search_memory.sh "test"`

---

## 🎯 Próximos Passos

### Melhorias Sugeridas

1. **Auto-save:**
   - Salvar conversas automaticamente ao fechar
   - Prompt para título automático

2. **Análise de Conversas:**
   - Resumos automáticos
   - Extração de tópicos principais
   - Trending conversations

3. **UI Web:**
   - Interface para navegar conversas
   - Gráfico de conhecimento
   - Timeline visual

4. **Embeddings Semânticos:**
   - Migrar de keyword para semantic search
   - Usar Vertex AI Embeddings
   - Similarity scoring melhorado

---

## ✅ Checklist Final

- [x] **Claude Code:** Scripts funcionando
- [x] **Backend:** Deployado e testado
- [x] **GCS Bucket:** Criado e funcional
- [ ] **Claude Desktop:** Configurado e testado
- [ ] **ChatGPT:** Custom GPT criado e testado
- [ ] **Cross-platform:** Teste completo realizado

**Quando todos estiverem marcados, você terá memória unificada completa! 🎉**

---

**Guia criado por:** Claude Code
**Data:** 2025-10-04
**Status:** Pronto para uso
