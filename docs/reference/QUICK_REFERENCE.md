# DARWIN 2.0 - Referência Rápida

**Última Atualização**: 14 de Outubro de 2025

---

## 🚀 Deploy

```bash
# 1. Deploy completo (30 min)
./deploy.sh

# 2. Configure acesso externo (15 min)
./setup_cloudflare.sh

# 3. Valide (5 min)
python3 test_mcp_integration.py

# 4. (Opcional) Frontend UI
cd darwin-plugin-frontend
kubectl apply -f k8s/deployment.yaml
```

---

## 💬 Uso Diário (Claude/Custom GPT)

### Salvar Memória

```
"Salve no DARWIN: descobri que scaffolds com high small-worldness (σ>1.5) 
promovem melhor diferenciação celular segundo o paper de Zhang et al 2024"
```

### Buscar Memória

```
"Busque tudo sobre small-world networks em biomaterials"
"O que já discutimos sobre entropia espectral?"
```

### Adicionar Papers

```
"Adicione este paper ao corpus de biomaterials: [cola texto completo]"
```

### Análise KEC

```
"Analise este scaffold MicroCT" + upload arquivo .tif
```

### Gerenciar Modelos

```
"Quais modelos tenho disponíveis?"
"Adicione o modelo gemini-1.5-flash"
"Desabilite o modelo gpt-4-turbo"
```

### Status Sistema

```
"Status do DARWIN?"
"Quantas conversas de biomaterials foram salvas?"
"Quando será o próximo fine-tune?"
```

---

## 🔧 Comandos Admin

### Ver Logs

```bash
# Core
kubectl logs -n darwin deployment/darwin-core -f

# Biomaterials plugin
kubectl logs -n darwin deployment/darwin-plugin-biomaterials -f

# Todos juntos
stern -n darwin .
```

### Status Pods

```bash
kubectl get pods -n darwin
kubectl describe pod -n darwin darwin-core-abc123
```

### Escalar

```bash
# Core (mais replicas)
kubectl scale -n darwin deployment/darwin-core --replicas=4

# Biomaterials (mais GPU)
kubectl scale -n darwin deployment/darwin-plugin-biomaterials --replicas=2
```

### Reiniciar

```bash
# Core
kubectl rollout restart -n darwin deployment/darwin-core

# Biomaterials
kubectl rollout restart -n darwin deployment/darwin-plugin-biomaterials
```

### Monitoramento

```bash
# Prometheus
kubectl port-forward -n darwin svc/prometheus 9090:9090

# Grafana
kubectl port-forward -n darwin svc/grafana 3000:3000
# User: admin, Pass: (veja secret)
```

---

## 📂 Estrutura de Arquivos

```
kec-biomaterials-scaffolds/
├── darwin-core/                    # Core principal
│   ├── app/
│   │   ├── main.py                 # FastAPI app
│   │   ├── routers/                # REST endpoints
│   │   ├── services/               # Business logic
│   │   │   ├── semantic_memory.py
│   │   │   ├── continuous_learning.py
│   │   │   ├── model_registry.py
│   │   │   ├── auto_training_pipeline.py
│   │   │   └── agentic_orchestrator.py
│   │   └── grpc_services/          # gRPC server
│   ├── protos/                     # Protocol Buffers
│   ├── k8s/                        # Kubernetes yamls
│   └── Dockerfile
│
├── darwin-plugin-biomaterials/     # Plugin GPU
│   ├── app/
│   │   ├── main.py
│   │   ├── services/
│   │   │   ├── microct_processor.py
│   │   │   ├── kec_calculator.py
│   │   │   ├── gnn_predictor.py
│   │   │   └── percolation_analyzer.py
│   │   └── grpc_services/          # gRPC client + server
│   ├── k8s/
│   └── Dockerfile
│
├── darwin-plugin-frontend/         # Plugin UI (opcional)
│   ├── app/main.py
│   ├── frontend/                   # React app
│   │   ├── src/
│   │   └── package.json
│   ├── k8s/
│   └── Dockerfile
│
├── k8s/                            # Infra K8s
│   ├── namespace.yaml
│   ├── chromadb/
│   ├── pulsar/
│   ├── monitoring/
│   └── envoy-gateway/
│
└── docs/                           # Documentação
    ├── DARWIN_2.0_PRODUCTION_READY.md
    ├── DARWIN_2.0_FINAL_ARCHITECTURE.md
    ├── ARCHITECTURE_DIAGRAM.md
    └── QUICK_REFERENCE.md (este arquivo)
```

---

## 🐛 Troubleshooting

### Core não inicia

