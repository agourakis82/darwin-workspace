# 🔧 Cloudflare ChatGPT 403 Fix

## 🎯 Problema Identificado

**Cloudflare está bloqueando o User-Agent do ChatGPT MCP!**

### Evidência

```bash
# Sem User-Agent customizado
curl https://gpt.agourakis.med.br/api/v1/plugins
→ 200 OK ✅

# Com User-Agent "ChatGPT-User"
curl -H "User-Agent: ChatGPT-User/1.0" https://gpt.agourakis.med.br/api/v1/plugins
→ 403 Forbidden (HTML da Cloudflare) ❌
```

### Logs do Backend

```
INFO: 179.125.169.148:0 - "OPTIONS /api/v1/plugins HTTP/1.1" 200 OK ✅
INFO: 179.125.169.148:0 - "GET /api/v1/plugins HTTP/1.1" 200 OK ✅
```

**Conclusão**: O backend está funcionando perfeitamente. O problema é a proteção do Cloudflare bloqueando certos User-Agents.

---

## ✅ Solução: Configurar Cloudflare WAF

### Opção 1: Dashboard Cloudflare (Recomendado)

1. **Acesse Cloudflare Dashboard**: https://dash.cloudflare.com
2. **Selecione seu domínio**: `agourakis.med.br`
3. **Vá em Security** → **WAF** (Web Application Firewall)
4. **Tools** → **User Agent Blocking**
5. **Adicione regra para PERMITIR ChatGPT**:

```
Rule: Allow ChatGPT User-Agent
Field: User Agent
Operator: contains
Value: ChatGPT
Action: Allow
```

Ou crie regra mais específica:

```
Expression: (http.user_agent contains "ChatGPT" or http.user_agent contains "GPT")
Action: Allow
```

### Opção 2: Desabilitar Bot Fight Mode (Temporário)

1. **Cloudflare Dashboard** → **Security**
2. **Bots** → **Configure Bot Fight Mode**
3. **Desabilite temporariamente** para teste
4. **Teste no ChatGPT** - deve funcionar
5. **Reabilite e configure whitelist** para ChatGPT User-Agent

### Opção 3: Firewall Rules

1. **Security** → **WAF** → **Custom Rules**
2. **Create Rule**:

```
Rule name: Allow ChatGPT MCP
Field: User Agent
Operator: contains
Value: ChatGPT
Action: Skip → All remaining custom rules + security features
```

Ou via expression:

```
Expression:
(http.host eq "gpt.agourakis.med.br" and
 http.request.uri.path contains "/api/v1/plugins" and
 (http.user_agent contains "ChatGPT" or http.user_agent contains "GPT" or http.user_agent contains "OpenAI"))

Action: Allow
```

### Opção 4: Page Rules (Simples)

1. **Rules** → **Page Rules**
2. **Create Page Rule**:

```
URL: gpt.agourakis.med.br/api/v1/plugins*
Settings:
  - Security Level: Essentially Off
  - Browser Integrity Check: Off
  - Challenge Passage: 30 minutes
```

---

## 🧪 Teste Após Configuração

```bash
# Teste 1: Sem User-Agent
curl https://gpt.agourakis.med.br/api/v1/plugins
# Deve retornar: 200 OK com JSON dos plugins ✅

# Teste 2: Com User-Agent ChatGPT
curl -H "User-Agent: ChatGPT-User/1.0" https://gpt.agourakis.med.br/api/v1/plugins
# Deve retornar: 200 OK com JSON dos plugins ✅ (não 403!)

# Teste 3: Com User-Agent GPT
curl -H "User-Agent: GPT-Connector/1.0" https://gpt.agourakis.med.br/api/v1/plugins
# Deve retornar: 200 OK com JSON dos plugins ✅
```

---

## 🔍 User-Agents Conhecidos do ChatGPT/OpenAI

Adicione estes à whitelist:

```
ChatGPT-User
GPT-Connector
OpenAI
Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ChatGPT)
```

---

## ⚡ Solução Rápida (Cloudflare CLI)

Se você tem `cloudflared` CLI com permissões:

```bash
# Criar regra WAF permitindo ChatGPT
curl -X POST "https://api.cloudflare.com/client/v4/zones/YOUR_ZONE_ID/firewall/rules" \
  -H "X-Auth-Email: YOUR_EMAIL" \
  -H "X-Auth-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  --data '{
    "filter": {
      "expression": "(http.user_agent contains \"ChatGPT\" or http.user_agent contains \"GPT\" or http.user_agent contains \"OpenAI\")",
      "paused": false
    },
    "action": "allow",
    "description": "Allow ChatGPT MCP Connector"
  }'
```

---

## 🎯 Alternativa: Usar Subdomínio Sem Proteção

Se você não conseguir configurar o Cloudflare WAF:

1. **Crie novo subdomínio** sem proxy Cloudflare:
   ```
   mcp.agourakis.med.br (Direct DNS, não proxied)
   ```

2. **Configure no ~/.cloudflared/config.yml**:
   ```yaml
   - hostname: mcp.agourakis.med.br
     service: http://127.0.0.1:8091
   ```

3. **Reinicie o tunnel**:
   ```bash
   pkill cloudflared
   cloudflared tunnel run darwin
   ```

4. **Configure DNS route**:
   ```bash
   cloudflared tunnel route dns darwin mcp.agourakis.med.br
   ```

5. **Use no ChatGPT**:
   ```
   URL: https://mcp.agourakis.med.br/api/v1/plugins
   ```

---

## 📊 Status Atual

```
✅ Backend funcionando (localhost:8091)
✅ 10 plugins carregados
✅ Autenticação removida
✅ CORS configurado corretamente
✅ Cloudflare Tunnel ativo
❌ Cloudflare WAF bloqueando User-Agent do ChatGPT
```

### Logs Confirmando Backend OK

```
INFO: 179.125.169.148:0 - "OPTIONS /api/v1/plugins HTTP/1.1" 200 OK
INFO: 179.125.169.148:0 - "GET /api/v1/plugins HTTP/1.1" 200 OK
INFO: 187.180.190.121:0 - "GET /api/v1/plugins HTTP/1.1" 200 OK
```

O backend está PERFEITAMENTE FUNCIONAL - apenas precisa configurar Cloudflare!

---

## 🚀 Próximos Passos

1. **Acesse Cloudflare Dashboard**
2. **Configure WAF para permitir ChatGPT** (Opção 1 acima)
3. **Teste** com os comandos curl acima
4. **Configure no ChatGPT MCP**
5. **Sucesso!** 🎉

---

**Data**: 2025-10-06
**Causa Raiz**: Cloudflare WAF/Bot Fight Mode bloqueando ChatGPT User-Agent
**Solução**: Whitelist ChatGPT User-Agent no Cloudflare Dashboard
**Status Backend**: 🟢 FUNCIONANDO PERFEITAMENTE
**Status Cloudflare**: ⚠️ PRECISA CONFIGURAÇÃO
