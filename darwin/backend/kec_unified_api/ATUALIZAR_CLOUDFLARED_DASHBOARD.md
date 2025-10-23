# 🔧 Atualizar Cloudflared via Dashboard

**Data:** 2025-10-21 10:35 UTC  
**Status:** ConfigMap criado, mas precisa atualizar no Dashboard  
**Motivo:** Cloudflare gerencia a config remotamente via Dashboard

---

## 🔍 DESCOBERTA

O Cloudflared está pegando a configuração do **Cloudflare Dashboard** (remoto), não do ConfigMap local do Kubernetes.

### Configuração Atual (via Dashboard):
```
❌ gpt.agourakis.med.br → http://127.0.0.1:8091
❌ ollama.agourakis.med.br → http://127.0.0.1:11434
❌ chroma.agourakis.med.br → http://127.0.0.1:8000
✅ mcp.agourakis.med.br → http://127.0.0.1:3334 (funciona)
```

### Configuração Necessária:
```
✅ gpt.agourakis.med.br → http://darwin-rag-service.darwin-rag:8091
✅ ollama.agourakis.med.br → http://ollama-service.darwin-rag:11434
✅ chroma.agourakis.med.br → http://darwin-qdrant.darwin:8000
✅ mcp.agourakis.med.br → http://darwin-remote-mcp.darwin:8093
```

---

## 📋 COMO ATUALIZAR VIA DASHBOARD

### Passo 1: Acesse o Dashboard

```
URL: https://dash.cloudflare.com/
Login: Sua conta Cloudflare
```

### Passo 2: Navegue para Tunnels

```
Menu: Zero Trust > Networks > Tunnels
Tunnel: 641d26a6-c464-4180-85e9-2f713b3a5535
```

### Passo 3: Edite as Rotas Públicas

Clique na aba **"Public Hostname"**

---

## 🎯 ROTAS A CONFIGURAR

### 1. GPT (Darwin RAG++ API) ⭐ PRIORIDADE

```
Public hostname: gpt.agourakis.med.br
Service:
  Type: HTTP
  URL: darwin-rag-service.darwin-rag.svc.cluster.local:8091
  
Connect timeout: 300
No TLS Verify: ✅ (enabled)
```

**OU se não funcionar DNS interno:**
```
URL: http://192.168.3.207:8091
(usando IP do LoadBalancer)
```

---

### 2. API (Darwin Core)

```
Public hostname: api.agourakis.med.br
Service:
  Type: HTTP
  URL: darwin-core.darwin.svc.cluster.local:8090
  
Connect timeout: 300
No TLS Verify: ✅
```

---

### 3. Ollama (LLM)

```
Public hostname: ollama.agourakis.med.br
Service:
  Type: HTTP
  URL: ollama-service.darwin-rag.svc.cluster.local:11434
  
Connect timeout: 300
No TLS Verify: ✅
```

**Nota:** Ollama pode estar Pending (falta CPU), então pode não responder ainda.

---

### 4. Qdrant

```
Public hostname: chroma.agourakis.med.br
Service:
  Type: HTTP
  URL: darwin-qdrant.darwin.svc.cluster.local:8000
  
Connect timeout: 300
No TLS Verify: ✅
```

---

### 5. MCP Server (já funciona, mas pode melhorar)

```
Public hostname: mcp.agourakis.med.br
Service:
  Type: HTTP
  URL: darwin-remote-mcp.darwin.svc.cluster.local:8093
  
Connect timeout: 300
No TLS Verify: ✅
```

**Alternativa (se acima não funcionar):**
```
URL: http://192.168.3.207:8093
(IP do LoadBalancer externo)
```

---

### 6. MCP Local (RAG Local)

```
Public hostname: mcp-local.agourakis.med.br
Service:
  Type: HTTP
  URL: darwin-rag-service.darwin-rag.svc.cluster.local:8091
  
Connect timeout: 300
No TLS Verify: ✅
```

---

### 7. MCP Public (RAG Local)

```
Public hostname: mcp-public.agourakis.med.br
Service:
  Type: HTTP
  URL: darwin-rag-service.darwin-rag.svc.cluster.local:8091
  
Connect timeout: 300
No TLS Verify: ✅
```

---

### 8. App (Web Frontend via Envoy)

```
Public hostname: app.agourakis.med.br
Service:
  Type: HTTP
  URL: envoy-gateway.darwin.svc.cluster.local:80
  
Connect timeout: 300
No TLS Verify: ✅
```

---

## 🔧 SE DNS INTERNO NÃO FUNCIONAR

Use os IPs dos LoadBalancers:

| Serviço | LoadBalancer IP | Porta |
|---------|-----------------|-------|
| Darwin RAG API | 192.168.3.207 | 8091 |
| MCP Server | 192.168.3.207 | 8093 |
| Envoy Gateway | 192.168.3.207 | 80 |

Exemplo:
```
gpt.agourakis.med.br → http://192.168.3.207:8091
```

