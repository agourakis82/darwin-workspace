# 🤖 Configuração CORRETA ChatGPT MCP para DARWIN

## ❌ Problema Identificado

O ChatGPT está tentando fazer OAuth no endpoint errado:
```
❌ https://api.agourakis.med.br/api/v1/plugins (ERRADO)
```

## ✅ Solução: Use Bearer Token (Não OAuth)

Para **MCP Connector** no ChatGPT, use **autenticação Bearer Token** simples:

---

## 🔧 Configuração no ChatGPT

### 1. Criar Novo Conector MCP

1. **Vá em**: ChatGPT Settings → MCP Connectors → Add Connector

2. **Preencha**:
   ```
   Name: DARWIN Meta-Discovery Engine

   Base URL: https://api.agourakis.med.br

   Authentication: Bearer Token

   Token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
   ```

### 2. Configuração Completa

```json
{
  "name": "DARWIN Meta-Discovery",
  "base_url": "https://api.agourakis.med.br",
  "auth_type": "bearer",
  "token": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE",
  "endpoints": {
    "search": "/api/v1/mcp/search",
    "save": "/api/v1/mcp/save",
    "list": "/api/v1/mcp/conversations",
    "plugins": "/api/v1/plugins"
  }
}
```

---

## 📡 URLs Importantes

### Base URL
```
https://api.agourakis.med.br
```

### Endpoints MCP
```
GET  /api/v1/mcp/search?query={texto}
POST /api/v1/mcp/save
GET  /api/v1/mcp/conversations
```

### Endpoints Plugins
```
GET  /api/v1/plugins
POST /api/v1/plugins/chemistry/molecules/admet
POST /api/v1/plugins/physics/mechanics/simulate
```

---

## 🧪 Teste Manual (para verificar)

### 1. Health Check (sem auth)
```bash
curl https://api.agourakis.med.br/health
```

### 2. Plugins List (com auth)
```bash
curl https://api.agourakis.med.br/api/v1/plugins \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

Se esses dois funcionarem, a configuração está correta!

---

## 🔄 Alternativa: Use Localhost Temporariamente

Se o domínio `api.agourakis.med.br` ainda não estiver acessível, use o tunnel temporário:

```
Base URL: https://split-joke-instructions-worm.trycloudflare.com
Token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

---

## ⚠️ IMPORTANTE: NÃO use OAuth para MCP

MCP Connector usa **Bearer Token simples**, não OAuth 2.0.

OAuth é apenas para:
- Custom GPT Actions
- Third-party integrations

Para MCP Connector:
✅ Use: `Bearer Token`
❌ Não use: `OAuth 2.0`

---

## 📝 Passos Exatos no ChatGPT

1. **Settings** → **Integrations** → **MCP Connectors**

2. **Add New Connector**

3. **Preencha o formulário**:
   - **Name**: `DARWIN`
   - **Description**: `Meta-Discovery Engine with 10 scientific plugins`
   - **Base URL**: `https://api.agourakis.med.br`
   - **Authentication Type**: Selecione `Bearer Token` ou `API Key`
   - **Token/API Key**: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`
   - **Header Name** (se pedir): `Authorization`
   - **Header Value Format** (se pedir): `Bearer {token}`

4. **Save & Test**

O ChatGPT deve fazer um teste automático e mostrar sucesso!

---

## ✅ Checklist

- [ ] Criar conector com **Bearer Token** (não OAuth)
- [ ] Base URL: `https://api.agourakis.med.br`
- [ ] Token: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`
- [ ] Teste automático passa
- [ ] Consegue listar plugins
- [ ] Consegue fazer buscas

---

## 🆘 Se Continuar com Erro

### Opção 1: Testar se API está acessível

Do seu terminal WSL:
```bash
curl -I https://api.agourakis.med.br/health
```

Se retornar "Connection refused", o problema é DNS/tunnel.

### Opção 2: Verificar se ChatGPT aceita o domínio

Alguns MCP connectors do ChatGPT só aceitam domínios verificados. Nesse caso:

**Use o tunnel temporário**:
```
https://split-joke-instructions-worm.trycloudflare.com
```

### Opção 3: Verificar logs do backend

```bash
tail -f /tmp/darwin_with_oauth.log | grep -E "172.183|api.agourakis"
```

Se aparecerem requisições de IPs 172.183.x.x, significa que ChatGPT está tentando acessar!

---

## 💡 Resumo

**PROBLEMA**: OAuth não funciona para MCP Connector
**SOLUÇÃO**: Use Bearer Token simples

```
URL: https://api.agourakis.med.br
Auth: Bearer Token
Token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

**Simples assim!** 🎉

---

**Data**: 2025-10-06
**Status**: ✅ Backend funcionando, aguardando configuração MCP no ChatGPT
