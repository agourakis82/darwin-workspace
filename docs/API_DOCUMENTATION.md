# DARWIN API Documentation

Documentação completa da API do DARWIN META-RESEARCH BRAIN.

## Base URL

```
http://localhost:8090
```

## Autenticação

Alguns endpoints requerem autenticação via Bearer Token:

```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

---

## Endpoints Principais

### Health Check

#### GET /health

Verifica a saúde do sistema (público).

**Response:**
```json
{
  "status": "healthy",
  "service": "DARWIN MCP",
  "chromadb": "connected",
  "timestamp": "2025-10-13T21:00:00.000000"
}
```

---

## MCP (Model Context Protocol)

### Salvar Memória

#### POST /darwinSaveMemory
#### POST /api/v1/mcp/darwinSaveMemory

Salva uma memória no DARWIN (público, sem autenticação).

**Request Body:**
```json
{
  "title": "Título da Memória",
  "content": "Conteúdo detalhado da memória",
  "domain": "biomaterials",
  "tags": ["kec", "scaffolds", "microct"],
  "platform": "custom_gpt"
}
```

**Response:**
```json
{
  "success": true,
  "id": "mem_20251013_210000_1234",
  "title": "Título da Memória",
  "domain": "biomaterials",
  "created_at": "2025-10-13T21:00:00.000000",
  "status": "saved"
}
```

### Buscar Memória

#### POST /darwinSearchMemory
#### POST /api/v1/mcp/darwinSearchMemory

Busca memórias semanticamente (público, sem autenticação).

**Request Body:**
```json
{
  "query": "KEC scaffolds biomaterials",
  "domain": "biomaterials",
  "limit": 5
}
```

**Response:**
```json
{
  "success": true,
  "query": "KEC scaffolds biomaterials",
  "memories": [
    {
      "id": "mem_20251013_210000_1234",
      "title": "Integração KEC 2.0",
      "content": "...",
      "domain": "biomaterials",
      "created_at": "2025-10-13T21:00:00.000000",
      "tags": ["kec", "scaffolds"],
      "distance": 0.85
    }
  ],
  "total": 1
}
```

### Salvar Memória (Autenticado)

#### POST /api/v1/mcp/save

Salva uma memória no DARWIN (requer autenticação).

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "Título da Memória",
  "content": "Conteúdo detalhado da memória",
  "domain": "biomaterials",
  "tags": ["kec", "scaffolds"],
  "platform": "api"
}
```

**Response:**
```json
{
  "id": "mem_20251013_210000_1234",
  "title": "Título da Memória",
  "domain": "biomaterials",
  "created_at": "2025-10-13T21:00:00.000000",
  "status": "saved"
}
```

### Listar Memórias

#### GET /api/v1/mcp/memories?limit=10

Lista memórias armazenadas (requer autenticação).

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

**Query Parameters:**
- `limit` (opcional): Número máximo de memórias (padrão: 10)

**Response:**
```json
{
  "memories": [
    {
      "id": "mem_20251013_210000_1234",
      "title": "Título da Memória",
      "domain": "biomaterials",
      "created_at": "2025-10-13T21:00:00.000000",
      "tags": ["kec", "scaffolds"]
    }
  ],
  "total": 1
}
```

---

## KEC 2.0 (Scaffolds Analysis)

### Status do KEC

#### GET /api/v1/kec/status

Verifica o status do serviço KEC.

**Response:**
```json
{
  "status": "operational",
  "service": "DARWIN KEC 2.0",
  "kec_available": true,
  "microct_available": true
}
```

### Analisar Scaffold

#### POST /api/v1/kec/analyze

Analisa um scaffold usando métricas KEC 2.0.

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: application/json
```

**Request Body:**
```json
{
  "include_ricci": false,
  "include_quantum": false,
  "graph_data": {
    "nodes": [...],
    "edges": [...]
  }
}
```

### Processar MicroCT

#### POST /api/v1/kec/microct/process

Processa uma imagem MicroCT e extrai métricas KEC.

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: multipart/form-data
```

**Request:**
- `file`: Arquivo .npy com imagem MicroCT

### Gerar Scaffold Sintético

#### POST /api/v1/kec/synthetic

Gera um scaffold sintético e calcula métricas KEC.

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: application/json
```

**Request Body:**
```json
{
  "size": [100, 100, 100],
  "porosity": 0.7,
  "structure_type": "blobs"
}
```

---

## Validação Científica

### Status da Validação

#### GET /api/v1/validation/status

Verifica o status do serviço de validação científica.

**Response:**
```json
{
  "status": "operational",
  "service": "DARWIN Scientific Validation",
  "validation_available": true
}
```

### Validar Dataset

#### POST /api/v1/validation/dataset

Valida um dataset científico completo.

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: multipart/form-data
```