---

## 📱 PASSO A PASSO VISUAL

### Na página do Tunnel:

1. **Public Hostname Tab**
   - Lista todas as rotas configuradas

2. **Para cada hostname:**
   ```
   [Edit] → Alterar Service URL → Save
   ```

3. **Adicionar novo hostname (se necessário):**
   ```
   [Add a public hostname]
   → Subdomain: gpt
   → Domain: agourakis.med.br
   → Type: HTTP
   → URL: darwin-rag-service.darwin-rag.svc.cluster.local:8091
   → Save
   ```

---

## 🧪 TESTAR APÓS ALTERAÇÕES

```bash
# Aguarde 30-60 segundos para propagação

# Testar GPT (Darwin RAG++)
curl https://gpt.agourakis.med.br/health

# Deve retornar:
# {"status": "healthy", ...} ou similar

# Testar via script
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
./test_urls_cloudflare.sh
```

---

## ⚠️ IMPORTANTE

### DNS Interno vs LoadBalancer:

**Opção 1: DNS Interno (Melhor)**
```
darwin-rag-service.darwin-rag.svc.cluster.local:8091
```
- ✅ Funciona dentro do cluster
- ✅ Não depende de IP externo
- ✅ Mais seguro

**Opção 2: LoadBalancer IP (Fallback)**
```
192.168.3.207:8091
```
- ✅ Funciona sempre
- ⚠️ Precisa de rede acessível do pod Cloudflared
- ⚠️ IP pode mudar

---

## 🚨 TROUBLESHOOTING

### Erro: "Unable to reach origin"
```
Solução: Use LoadBalancer IP ao invés de DNS interno
Exemplo: http://192.168.3.207:8091
```

### Erro: "502 Bad Gateway"
```
Causa: Serviço não está rodando (pod offline)
Verificar: kubectl get pods -n darwin-rag
```

### Erro: "Connection timeout"
```
Causa: Timeout muito baixo ou serviço muito lento
Solução: Aumentar connectTimeout para 300s
```

### Erro: "DNS resolution failed"
```
Causa: Pod Cloudflared não consegue resolver DNS do K8s
Solução: Use LoadBalancer IP (192.168.3.207)
```

---

## 📊 STATUS DOS SERVIÇOS BACKEND

Antes de configurar, verifique se os serviços estão rodando:

```bash
# Darwin RAG API
kubectl get pods -n darwin-rag -l app=darwin-rag-api
# Deve estar: Running

# Ollama
kubectl get pods -n darwin-rag -l app=ollama
# Status atual: Pending (falta CPU)

# MCP Server
kubectl get pods -n darwin -l app=darwin-remote-mcp
# Deve estar: Running

# Darwin Core
kubectl get pods -n darwin -l app=darwin-core
# Deve estar: Running
```

---

## 🎯 PRIORIDADE PARA CUSTOM GPT

### Configure PRIMEIRO (essencial):

1. **gpt.agourakis.med.br** → darwin-rag-service:8091 ⭐
2. **mcp-local.agourakis.med.br** → darwin-rag-service:8091

### Configure DEPOIS (opcional):

3. api.agourakis.med.br → darwin-core:8090
4. ollama.agourakis.med.br → ollama-service:11434
5. chroma.agourakis.med.br → darwin-qdrant:8000
6. app.agourakis.med.br → envoy-gateway:80

---

## ✅ VERIFICAÇÃO FINAL

Após configurar no Dashboard:

```bash
# 1. Aguarde propagação (30-60s)
sleep 60

# 2. Teste URLs
./test_urls_cloudflare.sh

# 3. Teste específico do GPT endpoint
curl -X POST https://gpt.agourakis.med.br/rag-local/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "strategy": "hybrid_search"}'

# 4. Ver Swagger UI
xdg-open https://gpt.agourakis.med.br/docs
```

---

## 📚 REFERÊNCIAS

- ConfigMap criado: `/tmp/cloudflared-config-darwin.yaml`
- Services K8s: `kubectl get svc -n darwin-rag` e `kubectl get svc -n darwin`
- LoadBalancer IPs: 192.168.3.207 (múltiplos serviços)
- Tunnel ID: 641d26a6-c464-4180-85e9-2f713b3a5535

---

## 🎉 DEPOIS DE CONFIGURAR

### Custom GPT Actions (OpenAPI):

```yaml
servers:
  - url: https://gpt.agourakis.med.br
    description: Darwin RAG++ via Cloudflare
```

### Endpoints disponíveis:

```
POST /rag-local/query - Query RAG system
GET /rag-local/status - Status check
GET /health - Health check
GET /docs - API documentation
```

---

**Criado:** 2025-10-21 10:35 UTC  
**Dashboard:** https://dash.cloudflare.com/  
**Tunnel ID:** 641d26a6-c464-4180-85e9-2f713b3a5535  
**Próximo:** Atualizar rotas no Dashboard Cloudflare



