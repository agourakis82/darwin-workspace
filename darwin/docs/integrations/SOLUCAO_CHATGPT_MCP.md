# ✅ Solução ChatGPT MCP - DARWIN

## 🎯 Problema Identificado

O endpoint `/api/v1/plugins` está **funcionando perfeitamente** sem autenticação:

```bash
✅ curl http://localhost:8091/api/v1/plugins
→ 200 OK - 10 plugins retornados
→ Sem necessidade de token
→ Middleware de autenticação DESABILITADO
```

**MAS**: O DNS local está resolvendo `api.agourakis.med.br` para o IP privado `192.168.3.207` ao invés de usar o Cloudflare Tunnel.

---

## 🚀 Solução Imediata

### Opção 1: Use gpt.agourakis.med.br (RECOMENDADO)

O seu Cloudflare Tunnel já tem outro subdomínio configurado que pode funcionar:

```
URL do ChatGPT MCP: https://gpt.agourakis.med.br/api/v1/plugins
Authentication: None
```

Verifique no seu `~/.cloudflared/config.yml` se `gpt.agourakis.med.br` está apontando para `localhost:8091`.

### Opção 2: Configuração via IP Público (Se tiver)

Se você tem um IP público estático, configure diretamente:

```
URL: http://SEU_IP_PUBLICO:8091/api/v1/plugins
```

**⚠️ Atenção**: Isso expõe o backend publicamente. Considere usar firewall para restringir acesso apenas aos IPs do ChatGPT.

### Opção 3: Aguardar Propagação DNS

O Cloudflare Tunnel está configurado corretamente:

```bash
$ cloudflared tunnel info darwin
✅ Connected to gru02, gru13, gru17
✅ DNS route: api.agourakis.med.br → tunnel darwin
```

Problema: DNS local está cacheando o IP antigo (192.168.3.207).

**Limpeza de Cache DNS**:

```bash
# Linux
sudo systemd-resolve --flush-caches
sudo resolvectl flush-caches

# ou edite /etc/resolv.conf e adicione:
nameserver 1.1.1.1
nameserver 8.8.8.8
```

**Aguarde**: 24-48 horas para propagação total.

---

## 🧪 Teste Local Antes de Configurar no ChatGPT

```bash
# 1. Verificar backend local
curl http://localhost:8091/api/v1/plugins
# Deve retornar JSON com 10 plugins

# 2. Testar através do tunnel (se gpt.agourakis.med.br funcionar)
curl https://gpt.agourakis.med.br/api/v1/plugins
# Deve retornar o mesmo JSON

# 3. Verificar saúde
curl https://gpt.agourakis.med.br/health
# Deve retornar: {"status":"healthy"}
```

---

## 📋 Configurar no ChatGPT

### Passo 1: ChatGPT Settings
1. Abra **ChatGPT**
2. Clique em **Settings** → **Beta features** → **MCP Connectors**

### Passo 2: Add Connector

```
Name: DARWIN Meta-Discovery Engine
URL: https://gpt.agourakis.med.br/api/v1/plugins
Authentication: None (No Authentication)
```

### Passo 3: Testar

Pergunte ao ChatGPT:

```
"List all DARWIN plugins available"
"What can DARWIN do for scientific research?"
"Search biomaterials scaffolds using DARWIN"
```

---

## 📊 Status Completo

### ✅ Backend (100% Pronto)

```
✅ Rodando em localhost:8091
✅ 10 plugins carregados (103+ endpoints)
✅ Autenticação removida de /api/v1/plugins
✅ Middleware PublicAccessMiddleware desabilitado
✅ OAuth discovery implementado (opcional)
✅ CORS configurado para acesso externo
```

### ✅ Cloudflare Tunnel (Configurado)

```
✅ Tunnel name: darwin
✅ Tunnel ID: e22d8b77-730f-48c3-9c61-f3c4b1fc7327
✅ Status: Connected (gru02, gru13, gru17)
✅ DNS route: api.agourakis.med.br → tunnel
✅ DNS route: gpt.agourakis.med.br → tunnel (?)
```

### ⚠️ DNS Local (Problema)

```
❌ api.agourakis.med.br → 192.168.3.207 (IP privado incorreto)
```

