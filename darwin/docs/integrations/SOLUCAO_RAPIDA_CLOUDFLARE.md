# ⚡ Solução Rápida - ChatGPT MCP 403 Error

## 🎯 Problema

```
Client error '403 Forbidden' for url 'https://gpt.agourakis.med.br/api/v1/plugins'
```

## ✅ Causa Identificada

**Cloudflare está bloqueando o User-Agent do ChatGPT!**

Seu backend está **100% funcional** - o problema é o Cloudflare WAF.

---

## 🚀 Solução Mais Rápida (5 minutos)

### 1. Acesse Cloudflare Dashboard

https://dash.cloudflare.com

### 2. Selecione Domínio

`agourakis.med.br`

### 3. Vá em Security → WAF

Clique em **Security** no menu esquerdo, depois **WAF**

### 4. Desabilite Bot Fight Mode (Teste)

- Clique em **Tools** → **Bot Fight Mode**
- **Desabilite temporariamente**
- Teste no ChatGPT

**OU** (melhor):

### 5. Crie Regra para Permitir ChatGPT

- **Security** → **WAF** → **Custom Rules**
- **Create Rule**:

```
Rule name: Allow ChatGPT MCP
Expression: (http.host eq "gpt.agourakis.med.br")
Action: Skip (All remaining custom rules)
```

Ou mais específico:

```
Expression:
(http.host eq "gpt.agourakis.med.br" and http.request.uri.path contains "/api/v1/plugins")

Action: Allow
```

### 6. Teste Novamente no ChatGPT

```
URL: https://gpt.agourakis.med.br/api/v1/plugins
Auth: None
```

Deve funcionar! ✅

---

## 🔧 Alternativa: Use Outro Subdomínio

Se não conseguir configurar Cloudflare, use `api.agourakis.med.br` sem proxy:

### 1. No Cloudflare DNS

```
Type: CNAME
Name: api
Target: gpt.agourakis.med.br
Proxy: OFF (cinza/nuvem desabilitada)
```

### 2. No ChatGPT MCP

```
URL: https://api.agourakis.med.br/api/v1/plugins
```

---

## 🧪 Teste Manual

```bash
# Antes da configuração (deve dar 403)
curl -H "User-Agent: ChatGPT-User/1.0" https://gpt.agourakis.med.br/api/v1/plugins

# Depois da configuração (deve dar 200)
curl -H "User-Agent: ChatGPT-User/1.0" https://gpt.agourakis.med.br/api/v1/plugins
```

---

## ✅ Confirmação

Backend está funcionando perfeitamente:

```
✅ Endpoint público: /api/v1/plugins
✅ Sem autenticação necessária
✅ 10 plugins carregados
✅ CORS configurado
✅ Logs mostram acessos externos bem-sucedidos (179.125.169.148)
```

**Só precisa liberar no Cloudflare!** 🎯

---

**Ação Imediata**: Vá em https://dash.cloudflare.com e desabilite Bot Fight Mode para `gpt.agourakis.med.br`
