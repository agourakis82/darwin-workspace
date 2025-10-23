# 🔧 CORREÇÃO CLOUDFLARE - Via Dashboard

**Data:** 2025-10-21  
**Status:** ⚠️ **REQUER AÇÃO MANUAL NO DASHBOARD**

---

## 🔴 Problema

- ❌ ClusterIP do Service K8s não responde (`10.43.22.105` e anteriores)
- ❌ API do Cloudflare não permite atualização de configuração (Error 7003)
- ❌ Custom GPT recebe Error 1033 ou 502

---

## ✅ Solução: LoadBalancer IP

**IP que funciona:** `192.168.3.207:8091`

```bash
✅ Teste confirmado:
curl http://192.168.3.207:8091/health
{"status":"healthy","service":"DARWIN Meta-Research Brain"...}
```

---

## 📋 AÇÃO NECESSÁRIA: Atualizar no Dashboard Cloudflare

### 1. Acessar Cloudflare Dashboard
1. Login em: https://dash.cloudflare.com/
2. Ir para: **Zero Trust** → **Networks** → **Tunnels**
3. Encontrar tunnel: **641d26a6-c464-4180-85e9-2f713b3a5535**

### 2. Editar Configuração (Public Hostnames)
Configurar o hostname `gpt.agourakis.med.br`:

| Campo | Valor |
|-------|-------|
| **Hostname** | `gpt.agourakis.med.br` |
| **Service** | `http://192.168.3.207:8091` |
| **TLS Verify** | ❌ Disabled (unchecked) |
| **Connect Timeout** | `60s` |

### 3. Salvar e Aguardar
- Clicar em **Save** / **Update**
- Aguardar 30-60 segundos para propagação
- O Cloudflared k8s detectará automaticamente a nova config

---

## 🧪 Validação Após Atualizar

```bash
# Teste 1: Health Check
curl -s https://gpt.agourakis.med.br/health | head -5

# Teste 2: RAG Status
curl -s https://gpt.agourakis.med.br/rag-local/status | head -20

# Teste 3: Custom GPT
# No ChatGPT Custom GPT, tentar:
# "Call the gpt.agourakis.med.br API with the getHealth operation"
```

---

## 🔍 Por que LoadBalancer e não Pod IP?

| Tipo | IP | Problema |
|------|-----|----------|
| **Pod IP** | `10.42.0.208` | ❌ Muda a cada restart do pod |
| **ClusterIP** | `10.43.22.105` | ❌ Não responde (bug do K3s) |
| **LoadBalancer** | `192.168.3.207` | ✅ Estável e acessível |

---

## 📌 Informações de Login

- **Dashboard:** https://dash.cloudflare.com/
- **Email:** (você sabe)
- **Senha:** Urso1982

---

## ⚠️ IMPORTANTE

**NÃO PODEMOS FAZER ISSO VIA API** porque o token não tem permissão para alterar configurações de tunnel (Error 7003). É necessário fazer via Dashboard.

---

## 📊 Status Atual dos Serviços

```
✅ Cloudflared: Running (2 replicas)
✅ Darwin RAG API: Running (1 replica)
✅ Qdrant: Running
✅ Ollama: Running
✅ LoadBalancer: Acessível em 192.168.3.207:8091

❌ Cloudflare Tunnel: Configurado com IP errado (10.43.164.40)
❌ Endpoint público: Retorna 502/1033
```

---

## 🚀 Após Corrigir no Dashboard

O Custom GPT deverá funcionar perfeitamente com o schema em:
`/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/CUSTOM_GPT_SCHEMA_CORRETO.json`

**Base URL:** `https://gpt.agourakis.med.br`

**Endpoints disponíveis:**
- `GET /health` → Health Check
- `GET /rag-local/status` → RAG Status
- `POST /rag-local/query` → Query RAG
- `POST /search-memory` → Search Memory
- `POST /save-memory` → Save Memory


