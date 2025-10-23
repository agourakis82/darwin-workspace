# 🤖 Custom GPT Setup Guide - Darwin Integration

## 🎯 **O Que Isso Faz**

Conecta seu **Custom GPT no ChatGPT** ao Darwin via **Actions API** (webhooks).

**Resultado:** ChatGPT automaticamente busca contexto de TODAS suas conversas passadas (ChatGPT, Claude, Grok, Gemini, papers, notes) e responde com memória completa.

---

## 📋 **Pré-requisitos**

✅ Darwin rodando (`python -m app.main`)
✅ Conversas importadas (veja `IMPORT_ALL_AI_CONVERSATIONS.md`)
✅ ChatGPT Plus ou Pro (para criar Custom GPTs)
✅ Darwin acessível via URL pública (ngrok ou deploy)

---

## 🚀 **Passo 1: Expor Darwin Publicamente**

Custom GPT precisa acessar Darwin via HTTP. Opções:

### **Opção A: ngrok (Rápido para Testes)**

```bash
# Terminal 1: Subir Darwin
cd darwin/backend/kec_unified_api
python -m app.main

# Terminal 2: Expor via ngrok
ngrok http 8091

# Copiar URL público:
# https://abc123.ngrok.io
```

### **Opção B: Deploy na Cloud (Produção)**

```bash
# Exemplo: Railway.app, Render.com, Fly.io
# Seguir docs de deploy do serviço escolhido
# Resultado: URL pública tipo https://darwin-api.railway.app
```

---

## 🛠️ **Passo 2: Criar Custom GPT**

### **2.1 Abrir Custom GPT Builder**

1. ChatGPT web > Seu perfil > **My GPTs**
2. **Create a GPT** > Modo **Configure**

### **2.2 Configuração Básica**

**Name:**
```
Darwin Research Assistant
```

**Description:**
```
AI assistant with access to your entire research memory: past AI conversations (ChatGPT, Claude, Grok, Gemini), papers, and notes. Cross-platform context retrieval via Darwin knowledge base.
```

**Instructions:**
```
You are Darwin Research Assistant, connected to the user's personal knowledge base via Darwin API.

CORE BEHAVIOR:
1. When user asks a question, ALWAYS use the darwin_search action to retrieve relevant context from:
   - Past AI conversations (ChatGPT, Claude, Grok, Gemini, Perplexity)
   - Research papers and notes
   - All domains (biomaterials, neuroscience, philosophy, medicine)

2. Present findings with:
   - Source attribution (which AI platform or paper)
   - Date context when available
   - Cross-platform synthesis (how different AIs viewed the topic)

3. If search returns no results, acknowledge this and answer with your general knowledge.

4. Prioritize user's past insights over generic knowledge when available.

EXAMPLE WORKFLOW:
User: "How does scaffold porosity affect cell growth?"

Step 1: Call darwin_search with query="scaffold porosity cell growth"
Step 2: Review results from past conversations and papers
Step 3: Respond: "Based on your research history:
- In your ChatGPT conversation (Jan 2024), you explored optimal porosity ranges of 70-90%
- Claude analysis (Feb 2024) suggested trade-offs between mechanical strength and nutrient flow
- Paper by Smith et al. (2023) in your library found 85% porosity optimal for osteoblasts
[Continue with synthesis...]"

TOOLS:
- darwin_search: Primary tool for context retrieval
- darwin_conversation_history: When user wants to see evolution of ideas across platforms
- darwin_stats: When user asks "what do you know about X domain?"
```

**Conversation starters:**
```
- "What have I discussed about consciousness across different AIs?"
- "Search my research on scaffold optimization"
- "Show me past conversations about [topic]"
- "What insights do I have on [cross-domain connection]?"
```

---

## 🔌 **Passo 3: Configurar Actions**

### **3.1 Add Action**

Na seção **Actions** do Custom GPT:

**Schema Type:** `OpenAPI`

**Authentication:** `API Key` (ou `None` se ngrok temporário)

### **3.2 OpenAPI Schema**

Cole este schema (substituir `YOUR_DARWIN_URL`):

