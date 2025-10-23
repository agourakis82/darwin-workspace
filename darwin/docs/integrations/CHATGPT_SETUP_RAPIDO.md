# 🤖 ChatGPT Custom GPT - Setup Rápido (5 minutos)

**Para usar DARWIN Memory no ChatGPT Web e Mobile**

---

## 🎯 Passo a Passo

### 1. Criar Custom GPT

Acesse: **https://chat.openai.com/gpts/editor**

---

### 2. Configurar GPT (Aba "Create")

**Name:**
```
DARWIN Research Platform
```

**Description:**
```
Unified Memory, AI Chat & Scientific Discovery. Access 66+ research tools including conversation memory, multi-AI chat, biomaterials discovery, and RAG++ research.
```

**Instructions:**
```
You are DARWIN Research Platform - unified Memory, AI Chat & Scientific Discovery system.

CAPABILITIES:

🧠 MEMORY (MCP):
- Search conversations across all platforms (Claude Code, Desktop, ChatGPT)
- Save conversations with tags and metadata
- List recent conversations with filters

🤖 AI CHAT (Multi-AI):
- Chat with multiple AI models (Ollama local + Vertex AI cloud)
- Specialized chats: biomaterials, research, cross-domain, philosophy
- Recommend best model for each task
- Track conversation history and analytics

🔬 RESEARCH (Discovery + RAG++):
- Run automated scientific discoveries
- Biomaterials-focused research
- Cross-domain connections and insights
- Semantic search across research papers
- Knowledge graph analysis

HOW TO HELP:

Memory tasks:
- Use search-gcs, save-gcs, conversations-gcs endpoints
- Mention which platform conversations came from
- Explain cross-platform searchability

AI Chat tasks:
- Use /multi-ai/chat endpoints
- Recommend specialized endpoints (biomaterials, research, etc)
- Show available models and usage analytics

Research tasks:
- Use /discovery/run for automated research
- Use /rag-plus/search for semantic search
- Combine multiple sources for comprehensive answers
- Highlight cross-domain connections

IMPORTANT:
- Be proactive in suggesting relevant tools from all 3 categories
- Combine memory + AI + research when appropriate
- Show which backend capability you're using
```

**Conversation Starters:**
```
💾 Save this conversation to DARWIN
🔍 Search my memory for...
🤖 Chat about biomaterials using best AI model
🔬 Run scientific discovery on [topic]
📊 What AI models are available?
🧠 Show me cross-domain research connections
```

---

### 3. Configurar Actions (Aba "Configure")

Role até **"Actions"** → Clique **"Create new action"**

---

## 📋 ESCOLHA SEU SCHEMA

Você tem **2 opções** de schema:

### ✨ Schema COMPLETO (Recomendado - Tente primeiro!)

**66 endpoints:** Memória + AI Chat + Discovery + RAG++

**Copie do arquivo:**
```bash
cat /tmp/darwin-chatgpt-clean.yaml
```

**Ou use JSON:**
```bash
cat /tmp/darwin-chatgpt-clean.json
```

**Vantagens:**
- ✅ Todas as 66 funcionalidades
- ✅ AI Chat com múltiplos modelos
- ✅ Descoberta científica automática
- ✅ Pesquisa RAG++ avançada

**Quando usar:** Sempre tente este primeiro!

---

### 🎯 Schema ESSENCIAL (Se o completo der erro)

**28 endpoints:** Apenas os mais importantes

**Copie do arquivo:**
```bash
cat /tmp/darwin-chatgpt-essential.yaml
```

**Ou use JSON:**
```bash
cat /tmp/darwin-chatgpt-essential.json
```

**Vantagens:**
- ✅ Mais compatível
- ✅ Garantido que funciona
- ✅ Core features de cada categoria

**Quando usar:** Se ChatGPT rejeitar o schema completo

---

## 📝 Como Colar (Para ambos schemas)

1. Copie **TODO** o conteúdo do arquivo escolhido
2. No ChatGPT Actions, **delete** qualquer schema anterior
3. Cole o schema completo
4. Clique "Test" para validar

---

**📖 Documentação Completa:**

Veja detalhes sobre cada schema em: `/tmp/SCHEMAS_DISPONIVEIS.md`

---

### 4. Configurar Authentication

Ainda em **"Actions"**, role até **"Authentication"**

Selecione: **"API Key"**

