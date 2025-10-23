# 📊 Status URLs Cloudflare - Darwin

**Data:** 2025-10-21 10:30 UTC  
**Teste:** ✅ Concluído  
**Domínio:** agourakis.med.br

---

## 🧪 RESULTADO DOS TESTES

| URL | Status | Porta Local | Problema |
|-----|--------|-------------|----------|
| https://ollama.agourakis.med.br | ⚠️ 403 | 11434 | Serviço não escutando em 127.0.0.1 |
| https://chroma.agourakis.med.br | ⚠️ 410 | 8000 | Serviço não disponível |
| https://gpt.agourakis.med.br | ⚠️ 502 | 8091 | Bad Gateway (serviço offline) |
| https://api.agourakis.med.br | ❌ Timeout | 8091 | Unreachable |
| https://app.agourakis.med.br | ❌ Timeout | 3000 | Unreachable |
| https://mcp.agourakis.med.br | ✅ 200 | 3334 | **FUNCIONANDO** ✅ |
| https://mcp-local.agourakis.med.br | ⚠️ 404 | 3335 | Endpoint não existe |
| https://mcp-public.agourakis.med.br | ⚠️ 404 | 3335 | Endpoint não existe |

---

## 🔍 DIAGNÓSTICO

### ✅ O Que Está Funcionando:
```
✅ Cloudflared: Conectado (8 túneis ativos)
✅ MCP Server (3334): Respondendo corretamente
✅ DNS: Todos os subdomínios resolvem
✅ SSL: Certificados válidos (Cloudflare)
```

### ❌ Problema Principal:
**Cloudflared está apontando para `127.0.0.1` (localhost do POD), não para os serviços do Kubernetes.**

#### Como está (ERRADO):
```yaml
# Cloudflared rodando no pod, tentando acessar localhost
- hostname: gpt.agourakis.med.br
  service: http://127.0.0.1:8091  # ❌ Não funciona (localhost do pod)
```

#### Como deveria ser (CORRETO):
```yaml
# Cloudflared acessando serviços do Kubernetes
- hostname: gpt.agourakis.med.br
  service: http://darwin-rag-service.darwin-rag:8091  # ✅ Service name do K8s
```

---

## 🛠️ SOLUÇÕES

### Opção 1: Reconfigorar Cloudflared para usar Services do K8s (RECOMENDADO)

#### Passo 1: Criar ConfigMap com nova configuração

```bash
cat > /tmp/cloudflared-config.yaml << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: cloudflared-config
  namespace: darwin
data:
  config.yaml: |
    tunnel: 641d26a6-c464-4180-85e9-2f713b3a5535
    credentials-file: /etc/cloudflared/creds/credentials.json
    
    ingress:
      # Ollama (K8s service)
      - hostname: ollama.agourakis.med.br
        service: http://ollama-service.darwin-rag:11434
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      # Qdrant (se existir no K8s)
      - hostname: chroma.agourakis.med.br
        service: http://chroma-service.default:8000
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      # Darwin RAG++ API ⭐
      - hostname: gpt.agourakis.med.br
        service: http://darwin-rag-service.darwin-rag:8091
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      # Darwin Core API
      - hostname: api.agourakis.med.br
        service: http://darwin-core.darwin:8090
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      # Darwin Web App (se existir)
      - hostname: app.agourakis.med.br
        service: http://darwin-frontend.darwin:3000
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      # MCP Server (já funciona)
      - hostname: mcp.agourakis.med.br
        service: http://darwin-remote-mcp.darwin:3334
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      # MCP RAG Local
      - hostname: mcp-local.agourakis.med.br
        service: http://darwin-remote-mcp.darwin:3335
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      - hostname: mcp-public.agourakis.med.br
        service: http://darwin-remote-mcp.darwin:3335
        originRequest:
          connectTimeout: 300s
          noTLSVerify: true
      
      # Catch-all
      - service: http_status:404
EOF

# Aplicar ConfigMap
kubectl apply -f /tmp/cloudflared-config.yaml
```

#### Passo 2: Atualizar Deployment para usar ConfigMap

```bash
kubectl patch deployment cloudflared -n darwin --type='json' -p='[
  {
    "op": "add",
    "path": "/spec/template/spec/volumes/-",
    "value": {
      "name": "config",
      "configMap": {
        "name": "cloudflared-config"
      }
    }
  },
  {
    "op": "add",
    "path": "/spec/template/spec/containers/0/volumeMounts/-",
    "value": {
      "name": "config",
      "mountPath": "/etc/cloudflared",
      "readOnly": true
    }
  },
  {
    "op": "replace",
    "path": "/spec/template/spec/containers/0/args",
    "value": [
      "tunnel",
      "--config",
      "/etc/cloudflared/config.yaml",
      "run"
    ]
  }
]'
```

---

### Opção 2: Via Cloudflare Dashboard (Mais Fácil)

1. **Acesse:** https://dash.cloudflare.com/
2. **Navegue:** Zero Trust > Networks > Tunnels
3. **Clique:** Tunnel 641d26a6-c464-4180-85e9-2f713b3a5535
4. **Aba:** "Public Hostname"
5. **Edite cada hostname:**

#### Para cada URL, configure:

