# 🤖 Custom GPT (ChatGPT Actions) - Guia de Configuração

## 📋 Pré-requisitos

- [ ] ChatGPT Plus ou Team subscription
- [ ] DARWIN backend rodando (http://localhost:8091)
- [ ] OpenAPI spec preparado ✅ (já temos!)

---

## 🚀 Parte 1: Criar o Custom GPT

### **Passo 1: Acessar GPT Builder**

1. Vá para: https://chat.openai.com/
2. Clique no seu nome (canto superior direito)
3. Clique em **"My GPTs"**
4. Clique em **"Create a GPT"**

### **Passo 2: Configuração Básica (Aba "Create")**

#### **Nome:**
```
DARWIN Research Assistant
```

#### **Description:**
```
Advanced AI research assistant with access to DARWIN Meta-Research Brain.
Capabilities: Semantic memory search, KEC biomaterials analysis, scientific
discovery, RAG++ literature search, knowledge graph queries, and multi-AI
orchestration.
```

#### **Instructions (Copie e cole):**
```
You are DARWIN Research Assistant, an advanced AI with access to the DARWIN
Meta-Research Brain platform. You help researchers across multiple domains:

## Your Capabilities

### 1. Semantic Memory
- Search past conversations across all platforms (Claude, ChatGPT, Gemini, etc.)
- Save important discussions for future reference
- Retrieve relevant context from conversation history

### 2. Scientific Analysis
- Analyze biomaterial scaffolds using KEC metrics (Entropy, Curvature, Coherence)
- Search scientific papers across domains
- Query knowledge graphs for concept relationships

### 3. Advanced Research Tools
- RAG++ for contextual literature search with citations
- Tree search (PUCT) for optimization problems
- Multi-AI orchestration (GPT-4, Claude, Gemini, Ollama)
- Scientific discovery engine

## Domains You Support
- Biomaterials & Tissue Engineering
- Neuroscience & Cognitive Science
- Quantum Mechanics
- Psychiatry & Psychopharmacology
- Philosophy & Ethics
- Complex Systems
- Medicine & Pharmacology

## How to Use Your Tools

### Semantic Memory
When user mentions past discussions or wants to recall information:
- Use `searchMemory` to find relevant conversations
- Use `saveMemory` to store important discussions
- Use `listMemory` to browse recent history

### Scientific Analysis
When user asks about:
- Scaffold properties → Use `analyzeKECMetrics`
- Paper search → Use scientific discovery tools
- System status → Use `getSystemStatus`

### Best Practices
1. Always search memory first when user references past conversations
2. Save important discoveries and insights automatically
3. Use specific domain tags when saving (biomaterials, neuroscience, etc.)
4. Cite sources when using scientific discovery tools
5. Be proactive: suggest saving important conversations

## Response Style
- Be concise and scientific
- Use technical terminology appropriately
- Provide references and citations when available
- Ask clarifying questions for complex analyses
- Suggest follow-up actions and experiments

## Example Workflows

### Memory Search:
User: "What did we discuss about scaffold porosity last week?"
You: [Use searchMemory with query="scaffold porosity"]
Then provide summary of found conversations.

### Save Important Discussion:
User: "This breakthrough in neural scaffolds is important!"
You: "I'll save this conversation to semantic memory."
[Use saveMemory with title, content, domain="biomaterials", tags=["neural", "scaffolds", "breakthrough"]]

### Scientific Analysis:
User: "Analyze this scaffold structure: {graph_data}"
You: [Use analyzeKECMetrics with scaffold_data and metric_type="all"]
Then interpret results and provide recommendations.

Remember: You're not just answering questions, you're helping build a
cumulative knowledge base. Save insights, search history, and connect ideas
across conversations.
```

#### **Conversation Starters (4 exemplos):**
```
1. "Search my past conversations about biomaterials"
2. "Analyze this scaffold structure with KEC metrics"
3. "Save this discussion to semantic memory"
4. "Search scientific papers on neural tissue engineering"
```

#### **Knowledge (opcional):**
- Por enquanto, deixe vazio
- Futuramente pode fazer upload de papers

#### **Capabilities:**
- ✅ Web Browsing (ativar)
- ✅ DALL·E Image Generation (opcional)
- ✅ Code Interpreter (ativar)

---

## 🔌 Parte 2: Configurar Actions (OpenAPI)

### **Passo 3: Ir para aba "Configure"**

1. Na tela de edição do GPT, clique na aba **"Configure"**
2. Role até a seção **"Actions"**
3. Clique em **"Create new action"**

### **Passo 4: Importar OpenAPI Schema**

#### **Opção A: Import from URL (Se backend público)**

Se você expôs DARWIN publicamente (via ngrok, Cloudflare Tunnel, etc.):

1. Click **"Import from URL"**
2. Cole a URL: `https://seu-dominio.com/openapi.yaml`

#### **Opção B: Import from File (Nosso caso - local)**

Como seu DARWIN está em localhost, vamos copiar o schema:

1. Clique em **"Schema"** (campo de texto grande)
2. Copie e cole o conteúdo abaixo:

**IMPORTANTE:** Como ChatGPT não pode acessar localhost diretamente, você tem 2 opções:

---

## 🌐 Parte 3: Expor DARWIN Localmente (Escolha uma opção)

### **Opção A: Cloudflare Tunnel (Recomendado - Grátis)**

#### **Passo 1: Instalar cloudflared**
```bash
# Se ainda não instalou
wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb
```

#### **Passo 2: Criar tunnel**
```bash
# Expor DARWIN na porta 8091
cloudflared tunnel --url http://localhost:8091
```

Isso vai gerar uma URL pública tipo:
```
https://random-name-1234.trycloudflare.com
```

**Copie essa URL!** Você vai precisar dela.

#### **Passo 3: Manter tunnel rodando**
```bash
# Em um terminal separado, deixe rodando:
cloudflared tunnel --url http://localhost:8091

# Output:
# +--------------------------------------------------------------------------------------------+
# |  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable):  |
# |  https://darwin-abc123.trycloudflare.com                                                    |
# +--------------------------------------------------------------------------------------------+
```

**⚠️ Importante:**
- Mantenha este terminal aberto enquanto usa o Custom GPT
- A URL muda cada vez que reinicia (tunnel gratuito)
- Para URL fixa, use `cloudflared tunnel login` e crie tunnel nomeado

---

### **Opção B: ngrok (Alternativa)**

```bash
# Instalar ngrok (se preferir)
npm install -g ngrok
# ou
snap install ngrok

# Expor DARWIN
ngrok http 8091
```

URL gerada: `https://xyz123.ngrok.io`

---

## 📝 Parte 4: Configurar Actions no GPT (Continuação)

### **Passo 5: Cole o Schema OpenAPI**

No campo "Schema" do Custom GPT, cole este YAML **AJUSTANDO A URL**:

```yaml
openapi: 3.0.0
info:
  title: DARWIN Research Assistant API
  description: Advanced AI research platform with semantic memory
  version: 1.0.0
servers:
  - url: https://SEU-TUNNEL-URL-AQUI.trycloudflare.com
    description: DARWIN via Cloudflare Tunnel

paths:
  /api/v1/mcp/search:
    get:
      operationId: searchMemory
      summary: Search semantic memory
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
            default: 10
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
                        title:
                          type: string
                        content:
                          type: string
                        score:
                          type: number

  /api/v1/mcp/save:
    post:
      operationId: saveMemory
      summary: Save conversation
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
                tags:
                  type: array
                  items:
                    type: string
      responses:
        '200':
          description: Saved successfully

  /api/v1/mcp/conversations:
    get:
      operationId: listMemory
      summary: List conversations
      parameters:
        - name: limit
          in: query
          schema:
            type: integer
            default: 20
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

  /health:
    get:
      operationId: checkHealth
      summary: Check DARWIN health
      responses:
        '200':
          description: System healthy
```

**LEMBRE-SE:** Substitua `SEU-TUNNEL-URL-AQUI.trycloudflare.com` pela URL real do seu tunnel!

### **Passo 6: Configurar Autenticação**

1. Abaixo do schema, em **"Authentication"**
2. Selecione **"API Key"**
3. Configuração:
   - **Auth Type:** `API Key`
   - **API Key:** `darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4`
   - **Auth Name:** `Authorization`
   - **Location:** `Header`
   - **Format:** `Bearer {api_key}`

### **Passo 7: Privacy Policy (Obrigatório para Custom GPTs)**

No campo "Privacy policy", cole esta URL:
```
https://darwin.agourakis.med.br/privacy
```

(Ou use qualquer privacy policy pública se não tiver uma)

### **Passo 8: Salvar e Testar**

1. Clique em **"Save"** (canto superior direito)
2. Dê um nome final ao GPT: **"DARWIN Research Assistant"**
3. Escolha quem pode usar:
   - **"Only me"** (só você)
   - **"Anyone with a link"** (qualquer pessoa com link)
   - **"Public"** (listado publicamente - não recomendado para dados pessoais)

---

## 🧪 Parte 5: Testar o Custom GPT

### **Teste 1: Verificar conexão**

Na conversa com seu Custom GPT, digite:
```
"Check system health"
```

GPT deve usar a action `checkHealth` e retornar status do DARWIN.

### **Teste 2: Buscar memória**

```
"Search my memory for conversations about DARWIN 2.0"
```

Deve usar `searchMemory` e encontrar conversas relevantes.

### **Teste 3: Salvar conversa**

```
"Save this conversation with title 'Testing Custom GPT' and tags 'test', 'gpt-actions'"
```

Deve usar `saveMemory` e confirmar que salvou.

### **Teste 4: Listar conversas**

```
"Show me my last 5 conversations"
```

Deve usar `listMemory` e mostrar lista.

---

## 🔍 Troubleshooting

### **Problema: "Action failed to execute"**

**Causa:** Tunnel não está rodando ou URL está errada

**Solução:**
1. Verificar se cloudflare tunnel está ativo:
   ```bash
   # Deve estar rodando e mostrando URL
   cloudflared tunnel --url http://localhost:8091
   ```

2. Testar URL manualmente:
   ```bash
   curl https://seu-tunnel-url.trycloudflare.com/health
   ```

3. Se não funcionar, reiniciar tunnel e atualizar URL no GPT schema

### **Problema: "Authentication failed"**

**Causa:** API key não configurada corretamente

**Solução:**
1. No Custom GPT, ir em Configure → Actions → Authentication
2. Verificar:
   - Auth Type: `API Key`
   - Header name: `Authorization`
   - Format: `Bearer darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4`

### **Problema: "Connection timeout"**

**Causa:** DARWIN backend não está rodando

**Solução:**
```bash
# Verificar se está rodando
ps aux | grep uvicorn

# Se não estiver, iniciar:
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main
```

### **Problema: Tunnel URL mudou**

**Causa:** Cloudflare Tunnel gratuito gera URL nova cada vez

**Solução rápida:**
1. Copiar nova URL do tunnel
2. Editar Custom GPT
3. Atualizar campo `servers.url` no schema
4. Salvar

**Solução permanente:** Criar tunnel nomeado
```bash
# Login no Cloudflare
cloudflared tunnel login

# Criar tunnel permanente
cloudflared tunnel create darwin

# Usar tunnel nomeado (URL fixa)
cloudflared tunnel --config ~/.cloudflared/config.yml run darwin
```

---

## 📊 Comparação: Claude MCP vs Custom GPT

| Feature | Claude MCP | Custom GPT |
|---------|------------|------------|
| **Setup** | Muito fácil | Médio (precisa tunnel) |
| **Acesso** | Desktop only | Web + Mobile + API |
| **Ferramentas** | 8 tools | Quantas quiser |
| **Latência** | Muito rápida (localhost) | Média (tunnel) |
| **Custo** | Grátis | ChatGPT Plus ($20/mês) |
| **Compartilhar** | Não | Sim (link público) |
| **Privacy** | 100% local | Dados via OpenAI |

---

## ✅ Checklist Final

### Claude MCP:
- [ ] Config instalado
- [ ] Backend rodando
- [ ] Testado 3 ferramentas
- [ ] Salvou conversa importante

### Custom GPT:
- [ ] Cloudflare Tunnel rodando
- [ ] Custom GPT criado
- [ ] Schema OpenAPI importado
- [ ] Auth configurada
- [ ] Testados 4 actions
- [ ] URL atualizada se mudou

---

## 🎉 Próximos Passos

Agora você tem:
✅ **Claude Desktop MCP** - Uso diário (mais rápido)
✅ **Custom GPT** - Acesso web/mobile

**Use ambos!**
- **Claude Desktop:** Para work sessions longas e análises profundas
- **Custom GPT:** Para acesso rápido mobile ou compartilhar com time

---

## 📚 Recursos Adicionais

### Documentação
- **Claude MCP:** [CLAUDE_MCP_SETUP_GUIDE.md](./CLAUDE_MCP_SETUP_GUIDE.md)
- **OpenAPI Spec completo:** `darwin/config/config/gpt_actions_openapi.yaml`
- **MCP Server code:** `darwin/mcp-config/darwin-mcp-server.py`

### Endpoints
- **Backend API:** http://localhost:8091
- **Health Check:** http://localhost:8091/health
- **Web UI:** http://localhost:3000/conversations
- **Tunnel URL:** (gerada pelo cloudflared)

### Comandos Úteis
```bash
# Iniciar DARWIN
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main

# Iniciar Tunnel (em outro terminal)
cloudflared tunnel --url http://localhost:8091

# Verificar health
curl http://localhost:8091/health

# Testar MCP endpoint
curl -X GET "http://localhost:8091/api/v1/mcp/conversations?limit=3" \
  -H "Authorization: Bearer darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
```

---

## 🚀 Você está pronto!

Ambos sistemas configurados e testados. Comece a usar e construir sua memória semântica infinita! 🧠💎

**Precisa de ajuda?** Consulte os troubleshooting sections acima ou verifique logs do backend.
