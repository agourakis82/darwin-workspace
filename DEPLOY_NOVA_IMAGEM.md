# 🚀 Deploy da Nova Imagem Darwin Core 2025.1.0

## ✅ O que foi feito

1. ✅ **Build da nova imagem** `darwin-core:2025.1.0` com:
   - MCP Server integrado (7 tools)
   - Custom GPT API endpoints
   - RAG++ completo
   - Otimizações de tamanho (5.84GB vs 7.64GB)

2. ✅ **Imagem exportada** para `/tmp/darwin-core-2025.1.0.tar` (5.5GB)

3. ✅ **Script criado** em `scripts/import-darwin-image-to-k3s.sh`

## 🔧 Próximo Passo: Importar Imagem no K3s

### Execute este comando:

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
./scripts/import-darwin-image-to-k3s.sh 2025.1.0
```

Este script vai:
1. Exportar a imagem Docker (já feito, mas re-exporta se necessário)
2. Importar no containerd do K3s (requer `sudo`)
3. Verificar se a imagem está disponível
4. Mostrar comando para atualizar o deployment

## 📦 Atualizar Deployment

Após importar a imagem, execute:

```bash
# Atualizar deployment para nova imagem
kubectl set image deployment/darwin-core \
  darwin-core=darwin-core:2025.1.0 -n darwin

# Deletar pods antigos para forçar recriação
kubectl delete pods -n darwin -l app=darwin-core

# Verificar status
kubectl get pods -n darwin -l app=darwin-core -w
```

## 🧪 Testar Novos Endpoints

### 1. MCP Server Tools

```bash
# Port-forward
kubectl port-forward -n darwin svc/darwin-core 8090:8090 &

# Listar tools MCP
curl http://localhost:8090/mcp/list_tools | jq

# Testar tool
curl -X POST http://localhost:8090/mcp/call_tool \
  -H "Content-Type: application/json" \
  -d '{
    "name": "darwin_rag_query",
    "arguments": {"query": "What is KEC?"}
  }' | jq
```

### 2. Custom GPT API

```bash
# Health check
curl http://localhost:8090/api/v1/gpt/health

# Analyze endpoint
curl -X POST http://localhost:8090/api/v1/gpt/analyze \
  -H "Authorization: Bearer seu-token-aqui" \
  -H "Content-Type: application/json" \
  -d '{
    "data": [1,2,3,4,5],
    "analysis_type": "kec"
  }' | jq
```

## 🆚 Comparação de Imagens

| Versão | Tamanho | MCP Server | Custom GPT API | RAG++ |
|--------|---------|------------|----------------|-------|
| 2.0.12 | 7.64GB  | ❌         | ❌             | ✅    |
| 2025.1.0 | 5.84GB | ✅ (7 tools) | ✅ (7 endpoints) | ✅ |

## 🔍 Verificar o que mudou

### Novos Arquivos:
- `app/api/mcp_tools.py` - Definições MCP tools
- `app/api/mcp_router.py` - Router FastAPI para MCP
- `app/api/gpt_endpoints.py` - Endpoints Custom GPT
- `app/api/auth.py` - Autenticação Bearer token

### Modificações:
- `app/main.py` - Registra novos routers

### Novos Tools MCP:
1. `darwin_rag_query` - Consulta RAG++ com hybrid search
2. `darwin_kec_analysis` - Análise KEC 3.0 GPU
3. `darwin_eeg_predict` - Predição EEG
4. `darwin_helio_correlate` - Correlação heliobiology
5. `darwin_save_memory` - Salvar memória
6. `darwin_search_memory` - Buscar memória
7. `darwin_health` - Health check

### Novos Endpoints Custom GPT:
1. `POST /api/v1/gpt/analyze` - Análise geral
2. `POST /api/v1/gpt/predict` - Predição
3. `POST /api/v1/gpt/visualize` - Visualização
4. `POST /api/v1/gpt/rag_query` - Query RAG++
5. `POST /api/v1/gpt/kec_analysis` - Análise KEC
6. `POST /api/v1/gpt/eeg_predict` - Predição EEG
7. `POST /api/v1/gpt/helio_correlate` - Correlação heliobiology

## 📝 Status Atual

- ✅ Build concluído
- ✅ Imagem exportada
- ⏳ **Aguardando: Importação no K3s** (requer `sudo`)
- ⏸️ Deployment rodando com imagem antiga (2.0.12) temporariamente

---

**Próxima ação**: Execute `./scripts/import-darwin-image-to-k3s.sh 2025.1.0`

