# DARWIN - Guia de Início Rápido

Este guia mostra como iniciar e testar o sistema DARWIN em 5 minutos.

---

## 1. Verificar se o Sistema Está Rodando

```bash
# Verificar se o backend está respondendo
curl http://localhost:8090/health

# Resposta esperada:
# {"status":"healthy","service":"DARWIN MCP","chromadb":"connected","timestamp":"..."}
```

---

## 2. Testar Rotas do Custom GPT

### Salvar Memória
```bash
curl -X POST http://localhost:8090/darwinSaveMemory \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Meu Primeiro Teste",
    "content": "Este é um teste do sistema DARWIN",
    "domain": "test",
    "tags": ["teste", "quick-start"],
    "platform": "curl"
  }'

# Resposta esperada:
# {"success":true,"id":"mem_...","title":"Meu Primeiro Teste","domain":"test","created_at":"...","status":"saved"}
```

### Buscar Memórias
```bash
curl -X POST http://localhost:8090/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{
    "query": "teste",
    "limit": 5
  }'

# Resposta esperada:
# {"success":true,"query":"teste","memories":[...],"total":...}
```

### Query AI com Contexto
```bash
curl -X POST http://localhost:8090/darwinQueryAI \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Como otimizar scaffolds para engenharia de tecidos?"
  }'

# Resposta esperada:
# {"success":true,"query":"...","context":[...],"response":"...","timestamp":"..."}
```

### Pesquisa em Biomaterials
```bash
curl -X POST http://localhost:8090/darwinResearchBiomaterials \
  -H "Content-Type: application/json" \
  -d '{
    "query": "KEC scaffolds optimization",
    "scaffold_type": "porous",
    "tissue_type": "bone"
  }'

# Resposta esperada:
# {"success":true,"query":"...","scaffold_type":"porous","tissue_type":"bone","results":[...],"total":...}
```

---

## 3. Testar Rotas MCP Autenticadas

### Salvar Memória (Autenticado)
```bash
curl -X POST http://localhost:8090/api/v1/mcp/save \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -d '{
    "title": "Teste Autenticado",
    "content": "Conteúdo protegido",
    "domain": "secure",
    "tags": ["auth", "secure"],
    "platform": "api"
  }'

# Resposta esperada:
# {"id":"mem_...","title":"Teste Autenticado","domain":"secure","created_at":"...","status":"saved"}
```

### Listar Memórias (Autenticado)
```bash
curl http://localhost:8090/api/v1/mcp/memories?limit=10 \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Resposta esperada:
# {"memories":[...],"total":...}
```

---

## 4. Testar KEC 2.0

### Status do Sistema KEC
```bash
curl http://localhost:8090/api/v1/kec/status

# Resposta esperada:
# {"status":"operational","version":"2.0.0","algorithms":["spectral_entropy","forman_curvature",...],"availability":"100%"}
```

### Analisar Scaffold (Autenticado)
```bash
curl -X POST http://localhost:8090/api/v1/kec/analyze \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -d '{
    "scaffold_type": "gyroid",
    "porosity": 0.75,
    "pore_size_range": [100, 400],
    "volume": [100, 100, 100]
  }'

# Resposta esperada:
# {"entropy":...,"curvature":...,"small_worldness":...,"percolation_diameter":...,"quality_assessment":...}
```

---

## 5. Testar Validação Científica

### Status da Validação
```bash
curl http://localhost:8090/api/v1/validation/status

# Resposta esperada:
# {"status":"ready","available_tests":[...],"api_clients":[...]}
```

### Teste de Normalidade (Autenticado)
```bash
curl -X POST http://localhost:8090/api/v1/validation/normality \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -d '{
    "data": [1.2, 1.5, 1.3, 1.6, 1.4, 1.7, 1.5, 1.8, 1.6, 1.9],
    "test_type": "shapiro"
  }'

# Resposta esperada:
# {"test":"shapiro","statistic":...,"p_value":...,"normal":true/false,"interpretation":"..."}
```

---

## 6. Scripts Prontos

### Iniciar Sistema Completo
```bash
# ChromaDB + Backend
cd darwin/backend
./scripts/start_darwin_complete.sh
```

### Parar Sistema
```bash
cd darwin/backend
./scripts/stop_darwin.sh
```

### Backend Apenas
```bash
cd darwin/backend/kec_unified_api
./start_minimal_backend.sh
```

---

## 7. Testar Via Python

```python
import requests

# URL base
BASE_URL = "http://localhost:8090"

# 1. Health check
response = requests.get(f"{BASE_URL}/health")
print("Health:", response.json())

# 2. Salvar memória
memory = {
    "title": "Teste Python",
    "content": "Testando via Python SDK",
    "domain": "python",
    "tags": ["python", "sdk"],
    "platform": "python"
}
response = requests.post(f"{BASE_URL}/darwinSaveMemory", json=memory)
print("Save:", response.json())

# 3. Buscar memórias
search = {"query": "python", "limit": 5}
response = requests.post(f"{BASE_URL}/darwinSearchMemory", json=search)
print("Search:", response.json())

# 4. Query AI
query = {"query": "Como usar o DARWIN para pesquisa em biomateriais?"}
response = requests.post(f"{BASE_URL}/darwinQueryAI", json=query)
print("Query AI:", response.json())
```

---

## 8. Verificar Logs

```bash
# Logs do backend
tail -f /tmp/darwin_backend.log

# Processos ativos
ps aux | grep uvicorn

# ChromaDB
docker logs -f chroma
```

---

## 9. Verificar Memórias Salvas

```bash
# Listar memórias recentes
curl -X POST http://localhost:8090/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{"query": "","limit": 20}' | jq '.memories[] | {title, domain, created_at}'
```

---

## 10. Troubleshooting Rápido

### Backend não responde?
```bash
# Verificar se está rodando
ps aux | grep uvicorn

# Reiniciar
pkill -9 -f uvicorn
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
CHROMA_HOST=localhost CHROMA_PORT=8001 uvicorn app.minimal_main:app --host 0.0.0.0 --port 8090 &
```

### ChromaDB não conecta?
```bash
# Verificar se está rodando
docker ps | grep chroma

# Reiniciar
cd darwin/infra/docker-compose
docker-compose -f docker-compose.local.yml restart chroma
```

### Erro 404 em rota?
```bash
# Verificar rotas disponíveis
curl http://localhost:8090/docs

# Ou
curl http://localhost:8090/openapi.json | jq '.paths | keys'
```

---

## 🎯 Checklist de Verificação

- [ ] Backend responde em `http://localhost:8090/health`
- [ ] ChromaDB conectado (check health response)
- [ ] `/darwinSaveMemory` retorna 200 OK
- [ ] `/darwinSearchMemory` retorna 200 OK
- [ ] `/darwinQueryAI` retorna 200 OK
- [ ] `/darwinResearchBiomaterials` retorna 200 OK
- [ ] Memórias são persistidas (buscar retorna salvas)
- [ ] KEC status retorna "operational"
- [ ] Validation status retorna "ready"

---

## 📚 Próximos Passos

1. Explorar [API Documentation](docs/API_DOCUMENTATION.md)
2. Ler [User Guides](docs/)
3. Ver [System Overview](docs/SYSTEM_OVERVIEW.md)
4. Testar dashboards frontend (quando disponível)
5. Integrar com Custom GPT ou Cursor

---

**Sistema funcionando? Parabéns! Você está pronto para usar o DARWIN.**