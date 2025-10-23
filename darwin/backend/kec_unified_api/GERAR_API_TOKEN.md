# 🔑 COMO GERAR API TOKEN DO CLOUDFLARE

**Problema:** O token fornecido é um **Tunnel Token**, não um **API Token**. Precisamos de um API Token para atualizar a configuração via API.

---

## 📋 Passo a Passo

### 1. Acessar Cloudflare Dashboard
- URL: https://dash.cloudflare.com/profile/api-tokens
- Login: (seu email)
- Senha: Urso1982

### 2. Criar API Token
1. Clicar em **"Create Token"**
2. Usar template **"Edit Cloudflare Zero Trust"** OU criar Custom Token

### 3. Permissões Necessárias (se Custom Token)
```
Account:
  ├─ Cloudflare Tunnel: Edit ✅
  └─ Zero Trust: Edit ✅

Zone: (não necessário)
```

### 4. Gerar e Copiar Token
- Clicar em **"Continue to Summary"**
- Clicar em **"Create Token"**
- **COPIAR O TOKEN** (só aparece uma vez!)

### 5. Testar Token
```bash
export CF_API_TOKEN="<seu_token_aqui>"
export CF_ACCOUNT_ID="e22d8b77-730f-48c3-9c61-f3c4b1fc7327"

curl -X GET "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/tunnels" \
  -H "Authorization: Bearer $CF_API_TOKEN" \
  -H "Content-Type: application/json"
```

Se retornar lista de tunnels = ✅ Token válido!

---

## 🚀 ALTERNATIVA MAIS RÁPIDA: Atualizar Diretamente no Dashboard

**Já que o Cloudflared está sincronizando do Dashboard mesmo:**

### Dashboard → Zero Trust → Networks → Tunnels
1. Encontrar tunnel: `641d26a6-c464-4180-85e9-2f713b3a5535`
2. Clicar em **"Configure"** → **"Public Hostnames"**
3. Editar `gpt.agourakis.med.br`:
   ```
   Service: http://192.168.3.207:8091
   TLS Verify: ❌ Desabilitado
   Connect Timeout: 60s
   ```
4. **Save**
5. Aguardar 30-60s para propagação automática

---

## ✅ Validação

```bash
# Após atualizar (Dashboard ou API):
curl -s https://gpt.agourakis.med.br/health | python3 -m json.tool

# Deve retornar:
{
  "status": "healthy",
  "service": "DARWIN Meta-Research Brain",
  ...
}
```

---

## 📊 Por que o ConfigMap não funciona?

O Cloudflared detectou que há uma **configuração remota no Dashboard** (version=29) e está usando ela, ignorando o ConfigMap local. Isso é comportamento padrão quando o tunnel é gerenciado remotamente.

**Solução:** Atualizar a configuração remota (Dashboard ou API com token válido).


