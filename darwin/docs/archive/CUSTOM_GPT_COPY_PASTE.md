# 📋 Custom GPT - Copiar e Colar (Validado)

## ✅ Schema OpenAPI Validado

**Arquivo:** `CUSTOM_GPT_SCHEMA_VALID.yaml`

---

## 🎯 Passo a Passo

### **Passo 1: Copiar o Schema Abaixo**

**IMPORTANTE:** Copie EXATAMENTE como está (incluindo a primeira linha `openapi: 3.1.0`)

```yaml
openapi: 3.1.0
info:
  title: DARWIN Research Assistant API
  description: Advanced AI research platform with semantic memory, scientific analysis, and knowledge discovery
  version: 1.0.0
servers:
  - url: https://api.agourakis.med.br
    description: DARWIN Production API

paths:
  /health:
    get:
      operationId: checkHealth
      summary: Check DARWIN system health
      description: Verify all DARWIN components are operational
      responses:
        '200':
          description: System status
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    example: healthy
                  service:
                    type: string
                  version:
                    type: string

  /api/v1/mcp/search:
    get:
      operationId: searchMemory
      summary: Search semantic memory
      description: Search past conversations across all platforms using semantic similarity
      parameters:
        - name: query
          in: query
          required: true
          schema:
            type: string
          description: Search query to find relevant conversations
          example: biomaterials scaffold design
        - name: top_k
          in: query
          required: false
          schema:
            type: integer
            default: 10
          description: Number of results to return
        - name: domain
          in: query
          required: false
          schema:
            type: string
          description: Filter by scientific domain
      responses:
        '200':
          description: Search results from semantic memory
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
                        score:
                          type: number
                        platform:
                          type: string
                        domain:
                          type: string
                        created_at:
                          type: string
                        tags:
                          type: array
                          items:
                            type: string

  /api/v1/mcp/save:
    post:
      operationId: saveMemory
      summary: Save conversation to memory
      description: Store conversation for future retrieval and semantic search
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - title
                - content
              properties:
                title:
                  type: string
                  description: Conversation title
                  example: Neural Scaffolds Design Discussion
                content:
                  type: string
                  description: Full conversation content
                domain:
                  type: string
                  description: Scientific domain
                  default: general
                  enum:
                    - biomaterials
                    - neuroscience
                    - quantum
                    - psychiatry
                    - philosophy
                    - complex_systems
                    - medicine
                    - pharmacology
                    - psychopharmacology
                    - general
                tags:
                  type: array
                  items:
                    type: string
                  description: Tags for categorization
                  example:
                    - scaffolds
                    - neural
                    - porosity
                platform:
                  type: string
                  default: chatgpt
                  description: Platform where conversation occurred
      responses:
        '200':
          description: Conversation saved successfully
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    example: success
                  conversation_id:
                    type: string
                  message:
                    type: string
                  saved_at:
                    type: string

  /api/v1/mcp/conversations:
    get:
      operationId: listMemory
      summary: List recent conversations
      description: Retrieve recent conversations from semantic memory
      parameters:
        - name: limit
          in: query
          required: false
          schema:
            type: integer
            default: 20
          description: Number of conversations to retrieve
        - name: domain
          in: query
          required: false
          schema:
            type: string
          description: Filter by domain
      responses:
        '200':
          description: List of recent conversations
          content:
            application/json:
              schema:
                type: object
                properties:
                  conversations:
                    type: array
                    items:
                      type: object
                      properties:
                        id:
                          type: string
                        title:
                          type: string
                        platform:
                          type: string
                        domain:
                          type: string
                        created_at:
                          type: string
                        tags:
                          type: array
                          items:
                            type: string
                  total:
                    type: integer

components:
  schemas: {}
```

---

### **Passo 2: Ir para ChatGPT**

1. Abra: https://chat.openai.com/
2. Clique no seu nome (canto superior direito)
3. Clique em **"My GPTs"**
4. Clique em **"Create a GPT"**

---

### **Passo 3: Configuração Básica (Aba "Create")**

**Nome:**
```
DARWIN Research Assistant
```

**Description:**
```
Advanced AI research assistant with semantic memory across all platforms. Search past conversations, save important discussions, and access DARWIN's research capabilities.
```

