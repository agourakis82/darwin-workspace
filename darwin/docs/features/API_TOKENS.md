# 🔑 DARWIN API Tokens

Sistema de autenticação via API tokens para integração com serviços externos.

---

## 🎯 Token Atual (MCP)

**Token criado para MCP Server:**

```
darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0
```

- **Nome**: MCP Server Token
- **Descrição**: Token for Claude Code MCP integration
- **Criado em**: 2025-09-30
- **Expira em**: 2026-09-30 (365 dias)
- **Token ID**: `token_a8e35a0d300bf334`
- **Status**: ✅ Ativo

---

## 📖 Como Usar

### Autenticação em Requisições HTTP

Adicione o header `Authorization` com o token:

```bash
curl https://api.agourakis.med.br/api/v1/conversations/search \
  -H "Authorization: Bearer darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0" \
  -H "Content-Type: application/json" \
  -d '{"query": "scaffold porosity", "top_k": 5}'
```

### No MCP Server

O token já está configurado em `/darwin/mcp-config.json`:

```json
{
  "env": {
    "DARWIN_API_URL": "https://mcp.agourakis.med.br",
    "DARWIN_API_KEY": "darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"
  }
}
```

---

## 🛠️ Gerenciamento de Tokens

### 1. Criar Novo Token

Primeiro, faça login para obter JWT:

```bash
curl -X POST https://api.agourakis.med.br/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"agourakis","password":"medresearch"}'
```

Depois, crie o token:

```bash
JWT_TOKEN="seu-jwt-aqui"

curl -X POST https://api.agourakis.med.br/api/v1/auth/tokens \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -d '{
    "name": "Nome do Token",
    "description": "Descrição opcional",
    "expires_in_days": 365
  }'
```

**Resposta:**

```json
{
  "token_id": "token_abc123...",
  "name": "Nome do Token",
  "description": "Descrição opcional",
  "token": "darwin_...",  // ⚠️ GUARDE ESTE TOKEN - só é mostrado uma vez!
  "created_at": "2025-09-30T...",
  "expires_at": "2026-09-30T...",
  "last_used": null
}
```

⚠️ **IMPORTANTE**: O token completo (`darwin_...`) só é mostrado **uma vez** durante a criação. Guarde-o em local seguro!

### 2. Listar Tokens

```bash
curl https://api.agourakis.med.br/api/v1/auth/tokens \
  -H "Authorization: Bearer darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"
```

**Resposta:**

```json
[
  {
    "token_id": "token_a8e35a0d300bf334",
    "name": "MCP Server Token",
    "description": "Token for Claude Code MCP integration",
    "created_at": "2025-09-30T22:57:04.347220",
    "expires_at": "2026-09-30T22:57:04.347220",
    "last_used": "2025-09-30T22:57:42.239257",
    "is_active": true
  }
]
```

### 3. Revogar Token

```bash
curl -X DELETE https://api.agourakis.med.br/api/v1/auth/tokens/token_a8e35a0d300bf334 \
  -H "Authorization: Bearer darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"
```

---

## 🔐 Segurança

### Características dos Tokens

- **Formato**: `darwin_{32-chars-base64url}`
- **Armazenamento**: SHA-256 hash (não reversível)
- **Validação**: Verificação de hash + expiração
- **Última Uso**: Timestamp atualizado automaticamente
- **Expiração**: Configurável (dias) ou nunca expira (null)

### Boas Práticas

1. ✅ **Nunca** compartilhe tokens publicamente
2. ✅ **Sempre** use HTTPS em produção
3. ✅ Configure expiração razoável (30-365 dias)
4. ✅ Revogue tokens não utilizados
5. ✅ Rotacione tokens periodicamente
6. ✅ Use tokens específicos para cada serviço

### Variáveis de Ambiente

**Backend (.env):**

```bash
AUTH_SECRET_KEY=your-secret-key-change-in-production
AUTH_USERNAME=agourakis
AUTH_PASSWORD=medresearch
```

**MCP Server:**

```bash
DARWIN_API_URL=https://mcp.agourakis.med.br
DARWIN_API_KEY=darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0
```

---

## 🎯 Casos de Uso

### 1. MCP (Model Context Protocol)

Token configurado para Claude Code/Desktop acessar conversas.

### 2. Custom GPT

Crie token dedicado para ChatGPT Actions:

```bash
curl -X POST https://api.agourakis.med.br/api/v1/auth/tokens \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -d '{"name":"ChatGPT Custom GPT","description":"Token for GPT Actions","expires_in_days":90}'
```

### 3. Scripts de Automação

Token para Python scripts, CI/CD, etc:

```python
import requests

headers = {
    "Authorization": "Bearer darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0",
    "Content-Type": "application/json"
}

response = requests.post(
    "https://api.agourakis.med.br/api/v1/conversations/search",
    headers=headers,
    json={"query": "biomaterials", "top_k": 10}
)

print(response.json())
```

### 4. Mobile Apps

Tokens dedicados por app:

```bash
curl -X POST https://api.agourakis.med.br/api/v1/auth/tokens \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -d '{"name":"iOS App","description":"DARWIN Mobile App token","expires_in_days":365}'
```

---

## 🧪 Teste de Token

### Verificar se Token Funciona

```bash
API_TOKEN="darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"

# Health check (não requer auth)
curl https://api.agourakis.med.br/health

# Endpoint protegido (requer auth)
curl https://api.agourakis.med.br/api/v1/auth/tokens \
  -H "Authorization: Bearer $API_TOKEN"
```

### Verificar Expiração

```bash
curl https://api.agourakis.med.br/api/v1/auth/tokens \
  -H "Authorization: Bearer $API_TOKEN" | grep -o '"expires_at":"[^"]*"'
```

---

## 📊 Endpoints Disponíveis

| Método | Endpoint | Descrição | Auth |
|--------|----------|-----------|------|
| `POST` | `/api/v1/auth/login` | Login (retorna JWT) | ❌ Público |
| `POST` | `/api/v1/auth/tokens` | Criar API token | ✅ JWT |
| `GET` | `/api/v1/auth/tokens` | Listar tokens | ✅ JWT ou API Token |
| `DELETE` | `/api/v1/auth/tokens/{id}` | Revogar token | ✅ JWT ou API Token |
| `POST` | `/api/v1/auth/logout` | Logout | ❌ Não autenticado |

---

## 🚨 Troubleshooting

### Erro 401: Unauthorized

**Problema:** Token inválido ou expirado

**Solução:**
1. Verifique se token está correto (copia/cola completo)
2. Verifique expiração: `GET /api/v1/auth/tokens`
3. Crie novo token se expirado

### Erro 404: Not Found

**Problema:** Endpoint não existe

**Solução:**
Verifique URL completa: `https://api.agourakis.med.br/api/v1/...`

### Token Não Funciona

**Problema:** Token criado mas não autentica

**Solução:**
```bash
# Listar tokens ativos
curl https://api.agourakis.med.br/api/v1/auth/tokens \
  -H "Authorization: Bearer $JWT_TOKEN"

# Verificar se token está na lista e is_active=true
```

---

## 📚 Documentação Relacionada

- **MCP Setup**: `/darwin/CONFIGURAR_MCP_VSCODE.md`
- **Custom GPT**: `/darwin/CUSTOM_GPT_INTEGRATION.md`
- **API Docs**: https://api.agourakis.med.br/docs

---

**Última atualização**: 2025-09-30
