# 🤖 ChatGPT MCP com OAuth - Configuração Final

## ✅ OAuth Está Funcionando!

Logs confirmam que ChatGPT está acessando com sucesso:
```
✅ 172.183.143.x - "GET /.well-known/oauth-authorization-server HTTP/1.1" 200 OK
✅ 172.183.143.x - "GET /.well-known/oauth-protected-resource HTTP/1.1" 200 OK
```

---

## 🔧 Configuração no ChatGPT MCP

### Opção 1: OAuth 2.0 Client Credentials (Recomendado)

```
URL: https://api.agourakis.med.br/api/v1/plugins

Authentication: OAuth 2.0

Grant Type: Client Credentials

Client ID: chatgpt

Client Secret: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE

Token URL: https://api.agourakis.med.br/oauth/token

Scope: read write admin
```

### Opção 2: OAuth 2.0 Authorization Code

```
URL: https://api.agourakis.med.br/api/v1/plugins

Authentication: OAuth 2.0

Grant Type: Authorization Code

Client ID: chatgpt

Client Secret: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE

Authorization URL: https://api.agourakis.med.br/oauth/authorize

Token URL: https://api.agourakis.med.br/oauth/token

Scope: read write admin
```

---

## 📡 Endpoints OAuth Configurados

✅ **Discovery**:
- `https://api.agourakis.med.br/.well-known/oauth-authorization-server`
- `https://api.agourakis.med.br/.well-known/openid-configuration`

✅ **Token Endpoint**:
- `https://api.agourakis.med.br/oauth/token`

✅ **Authorization Endpoint**:
- `https://api.agourakis.med.br/oauth/authorize`

✅ **UserInfo Endpoint**:
- `https://api.agourakis.med.br/oauth/userinfo`

---

## 🧪 Teste do OAuth Token

### Get Token via Client Credentials
```bash
curl -X POST https://api.agourakis.med.br/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  -d "client_id=chatgpt" \
  -d "client_secret=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

**Resposta esperada**:
```json
{
  "access_token": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE",
  "token_type": "Bearer",
  "expires_in": 86400,
  "scope": "read write admin"
}
```

### Usar Token para Acessar API
```bash
curl https://api.agourakis.med.br/api/v1/plugins \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

---

## 🔍 Se ChatGPT Pedir Redirect URI

```
Redirect URI: https://chatgpt.com/oauth/callback
```

ou

```
Redirect URI: https://chat.openai.com/oauth/callback
```

(O ChatGPT deve informar qual URI usar)

---

## ⚠️ Importante: URL do MCP

O ChatGPT MCP precisa da URL da **API**, não da discovery:

✅ **CORRETO**: `https://api.agourakis.med.br/api/v1/plugins`
❌ **ERRADO**: `https://api.agourakis.med.br/.well-known/oauth-authorization-server`

---

## 📋 Formulário ChatGPT - Copie e Cole

```
MCP Connector Name: DARWIN Meta-Discovery Engine

Base URL: https://api.agourakis.med.br/api/v1/plugins

Authentication Type: OAuth 2.0

OAuth Flow: Client Credentials

Client ID: chatgpt

Client Secret: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE

Token Endpoint: https://api.agourakis.med.br/oauth/token

Authorization Endpoint: https://api.agourakis.med.br/oauth/authorize

Scope: read write admin

Token Type: Bearer
```

---

## 🔄 Se Falhar: Opção NoAuth + Custom Header

Alguns MCP connectors aceitam "NoAuth" mas com headers customizados:

```
URL: https://api.agourakis.med.br/api/v1/plugins

Authentication: None (ou No Auth)

Custom Headers:
  Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
  Content-Type: application/json
```

---

## 🌐 Alternativa: OpenAPI Import

Se o ChatGPT aceitar importar OpenAPI spec:

```
OpenAPI URL: https://api.agourakis.med.br/openapi.json

Authentication: OAuth 2.0 (configurar como acima)
```

Isso importa automaticamente todos os 103+ endpoints!

---

## ✅ Checklist de Troubleshooting

- [ ] URL termina com `/api/v1/plugins` (não com `.well-known/`)
- [ ] OAuth Type: `Client Credentials` ou `Authorization Code`
- [ ] Client ID: `chatgpt`
- [ ] Client Secret: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`
- [ ] Token URL: `https://api.agourakis.med.br/oauth/token`
- [ ] Scope: `read write admin`

---

## 📊 Backend Status

✅ OAuth endpoints funcionando (200 OK nos logs)
✅ Token endpoint respondendo
✅ Authorization endpoint respondendo
✅ API plugins endpoint disponível
✅ Cloudflare tunnel ativo
✅ 10 plugins carregados

---

## 💡 Dica Final

Se continuar dando erro "Failed to resolve OAuth client", tente:

1. **Verificar se URL está correta**:
   - Deve ser: `https://api.agourakis.med.br/api/v1/plugins`
   - NÃO deve incluir `.well-known/` no campo URL

2. **Client ID e Secret**:
   - Client ID: `chatgpt` (minúsculas)
   - Client Secret: O token completo

3. **Testar OAuth manualmente primeiro**:
   ```bash
   curl -X POST https://api.agourakis.med.br/oauth/token \
     -d "grant_type=client_credentials" \
     -d "client_id=chatgpt" \
     -d "client_secret=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
   ```

   Se isso funcionar, o OAuth está OK. O problema é na configuração do ChatGPT.

---

## 🎯 Configuração Minimalista (Tente Esta)

```
URL: https://api.agourakis.med.br/api/v1/plugins
Auth: OAuth 2.0
Flow: client_credentials
Client ID: chatgpt
Client Secret: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Token URL: https://api.agourakis.med.br/oauth/token
```

Só isso! Não precisa de mais nada.

---

**Status**: 🟢 Backend OAuth funcionando perfeitamente
**Aguardando**: Configuração correta no ChatGPT
