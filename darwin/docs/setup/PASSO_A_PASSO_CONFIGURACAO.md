# 🚀 Configuração Claude Desktop + ChatGPT - Passo a Passo

**Data:** 2025-10-04
**Status:** Instruções Passo a Passo

---

## ✅ PARTE 1: Claude Desktop (99% PRONTO!)

### Status: Configuração atualizada automaticamente! ✅

A configuração do Claude Desktop já foi atualizada em:
```
~/.config/claude/claude_desktop_config.json
```

### 📋 O Que Fazer Agora:

#### Passo 1: Reiniciar Claude Desktop

**IMPORTANTE:** Você precisa reiniciar completamente o Claude Desktop para carregar a nova configuração.

1. **Fechar Claude Desktop:**
   - Clique com botão direito no ícone da bandeja
   - Selecione "Quit" ou "Sair"
   - **OU** use: `pkill -9 claude` (se estiver travado)

2. **Abrir novamente:**
   - Procure "Claude" no menu de aplicações
   - Abra normalmente

#### Passo 2: Verificar MCP Tools

1. Abra Claude Desktop
2. Vá em **Settings** (⚙️)
3. Clique em **Developer**
4. Role até **MCP Servers**

**Você deve ver:**
```
✅ darwin-memory
   Status: Connected (verde)
   Tools: 3 available
```

**Se aparecer erro:**
- Verifique logs em Developer → View Logs
- Certifique-se que Node.js está no PATH: `which node`

#### Passo 3: Testar as Ferramentas MCP

No chat do Claude Desktop, digite:

**Teste 1 - Buscar:**
```
Search my DARWIN memory for conversations about "memoria"
```

**Resposta esperada:**
Claude Desktop vai usar a ferramenta `darwin_search_context` e retornar as conversas encontradas (incluindo a que você salvou no Claude Code!).

**Teste 2 - Salvar:**
```
Save this conversation to DARWIN with title "First conversation from Claude Desktop"
```

**Resposta esperada:**
Claude confirma que salvou e retorna o conversation_id.

**Teste 3 - Listar:**
```
List my recent DARWIN conversations
```

**Resposta esperada:**
Lista de todas as conversas, incluindo as do Claude Code.

---

## 🤖 PARTE 2: ChatGPT Custom GPT

### 📋 Passo a Passo Completo:

#### Passo 1: Abrir GPT Editor

1. Acesse: **https://chat.openai.com/gpts/editor**
2. Clique em **"Create a GPT"**
3. Preencha:
   - **Name:** `DARWIN Memory`
   - **Description:**
   ```
   Your unified conversation memory across all AI platforms.
   Search, save, and retrieve conversations from Claude Code, Claude Desktop, and ChatGPT.
   ```

#### Passo 2: Configurar Instructions

Na aba **"Configure"** → **"Instructions"**, cole:

```
You are DARWIN Memory, a unified conversation memory system that works across all AI platforms.

**Your capabilities:**
- Search through all saved conversations (from Claude Code, Claude Desktop, and ChatGPT)
- Save new conversations for future reference
- List recent conversations with filters by domain and platform

**How to help users:**

1. **When user asks to search memory:**
   - Use the searchDarwinMemory action with their query
   - Present results clearly showing: title, platform, score, and preview
   - Mention the relevance score to indicate match quality
   - If multiple results, summarize the most relevant ones first

2. **When user asks to save current conversation:**
   - Use saveToDarwinMemory action
   - Create a descriptive title based on the conversation
   - Extract 3-5 key topics as tags
   - Set platform to "chatgpt"
   - Confirm successful save with the conversation ID

3. **When user asks to list conversations:**
   - Use listDarwinConversations action
   - Show conversations organized by date (most recent first)
   - Allow filtering by domain or platform if requested
   - Mention which platform each conversation came from

**Important behaviors:**
- ALWAYS mention which platform a conversation was saved from (claude-code, claude, chatgpt)
- Explain that saved conversations are searchable across ALL platforms
- Be proactive: if user discusses a topic, suggest searching memory for related past conversations
- When saving, automatically suggest good titles and tags based on conversation content

**Examples:**

User: "What did we discuss about machine learning?"
You: *Uses searchDarwinMemory* "I found 3 conversations about machine learning:
1. 'ML Model Training Tips' (claude-code, score 0.85)
2. 'Neural Network Architecture' (chatgpt, score 0.72)
..."

User: "Remember this conversation"
You: *Uses saveToDarwinMemory with title 'Discussion about X' and tags ['X', 'Y', 'Z']*
"Saved to DARWIN memory! ID: conv_chatgpt_20251004_123456. You can now search for this across all platforms."
```

