# ⚠️ Corrigir Erro 523 - Cloudflare

## O que é o Erro 523?

**Erro 523:** "Origin is unreachable" - O Cloudflare não consegue conectar ao seu servidor.

## ✅ Diagnóstico Atual

```
✓ Cloudflare Tunnel: CONECTADO (4 conexões ativas)
✓ Backend API: FUNCIONANDO (porta 8091)
✓ Configuração Local: CORRETA
```

**Problema:** Configuração no Cloudflare Dashboard

---

## 🔧 Como Corrigir

### Passo 1: Login no Cloudflare Dashboard

1. Acesse: https://dash.cloudflare.com/
2. Selecione o domínio: **agourakis.med.br**

### Passo 2: Verificar DNS

1. Vá em: **DNS** → **Records**

2. Procure o registro `api.agourakis.med.br`

3. **Verifique se:**
   - **Type:** CNAME
   - **Name:** api
   - **Target:** `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com`
   - **Proxy status:** 🟠 Proxied (laranja) ✅

4. **Se não existir, CRIE:**
   - Click **Add record**
   - Type: **CNAME**
   - Name: **api**
   - Target: **e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com**
   - Proxy status: **Proxied** (ative o botão laranja)
   - Click **Save**

### Passo 3: Verificar Tunnel

1. Vá em: **Access** → **Tunnels** (ou **Zero Trust** → **Networks** → **Tunnels**)

2. Procure o tunnel: **darwin**

3. **Verifique se está:**
   - Status: 🟢 **HEALTHY** (verde)
   - Active connectors: **4/4**

4. **Se não estiver healthy:**
   - Click no tunnel
   - Click **Configure**
   - Verifique se as Public Hostnames estão corretas:
     - **Hostname:** api.agourakis.med.br
     - **Service:** http://127.0.0.1:8091

### Passo 4: Limpar Cache do Cloudflare

1. Vá em: **Caching** → **Configuration**
2. Click: **Purge Everything**
3. Confirme

---

## 🧪 Teste Após Correção

Aguarde **2-5 minutos** após fazer as mudanças, então teste:

```bash
curl https://api.agourakis.med.br/health
```

Deve retornar:
```json
{"status":"healthy","service":"Darwin Meta-Research Brain",...}
```

---

## 🔍 Verificação Rápida

**No seu terminal local, rode:**

```bash
# 1. Verificar se o tunnel está conectado
ps aux | grep cloudflared | grep -v grep

# 2. Verificar se o backend responde
curl http://localhost:8091/health

# 3. Ver logs do tunnel
tail -f /opt/darwin/logs/cloudflared-new.log
```

**Todos devem estar OK! O problema é no DNS do Cloudflare.**

---

## ✅ Configuração Correta Esperada

### DNS Record (Cloudflare Dashboard)

| Type  | Name | Content                                           | Proxy  |
|-------|------|---------------------------------------------------|--------|
| CNAME | api  | e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com | 🟠 Proxied |

### Tunnel Configuration

**Public Hostname:**
- Subdomain: `api`
- Domain: `agourakis.med.br`
- Path: (empty)
- Service Type: `HTTP`
- URL: `127.0.0.1:8091`

---

## ⚠️ Erros Comuns

### ❌ DNS em "DNS Only" (cinza)
**Solução:** Clique no ícone para mudar para "Proxied" (laranja)

### ❌ CNAME apontando para IP
**Solução:** Deve apontar para `.cfargotunnel.com`, não para IP

### ❌ Tunnel Inactive
**Solução:** Reinicie o tunnel localmente:
```bash
/opt/darwin/restart-darwin-native.sh
```

---

## 📞 Ainda com problemas?

Se após seguir todos os passos ainda tiver erro 523:

1. **Verifique firewall:**
   ```bash
   sudo ufw status
   ```

2. **Reinicie o tunnel:**
   ```bash
   pkill cloudflared
   cloudflared tunnel run darwin
   ```

3. **Aguarde propagação DNS:** 5-10 minutos

---

## 🎯 Resultado Esperado

Após corrigir, você deve conseguir:

1. ✅ Acessar `https://api.agourakis.med.br/health` e ver resposta JSON
2. ✅ Configurar o Custom GPT com o schema
3. ✅ Testar no Custom GPT e receber respostas

---

**O Cloudflare Tunnel está funcionando localmente!**
**Só precisa acertar a configuração DNS no dashboard.**
