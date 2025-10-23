# 🚀 DARWIN Remote MCP Server - Kubernetes Deployment

## 📋 Visão Geral

Este guia implementa o **Remote MCP Server** do DARWIN no Kubernetes, permitindo integração com:
- **ChatGPT Connectors** (Deep Research)
- **ChatGPT API** (Responses API)
- **Desenvolvimento local** via MCP tools

Baseado na especificação oficial OpenAI: https://platform.openai.com/docs/mcp

## 🏗️ Arquitetura

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   ChatGPT       │    │   Cloudflared    │    │   K8s Cluster   │
│   Connectors    │────│   Tunnel         │────│                 │
│   & API         │    │                  │    │ ┌─────────────┐ │
└─────────────────┘    └──────────────────┘    │ │MCP Server   │ │
                                               │ │Port: 8093   │ │
                                               │ └─────────────┘ │
                                               │ ┌─────────────┐ │
                                               │ │DARWIN Core  │ │
                                               │ │Port: 8090   │ │
                                               │ └─────────────┘ │
                                               └─────────────────┘
```

## 📁 Arquivos Criados

### **Kubernetes Manifests:**
- `darwin-core/k8s/remote-mcp-deployment.yaml` - Deployment e Service
- `darwin-core/k8s/mcp-secrets.yaml` - Secrets para tokens
- `cloudflare-tunnel-mcp.yaml` - Configuração do tunnel

### **Aplicação:**
- `darwin-remote-mcp-server.py` - Servidor MCP completo
- `start-remote-mcp-server.sh` - Script de execução local

## 🚀 Deploy no Kubernetes

### 1. **Build da Imagem Docker**

```bash
# Criar Dockerfile
cat > Dockerfile.mcp << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
RUN pip install mcp fastapi uvicorn aiohttp

COPY darwin-remote-mcp-server.py .

EXPOSE 8093
ENV MCP_SERVER_HOST=0.0.0.0
ENV MCP_SERVER_PORT=8093

CMD ["python3", "darwin-remote-mcp-server.py"]
EOF

# Build da imagem
docker build -f Dockerfile.mcp -t darwin-remote-mcp:1.0.0 .

# Tag e push (se usando registry)
docker tag darwin-remote-mcp:1.0.0 your-registry/darwin-remote-mcp:1.0.0
docker push your-registry/darwin-remote-mcp:1.0.0
```

### 2. **Deploy dos Manifests**

```bash
# Aplicar secrets
kubectl apply -f darwin-core/k8s/mcp-secrets.yaml

# Deploy do MCP Server
kubectl apply -f darwin-core/k8s/remote-mcp-deployment.yaml

# Verificar deploy
kubectl get pods -n darwin -l app=darwin-remote-mcp
kubectl get svc -n darwin -l app=darwin-remote-mcp
```

### 3. **Configurar Cloudflared (Externo)**

```bash
# Para acesso externo via cloudflared local
cp cloudflare-tunnel-mcp.yaml ~/.cloudflared/config.yml

# Restart cloudflared
cloudflared tunnel run --config ~/.cloudflared/config.yml
```

### 4. **Verificar Funcionamento**

```bash
# Health check interno
kubectl exec -n darwin deployment/darwin-remote-mcp -- curl -s http://localhost:8093/health

# Health check externo (após configurar cloudflared)
curl -s https://mcp.agourakis.med.br/health

# Teste SSE endpoint
curl -N https://mcp.agourakis.med.br/sse/
```

## 🔧 Configuração no ChatGPT

### **1. ChatGPT Connectors (UI)**

1. Vá em **Settings → Connectors**
2. **Add Connector → Create New**
3. Configure:
   ```
   Name: DARWIN Research
   Server URL: https://mcp.agourakis.med.br/sse/
   Allowed Tools: search, fetch
   ```

### **2. ChatGPT API (Deep Research)**

```bash
curl https://api.openai.com/v1/responses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -d '{
  "model": "o4-mini-deep-research",
  "input": [
    {
      "role": "user",
      "content": [
        {
          "type": "input_text",
          "text": "Search for biomaterials research about PCL scaffolds"
        }
      ]
    }
  ],
  "tools": [
    {
      "type": "mcp",
      "server_label": "darwin",
      "server_url": "https://mcp.agourakis.med.br/sse/",
      "allowed_tools": [
        "search",
        "fetch"
      ],
      "require_approval": "never"
    }
  ]
}'
```

## 🛠️ Ferramentas Implementadas

### **`search` Tool**
```json
{
  "name": "search",
  "description": "Search DARWIN semantic memory for relevant information",
  "input": {
    "query": "biomaterials PCL scaffolds"
  }
}
```

**Resposta:**
```json
{
  "content": [{
    "type": "text",
    "text": "{\"results\":[{\"id\":\"doc-1\",\"title\":\"PCL Scaffold Analysis\",\"url\":\"https://gpt.agourakis.med.br/memory/doc-1\"}]}"
  }]
}
```

### **`fetch` Tool**
```json
{
  "name": "fetch", 
  "description": "Fetch full document content by ID",
  "input": {
    "id": "doc-1"
  }
}
```

**Resposta:**
```json
{
  "content": [{
    "type": "text",
    "text": "{\"id\":\"doc-1\",\"title\":\"PCL Scaffold Analysis\",\"text\":\"Full content...\",\"url\":\"https://gpt.agourakis.med.br/memory/doc-1\",\"metadata\":{\"domain\":\"biomaterials\"}}"
  }]
}
```

## 🏥 Health Checks

### **Endpoints Disponíveis:**

- **`/health`** - Health check básico
- **`/sse/`** - SSE endpoint para MCP

### **Monitoramento:**

```bash
# Logs do pod
kubectl logs -n darwin -l app=darwin-remote-mcp -f

# Status dos serviços
kubectl get all -n darwin -l app=darwin-remote-mcp

# Health check contínuo
watch -n 5 'curl -s https://mcp.agourakis.med.br/health | jq'
```

## 🚨 Troubleshooting

### **Problema: "Connection refused"**
```bash
# Verificar se o pod está rodando
kubectl get pods -n darwin -l app=darwin-remote-mcp

# Verificar logs
kubectl logs -n darwin -l app=darwin-remote-mcp
```

### **Problema: "Invalid credentials"**
```bash
# Verificar secret
kubectl get secret -n darwin darwin-api-secrets -o yaml

# Recriar se necessário
kubectl delete secret -n darwin darwin-api-secrets
kubectl apply -f darwin-core/k8s/mcp-secrets.yaml
```

### **Problema: "DARWIN API unreachable"**
```bash
# Verificar conectividade interna
kubectl exec -n darwin deployment/darwin-remote-mcp -- curl -s http://darwin-core:8090/api/v1/health
```

## 📊 Métricas e Observabilidade

O servidor expõe métricas Prometheus em `/metrics` e integra com OpenTelemetry:

- **Latência** de requests
- **Taxa de erro** das APIs
- **Throughput** de busca/fetch
- **Health status** contínuo

## 🔒 Segurança

- ✅ **HTTPS** via Cloudflared
- ✅ **Token authentication** via secrets K8s
- ✅ **Read-only** operations (search/fetch)
- ✅ **Network policies** (se necessário)
- ✅ **Non-root** container execution

---

**🎯 Resultado**: Remote MCP Server totalmente funcional no Kubernetes, pronto para integração com ChatGPT Connectors e Deep Research API! 🚀
