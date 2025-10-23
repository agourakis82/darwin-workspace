# DARWIN - Análise Completa da Arquitetura

**Data**: 14 de Outubro de 2025  
**Objetivo**: Mapear toda a arquitetura para resolver problema MCP 404  
**Status**: 🔍 Investigação em Andamento

---

## 1. VISÃO GERAL DO SISTEMA

### 1.1 Propósito Principal
O DARWIN é uma **plataforma científica meta-pesquisa** que combina:
- **PBPK System**: Modelagem farmaco cinética
- **15 Plugins Científicos**: Biomaterials, Chemistry, Physics, etc.
- **KEC 2.0**: Análise de scaffolds biomédicos
- **MCP Integration**: Memória semântica com Custom GPT/Claude
- **Validação Estatística**: Análise científica rigorosa nível Q1/Nature

### 1.2 Componentes Principais

```
┌──────────────────────────────────────────────────────────────┐
│                    DARWIN ARCHITECTURE                        │
├──────────────────────────────────────────────────────────────┤
│  Frontend              Backend              Database          │
│  (Next.js 15)         (FastAPI)            (ChromaDB)        │
│  Port: 3000           Port: 8090/8091     Port: 8001        │
│                                                               │
│  ├─ Dashboards        ├─ 15 Plugins       ├─ Vector Store   │
│  ├─ Visualizations    ├─ Routers (20+)    └─ Memories       │
│  └─ Real-time UI      └─ Services                           │
├──────────────────────────────────────────────────────────────┤
│  MCP Server (TypeScript)                                     │
│  Location: mcp-darwin-server/                                │
│  Port: 3333                                                  │
│  Purpose: Integration with Claude/Cursor/Custom GPT          │
└──────────────────────────────────────────────────────────────┘
```

---

## 2. BACKEND - ESTRUTURA DETALHADA

### 2.1 Localização
`darwin/backend/kec_unified_api/`

### 2.2 Múltiplos Main.py (PROBLEMA IDENTIFICADO)

Existem **4 arquivos main.py** no diretório `app/`:

| Arquivo | Tamanho | Características |
|---------|---------|-----------------|
| `main.py` | 4.5KB | Minimal - rotas hardcoded em `/api/v1/mcp/*` |
| `main_cloud.py` | 9.4KB | Cloud version - imports manuais de routers |
| `fixed_main.py` | 9.0KB | Fixed version - usa bootstrap system |
| `minimal_main.py` | 20.2KB | Minimal mas maior! Muitas rotas públicas |

**Plus**: `kec_unified_api/main.py` (root loader)
- Escolhe entre `app.main` ou `app.main_cloud` baseado em `ENVIRONMENT`

### 2.3 Sistema de Plugins (15 Total)

Localização: `app/plugins/`

1. **biomaterials** - Análise de scaffolds, MicroCT, KEC
2. **chemistry** - ADMET, Retrosynthesis, Properties
3. **complex_systems** - Network analysis
4. **discovery** - Scientific discovery
5. **heliobiology** - Solar activity correlations
6. **huggingface** - AI models integration
7. **internal_medicine** - Clinical diagnosis
8. **meta_discovery** - Meta-research
9. **neuroscience** - Neural analysis
10. **philosophy** - Philosophical inquiry
11. **physics** - Physics simulations
12. **psychiatry** - Mental health assessments
13. **q1_scholar** - Academic research
14. **quantum_mechanics** - Quantum calculations
15. **pbpk** (implícito) - Pharmacokinetics

### 2.4 Sistema de Routers (20+)

Localização: `app/routers/`

Routers identificados:
- `memory.py` - ✅ **Semantic memory** (o que precisamos!)
- `mcp.py` - MCP integration
- `ai_models_router.py` - AI models management
- `multi_ai_comparison.py` - Multi-AI comparison
- `kec_metrics.py` - KEC analysis
- `custom_gpt.py` - Custom GPT integration
- `rag_plus.py` - RAG enhanced research
- `knowledge_graph.py` - Knowledge graph
- `scientific_agents.py` - Scientific agents
- `score_contracts.py` - Score contracts
- `ai_agents.py` - AI agents
- `alerts.py` - Smart alerts
- `conversations.py` - Conversation management
- `statistics.py` - Statistical analysis
- `websocket.py` - Real-time updates
- `frontend_router.py` - Frontend proxy
- `oauth.py` - OAuth authentication
- `neuro_symbolic.py` - Neuro-symbolic AI
- ... (mais routers)

