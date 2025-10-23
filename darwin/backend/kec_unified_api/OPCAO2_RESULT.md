# ✅ Opção 2: Redução de Recursos - RESULTADO

**Data:** 2025-10-21 07:15 UTC  
**Ação:** Ajuste de recursos para adequar ao cluster K8s

---

## 🔧 AÇÕES REALIZADAS

### 1. Liberação de CPU (Darwin namespace)
```bash
✅ Cloudflared: 2 replicas → 0 (parado, já estava em crash)
✅ Envoy Gateway: 2 replicas → 1 (-1 replica)
✅ MCP Server: 2 replicas → 1 (-1 replica)
```
**CPU Liberada:** ~2-3 CPU

### 2. Redução de Recursos RAG++ (darwin-rag namespace)
```bash
✅ Qdrant:
   CPU: 2→0.5-1 CPU (-75%)
   Memory: mantido (2-4GB)
   
✅ Ollama:
   CPU: 4→0.5-2 CPU (-87%)
   Memory: 16→4-8GB (-50%)
   GPU: Removido (K8s não tem GPU configurada)
   
✅ Darwin RAG API:
   CPU: 2→0.5-1 CPU per replica (-75%)
   Memory: 8→2-4GB per replica (-50%)
   Replicas: 2→1 (-50%)
```

**Total Necessário ANTES:** 10 CPU, 32GB RAM  
**Total Necessário AGORA:** ~2.5 CPU, ~14GB RAM (-75% CPU, -56% RAM)

---

## 📊 STATUS ATUAL

### Darwin-rag namespace
```
✅ Qdrant: RUNNING (1/1) 
❌ Ollama: PENDING (Insufficient CPU ainda)
❌ Darwin RAG API: ErrImageNeverPull (imagem local não disponível)
```

### Darwin namespace
```
✅ Darwin Core: Running
✅ Qdrant: Running
✅ MCP Server: Running (1/1) - reduzido
✅ Envoy Gateway: Running (1/1) - reduzido
✅ Biomaterials Plugin: Running
⭕ Cloudflared: 0/0 - parado
```

---

## ⚠️  PROBLEMAS IDENTIFICADOS

### 1. **Imagem Docker não disponível no node K8s**
```
Error: ErrImageNeverPull
Causa: darwin-rag:latest foi construído localmente
Solução: Precisa estar no registry do node K8s
```

**Opções:**
- A) Push para registry local/privado
- B) Carregar image no node: `k3s ctr images import`
- C) Buildar no node K8s diretamente

### 2. **CPU ainda insuficiente para Ollama**
```
Status: Pending
Causa: Mesmo com 0.5-2 CPU, cluster está saturado
```

**Verificação necessária:**
```bash
kubectl top nodes  # Ver uso real de CPU
kubectl describe node  # Ver capacity vs allocatable
```

### 3. **GPU não configurada no K8s**
```
Causa: Cluster não tem nvidia-device-plugin
GPU física: 20GB disponível
K8s: Não vê GPU
```

**Para usar GPU:**
```bash
# Instalar NVIDIA device plugin
kubectl apply -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.14.0/nvidia-device-plugin.yml
```

---

## 🎯 PRÓXIMOS PASSOS

### IMEDIATO (5 min) - Resolver imagem

#### Opção A: Load image no node
```bash
# Exportar
docker save darwin-rag:latest -o /tmp/darwin-rag.tar

# Importar no k3s (ou node K8s)
sudo k3s ctr images import /tmp/darwin-rag.tar

# Ou se for outro K8s:
# docker load -i /tmp/darwin-rag.tar (no node)
```

#### Opção B: Push para registry
```bash
# Tag e push
docker tag darwin-rag:latest localhost:5000/darwin-rag:latest
docker push localhost:5000/darwin-rag:latest

# Update deployment
kubectl set image deployment/darwin-rag-api darwin-rag-api=localhost:5000/darwin-rag:latest -n darwin-rag
```

### CURTO PRAZO (15 min) - Liberar mais CPU

#### Opção 1: Parar Qdrant (se não estiver em uso)
```bash
kubectl scale statefulset darwin-qdrant -n darwin --replicas=0
# Libera: ~1-2 CPU
```

