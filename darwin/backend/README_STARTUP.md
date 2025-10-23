# Guia de Inicialização do DARWIN Backend

Este guia fornece instruções detalhadas para inicializar o backend do DARWIN, incluindo o ChromaDB e os endpoints necessários.

## Pré-requisitos

Antes de iniciar o backend, certifique-se de que você tem os seguintes pré-requisitos instalados:

- Docker e Docker Compose
- Python 3.10+
- Pip
- Git (para clonar o repositório)

## Estrutura do Backend

O backend do DARWIN é composto por vários componentes:

1. **ChromaDB**: Banco de dados vetorial para armazenamento e recuperação de memórias.
2. **FastAPI Backend**: API REST para interação com o sistema.
3. **MCP (Model Context Protocol)**: Endpoints para integração com modelos como Claude.
4. **KEC 2.0**: Serviço para análise de scaffolds biomédicos.
5. **Scientific Validation**: Serviço para validação científica de dados.

## Instalação de Dependências

### 1. Clone o Repositório

```bash
git clone https://github.com/yourusername/kec-biomaterials-scaffolds.git
cd kec-biomaterials-scaffolds
```

### 2. Instale as Dependências Python

```bash
cd darwin/backend/kec_unified_api
pip install -r requirements.txt

# Dependências adicionais para KEC 2.0
pip install networkx scipy numpy matplotlib porespy
pip install graphriccicurvature pot
```

## Inicialização do Backend

### Opção 1: Inicialização Completa

Para iniciar todos os componentes do backend de uma vez, use o script de inicialização completa:

```bash
cd darwin/backend
./start_darwin_backend.sh
```

Este script irá:
1. Verificar e iniciar o ChromaDB se necessário
2. Limpar o cache Python
3. Iniciar o backend FastAPI na porta 8090

### Opção 2: Inicialização Manual

Se preferir iniciar os componentes manualmente, siga estas etapas:

#### 1. Iniciar ChromaDB

```bash
cd darwin/infra/docker-compose
docker-compose -f docker-compose.local.yml up -d chroma
```

Verifique se o ChromaDB está rodando:

```bash
curl http://localhost:8001/api/v1/heartbeat
```

#### 2. Iniciar o Backend FastAPI

```bash
cd darwin/backend/kec_unified_api
export CHROMA_HOST=localhost
export CHROMA_PORT=8001
uvicorn app.fixed_main:app --host 0.0.0.0 --port 8090 --log-level info
```

### Opção 3: Backend Minimalista

Se você precisar apenas do endpoint MCP, pode usar o backend minimalista:

```bash
cd darwin/backend
./start_minimal_backend.sh
```

## Verificação da Inicialização

Após iniciar o backend, você pode verificar se ele está funcionando corretamente:

### 1. Verificar Saúde do Backend

```bash
curl http://localhost:8090/health
```

Você deve receber uma resposta como:

```json
{
  "status": "healthy",
  "service": "DARWIN MCP",
  "chromadb": "connected",
  "timestamp": "2025-10-13T20:35:32.711932"
}
```

### 2. Verificar Endpoint MCP

```bash
curl -X POST http://localhost:8090/api/v1/mcp/save \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -d '{"title":"Teste MCP","content":"Teste de salvamento de memória via MCP","domain":"test","tags":["test","mcp"],"platform":"curl"}'
```

### 3. Verificar Endpoint KEC

```bash
curl http://localhost:8090/kec/status
```

### 4. Verificar Endpoint de Validação Científica

```bash
curl http://localhost:8090/validation/status
```

## Portas Utilizadas

- **8001**: ChromaDB
- **8090**: Backend FastAPI

## Configuração de Ambiente

O backend utiliza as seguintes variáveis de ambiente:

- `CHROMA_HOST`: Host do ChromaDB (padrão: localhost)
- `CHROMA_PORT`: Porta do ChromaDB (padrão: 8001)

## Solução de Problemas

Se você encontrar problemas ao iniciar o backend, consulte o [Guia de Solução de Problemas](TROUBLESHOOTING.md).

## Próximos Passos

Após iniciar o backend com sucesso, você pode:

1. Explorar a documentação da API em `http://localhost:8090/docs`
2. Configurar o frontend para se comunicar com o backend
3. Explorar os endpoints disponíveis para análise de scaffolds e validação científica

## Recursos Adicionais

- [Documentação do FastAPI](https://fastapi.tiangolo.com/)
- [Documentação do ChromaDB](https://docs.trychroma.com/)
- [Documentação do KEC 2.0](docs/KEC_2.0_IMPLEMENTATION_PLAN.md)
- [Documentação da Validação Científica](docs/SCIENTIFIC_VALIDATION.md)