```bash
# Ver logs
kubectl logs -n darwin deployment/darwin-core

# Problemas comuns:
# - ChromaDB não disponível → verificar pod chromadb
# - Pulsar não disponível → verificar pods pulsar
# - gRPC bind error → verificar se porta 50051 está livre
```

### Biomaterials plugin não responde

```bash
# Ver logs
kubectl logs -n darwin deployment/darwin-plugin-biomaterials

# Problemas comuns:
# - GPU não detectada → verificar nvidia-device-plugin
# - OOM (Out of Memory) → reduzir batch size ou aumentar RAM
# - gRPC timeout → aumentar timeout no Core
```

### Memória não salva

```bash
# Testar ChromaDB diretamente
kubectl port-forward -n darwin svc/chromadb 8000:8000
curl http://localhost:8000/api/v1/collections

# Ver logs do Core
kubectl logs -n darwin deployment/darwin-core | grep "semantic_memory"
```

### Auto-training não dispara

```bash
# Ver logs do pipeline
kubectl logs -n darwin deployment/darwin-core | grep "auto_training"

# Verificar contador de conversas
# (consulte via Claude: "Quantas conversas de biomaterials?")

# Threshold padrão: 100 conversas
```

### Frontend não carrega

```bash
# Verificar se build existe
kubectl exec -n darwin deployment/darwin-plugin-frontend -- ls /app/frontend/build

# Rebuild se necessário
cd darwin-plugin-frontend/frontend
npm run build

# Reconstruir imagem
docker build -t darwin-plugin-frontend:2.0.0 ..
kubectl rollout restart -n darwin deployment/darwin-plugin-frontend
```

---

## 📊 Monitoramento

### Métricas Importantes

| Métrica | Normal | Alerta |
|---------|--------|--------|
| CPU Core | < 50% | > 80% |
| RAM Core | < 20 GB | > 28 GB |
| GPU Biomaterials | < 80% | > 95% |
| ChromaDB storage | < 80 GB | > 90 GB |
| Pulsar lag | < 100 msgs | > 1000 msgs |
| gRPC latency | < 500ms | > 2s |

### Dashboards Grafana

1. **System Overview** - CPU, RAM, GPU
2. **DARWIN Core** - Requests, latency, errors
3. **Semantic Memory** - Saves, searches, hit rate
4. **Continuous Learning** - Interactions, profile growth
5. **Auto-Training** - Conversations, training status
6. **Plugins** - Health, gRPC calls, processing time

---

## 🔐 Segurança

### Tokens

```bash
# MCP token (Claude)
DARWIN_TOKEN=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE

# API keys (modelos comerciais)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AI...
```

### Cloudflare

- Tunnel auth: via `cloudflared login`
- DNS: mcp-public.agourakis.med.br
- Firewall rules: IP whitelist (opcional)

### K8s RBAC

```bash
# View permissions
kubectl get rolebindings -n darwin
kubectl get clusterrolebindings | grep darwin
```

---

## 📚 Documentação Completa

| Arquivo | Descrição |
|---------|-----------|
| `DARWIN_2.0_PRODUCTION_READY.md` | Sistema completo |
| `DARWIN_2.0_FINAL_ARCHITECTURE.md` | Arquitetura detalhada |
| `ARCHITECTURE_DIAGRAM.md` | Diagramas visuais |
| `QUICK_REFERENCE.md` | Este arquivo |
| `darwin-core/README.md` | Core específico |
| `darwin-plugin-biomaterials/README.md` | Plugin Biomaterials |
| `darwin-plugin-frontend/README.md` | Plugin Frontend |

---

## 🆘 Suporte

### Logs Importantes

```bash
# Tudo junto (recomendado)
stern -n darwin . > darwin-logs.txt

# Ou individual:
kubectl logs -n darwin deployment/darwin-core > core.log
kubectl logs -n darwin deployment/darwin-plugin-biomaterials > biomaterials.log
```

### Informações para Debug

```bash
# System info
kubectl get nodes -o wide
kubectl top nodes
kubectl top pods -n darwin

# DARWIN status
kubectl get all -n darwin
kubectl describe deployment -n darwin darwin-core
```

### Backup

```bash
# ChromaDB data
kubectl exec -n darwin deployment/chromadb -- tar czf /tmp/backup.tar.gz /data
kubectl cp darwin/chromadb-abc:/tmp/backup.tar.gz ./chromadb-backup.tar.gz

# Configurações
kubectl get configmap -n darwin -o yaml > darwin-config-backup.yaml
kubectl get secret -n darwin -o yaml > darwin-secrets-backup.yaml
```

---

**DARWIN 2.0 - Pronto para uso! 🧠✨**

**Qualquer dúvida, pergunte ao Claude via MCP!** 💬