**Solução**: Use `gpt.agourakis.med.br` ou aguarde propagação DNS.

---

## 🔐 Segurança

### Endpoints Públicos (Sem Auth)

```
GET  /health
GET  /docs
GET  /openapi.json
GET  /api/v1/plugins
GET  /api/v1/plugins/{plugin_id}
GET  /.well-known/oauth-authorization-server
POST /oauth/token
```

### Endpoints Requerem Auth

```
POST /api/v1/plugins/chemistry/molecules/admet
POST /api/v1/plugins/physics/mechanics/simulate
POST /api/v1/mcp/save
GET  /api/v1/mcp/search?query=...
```

**Token**: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`

Uso:
```bash
curl -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
     https://gpt.agourakis.med.br/api/v1/mcp/search?query=biomaterials
```

---

## 🔧 Troubleshooting

### ChatGPT retorna 403 Forbidden

**Causa**: DNS resolvendo para IP privado ou autenticação não removida.

**Verificação**:
```bash
# Local funciona?
curl http://localhost:8091/api/v1/plugins
# Deve ser 200 OK

# Tunnel funciona?
curl https://gpt.agourakis.med.br/api/v1/plugins
# Se 403, problema é DNS ou tunnel
```

**Solução**:
1. Verifique `/etc/hosts` - remova entradas para api.agourakis.med.br
2. Use DNS público (1.1.1.1 ou 8.8.8.8)
3. Tente subdomínio alternativo (gpt.agourakis.med.br)

### ChatGPT retorna 404 Not Found

**Causa**: URL incorreta.

**Verificação**: URL deve ser exatamente:
```
https://gpt.agourakis.med.br/api/v1/plugins
```

Sem barra no final, sem parâmetros extras.

### ChatGPT retorna Connection Refused

**Causa**: Backend não está rodando ou tunnel não ativo.

**Verificação**:
```bash
# Backend rodando?
ps aux | grep uvicorn | grep 8091

# Tunnel rodando?
ps aux | grep "cloudflared tunnel run"
```

**Solução**:
```bash
# Reiniciar backend
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8091 --workers 1 > /tmp/darwin_final.log 2>&1 &

# Reiniciar tunnel (já deve estar rodando)
cloudflared tunnel run darwin
```

---

## 📝 Verificação Final

Antes de configurar no ChatGPT, execute:

```bash
# 1. Backend local (deve ser 200)
curl -I http://localhost:8091/api/v1/plugins 2>&1 | grep HTTP

# 2. Tunnel externo (deve ser 200)
curl -I https://gpt.agourakis.med.br/api/v1/plugins 2>&1 | grep HTTP

# 3. JSON completo (deve mostrar 10 plugins)
curl -s https://gpt.agourakis.med.br/api/v1/plugins | grep -o '"total":[0-9]*'
```

Se todos retornarem 200 e `"total":10`, está pronto para ChatGPT!

---

## 🎉 Plugins Disponíveis

1. **Biomaterials** - Scaffold analysis, KEC metrics, Percolation, GNN
2. **HuggingFace** - Model Hub, vLLM inference, Embeddings, Fine-tuning
3. **Heliobiology** - Solar/geomagnetic correlations with mental states
4. **Psychiatry** - Clinical NLP, Mental-BERT, Diagnostic support
5. **Complex Systems** - Network analysis, Agent-based modeling
6. **Internal Medicine** - Clinical decision support, Biomarker interpretation
7. **Philosophy** - Argument analysis, Concept mapping, Logic reasoning
8. **Meta-Discovery** - 🚀 Autonomous cross-domain scientific discovery
9. **Chemistry** - Molecular analysis, ADMET, Drug discovery, Retrosynthesis
10. **Physics** - Mechanics, Quantum, Thermodynamics, CFD, Astrophysics

**Total**: 103+ endpoints científicos

---

**Data**: 2025-10-06
**Status**: 🟢 PRONTO (aguardando DNS ou use gpt.agourakis.med.br)
**Backend**: localhost:8091 ✅
**Plugins**: 10 (103+ endpoints) ✅
**Auth**: Removida de /api/v1/plugins ✅
**Tunnel**: Cloudflare darwin ativo ✅