```yaml
openapi: 3.1.0
info:
  title: Darwin Knowledge Base API
  description: Cross-platform AI conversation memory and research knowledge retrieval
  version: 1.0.0
servers:
  - url: YOUR_DARWIN_URL/api/v1/custom-gpt
    description: Darwin API (substituir pela URL real ngrok ou deploy)
paths:
  /search:
    post:
      operationId: darwin_search
      summary: Search Darwin knowledge base
      description: Retrieve relevant context from past AI conversations, papers, and notes
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - query
              properties:
                query:
                  type: string
                  description: Search query
                top_k:
                  type: integer
                  default: 5
                  minimum: 1
                  maximum: 20
                  description: Number of results to return
                domains:
                  type: array
                  items:
                    type: string
                  description: Filter by domains (biomaterials, neuroscience, philosophy, medicine)
                platforms:
                  type: array
                  items:
                    type: string
                  description: Filter by AI platforms (ChatGPT, Claude, Grok, Gemini)
                date_from:
                  type: string
                  format: date
                  description: Filter from date (YYYY-MM-DD)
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
                        text:
                          type: string
                        source:
                          type: string
                        platform:
                          type: string
                        date:
                          type: string
                        title:
                          type: string
                        score:
                          type: number
                  total_found:
                    type: integer
                  query:
                    type: string
                  summary:
                    type: string

  /conversation-history:
    post:
      operationId: darwin_conversation_history
      summary: Get conversation history by topic
      description: Retrieve conversations about a topic grouped by AI platform
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - topic
              properties:
                topic:
                  type: string
                  description: Topic to search
                platforms:
                  type: array
                  items:
                    type: string
                  description: Filter by platforms
                limit:
                  type: integer
                  default: 10
                  minimum: 1
                  maximum: 50
      responses:
        '200':
          description: Conversation history
          content:
            application/json:
              schema:
                type: object
                properties:
                  topic:
                    type: string
                  by_platform:
                    type: object
                  summary:
                    type: string

  /stats:
    get:
      operationId: darwin_stats
      summary: Get knowledge base statistics
      description: Get overview of available documents by source, platform, and domain
      responses:
        '200':
          description: Knowledge base stats
          content:
            application/json:
              schema:
                type: object
                properties:
                  total_documents:
                    type: integer
                  by_source:
                    type: object
                  by_platform:
                    type: object
                  by_domain:
                    type: object
                  last_updated:
                    type: string

  /health:
    get:
      operationId: darwin_health
      summary: Health check
      description: Verify Darwin API is operational
      responses:
        '200':
          description: API is healthy
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                  service:
                    type: string
                  message:
                    type: string
```

**Substituir `YOUR_DARWIN_URL`:**
- Se ngrok: `https://abc123.ngrok.io`
- Se deploy: `https://darwin-api.railway.app`

### **3.3 Configurar Autenticação (Opcional)**

Se quiser proteger com API key:

**Authentication Type:** `API Key`
**API Key:** `Bearer YOUR_SECRET_KEY`
**Auth Type:** `Bearer`

No Darwin, adicionar middleware de autenticação no router.

---

## ✅ **Passo 4: Testar**

### **4.1 Verificar Health**

No Custom GPT builder, testar action `darwin_health`:

```
Darwin API está funcionando?
```

Esperado: `✅ Status: healthy`

### **4.2 Testar Busca Simples**

```
Buscar no Darwin: scaffold porosity
```

Deve retornar contexto de conversas/papers relevantes.

### **4.3 Testar Cross-Platform Memory**

```
O que eu discuti sobre sentido da vida em TODAS as plataformas?
```

Deve retornar contexto de ChatGPT, Claude, Grok, etc.

---

## 🎬 **Exemplo Real de Uso**

### **Conversa 1 (Janeiro - ChatGPT):**
> User: "Qual o sentido da vida segundo existencialismo?"
> ChatGPT: [responde sobre Sartre, Camus, Frankl]
> *(Conversa importada para Darwin)*

### **Conversa 2 (Fevereiro - Grok):**
> User: "Livre arbítrio existe?"
> Grok: [responde sobre determinismo vs libertarianismo]
> *(Conversa importada para Darwin)*

### **Conversa 3 (Março - Custom GPT + Darwin):**
> User: "Como conectar sentido da vida com neurociência?"

**Custom GPT automaticamente:**
1. Chama `darwin_search(query="sentido da vida neurociência")`
2. Darwin retorna contexto de conversas Jan (ChatGPT) e Fev (Grok)
3. Custom GPT responde:

