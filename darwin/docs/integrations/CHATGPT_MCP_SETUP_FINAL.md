# ChatGPT MCP - Setup Final (Sem Autenticação)

## ✅ Status: PRONTO PARA USO

O backend DARWIN está configurado **sem autenticação** no endpoint `/api/v1/plugins` para integração com ChatGPT MCP.

---

## 🎯 Configuração Rápida

### Opção 1: Tunnel Temporário (Funcionando AGORA)

```
URL: https://identifies-myrtle-nano-constant.trycloudflare.com/api/v1/plugins
Authentication: None
```

### Opção 2: Domínio Próprio (Após DNS Propagar)

```
URL: https://api.agourakis.med.br/api/v1/plugins
Authentication: None
```

---

## 🔍 Problema Identificado

### DNS Local Incorreto

```bash
$ nslookup api.agourakis.med.br
Name:	api.agourakis.med.br
Address: 192.168.3.207  # ❌ IP local incorreto
```

**Solução**: O Cloudflare Tunnel está configurado corretamente, mas o DNS local está resolvendo para um IP privado ao invés de usar o túnel do Cloudflare.

### Cloudflare Tunnel Status

```bash
$ cloudflared tunnel info darwin
NAME:     darwin
ID:       e22d8b77-730f-48c3-9c61-f3c4b1fc7327
STATUS:   ✅ Connected (gru02, gru13, gru17)
```

---

## ✅ Verificações Completas

### 1. Backend Funcionando Localmente

```bash
$ curl http://localhost:8091/api/v1/plugins
✅ HTTP/1.1 200 OK
✅ 10 plugins retornados
✅ Sem autenticação necessária
```

### 2. Middleware Desabilitado

```python
# app/main.py (linha 455-461)
# TEMPORARILY DISABLED for ChatGPT MCP integration
# app.add_middleware(PublicAccessMiddleware)
```

### 3. Endpoints Públicos Configurados

```python
# app/middleware/security.py (linha 26-36)
ALLOWED_PUBLIC_PATHS = [
    "/health",
    "/docs",
    "/openapi.json",
    "/api/v1/plugins",     # ✅ Público
    "/oauth",              # ✅ Público
    "/.well-known",        # ✅ Público
]
```

### 4. OAuth Discovery Implementado (Opcional)

```bash
$ curl http://localhost:8091/.well-known/oauth-authorization-server
✅ 200 OK - OAuth metadata disponível
```

---

## 📋 10 Plugins Disponíveis

1. **Biomaterials Master's Research** - Scaffold analysis, KEC, Percolation, GNN
2. **HuggingFace Core** - Model Hub, vLLM, Embeddings, Fine-tuning
3. **Heliobiology Research** - Solar/geomagnetic correlations with mental states
4. **Psychiatry & Neuroscience** - Clinical psychiatry with NLP models
5. **Complex Systems & Cognition** - Network analysis, agent-based modeling
6. **Internal Medicine** - Clinical decision support, biomarker interpretation
7. **Philosophy & Critical Thinking** - Argument analysis, concept mapping
8. **Meta-Discovery Engine** - Autonomous cross-domain scientific discovery
9. **Chemistry & Drug Discovery** - Molecular analysis, ADMET, retrosynthesis
10. **Physics & Simulations** - Classical/quantum mechanics, CFD, thermodynamics

**Total**: 103+ endpoints científicos

---

## 🚀 Como Configurar no ChatGPT

### Passo 1: Abra ChatGPT Settings

1. Clique em **Settings** (ícone de engrenagem)
2. Vá em **MCP Connectors** ou **Custom GPTs**

### Passo 2: Add New Connector

```
Name: DARWIN Meta-Discovery
URL: https://identifies-myrtle-nano-constant.trycloudflare.com/api/v1/plugins
Authentication: None (No Authentication)
```

### Passo 3: Teste

Pergunte ao ChatGPT:

```
"List all DARWIN plugins"
"What scientific domains does DARWIN cover?"
"Search for biomaterials scaffolds research"
```

---

## 🔧 Troubleshooting

### Se der 403 Forbidden

**Causa**: DNS local resolvendo para IP privado (192.168.3.207).

**Soluções**:

1. **Use o tunnel temporário** (recomendado):
   ```
   https://identifies-myrtle-nano-constant.trycloudflare.com/api/v1/plugins
   ```

2. **Limpe o cache DNS**:
   ```bash
   sudo systemd-resolve --flush-caches
   sudo resolvectl flush-caches
   ```

3. **Use DNS público** (Google ou Cloudflare):
   ```bash
   # Adicione ao /etc/resolv.conf
   nameserver 1.1.1.1
   nameserver 8.8.8.8
   ```

4. **Aguarde propagação DNS** (24-48 horas):
   - O Cloudflare já está configurado corretamente
   - Apenas DNS local está cacheando IP antigo

### Se der Connection Refused

**Verifique o backend**:
```bash
ps aux | grep uvicorn
# Deve mostrar: python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8091
```

**Verifique o tunnel**:
```bash
ps aux | grep cloudflared
# Deve mostrar: cloudflared tunnel run darwin
```

### Se der 404 Not Found

**Verifique a URL** - deve ser exatamente:
```
/api/v1/plugins
```

Sem barra no final, sem parâmetros extras.

---

## 📊 Logs de Sucesso

```
INFO:     127.0.0.1:45566 - "GET /api/v1/plugins HTTP/1.1" 200 OK
INFO:     23.98.186.69:0 - "GET /health HTTP/1.1" 200 OK
```

**23.98.186.69** = IP do ChatGPT acessando com sucesso o endpoint `/health`

---

## 🔐 Autenticação para Endpoints de Ação

Endpoints de **leitura** são públicos. Endpoints de **ação** requerem token:

```bash
# Público (sem auth)
GET /api/v1/plugins
GET /api/v1/plugins/{plugin_id}
GET /health

# Requer token Bearer
POST /api/v1/plugins/chemistry/molecules/admet
POST /api/v1/plugins/physics/mechanics/simulate
POST /api/v1/mcp/save
GET  /api/v1/mcp/search?query=...
```

**Token**: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`

---

## 📝 Próximos Passos

1. **Configure no ChatGPT** usando tunnel temporário
2. **Teste os 10 plugins** disponíveis
3. **Aguarde propagação DNS** para usar domínio próprio (24-48h)
4. **Monitore logs** em `/tmp/darwin_final.log`

---

## ✅ Checklist Final

- [x] Backend rodando (localhost:8091)
- [x] 10 plugins carregados
- [x] Autenticação removida de `/api/v1/plugins`
- [x] Middleware desabilitado
- [x] Tunnel Cloudflare ativo
- [x] OAuth discovery implementado (opcional)
- [x] Endpoint testado localmente (200 OK)
- [x] Tunnel temporário criado
- [ ] Configurado no ChatGPT MCP
- [ ] Testado com ChatGPT

---

**Data**: 2025-10-06
**Status**: 🟢 **PRONTO PARA CHATGPT MCP**
**Backend**: localhost:8091
**Tunnel**: https://identifies-myrtle-nano-constant.trycloudflare.com
**Plugins**: 10 (103+ endpoints)