**Request:**
- `file`: Arquivo CSV ou Excel
- `target_column`: Coluna alvo
- `group_column` (opcional): Coluna de agrupamento
- `level`: Nível de validação (basic, standard, rigorous, publication, q1_nature)

**Response:**
```json
{
  "dataset_info": {...},
  "descriptive_stats": {...},
  "tests": [...],
  "correlation_analysis": {...},
  "multiple_testing_correction": {...},
  "execution_time_ms": 1234.56
}
```

### Análise de Correlação

#### POST /api/v1/validation/correlation

Analisa a correlação entre duas variáveis.

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: multipart/form-data
```

**Request:**
- `file`: Arquivo CSV ou Excel
- `x_column`: Nome da coluna X
- `y_column`: Nome da coluna Y
- `method`: Método de correlação (pearson, spearman, kendall)

### Teste de Normalidade

#### POST /api/v1/validation/normality

Testa a normalidade de uma variável.

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: multipart/form-data
```

**Request:**
- `file`: Arquivo CSV ou Excel
- `column`: Nome da coluna

### Comparação de Grupos

#### POST /api/v1/validation/compare

Compara grupos em relação a uma variável.

**Headers:**
```
Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
Content-Type: multipart/form-data
```

**Request:**
- `file`: Arquivo CSV ou Excel
- `column`: Nome da coluna a comparar
- `group_column`: Nome da coluna de agrupamento
- `test_type`: Tipo de teste (ttest, mannwhitney, auto)

---

## Rotas de Compatibilidade

Para compatibilidade com plugins antigos, as seguintes rotas também estão disponíveis:

- `/darwinSaveMemory` → Alias para `/api/v1/mcp/darwinSaveMemory`
- `/darwinSearchMemory` → Alias para `/api/v1/mcp/darwinSearchMemory`
- `/darwin_save_memory` → Alias para `/api/v1/mcp/darwinSaveMemory`
- `/darwin_search_memory` → Alias para `/api/v1/mcp/darwinSearchMemory`

---

## Códigos de Status HTTP

- `200 OK`: Requisição bem-sucedida
- `401 Unauthorized`: Token de autenticação inválido ou ausente
- `404 Not Found`: Endpoint não encontrado
- `422 Unprocessable Entity`: Dados de entrada inválidos
- `500 Internal Server Error`: Erro interno do servidor
- `503 Service Unavailable`: Serviço temporariamente indisponível

---

## Exemplos de Uso

### Python

```python
import requests

# Salvar memória
response = requests.post(
    "http://localhost:8090/darwinSaveMemory",
    json={
        "title": "Teste",
        "content": "Conteúdo",
        "domain": "test",
        "tags": ["test"],
        "platform": "python"
    }
)
print(response.json())

# Buscar memórias
response = requests.post(
    "http://localhost:8090/darwinSearchMemory",
    json={
        "query": "KEC scaffolds",
        "limit": 5
    }
)
print(response.json())
```

### cURL

```bash
# Salvar memória
curl -X POST http://localhost:8090/darwinSaveMemory \
  -H "Content-Type: application/json" \
  -d '{"title":"Teste","content":"Conteúdo","domain":"test","tags":["test"],"platform":"curl"}'

# Buscar memórias
curl -X POST http://localhost:8090/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{"query":"KEC scaffolds","limit":5}'
```

### JavaScript/TypeScript

```javascript
// Salvar memória
const response = await fetch('http://localhost:8090/darwinSaveMemory', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    title: 'Teste',
    content: 'Conteúdo',
    domain: 'test',
    tags: ['test'],
    platform: 'javascript'
  })
});
const data = await response.json();
console.log(data);

// Buscar memórias
const searchResponse = await fetch('http://localhost:8090/darwinSearchMemory', {
  method: 'POST',
  headers: {
    'Content-Type: 'application/json'
  },
  body: JSON.stringify({
    query: 'KEC scaffolds',
    limit: 5
  })
});
const searchData = await searchResponse.json();
console.log(searchData);
```

---

## Documentação Interativa

Acesse a documentação interativa Swagger em:

```
http://localhost:8090/docs
```

---

## Suporte

Para mais informações, consulte:
- [Guia de Inicialização](../darwin/backend/README_STARTUP.md)
- [Troubleshooting](../darwin/backend/TROUBLESHOOTING.md)
- [Configuração MCP](../darwin/mcp/README_MCP.md)