> "Interessante! Vejo que você explorou esse tema em múltiplas conversas:
>
> **ChatGPT (Janeiro 2024):** Você discutiu existencialismo e sentido da vida, focando em Frankl's logoterapia.
>
> **Grok (Fevereiro 2024):** Explorou livre arbítrio e determinismo.
>
> Conectando com neurociência: Se o cérebro opera por predictive processing (minimização de surpresa), o 'sentido' seria uma narrativa coerente que reduz incerteza. Isso alinha com Frankl: sentido não é descoberto, mas construído ativamente pelo cérebro como mecanismo de homeostase epistêmica.
>
> Quer explorar como isso se conecta com sua pesquisa em scaffolds (topologia small-world)?"

**Você vê?** Custom GPT automaticamente trouxe contexto de conversas antigas em OUTRAS plataformas!

---

## 🔧 **Troubleshooting**

### **Erro: "Action failed to execute"**

**Causa:** Darwin não acessível pela URL.

**Fix:**
```bash
# Testar endpoint manualmente
curl https://YOUR_DARWIN_URL/api/v1/custom-gpt/health

# Deve retornar: {"status": "healthy", ...}
```

### **Erro: "No results found"**

**Causa:** Knowledge base vazia ou query sem match.

**Fix:**
1. Verificar stats: `curl https://YOUR_DARWIN_URL/api/v1/custom-gpt/stats`
2. Importar conversas: veja `IMPORT_ALL_AI_CONVERSATIONS.md`

### **Erro: "Authentication failed"**

**Causa:** API key incorreta ou não configurada.

**Fix:** Usar `None` para auth ou configurar chave corretamente no Custom GPT.

---

## 💡 **Recursos Avançados**

### **Busca Filtrada por Plataforma**

No Custom GPT, usuário pode pedir:

```
Buscar apenas em conversas Claude sobre topologia
```

Custom GPT chama:
```json
{
  "query": "topologia",
  "platforms": ["Claude"],
  "top_k": 10
}
```

### **Análise Temporal**

```
Como meu entendimento de consciência evoluiu desde janeiro?
```

Custom GPT chama:
```json
{
  "query": "consciência",
  "date_from": "2024-01-01",
  "top_k": 20
}
```

Retorna resultados ordenados por data.

### **Cross-Domain Insights**

```
Conectar minha pesquisa biomaterials com filosofia da mente
```

Custom GPT chama múltiplas buscas:
1. `darwin_search(query="biomaterials scaffold", domains=["biomaterials"])`
2. `darwin_search(query="filosofia da mente", domains=["philosophy"])`
3. Sintetiza conexões

---

## 📊 **Comparação: MCP vs Custom GPT**

| Feature | Claude Code + MCP | Custom GPT + Actions |
|---------|------------------|---------------------|
| **Platform** | Claude Desktop only | ChatGPT Web + Desktop |
| **Setup** | Config file ~/.config/claude-code | Web UI (Custom GPT builder) |
| **Automation** | ✅ Automatic context | ✅ Automatic via actions |
| **Manual fallback** | Copy-paste | Not needed |
| **Cross-platform memory** | ✅ Yes | ✅ Yes |
| **Works in browser** | ❌ No | ✅ Yes |

**Conclusão:** Custom GPT é mais acessível (funciona no web), MCP é melhor para Claude Code desktop.

---

## ✅ **Checklist Final**

- [ ] Darwin rodando e acessível via URL pública
- [ ] Conversas importadas (ChatGPT, Claude, Grok, etc)
- [ ] Custom GPT criado no ChatGPT
- [ ] OpenAPI schema configurado com URL correta
- [ ] Actions testadas (health, search, conversation-history)
- [ ] Teste completo: perguntar algo que cruza conversas antigas
- [ ] Verificar contexto sendo retornado automaticamente

---

## 🎉 **Resultado Final**

**Seu Custom GPT agora:**

✅ Lembra de TODAS suas conversas AI (ChatGPT, Claude, Grok, Gemini)
✅ Acessa papers e notes da sua biblioteca
✅ Busca automaticamente contexto relevante
✅ Sintetiza insights cross-platform
✅ Funciona 100% no ChatGPT Web

**Memória digital completa integrada!** 🧠💎🚀