### 2.5 Bootstrap System

Localização: `app/bootstrap/routers.py`

**Função**: Carregamento dinâmico de routers com feature flags

- `RouterSpec`: Especificação de cada router
- `LoadedRouter`: Router carregado com metadata
- `load_optional_routers()`: Função principal de carregamento
- **ROUTER_SPECS**: Lista com todos os routers

**Problema**: Adicionamos memory router ao bootstrap, MAS:
- `main_cloud.py` NÃO usa bootstrap
- `main.py` NÃO usa bootstrap
- Apenas `fixed_main.py` usa bootstrap

---

## 3. MEMORY ROUTER - ANÁLISE ESPECÍFICA

### 3.1 Router Correto (`app/routers/memory.py`)

**Prefixo definido no router**: `/api/v1/memory` (linha 21)

**Endpoints expostos**:
- `POST /save` → URL completa: `/api/v1/memory/save`
- `POST /search` → URL completa: `/api/v1/memory/search`

**Service usado**: `SemanticMemoryService` (app/services/semantic_memory.py)

**Modelo de dados**:
```python
class MemorySaveRequest:
    content: str
    title: Optional[str]
    platform: Platform = "OTHER"
    domain: Domain = "GENERAL"
    tags: List[str] = []
```

### 3.2 MCP Router Alternativo (`app/routers/mcp.py`)

**Prefixo**: Definido ao incluir (tipicamente `/api/v1/mcp`)

**Endpoints próprios**:
- `POST /save` → Com prefix: `/api/v1/mcp/save`
- `POST /darwinSaveMemory` → Endpoint público
- `POST /darwinSearchMemory` → Endpoint público

**Problema**: TypeScript espera `/api/v1/memory/save`, não `/api/v1/mcp/save`!

---

## 4. MCP SERVER (TypeScript)

### 4.1 Localização
`mcp-darwin-server/src/web-server.ts`

### 4.2 Configuração Crítica

```typescript
// Linha 20
const DARWIN_API_BASE = process.env.DARWIN_API_BASE || 'https://api.agourakis.med.br';

// Linha 622 - saveMemory()
DARWIN_API_BASE + '/api/v1/memory/save'

// Linha 666 - searchMemory()
DARWIN_API_BASE + '/api/v1/memory/search'
```

**Descoberta**: MCP Server chama `https://api.agourakis.med.br/api/v1/memory/save`

### 4.3 Fluxo Completo

```
Custom GPT
  ↓ POST /execute/darwin_save_memory
TypeScript MCP (mcp-public.agourakis.med.br)
  ↓ Handler: darwin_save_memory
  ↓ POST https://api.agourakis.med.br/api/v1/memory/save
Python FastAPI Backend (qual main.py?)
  ↓ Memory Router (/api/v1/memory)
  ↓ SemanticMemoryService
ChromaDB (localhost:8001)
  ↓ Vector storage
```

---

## 5. PROBLEMA IDENTIFICADO

### 5.1 Erro 504 Gateway Timeout

Teste realizado:
```bash
curl -k https://api.agourakis.med.br/api/v1/memory/save
```

**Resultado**: 504 Gateway Time-out (nginx)

**Causa Provável**:
1. Backend Python não está respondendo
2. OU backend não tem rota `/api/v1/memory/save` registrada
3. OU backend está em porta diferente da esperada pelo nginx

### 5.2 Análise dos main.py

#### `app/main.py` (4.5KB)
- ❌ Rotas hardcoded em `/api/v1/mcp/save` (não `/api/v1/memory/save`)
- ❌ NÃO carrega memory router
- ✅ Adicionamos include_router para memory (mas não testado)

#### `app/main_cloud.py` (9.4KB)  
- ❌ NÃO usa bootstrap system
- ❌ Carrega routers manualmente
- ❌ NÃO tinha memory router (adicionamos agora)
- ✅ Adicionamos include_router para memory (linha 253-259)

#### `app/fixed_main.py` (9.0KB)
- ✅ Usa bootstrap system
- ✅ Memory router já está no bootstrap
- ❓ Não sabemos se é este que está rodando

#### `app/minimal_main.py` (20.2KB)
- ❓ Grande mas não analisado ainda
- Possível que tenha rotas públicas

### 5.3 Qual Main.py Está Rodando?

**Loader** (`kec_unified_api/main.py`):
```python
if os.getenv("ENVIRONMENT") == "production":
    from app.main_cloud import app  # Produção
else:
    from app.main import app  # Desenvolvimento
```