**Instructions:**
```
You are DARWIN Research Assistant with access to semantic memory across all AI platforms.

Your capabilities:
1. Search past conversations semantically
2. Save important discussions to memory
3. List recent conversation history
4. Check system health

Always be proactive:
- When user mentions past discussions, search memory
- Suggest saving important conversations
- Use tags for better organization

Be concise, scientific, and helpful.
```

**Conversation starters:**
```
Search my conversations about biomaterials
Save this discussion to memory
List my recent conversations
Check DARWIN system status
```

---

### **Passo 4: Adicionar Actions (Aba "Configure")**

1. Na aba **"Configure"**, role até **"Actions"**
2. Clique em **"Create new action"**
3. No campo **"Schema"**, cole o YAML completo do Passo 1
4. Clique em **"Test"** (deve aparecer sem erros)

---

### **Passo 5: Configurar Autenticação**

Abaixo do schema, em **"Authentication"**:

1. Clique em **"Authentication"**
2. Selecione **"API Key"**
3. Configure:

**Authentication Type:**
```
API Key
```

**API Key:**
```
darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4
```

**Auth Type:**
```
Bearer
```

**Custom Header Name:**
```
Authorization
```

4. Clique em **"Save"**

---

### **Passo 6: Privacy Policy**

No campo **"Privacy policy"** (obrigatório):
```
https://api.agourakis.med.br/privacy
```

---

### **Passo 7: Salvar GPT**

1. Clique em **"Save"** (canto superior direito)
2. Escolha quem pode usar:
   - **"Only me"** (recomendado)
   - **"Anyone with a link"**
   - **"Public"** (não recomendado)

---

## 🧪 Passo 8: Testar

Abra uma conversa com seu novo GPT e teste:

**Teste 1:**
```
Check system health
```
Deve retornar: "DARWIN is healthy, all 15+ components operational"

**Teste 2:**
```
Search for DARWIN 2.0
```
Deve encontrar a conversa sobre DARWIN 2.0 framework

**Teste 3:**
```
List my last 5 conversations
```
Deve mostrar lista de conversas recentes

**Teste 4:**
```
Save this conversation with title "Testing Custom GPT" and tags "test", "gpt"
```
Deve confirmar que salvou com ID

---

## ✅ Checklist

- [ ] Schema YAML copiado completo (incluindo `openapi: 3.1.0`)
- [ ] GPT criado no ChatGPT
- [ ] Nome: DARWIN Research Assistant
- [ ] Instructions configuradas
- [ ] Action criada com schema
- [ ] Authentication configurada (Bearer token)
- [ ] Privacy policy adicionada
- [ ] GPT salvo
- [ ] Teste 1 passou (health check)
- [ ] Teste 2 passou (search)
- [ ] Teste 3 passou (list)
- [ ] Teste 4 passou (save)

---

## 🔍 Troubleshooting

### "Could not parse valid OpenAPI spec"

**Causa:** Copiou incorretamente ou faltou parte do YAML

**Solução:**
1. Copie NOVAMENTE o YAML completo do Passo 1
2. Certifique-se de incluir a primeira linha: `openapi: 3.1.0`
3. Certifique-se de incluir a última linha: `components:`
4. Não adicione ou remova espaços/indentação

### "Invalid authentication"

**Causa:** Token não configurado corretamente

**Solução:**
1. Verificar em Authentication:
   - Type: `API Key`
   - Auth Type: `Bearer`
   - Header Name: `Authorization`
   - API Key: `darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4`

### "Action failed"

**Causa:** Cloudflare Tunnel não está rodando

**Solução:**
```bash
# Verificar tunnel
ps aux | grep cloudflared

# Se não estiver, iniciar
cloudflared tunnel --config ~/.cloudflared/config.yml run

# Testar
curl https://api.agourakis.med.br/health
```

---

## 📁 Arquivo Local

Schema completo também disponível em:
```
darwin/docs/CUSTOM_GPT_SCHEMA_VALID.yaml
```

---

## 🎉 Pronto!

Seu Custom GPT está configurado e funcionando com DARWIN! 🚀
