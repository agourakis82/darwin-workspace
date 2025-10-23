# 🔐 ChatGPT OAuth Setup - DARWIN Integration

## ✅ OAuth 2.0 Implemented Successfully!

O ChatGPT agora exige OAuth 2.0 para ações personalizadas. Implementamos completamente a autenticação OAuth no DARWIN.

## 🚀 Configuração no ChatGPT

### 1. **Criar Custom GPT**

1. Acesse: https://chat.openai.com/gpts/editor
2. Clique **"Create a GPT"**
3. Configure:
   ```
   Name: DARWIN Memory Assistant
   Description: Saves and searches scientific information using semantic memory with OAuth
   ```

### 2. **Configurar Actions**

**Opção A: URL do Schema (Recomendado)**
```
https://gpt.agourakis.med.br/darwin-custom-gpt-schema.json
```

**Opção B: Upload Manual**
- Baixe o arquivo `darwin-custom-gpt-schema.json`
- Faça upload no ChatGPT

### 3. **Configurar Authentication**

⚠️ **IMPORTANTE**: Selecione **"OAuth"** (não Bearer Token)

**OAuth Configuration:**
```
Authorization URL: https://gpt.agourakis.med.br/oauth/authorize
Token URL: https://gpt.agourakis.med.br/oauth/token
Scope: read write
Client ID: chatgpt-darwin-client
Client Secret: darwin-gpt-2024-secure-key
```

### 4. **Teste**

Execute estes comandos para testar:
```
- "Check DARWIN system health"
- "Save this note: [qualquer informação]"
- "Search for: [termo de busca]"
```

## 🔧 Endpoints OAuth Implementados

### **Authorization Server Metadata**
```
GET https://gpt.agourakis.med.br/.well-known/oauth-authorization-server
```

### **Authorization Flow**
```
GET https://gpt.agourakis.med.br/oauth/authorize
  ?response_type=code
  &client_id=chatgpt-darwin-client
  &redirect_uri=<chatgpt_callback>
  &scope=read+write
```

### **Token Exchange**
```
POST https://gpt.agourakis.med.br/oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code
&code=<auth_code>
&redirect_uri=<chatgpt_callback>
&client_id=chatgpt-darwin-client
&client_secret=darwin-gpt-2024-secure-key
```

### **User Info**
```
GET https://gpt.agourakis.med.br/oauth/userinfo
Authorization: Bearer <access_token>
```

## 🎯 Scopes Disponíveis

- **`read`** - Acesso de leitura à memória semântica
- **`write`** - Acesso de escrita à memória semântica  
- **`admin`** - Acesso administrativo completo

## 🔄 Fluxos Suportados

### **1. Authorization Code Flow (Recomendado)**
- Seguro para aplicações web
- Suporta PKCE
- Usado pelo ChatGPT

### **2. Client Credentials Flow**
- Para autenticação máquina-máquina
- Adequado para integrações automáticas

## 🛠️ Troubleshooting

### Problema: "Invalid client credentials"
**Solução**: Verifique se:
- Client ID: `chatgpt-darwin-client`
- Client Secret: `darwin-gpt-2024-secure-key`

### Problema: "Authorization failed"
**Solução**: Verifique se os URLs estão corretos:
- Authorization URL: `https://gpt.agourakis.med.br/oauth/authorize`
- Token URL: `https://gpt.agourakis.med.br/oauth/token`

### Problema: "Scope not granted"
**Solução**: Use scope: `read write` (sem admin inicialmente)

## 📋 Configuração Completa

```json
{
  "oauth": {
    "authorization_url": "https://gpt.agourakis.med.br/oauth/authorize",
    "token_url": "https://gpt.agourakis.med.br/oauth/token",
    "client_id": "chatgpt-darwin-client",
    "client_secret": "darwin-gpt-2024-secure-key",
    "scope": "read write"
  }
}
```

## 🔒 Segurança

- ✅ HTTPS obrigatório
- ✅ PKCE suportado
- ✅ Scopes granulares
- ✅ Token expiration (1 hora)
- ✅ Token revocation implementado

---

**🎉 Resultado**: ChatGPT agora pode usar OAuth 2.0 para acessar DARWIN de forma segura e conforme às novas exigências!