#### Passo 3: Adicionar Actions (OpenAPI)

1. Na aba **"Configure"** → **"Actions"**
2. Clique em **"Create new action"**
3. Cole o OpenAPI spec:

```yaml
openapi: 3.1.0
info:
  title: DARWIN Memory API
  description: Unified conversation memory system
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
        - name: domain
          in: query
          schema:
            type: string
        - name: platform
          in: query
          schema:
            type: string
      security:
        - BearerAuth: []
      responses:
        '200':
          description: Search results
          content:
            application/json:
              schema:
                type: object
                properties:
                  results:
                    type: array
                    items:
                      type: object
                      properties:
                        id:
                          type: string
                        title:
                          type: string
                        content:
                          type: string
                        platform:
                          type: string
                        domain:
                          type: string
                        tags:
                          type: array
                          items:
                            type: string
                        score:
                          type: number
                  query:
                    type: string
                  total_results:
                    type: integer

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
      responses:
        '200':
          description: Saved successfully
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                  conversation_id:
                    type: string
                  message:
                    type: string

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
        - name: domain
          in: query
          schema:
            type: string
        - name: platform
          in: query
          schema:
            type: string
      security:
        - BearerAuth: []
      responses:
        '200':
          description: List of conversations
          content:
            application/json:
              schema:
                type: object
                properties:
                  conversations:
                    type: array
                    items:
                      type: object
                  total:
                    type: integer

components:
  securitySchemes:
    BearerAuth:
      type: http
      scheme: bearer
```

#### Passo 4: Configurar Authentication

1. Ainda em **"Actions"**, role até **"Authentication"**
2. Selecione: **"API Key"**
3. Configure:
   - **Authentication Type:** `Bearer`
   - **Header Name:** `Authorization`
   - **Token:** `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`

