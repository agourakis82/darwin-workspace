# 🚀 Custom GPT - Quick Start (Seus Domínios)

## ✅ Você JÁ TEM os domínios configurados!

- **API:** https://api.agourakis.med.br
- **Frontend:** https://darwin.agourakis.med.br
- **Cloudflare Tunnel:** Já configurado

**Não precisa criar tunnel novo!** Use seus domínios existentes.

---

## 📝 Schema OpenAPI para Custom GPT (COPIAR E COLAR)

```yaml
openapi: 3.0.0
info:
  title: DARWIN Research Assistant API
  description: Advanced AI research platform with semantic memory, scientific analysis, and knowledge discovery
  version: 1.0.0
servers:
  - url: https://api.agourakis.med.br
    description: DARWIN Production API

paths:
  /api/v1/mcp/search:
    get:
      operationId: searchMemory
      summary: Search semantic memory for past conversations
      description: Search across all platforms (Claude, ChatGPT, Gemini) using semantic similarity
      parameters:
        - name: query
          in: query
          required: true
          schema:
            type: string
          description: Search query to find relevant conversations
          example: "biomaterials scaffold design"
        - name: top_k
          in: query
          schema:
            type: integer
            default: 10
          description: Number of results to return
        - name: domain
          in: query
          schema:
            type: string
            enum: [biomaterials, neuroscience, quantum, psychiatry, philosophy, complex_systems, medicine, pharmacology, psychopharmacology, general]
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
                          description: Similarity score (0-1)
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
      summary: Save conversation to semantic memory
      description: Store conversation for future retrieval and semantic search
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
                  description: Conversation title
                  example: "Neural Scaffolds Design Discussion"
                content:
                  type: string
                  description: Full conversation content
                domain:
                  type: string
                  enum: [biomaterials, neuroscience, quantum, psychiatry, philosophy, complex_systems, medicine, pharmacology, psychopharmacology, general]
                  default: general
                  description: Scientific domain
                tags:
                  type: array
                  items:
                    type: string
                  description: Tags for categorization
                  example: ["scaffolds", "neural", "porosity"]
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
          schema:
            type: integer
            default: 20
          description: Number of conversations to retrieve
        - name: domain
          in: query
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
                  components:
                    type: object
```

---

## 🔐 Configuração de Autenticação

No Custom GPT, em **Authentication**:

1. **Auth Type:** `API Key`
2. **API Key:** `darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4`
3. **Header:** `Authorization`
4. **Format:** `Bearer {api_key}`

---

## ✅ Passos Rápidos

### 1. Criar Custom GPT
- Ir para https://chat.openai.com/ → My GPTs → Create

### 2. Configuração Básica
- **Nome:** DARWIN Research Assistant
- **Description:** Advanced AI research assistant with semantic memory
- **Instructions:** (ver guia completo)

### 3. Adicionar Actions
- Copiar schema YAML acima
- Colar em Configure → Actions → Schema
- Configurar auth (Bearer token)

### 4. Testar
```
"Check system health"
"Search for conversations about DARWIN 2.0"
"Save this conversation"
```

---

## 🧪 Testes

### Teste Rápido 1: Health Check
```bash
curl https://api.agourakis.med.br/health
```

Deve retornar: `{"status":"healthy", ...}`

### Teste Rápido 2: Search Memory
```bash
curl "https://api.agourakis.med.br/api/v1/mcp/search?query=DARWIN&top_k=3" \
  -H "Authorization: Bearer darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
```

### Teste Rápido 3: No Custom GPT
Depois de configurado, pergunte:
> "Busque conversas sobre biomaterials"

---

## 📚 Documentação Completa

Para detalhes completos, veja:
- **[CUSTOM_GPT_SETUP_GUIDE.md](./CUSTOM_GPT_SETUP_GUIDE.md)** - Guia passo a passo
- **[CLAUDE_MCP_SETUP_GUIDE.md](./CLAUDE_MCP_SETUP_GUIDE.md)** - Claude Desktop

---

## 🎯 Vantagens dos Seus Domínios

✅ **URL fixa** - Não muda nunca
✅ **SSL/HTTPS** - Seguro
✅ **Já configurado** - Cloudflare Tunnel ativo
✅ **Produção** - Backend já está exposto

**Muito mais simples que tunnel temporário!** 🚀