#### Opção 2: Parar Biomaterials Plugin (se não essencial)
```bash
kubectl scale deployment darwin-plugin-biomaterials -n darwin --replicas=0
# Libera: ~0.5-1 CPU
```

#### Opção 3: Reduzir Darwin Core
```bash
kubectl patch deployment darwin-core -n darwin --type='json' \
  -p='[{"op": "replace", "path": "/spec/template/spec/containers/0/resources/requests/cpu", "value": "500m"}]'
```

### MÉDIO PRAZO (30 min) - Configurar GPU

```bash
# 1. Instalar NVIDIA device plugin
kubectl apply -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.14.0/nvidia-device-plugin.yml

# 2. Verificar
kubectl get nodes -o jsonpath='{.items[*].status.allocatable.nvidia\.com/gpu}'

# 3. Re-adicionar GPU ao Ollama
kubectl patch deployment ollama -n darwin-rag --type='json' \
  -p='[{"op": "add", "path": "/spec/template/spec/containers/0/resources/limits/nvidia.com~1gpu", "value": "1"}]'
```

---

## 📋 COMANDOS ÚTEIS

### Verificar recursos do cluster
```bash
# CPU/Memory disponível
kubectl top nodes
kubectl describe node | grep -A 5 "Allocated resources"

# Pods por consumo
kubectl top pods -n darwin --sort-by=cpu
kubectl top pods -n darwin-rag --sort-by=cpu
```

### Forçar recriação de pods
```bash
kubectl rollout restart deployment darwin-rag-api -n darwin-rag
kubectl rollout restart deployment ollama -n darwin-rag
```

### Ver logs
```bash
kubectl logs -f qdrant-56785698ff-mcdfn -n darwin-rag
kubectl describe pod <pod-name> -n darwin-rag
```

---

## 🎯 RECOMENDAÇÃO FINAL

**Para ter RAG++ rodando AGORA:**

### 🚀 Use Docker Local (2 min)
```bash
# Qdrant já está rodando ✅

# 1. Ollama com GPU física
docker run -d --gpus all \
  -v ollama:/root/.ollama \
  -p 11434:11434 \
  --name ollama \
  ollama/ollama

# 2. Darwin RAG API (usa Qdrant local + Ollama local)
docker run -d \
  -p 8091:8091 \
  --network host \
  --name darwin-rag \
  -e QDRANT_URL=localhost \
  -e QDRANT_PORT=6333 \
  -e OLLAMA_URL=http://localhost:11434 \
  darwin-rag:latest

# 3. Puxar modelo
docker exec ollama ollama pull qwen2.5-coder:7b

# 4. Testar
curl http://localhost:8091/health
```

**Vantagens:**
- ✅ Usa GPU física (20GB)
- ✅ Funcional em 2 minutos
- ✅ Usa Qdrant já rodando
- ✅ Sem problemas de CPU K8s
- ✅ Ideal para testar antes de ajustar K8s

---

**Para K8s Production:**
1. Resolver imagem (load no node)
2. Configurar GPU no K8s
3. Liberar mais CPU (parar serviços não essenciais)
4. Ou escalar cluster

---

## 📊 RESUMO

| Componente | Antes | Depois | Status |
|------------|-------|--------|--------|
| **CPU Total** | 10 CPU | 2.5 CPU | -75% ✅ |
| **Memory Total** | 32GB | 14GB | -56% ✅ |
| **Qdrant** | Pending | **Running** | ✅ |
| **Ollama** | Pending | Pending (CPU) | ⚠️  |
| **RAG API** | Pending | Image Error | ⚠️  |
| **Cloudflared** | Crash | Stopped | ✅ |
| **Envoy** | 2 replicas | 1 replica | ✅ |
| **MCP** | 2 replicas | 1 replica | ✅ |

---

**Criado:** 2025-10-21 07:15 UTC  
**Status:** Opção 2 parcialmente aplicada - Qdrant rodando, Ollama e API precisam ajustes  
**Recomendação:** Docker local para teste imediato OU resolver imagem+CPU para K8s