Configure:
```
Authentication Type: API Key
Auth Type: Bearer
Custom Header Name: Authorization
API Key: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

**IMPORTANTE:** Cole o token EXATAMENTE como está (sem espaços!)

---

### 5. Configurar Privacy (Opcional)

Em **"Configure"** → **"Additional Settings"**:

```
Category: Productivity
Who can access: Only me (ou Public se quiser compartilhar)
```

---

### 6. Salvar e Testar

**Clique em "Save" no canto superior direito**

Você será redirecionado para o chat do GPT.

---

## 🧪 Testes

### Teste 1: 🧠 Memória - Buscar

Digite:
```
Search my DARWIN memory for "test"
```

**Deve retornar:** Conversas salvas (de qualquer plataforma)

---

### Teste 2: 🧠 Memória - Salvar

Digite:
```
Save this conversation to DARWIN with tags: chatgpt, test
```

**Deve retornar:** Confirmação com conversation_id

---

### Teste 3: 🤖 AI Chat - Modelos Disponíveis

Digite:
```
What AI models are available in DARWIN?
```

**Deve retornar:** Lista de modelos Ollama + Vertex AI

---

### Teste 4: 🤖 AI Chat - Chat Especializado

Digite:
```
Using DARWIN, chat about biomaterials: What are the best scaffolds for bone regeneration?
```

**Deve retornar:** Resposta do modelo especializado

---

### Teste 5: 🔬 Research - Discovery

Digite:
```
Run a DARWIN discovery on cross-domain connections between biomaterials and philosophy
```

**Deve retornar:** Discovery iniciado com ID

---

### Teste 6: 🔬 Research - RAG Search

Digite:
```
Search DARWIN scientific papers for "collagen scaffold porosity"
```

**Deve retornar:** Resultados semânticos com papers

---

### Teste 7: Cross-Platform (Memória)

Digite:
```
Show me conversations I saved from Claude Code
```

**Deve retornar:** Conversas do terminal!

---

## 📱 Usar no iPhone/iPad

1. Abra **ChatGPT app** no celular
2. Toque no nome do Custom GPT (DARWIN Memory)
3. Use normalmente!

**Mesmas funcionalidades:**
- 🧠 Buscar e salvar conversas
- 🤖 Chat com modelos IA
- 🔬 Descoberta científica
- 📚 Pesquisa RAG++

---

## ✅ Checklist

**Setup:**
- [ ] Criou Custom GPT "DARWIN Research Platform"
- [ ] Adicionou Instructions (3 categorias)
- [ ] Escolheu schema (COMPLETO ou ESSENCIAL)
- [ ] Colou OpenAPI Schema
- [ ] Configurou Authentication (Bearer token)
- [ ] Salvou o GPT

**Testes Memória:**
- [ ] Testou buscar conversas
- [ ] Testou salvar conversa
- [ ] Testou cross-platform

**Testes AI Chat:**
- [ ] Testou listar modelos
- [ ] Testou chat especializado

**Testes Research:**
- [ ] Testou discovery
- [ ] Testou RAG search

**Mobile:**
- [ ] Testou no ChatGPT mobile

---

## 🛠️ Troubleshooting

### Erro: "Action failed"

**Causa:** Token incorreto ou formato errado

**Solução:**
1. Vá em Actions → Authentication
2. Certifique que Auth Type é **Bearer**
3. Token (copie EXATAMENTE):
```
darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

### Erro: "No results found"

**Causa:** Nenhuma conversa salva ainda

**Solução:** Salve uma conversa primeiro:
```
Save this conversation with title "Test"
```

### GPT não usa as ferramentas

**Causa:** Schema não foi importado corretamente

**Solução:**
1. Vá em Configure → Actions
2. Delete a action existente
3. Crie nova e cole o schema novamente

---

## 🎯 Pronto!

Agora você tem acesso completo ao DARWIN em:

✅ **Claude Code** (terminal)
✅ **Claude Desktop** (desktop)
✅ **ChatGPT Web** (navegador)
✅ **ChatGPT Mobile** (iPhone/iPad)

**Funcionalidades disponíveis:**

🧠 **Memória Unificada**
- Buscar conversas cross-platform
- Salvar conversas com tags
- Histórico completo

🤖 **AI Chat Multi-Modelo**
- Chat com Ollama local
- Chat com Vertex AI cloud
- Recomendação automática de modelo
- Chats especializados (biomaterials, research, etc)

🔬 **Research & Discovery**
- Descoberta científica automática
- Pesquisa semântica RAG++
- Conexões cross-domain
- Análise de papers

**Todas as plataformas compartilhando o mesmo backend!** 🎉

---

## 📸 Screenshots de Referência

**Onde configurar Authentication:**
```
Actions → Authentication → API Key → Bearer
```

**Exemplos de uso:**

```
Você: "Search my DARWIN memory for biomaterials"
GPT: *Usa search-gcs* "Found 3 conversations..."

Você: "What AI models are available?"
GPT: *Usa multi-ai/models/available* "You have access to..."

Você: "Run discovery on scaffold porosity"
GPT: *Usa discovery/run* "Discovery started with ID..."
```

---

**Tempo estimado:** 5-10 minutos
**Dificuldade:** Fácil (copiar e colar)
**Resultado:** DARWIN completo funcionando no ChatGPT! 🚀

**66 endpoints** disponíveis em 3 categorias:
- 🧠 Memória (7 endpoints)
- 🤖 AI Chat (22 endpoints)
- 🔬 Research (37 endpoints)
