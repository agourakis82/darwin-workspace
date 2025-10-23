# ✅ Custom GPT - Problema Resolvido!

## 🔧 O Problema

**Error 1033** do Cloudflare: Tunnel não estava conectado ao backend.

## ✅ Solução Aplicada

1. **Cloudflare Tunnel iniciado:**
   ```bash
   cloudflared tunnel --config ~/.cloudflared/config.yml run
   ```

2. **Status atual:**
   - ✅ Tunnel rodando em background
   - ✅ 4 conexões ativas (gru13, gru08, gru18)
   - ✅ api.agourakis.med.br → localhost:8091
   - ✅ darwin.agourakis.med.br → localhost:3002
   - ✅ mcp.agourakis.med.br → localhost:8091

3. **Endpoints testados:**
   - ✅ `/health` - Healthy, 15+ componentes OK
   - ✅ `/api/v1/mcp/conversations` - Lista conversas
   - ✅ `/api/v1/mcp/search` - Busca semântica

---

## 🚀 Agora Você Pode Criar o Custom GPT

### Schema OpenAPI (COPIAR E COLAR)

```yaml
openapi: 3.0.0
info:
  title: DARWIN Research Assistant
  description: AI research platform with semantic memory
  version: 1.0.0
servers:
  - url: https://api.agourakis.med.br
    description: DARWIN Production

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
          description: Saved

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
          description: Conversation list

  /health:
    get:
      operationId: checkHealth
      summary: Check system health
      responses:
        '200':
          description: System status
```

### Autenticação

- **Type:** API Key
- **Key:** `darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4`
- **Header:** `Authorization`
- **Format:** `Bearer {api_key}`

---

## 📝 Passos Rápidos

### 1. Ir para ChatGPT
https://chat.openai.com/ → My GPTs → Create

### 2. Configure
- **Nome:** DARWIN Research Assistant
- **Description:** AI research assistant with semantic memory
- **Instructions:** (ver CUSTOM_GPT_SETUP_GUIDE.md)

### 3. Add Actions
- Copiar schema YAML acima
- Colar em Configure → Actions → Schema
- Configurar auth (Bearer token)
- Salvar

### 4. Testar
```
"Check system health"
"Search for DARWIN 2.0"
"List my recent conversations"
```

---

## 🧪 Testes de Verificação

### Via Curl (para confirmar que está funcionando)

```bash
# Health check
curl https://api.agourakis.med.br/health

# Search
curl "https://api.agourakis.med.br/api/v1/mcp/search?query=biomaterials&top_k=3" \
  -H "Authorization: Bearer darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"

# List
curl "https://api.agourakis.med.br/api/v1/mcp/conversations?limit=5" \
  -H "Authorization: Bearer darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
```

Todos devem retornar JSON válido.

---

## 🔄 Manter Tunnel Rodando

### Opção 1: Terminal em background (atual)
```bash
# Já está rodando via nohup
# Logs em: /tmp/cloudflare-tunnel.log
tail -f /tmp/cloudflare-tunnel.log
```

### Opção 2: Systemd (permanente)

Criar service para iniciar automaticamente no boot:

```bash
sudo tee /etc/systemd/system/cloudflare-tunnel.service > /dev/null <<EOF
[Unit]
Description=Cloudflare Tunnel
After=network.target

[Service]
Type=simple
User=agourakis82
ExecStart=/usr/local/bin/cloudflared tunnel --config /home/agourakis82/.cloudflared/config.yml run
Restart=on-failure
RestartSec=5s

[Install]
WantedBy=multi-user.target
EOF

# Ativar
sudo systemctl enable cloudflare-tunnel
sudo systemctl start cloudflare-tunnel

# Verificar status
sudo systemctl status cloudflare-tunnel
```

---

## ✅ Checklist Final

- [x] Cloudflare Tunnel rodando
- [x] https://api.agourakis.med.br acessível
- [x] /health retorna healthy
- [x] MCP endpoints funcionando
- [x] Auth testada
- [ ] Custom GPT criado (próximo passo!)

---

## 🎉 Pronto para Criar o GPT!

Siga o schema acima e vai funcionar perfeitamente! 🚀

**Logs do tunnel:** `/tmp/cloudflare-tunnel.log`
**Status:** `curl https://api.agourakis.med.br/health`
