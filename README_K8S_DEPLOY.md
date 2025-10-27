# Darwin Core 2025 - Kubernetes Deploy Guide

**Quick Start**: Darwin Core com RAG++, KEC 3.0, MCP Server e Custom GPT API em K8s.

---

## 🚀 Quick Deploy (5 minutos)

```bash
# 1. Setup GHCR (crie PAT no GitHub primeiro)
export GHCR_TOKEN="seu_token_github"
./scripts/setup-ghcr.sh

# 2. Build Docker image
./scripts/build-darwin-core.sh

# 3. Deploy no K8s
./scripts/deploy-darwin-k8s.sh

# 4. Verificar
kubectl get pods -n darwin
kubectl port-forward -n darwin svc/darwin-core 8000:8000

# 5. Testar
curl http://localhost:8000/health
open http://localhost:8000/docs
```

---

## 📚 Documentação Completa

- **[DARWIN_K8S_REDEPLOY_STATUS.md](./DARWIN_K8S_REDEPLOY_STATUS.md)** - Status de implementação detalhado
- **[docs/GHCR_SETUP.md](./docs/GHCR_SETUP.md)** - Setup GitHub Container Registry
- **[docs/DEPLOYMENT_GUIDE.md](./docs/DEPLOYMENT_GUIDE.md)** - Guia de deploy completo (TODO)
- **[docs/MCP_INTEGRATION.md](./docs/MCP_INTEGRATION.md)** - Como usar MCP tools (TODO)
- **[docs/CUSTOM_GPT_API.md](./docs/CUSTOM_GPT_API.md)** - Custom GPT integration (TODO)

---

## ✅ O Que Está Implementado

- ✅ **K3s cluster** rodando
- ✅ **Qdrant + Redis + Ollama** deployados (namespace darwin-rag)
- ✅ **Docker image** otimizada (<1GB)
- ✅ **MCP Server** com 6 tools (rag_query, kec_analysis, etc)
- ✅ **Custom GPT API** (/api/v1/analyze, /api/v1/kec, /api/v1/rag_query)
- ✅ **K8s manifests** completos (deployment, service, configmap, secrets)
- ✅ **Scripts** de automação (setup, build, deploy)

---

## 🔑 Pré-requisitos

1. **K3s** instalado (ou qualquer Kubernetes)
2. **kubectl** configurado
3. **Docker** instalado
4. **GitHub PAT** com scope `write:packages` ([criar aqui](https://github.com/settings/tokens))

---

## 📦 Componentes

### Darwin Core (namespace: darwin)
- **Deployment**: 2 replicas, zero downtime
- **Service**: ClusterIP (porta 8000 HTTP, 50051 gRPC)
- **Image**: ghcr.io/agourakis82/darwin-core:latest

### Dependências (namespace: darwin-rag)
- **Qdrant**: Vector database (porta 6333)
- **Redis**: Cache (porta 6379)
- **Ollama**: LLMs locais (porta 11434)

---

## 🌐 Exposição Externa

**Cloudflare Tunnel** (recomendado):
```bash
# TODO: Script em desenvolvimento
./scripts/setup-cloudflare-tunnel.sh
```

Expõe `darwin.agourakis.med.br` com:
- SSL automático
- Zero firewall config
- DDoS protection

---

## 🧪 Testes

```bash
# Port-forward
kubectl port-forward -n darwin svc/darwin-core 8000:8000

# Health check
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/health

# MCP tools
curl http://localhost:8000/mcp/tools

# Custom GPT (requer auth)
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/api/v1/rag_query \
  -d '{"query":"biomaterials","top_k":5}'

# Swagger UI
open http://localhost:8000/docs
```

---

## 🔧 Troubleshooting

Ver [DARWIN_K8S_REDEPLOY_STATUS.md](./DARWIN_K8S_REDEPLOY_STATUS.md#-troubleshooting)

---

## 📞 Suporte

- **Issues**: GitHub Issues
- **Status**: [DARWIN_K8S_REDEPLOY_STATUS.md](./DARWIN_K8S_REDEPLOY_STATUS.md)
- **Email**: agourakis@...

---

**Darwin Core 2025** - Estado da arte em IA para pesquisa científica 🚀