**Screenshot de como deve ficar:**
```
Authentication Method: API Key
Auth Type: Bearer
Custom Header Name: Authorization
API Key: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

#### Passo 5: Configurar Privacy

1. Na aba **"Configure"**
2. Role até **"Additional Settings"**
3. **Conversation starters** (opcional):
   ```
   - "Search my memory for conversations about..."
   - "Save this conversation to DARWIN"
   - "List my recent conversations"
   - "What did we discuss about...?"
   ```

#### Passo 6: Salvar e Testar

1. Clique em **"Save"** (canto superior direito)
2. O GPT será criado e você será redirecionado para o chat

**Teste 1 - Buscar:**
```
Search my memory for "memoria"
```

**Teste 2 - Salvar:**
```
Save this conversation with title "ChatGPT Integration Test"
```

**Teste 3 - Listar:**
```
List my recent conversations
```

**Teste 4 - Cross-platform:**
```
Show me conversations saved from Claude Code
```

---

## 🧪 PARTE 3: Teste Cross-Platform Completo

### Cenário: Claude Code → Claude Desktop → ChatGPT

#### Teste 1: Claude Code → ChatGPT

1. **No Claude Code (terminal):**
   ```bash
   ./scripts/save_conversation.sh \
     "Cross-Platform Test from Claude Code" \
     "This conversation should appear in ChatGPT" \
     cross-platform test
   ```

2. **No ChatGPT Custom GPT:**
   ```
   Search my memory for "cross-platform"
   ```

   **Esperado:** Encontra a conversa salva no Claude Code!

#### Teste 2: ChatGPT → Claude Desktop

1. **No ChatGPT:**
   ```
   Save this conversation with title "Response from ChatGPT"
   ```

2. **No Claude Desktop:**
   ```
   Search my DARWIN memory for "ChatGPT"
   ```

   **Esperado:** Encontra a conversa salva no ChatGPT!

#### Teste 3: Claude Desktop → Claude Code

1. **No Claude Desktop:**
   ```
   Save this conversation to DARWIN with title "Claude Desktop Conversation"
   ```

2. **No Claude Code (terminal):**
   ```bash
   ./scripts/search_memory.sh "Claude Desktop"
   ```

   **Esperado:** Encontra a conversa salva no Claude Desktop!

---

## ✅ Checklist de Validação

### Claude Desktop
- [ ] Config atualizada em ~/.config/claude/claude_desktop_config.json
- [ ] Claude Desktop reiniciado
- [ ] MCP Server aparece em Settings → Developer → MCP Servers
- [ ] Teste de busca funcionou
- [ ] Teste de salvar funcionou
- [ ] Teste de listar funcionou

### ChatGPT
- [ ] Custom GPT criado
- [ ] Instructions adicionadas
- [ ] OpenAPI spec importado
- [ ] Authentication configurada (Bearer token)
- [ ] Teste de busca funcionou
- [ ] Teste de salvar funcionou
- [ ] Teste de listar funcionou

### Cross-Platform
- [ ] Claude Code → ChatGPT (busca encontra conversa)
- [ ] ChatGPT → Claude Desktop (busca encontra conversa)
- [ ] Claude Desktop → Claude Code (busca encontra conversa)
- [ ] Todas as 3 plataformas veem as mesmas conversas

---

## 🛠️ Troubleshooting

### Claude Desktop: MCP não aparece

**Problema:** darwin-memory não aparece em MCP Servers

**Soluções:**
1. Verificar config: `cat ~/.config/claude/claude_desktop_config.json`
2. Verificar Node.js: `which node && node --version`
3. Ver logs: Settings → Developer → View Logs
4. Reiniciar: `pkill -9 claude && claude`

### ChatGPT: Authentication failed

**Problema:** 401 Unauthorized ao testar actions

**Soluções:**
1. Verificar token (sem espaços extras)
2. Token correto: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`
3. Auth Type: Bearer (não API Key)
4. Testar manualmente:
   ```bash
   curl https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/health \
     -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
   ```

### Cross-Platform: Conversa não aparece

**Problema:** Salvar em uma plataforma, não aparece em outra

**Soluções:**
1. Verificar que todas usam a mesma URL backend
2. Verificar que todas usam o mesmo token
3. Esperar ~5 segundos (GCS sync)
4. Buscar pelo ID específico da conversa

---

## 🎉 Próximos Passos

Quando tudo estiver funcionando:

1. **Salve esta sessão:**
   ```bash
   ./scripts/save_conversation.sh \
     "DARWIN Memory - Configuração Completa" \
     "Configuramos memória unificada em 3 plataformas: Claude Code, Claude Desktop e ChatGPT. Sistema totalmente funcional com cross-platform search." \
     darwin memoria completo configuracao
   ```

2. **Use naturalmente:**
   - Claude Code: Scripts em `./scripts/`
   - Claude Desktop: Fale normalmente "search my memory..."
   - ChatGPT: Use o Custom GPT

3. **Compartilhe:**
   - Toda conversa salva fica disponível nas 3 plataformas
   - Busca inteligente por keywords
   - Tags para organização

---

**Configuração criada por:** Claude Code
**Data:** 2025-10-04
**Status:** Pronto para usar! 🚀
