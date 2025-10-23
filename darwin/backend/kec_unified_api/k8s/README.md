# 🚀 Darwin RAG++ 2025 - Kubernetes Deployment

Deploy completo do RAG++ 2025 com todas as 12 features no Kubernetes.

---

## 📦 Componentes

### 1. **Qdrant** (Vector Store)
- **Image:** `qdrant/qdrant:latest`
- **Storage:** 20GB PVC
- **Ports:** 6333 (HTTP), 6334 (gRPC)
- **Resources:** 2-4GB RAM, 1-2 CPU

### 2. **Ollama** (LLM)
- **Image:** `ollama/ollama:latest`
- **Storage:** 100GB PVC (para modelos)
- **Port:** 11434
- **Resources:** 8-16GB RAM, 4-8 CPU, 1 GPU (opcional)
- **Models:** qwen2.5-coder:7b, nomic-embed-text, +10 Darwin custom

### 3. **Darwin RAG API**
- **Image:** `darwin-rag:latest` (custom)
- **Replicas:** 2-10 (HPA)
- **Port:** 8091
- **Resources:** 4-8GB RAM, 2-4 CPU
- **Features:** Todas as 12 features RAG++ 2025

---

## 🚀 Quick Deploy

```bash
# Deploy tudo
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
./k8s/deploy.sh
```

---

## 📋 Deploy Manual

### 1. Build da imagem

```bash
docker build -f Dockerfile.rag -t darwin-rag:latest .
```

### 2. Apply no K8s

```bash
# Criar namespace
kubectl create namespace darwin-rag

# Deploy Qdrant
kubectl apply -f k8s/rag-deployment.yaml

# Aguardar Qdrant
kubectl wait --for=condition=ready pod -l app=qdrant -n darwin-rag --timeout=300s

# Deploy Ollama
kubectl wait --for=condition=ready pod -l app=ollama -n darwin-rag --timeout=300s

# Pull modelos no Ollama
OLLAMA_POD=$(kubectl get pods -n darwin-rag -l app=ollama -o jsonpath='{.items[0].metadata.name}')
kubectl exec -n darwin-rag $OLLAMA_POD -- ollama pull qwen2.5-coder:7b
kubectl exec -n darwin-rag $OLLAMA_POD -- ollama pull nomic-embed-text

# Deploy API
kubectl wait --for=condition=ready pod -l app=darwin-rag-api -n darwin-rag --timeout=300s
```

---

## 🔍 Verificar Status

```bash
# Pods
kubectl get pods -n darwin-rag

# Services
kubectl get svc -n darwin-rag

# Logs da API
kubectl logs -f -n darwin-rag -l app=darwin-rag-api

# Logs do Ollama
kubectl logs -f -n darwin-rag -l app=ollama

# Logs do Qdrant
kubectl logs -f -n darwin-rag -l app=qdrant
```

---

## 🌐 Acessar API

### Opção 1: Port Forward

```bash
kubectl port-forward -n darwin-rag svc/darwin-rag-service 8091:8091
```

Então acesse: `http://localhost:8091`

### Opção 2: LoadBalancer

```bash
# Get external IP
kubectl get svc darwin-rag-service -n darwin-rag

# Access
curl http://<EXTERNAL-IP>:8091/health
```

### Opção 3: Ingress

Configure DNS: `darwin-rag.local` → Ingress IP

```bash
# Get ingress IP
kubectl get ingress darwin-rag-ingress -n darwin-rag
```

---

## 🧪 Testar

```bash
# Health check
curl http://localhost:8091/health

# RAG query (via MCP)
curl -X POST http://localhost:8091/api/v1/mcp/rag-local/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is PBPK modeling?",
    "strategy": "auto"
  }'

# Status de todas features
curl http://localhost:8091/api/v1/mcp/rag-local/status
```

---

## 📊 Monitoramento

### Prometheus + Grafana (opcional)

```bash
# Install Prometheus Operator
kubectl apply -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/main/bundle.yaml

# ServiceMonitor para Darwin RAG
kubectl apply -f k8s/servicemonitor.yaml
```

### Métricas básicas