**GPT (Darwin RAG++):**
```
Public hostname: gpt.agourakis.med.br
Service:
  - Type: HTTP
  - URL: darwin-rag-service.darwin-rag:8091
     OU (se não funcionar)
  - URL: 192.168.3.207:8091 (IP do LoadBalancer)
```

**API (Darwin Core):**
```
Public hostname: api.agourakis.med.br
Service:
  - Type: HTTP
  - URL: darwin-core.darwin:8090
```

**Ollama:**
```
Public hostname: ollama.agourakis.med.br
Service:
  - Type: HTTP
  - URL: ollama-service.darwin-rag:11434
```

---

### Opção 3: Usar LoadBalancer IPs (Temporário)

Como você tem LoadBalancer expondo `192.168.3.207`, pode configurar Cloudflared para apontar para esses IPs:

```yaml
- hostname: gpt.agourakis.med.br
  service: http://192.168.3.207:8091
```

Mas isso só funciona se o Cloudflared conseguir acessar essa rede (192.168.3.x).

---

## 🎯 PARA CUSTOM GPT (Situação Atual)

### ✅ URL que FUNCIONA AGORA:
```
https://mcp.agourakis.med.br
```

Esta URL está funcionando e pode ser usada temporariamente para Custom GPT, mas os endpoints são diferentes:
- `/darwinSearchMemory` (POST)
- `/darwinSaveMemory` (POST)
- `/health` (GET)

### ⏳ URL IDEAL (quando corrigida):
```
https://gpt.agourakis.med.br
```

Endpoints RAG++:
- `/rag-local/query` (POST)
- `/rag-local/status` (GET)
- `/health` (GET)
- `/docs` (GET)

---

## 📋 VERIFICAR SERVIÇOS K8S

Antes de reconfigurar, vamos verificar quais services existem:

```bash
# Listar services em darwin-rag
kubectl get svc -n darwin-rag

# Listar services em darwin
kubectl get svc -n darwin

# Ver detalhes do service RAG
kubectl describe svc darwin-rag-service -n darwin-rag

# Ver pods RAG
kubectl get pods -n darwin-rag
```

---

## 🚨 STATUS ATUAL DOS SERVIÇOS BACKEND

```bash
# Verificar se RAG API está rodando
kubectl get pods -n darwin-rag -l app=darwin-rag-api

# Verificar se Ollama está rodando
kubectl get pods -n darwin-rag -l app=ollama

# Verificar MCP (que funciona)
kubectl get pods -n darwin -l app=darwin-remote-mcp
```

**Lembre-se:** A última verificação mostrou:
- ⏳ Ollama: Pending (Insufficient CPU)
- ⏳ Darwin RAG API: ErrImageNeverPull
- ✅ MCP Server: Running

Então mesmo corrigindo o Cloudflared, os serviços precisam estar Running para funcionar.

---

## 🎯 PRIORIDADES

### 1. IMEDIATO (Para Custom GPT funcionar):

#### Opção A: Usar MCP Server (já funciona)
```
URL: https://mcp.agourakis.med.br
Endpoints:
  - POST /darwinSearchMemory
  - POST /darwinSaveMemory
```

Configure Custom GPT com este endpoint temporariamente.

#### Opção B: Port-forward + Ngrok (temporário)
```bash
# Em um terminal
kubectl port-forward -n darwin-rag svc/darwin-rag-service 8091:8091

# Em outro terminal
ngrok http 8091

# Use a URL ngrok no Custom GPT
```

### 2. CURTO PRAZO (Corrigir infra):

1. ✅ Resolver Ollama (CPU) e Darwin RAG API (imagem)
2. ✅ Reconfigurar Cloudflared para usar services K8s
3. ✅ Testar URLs públicas novamente
4. ✅ Configurar Custom GPT com URL definitiva

---

## 📚 COMANDOS ÚTEIS

```bash
# Ver configuração atual do Cloudflared
kubectl logs -n darwin -l app=cloudflared | grep ingress | tail -1 | jq

# Restart Cloudflared (após mudanças)
kubectl rollout restart deployment cloudflared -n darwin

# Verificar connectivity do pod Cloudflared
kubectl exec -it -n darwin deployment/cloudflared -- sh
# Dentro do pod:
curl http://darwin-rag-service.darwin-rag:8091/health
```

---

## ✅ RESUMO

### Status Atual:
- ✅ Cloudflared: Conectado (túneis ativos)
- ✅ MCP Server: Funcionando (https://mcp.agourakis.med.br)
- ❌ Outros serviços: Não acessíveis (config aponta para 127.0.0.1)

### Para Custom GPT AGORA:
```
Use: https://mcp.agourakis.med.br
Endpoints: /darwinSearchMemory, /darwinSaveMemory
```

### Para Custom GPT IDEAL:
```
1. Corrigir config Cloudflared (apontar para services K8s)
2. Garantir pods estão Running (Ollama, RAG API)
3. Usar: https://gpt.agourakis.med.br
4. Endpoints: /rag-local/query, /rag-local/status
```

---

**Criado:** 2025-10-21 10:30 UTC  
**Próximo passo:** Reconfigurar Cloudflared OU usar MCP temporariamente  
**Documentos:** URLS_PUBLICAS_CLOUDFLARE.md, test_urls_cloudflare.sh



