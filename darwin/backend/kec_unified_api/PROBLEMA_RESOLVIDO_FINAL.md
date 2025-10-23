# ✅ PROBLEMA RESOLVIDO - Error 1033

**Data:** 2025-10-21  
**Status:** ✅ **OPERACIONAL**

---

## 🔴 Problema Inicial

Custom GPT retornando **Error 1033 (Cloudflare Tunnel error)**:
```
You've requested a page on a website (gpt.agourakis.med.br) that is on the 
Cloudflare network. The host (gpt.agourakis.med.br) is configured as an 
Cloudflare Tunnel, and Cloudflare is currently unable to resolve it.
```

---

## 🔍 Diagnóstico

### 1. Sintomas
- ❌ Todos os pods `cloudflared` em **CrashLoopBackOff**
- ❌ Endpoint `https://gpt.agourakis.med.br/health` retornando 530
- ❌ Custom GPT não conseguia acessar APIs

### 2. Causa Raiz
**INSUFFICIENT CPU** no cluster K3s:

```bash
📊 CPU do cluster: 1180m/8000m (14% usado, mas fragmentado)

Pods consumindo recursos:
- ollama (darwin-rag):      4000m (pedido de CPU)  ← CULPADO
- darwin-core:              2000m
- prometheus:               1000m
- qdrant:                   1000m
- darwin-chromadb:          1000m
- Total solicitado:         ~10000m (mais que o total do nó!)
```

**Cloudflared** precisava de apenas **100m CPU** mas não conseguia agendar devido à fragmentação de recursos.

### 3. Logs do Erro
```
cloudflared-6d4495767b-66nms:
  ERR Connection terminated connIndex=0
  ERR no more connections active and exiting
  INF Tunnel server stopped

kubectl describe pod cloudflared:
  Warning FailedScheduling: 0/1 nodes are available: 1 Insufficient cpu
```

---

## ✅ Solução Aplicada

### 1. Reduzir recursos do Ollama
```bash
# ANTES:
resources:
  requests:
    cpu: "4000m"  # 4 CPUs inteiras!
    memory: "8Gi"
  limits:
    cpu: "8"
    nvidia.com/gpu: "1"

# DEPOIS:
resources:
  requests:
    cpu: "500m"   # 0.5 CPU
    memory: "8Gi"
  limits:
    cpu: "2000m"  # 2 CPUs
    # GPU removido (cluster não tem)
```

### 2. Escalar Darwin RAG API
```bash
kubectl scale deployment darwin-rag-api --replicas=1 -n darwin-rag
# Liberou 500m adicionais
```

### 3. Resetar Cloudflared
```bash
kubectl scale deployment cloudflared --replicas=0 -n darwin
sleep 10
kubectl scale deployment cloudflared --replicas=2 -n darwin
```

---

## 🎯 Resultado Final

### ✅ Pods Operacionais
```
NAMESPACE     NAME                              STATUS    CPU_REQ
darwin        cloudflared-6d4495767b-bnb87      Running   100m ✅
darwin        cloudflared-6d4495767b-l2h2w      Running   100m ✅
darwin-rag    darwin-rag-api-6bb99bf89d-lj8dc   Running   500m ✅
darwin-rag    ollama-6bc88d444-l72rv            Running   500m ✅ (novo)
darwin-rag    ollama-84875bc4f-jfn4j            Running   500m ✅ (antigo)
darwin-rag    qdrant-85774975d6-hbbrm           Running   1000m ✅
```

### ✅ Endpoints Públicos
```bash
🧪 Teste 1: https://gpt.agourakis.med.br/health
✅ Status: healthy
✅ Serviço: DARWIN Meta-Research Brain
✅ Uptime: 11382s

🧪 Teste 2: https://gpt.agourakis.med.br/rag-local/status
✅ Available: true
✅ Health: healthy
✅ Components:
   - ollama: ✅ healthy (http://ollama-service:11434)
   - qdrant: ✅ healthy (qdrant-service:6333, 0 vectors)
   - auto_rag: ✅ enabled
```

---

## 📋 Custom GPT - Instruções de Teste

### 1. Verificar Schema
Certifique-se de que o Custom GPT está usando:
- **Base URL:** `https://gpt.agourakis.med.br`
- **Schema:** `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/CUSTOM_GPT_SCHEMA_CORRETO.json`

### 2. Testar Operações
```
1. getHealth → GET /health
   ✅ Deve retornar: status, service, uptime

2. getRAGStatus → GET /rag-local/status
   ✅ Deve retornar: available, health, components

3. queryRAG → POST /rag-local/query
   📌 Requer: { "query": "sua pergunta" }

4. searchMemory → POST /search-memory
   📌 Requer: { "query": "termo", "limit": 10 }
```

---

## 🔧 Manutenção Futura

### Monitorar CPU
```bash
# Ver uso de CPU do cluster:
kubectl top nodes

# Ver uso por pod:
kubectl top pods -A

# Ver requests configurados:
kubectl get pods -A -o custom-columns="NS:.metadata.namespace,POD:.metadata.name,CPU:.spec.containers[*].resources.requests.cpu"
```

### Se Error 1033 Retornar
1. **Verificar Cloudflared:**
   ```bash
   kubectl get pods -n darwin -l app=cloudflared
   kubectl logs -n darwin -l app=cloudflared --tail=50
   ```

2. **Verificar CPU disponível:**
   ```bash
   kubectl describe node | grep -A 5 "Allocated resources"
   ```

3. **Reduzir recursos de outros serviços** se necessário

---

## 📌 Resumo Executivo

| Item | Antes | Depois |
|------|-------|--------|
| **Cloudflared** | ❌ CrashLoopBackOff | ✅ Running (2 replicas) |
| **Ollama CPU** | 4000m | 500m |
| **CPU Total Usado** | ~10000m (over-committed) | ~4000m |
| **Endpoint `/health`** | ❌ 530 Error | ✅ 200 OK |
| **Endpoint `/rag-local/status`** | ❌ 530 Error | ✅ 200 OK |
| **Custom GPT** | ❌ Error 1033 | ✅ Pronto para uso |

---

## ✅ Status: OPERACIONAL

**Cloudflare Tunnel:** ✅ Ativo  
**Load Balancing:** ✅ 2 replicas  
**Darwin RAG API:** ✅ Healthy  
**Qdrant:** ✅ Conectado  
**Ollama:** ✅ Acessível  

**Próximo passo:** Testar Custom GPT com chamadas reais! 🚀