```bash
# CPU/Memory de cada pod
kubectl top pods -n darwin-rag

# HPA status
kubectl get hpa -n darwin-rag

# Events
kubectl get events -n darwin-rag --sort-by='.lastTimestamp'
```

---

## 🔧 Configuração

### Variáveis de ambiente (ConfigMap)

Edite `k8s/rag-deployment.yaml`:

```yaml
data:
  GENERATION_MODEL: "qwen2.5-coder:7b"  # ou outro modelo
  EMBEDDING_MODEL: "BAAI/bge-large-en-v1.5"  # para BGE
  ENABLE_AGENTIC_RAG: "true"
  ENABLE_GRAPH_RAG: "true"
  ENABLE_HIPPO_RAG: "true"
  ENABLE_R4: "true"
  ENABLE_MULTIMODAL: "true"
  ENABLE_RAGCACHE: "true"
```

Depois:

```bash
kubectl apply -f k8s/rag-deployment.yaml
kubectl rollout restart deployment/darwin-rag-api -n darwin-rag
```

---

## 🔄 Escalar

### Manual

```bash
# Escalar API
kubectl scale deployment darwin-rag-api -n darwin-rag --replicas=5

# Escalar Qdrant (stateful)
kubectl scale statefulset qdrant -n darwin-rag --replicas=3
```

### Auto-scaling (HPA)

Já configurado! Escala de 2-10 replicas baseado em:
- CPU > 70%
- Memory > 80%

```bash
# Ver HPA
kubectl get hpa darwin-rag-hpa -n darwin-rag

# Editar limites
kubectl edit hpa darwin-rag-hpa -n darwin-rag
```

---

## 🗑️ Cleanup

```bash
# Deletar tudo
kubectl delete namespace darwin-rag

# Ou deletar componentes individuais
kubectl delete -f k8s/rag-deployment.yaml
```

---

## 📈 Performance Tuning

### Qdrant

```yaml
resources:
  requests:
    memory: "4Gi"  # Aumentar para mais vetores
    cpu: "2000m"
  limits:
    memory: "8Gi"
    cpu: "4000m"
```

### Ollama

```yaml
resources:
  limits:
    nvidia.com/gpu: "1"  # Usar GPU para inferência
    memory: "32Gi"  # Para modelos grandes
```

### API

```yaml
replicas: 10  # Mais replicas para alta carga
```

---

## 🐛 Troubleshooting

### Pod não inicia

```bash
kubectl describe pod <pod-name> -n darwin-rag
kubectl logs <pod-name> -n darwin-rag
```

### Qdrant não conecta

```bash
# Verificar service
kubectl get svc qdrant-service -n darwin-rag

# Test from API pod
kubectl exec -it <api-pod> -n darwin-rag -- curl http://qdrant-service:6333/collections
```

### Ollama sem modelos

```bash
# Listar modelos
kubectl exec -n darwin-rag <ollama-pod> -- ollama list

# Pull modelo
kubectl exec -n darwin-rag <ollama-pod> -- ollama pull qwen2.5-coder:7b
```

### API retorna 500

```bash
# Verificar logs
kubectl logs -f <api-pod> -n darwin-rag

# Verificar variáveis de ambiente
kubectl exec <api-pod> -n darwin-rag -- env | grep -E "OLLAMA|QDRANT"
```

---

## 🎯 Features Habilitadas

✅ Todas as 12 features RAG++ 2025:

1. ✅ Agentic RAG
2. ✅ GraphRAG
3. ✅ HippoRAG
4. ✅ BGE Embeddings
5. ✅ Multimodal RAG
6. ✅ R4 Re-ranking
7. ✅ RAGCache GPU
8. ✅ Hybrid Search
9. ✅ Self-RAG
10. ✅ Query Transform
11. ✅ Adaptive Retrieval
12. ✅ Multi-level Cache

---

## 📚 Documentação

- **Guia completo:** `../RAG_2025_COMPLETO_100_PERCENT.md`
- **Quick start:** `../RAG_2025_QUICK_START.md`
- **Features:** `../RAG_MELHORIAS_2025_WEB.md`

---

**🎉 Darwin RAG++ 2025 no Kubernetes!**

**Status:** 🟢 Production Ready  
**Cost:** $0 (infrastructure only)  
**Performance:** Estado da Arte 2025