**Hipótese**: Se `ENVIRONMENT=production`, está usando `main_cloud.py`

---

## 6. DIAGNÓSTICO NECESSÁRIO

### 6.1 Verificar Serviço Ativo

```bash
# Verificar processo Python
ps aux | grep uvicorn

# Verificar portas
ss -tlnp | grep 8090
ss -tlnp | grep 8091

# Verificar qual app está rodando
# (olhar nos logs de inicialização)
```

### 6.2 Testar Camadas Isoladamente

**Layer 1 - ChromaDB**:
```bash
curl localhost:8001/api/v1/heartbeat
```

**Layer 2 - Backend Local**:
```bash
curl localhost:8090/health
curl localhost:8090/api/v1/memory/save -X POST -H "Content-Type: application/json" -d '{...}'
```

**Layer 3 - Backend via Nginx**:
```bash
curl https://api.agourakis.med.br/health
curl https://api.agourakis.med.br/api/v1/memory/save -X POST ...
```

**Layer 4 - MCP Server Local**:
```bash
curl localhost:3333/health
curl localhost:3333/execute/darwin_save_memory -X POST ...
```

**Layer 5 - MCP Server Public**:
```bash
curl https://mcp-public.agourakis.med.br/health
curl https://mcp-public.agourakis.med.br/execute/darwin_save_memory -X POST ...
```

---

## 7. CORREÇÕES APLICADAS ATÉ AGORA

### 7.1 OpenAPI Spec
✅ Atualizado para snake_case:
- `/execute/darwinSaveMemory` → `/execute/darwin_save_memory`
- `/execute/darwinSearchMemory` → `/execute/darwin_search_memory`
- etc.

### 7.2 Bootstrap System
✅ Adicionado memory router ao `ROUTER_SPECS` em `app/bootstrap/routers.py`

### 7.3 main_cloud.py
✅ Adicionado import manual do memory router (linhas 253-259)

### 7.4 main.py
✅ Adicionado import manual do memory router

---

## 8. PRÓXIMOS PASSOS

### 8.1 URGENTE - Descobrir Estado de Produção
1. Verificar qual main.py está rodando
2. Verificar se backend está respondendo
3. Verificar logs de inicialização
4. Verificar variável ENVIRONMENT

### 8.2 Teste Completo
1. Verificar cada camada isoladamente
2. Identificar onde o 504 é gerado
3. Verificar nginx config
4. Verificar backend accessibility

### 8.3 Solução Definitiva
Baseado nos achados, escolher UMA das opções:

**Opção A**: Usar main_cloud.py (se é o que está rodando)
- Garantir que memory router está incluído
- Restart do backend
- Teste end-to-end

**Opção B**: Migrar para fixed_main.py (usa bootstrap)
- Mais robusto e mantível
- Todos os routers carregados automaticamente
- Restart do backend
- Teste end-to-end

**Opção C**: Consolidar em um único main.py
- Criar main.py definitivo
- Deprecar os demais
- Documentar claramente

---

## 9. INFORMAÇÕES TÉCNICAS

### 9.1 Portas
- Frontend: 3000
- Backend FastAPI: 8090 ou 8091
- ChromaDB: 8001
- Ollama: 11434
- TypeScript MCP: 3333

### 9.2 Domínios
- MCP Public: https://mcp-public.agourakis.med.br
- Backend API: https://api.agourakis.med.br
- Frontend: https://darwin.agourakis.med.br (?)

### 9.3 Variáveis de Ambiente Críticas
```bash
ENVIRONMENT=production  # Escolhe main_cloud.py
CHROMA_HOST=localhost
CHROMA_PORT=8001
OLLAMA_URL=http://localhost:11434
DARWIN_API_BASE=https://api.agourakis.med.br  # TypeScript MCP
```

---

## 10. CONCLUSÃO PRELIMINAR

### Problema Root Cause (Hipótese):
1. ✅ OpenAPI spec estava com nomes errados (CORRIGIDO)
2. ✅ Memory router não estava registrado (CORRIGIDO no código)
3. ❌ **Backend em produção não reiniciado** (correções não aplicadas)
4. ❌ OU backend está offline/inacessível (504 Gateway Timeout)

### Ação Imediata Necessária:
1. **Verificar se backend está rodando**
2. **Restart do backend** para carregar correções
3. **Testar cada camada** para confirmar funcionamento
4. **Monitorar logs** durante os testes

---

**Próxima Fase**: Diagnóstico de Produção e Testes de Camadas



