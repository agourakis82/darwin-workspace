# DARWIN - Guia Completo de Arquitetura

**Versão**: 1.0.0  
**Data**: 14 de Outubro de 2025  
**Status**: Em Construção 🏗️

---

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Core do Sistema](#core-do-sistema)
3. [Sistema de Memória (RAG++)](#sistema-de-memória-rag)
4. [Machine Learning e AI](#machine-learning-e-ai)
5. [Plugins](#plugins)
6. [Deploy e Infraestrutura](#deploy-e-infraestrutura)

---

## Visão Geral

DARWIN (Data-driven AI Research With Integrated Neural systems) é um meta-framework científico que integra 15 plugins especializados para descoberta científica cross-domain.

### Componentes Principais

```
┌─────────────────────────────────────────────────────────────┐
│                    DARWIN ECOSYSTEM                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐             │
│  │ Frontend │────│ Backend  │────│ ChromaDB │             │
│  │ (React)  │    │ FastAPI  │    │ (8001)   │             │
│  └──────────┘    └──────────┘    └──────────┘             │
│                        │                                     │
│                        ├── 22 Routers                       │
│                        ├── 15 Plugins                       │
│                        ├── AI Ensemble                      │
│                        └── ML Pipeline                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Core do Sistema

### 1. Arquivo Principal: `app/main.py`

**Localização**: `darwin/backend/kec_unified_api/app/main.py`

**Responsabilidades**:
1. **Lifespan Management**: Gerencia inicialização e shutdown
2. **Bootstrap System**: Carrega routers dinamicamente
3. **CORS Configuration**: Permite acesso cross-origin
4. **Error Handling**: Trata exceções globalmente
5. **Health Monitoring**: Endpoint `/health` com status detalhado

**Fluxo de Inicialização**:

```python
# 1. Lifespan Manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP
    logger.info("🚀 Iniciando DARWIN")
    app.state.start_time = datetime.now()
    
    # Carregar routers via bootstrap
    if BOOTSTRAP_AVAILABLE:
        loaded_routers = load_optional_routers(settings)
        for router in loaded_routers:
            app.include_router(router.router, **router.include_kwargs)
            await router.startup()  # Hook de inicialização
    
    yield  # Sistema rodando
    
    # SHUTDOWN
    for router in loaded_routers:
        await router.shutdown()  # Hook de limpeza
    logger.info("👋 DARWIN encerrado")

# 2. Criar FastAPI app
app = FastAPI(lifespan=lifespan, ...)
```

**Pontos-Chave**:
- ✅ Usa `@asynccontextmanager` para startup/shutdown limpo
- ✅ Bootstrap carrega routers automaticamente
- ✅ Cada router pode ter hooks `startup()` e `shutdown()`
- ✅ Timestamp de início armazenado em `app.state`

### 2. Bootstrap System: `app/bootstrap/routers.py`

**Localização**: `darwin/backend/kec_unified_api/app/bootstrap/routers.py`

**Objetivo**: Carregamento dinâmico de routers sem modificar `main.py`

**Estrutura**:

```python
@dataclass
class RouterSpec:
    name: str                    # Nome do router
    module: str                  # Caminho de import
    description: str             # Descrição
    emoji: str = ""             # Emoji visual
    include_kwargs: dict = {}   # Argumentos para include_router
    startup: Callable = None    # Hook de inicialização
    shutdown: Callable = None   # Hook de limpeza
    feature_flag: str = None    # Feature flag opcional
    health_check: Callable = None  # Health check opcional

# Lista de todos os routers
ROUTER_SPECS = [
    RouterSpec(
        name="memory",
        module="app.routers.memory",
        description="Semantic Memory System",
        emoji="🧠",
        include_kwargs={"prefix": "/api/v1/memory", "tags": ["Memory"]},
    ),
    # ... 21 outros routers
]
```

**Routers Carregados** (21/22 atualmente):
1. 🧠 memory - Semantic Memory System
2. 🔬 biomaterials - Biomaterials Research
3. 🧪 chemistry - Chemistry & Drug Discovery
4. 🧬 psychiatry - Mental Health Assessment
5. 🏥 internal_medicine - Clinical Decision Support
6. 🎓 q1_scholar - Academic Literature Search
7. 🔍 discovery - Scientific Discovery Engine
8. 🔭 meta_discovery - Cross-Domain Hypothesis
9. ⚛️ physics - Physics Simulations
10. 🌊 quantum - Quantum Mechanics
11. 🧠 neuroscience - Neuroscience Analysis
12. ☀️ heliobiology - Solar-Biological Correlations
13. 🕸️ complex_systems - Network Analysis
14. 💭 philosophy - Philosophical Reasoning
15. 🤖 huggingface - AI Model Hub
16. ... e mais

**Vantagens do Bootstrap**:
- ✅ Adicionar novo router sem modificar `main.py`
- ✅ Feature flags para ligar/desligar routers
- ✅ Hooks de startup/shutdown por router
- ✅ Melhor organização e manutenção

### 3. Health Check Endpoint

**Endpoint**: `GET /health`

**Resposta**:
```json
{
  "status": "healthy",
  "service": "DARWIN Meta-Research Brain",
  "version": "1.0.0",
  "timestamp": "2025-10-14T11:17:44.004740+00:00",
  "uptime_seconds": 14.004867,
  "components": {
    "fastapi": "operational",
    "chromadb": "operational",
    "bootstrap": "enabled",
    "routers_loaded": "21/22"
  }
}
```

---

## Sistema de Memória (RAG++)

### Arquitetura RAG++

**RAG** = Retrieval-Augmented Generation  
**RAG++** = RAG com semantic search, multi-domain, e metadata rica

**Componentes**:

```
┌─────────────────────────────────────────────────────┐
│              RAG++ ARCHITECTURE                      │
├─────────────────────────────────────────────────────┤
│                                                      │
│  1. Input                                           │
│     ├─ User query                                   │
│     ├─ Domain filter (opcional)                    │
│     └─ Top-k results                               │
│                                                      │
│  2. Embedding                                       │
│     ├─ Sentence Transformers                       │
│     ├─ Vector representation (384-768 dims)        │
│     └─ Normalized embeddings                       │
│                                                      │
│  3. Retrieval (ChromaDB)                           │
│     ├─ Semantic similarity search                  │
│     ├─ Metadata filtering (domain, platform)      │
│     ├─ Ranking by relevance                        │
│     └─ Top-k selection                             │
│                                                      │
│  4. Augmentation                                    │
│     ├─ Inject retrieved context                    │
│     ├─ Cross-reference metadata                    │
│     └─ Build rich context                          │
│                                                      │
│  5. Generation (AI models)                          │
│     └─ LLM generates response with context        │
│                                                      │
└─────────────────────────────────────────────────────┘
```

### Semantic Memory Service

**Arquivo**: `app/services/semantic_memory.py`

**Responsabilidades**:
1. Salvar memórias conversacionais
2. Buscar semanticamente
3. Gerenciar metadados (domain, platform, tags)
4. Integração com ChromaDB

**Domain Enum** (17 domínios):
```python
class Domain(str, Enum):
    BIOMATERIALS = "biomaterials"
    CHEMISTRY = "chemistry"
    PBPK = "pbpk"
    PSYCHIATRY = "psychiatry"
    INTERNAL_MEDICINE = "internal_medicine"
    META_DISCOVERY = "meta_discovery"
    Q1_SCHOLAR = "q1_scholar"
    DISCOVERY = "discovery"
    HELIOBIOLOGY = "heliobiology"
    COMPLEX_SYSTEMS = "complex_systems"
    PHYSICS = "physics"
    NEUROSCIENCE = "neuroscience"
    QUANTUM = "quantum"
    PHILOSOPHY = "philosophy"
    GENERAL = "general"
    RESEARCH = "research"
    CODE_GENERATION = "code_generation"
```

**Platform Enum**:
```python
class Platform(str, Enum):
    CHATGPT = "chatgpt"
    CLAUDE = "claude"
    CLAUDE_CODE = "claude-code"
    GEMINI = "gemini"
    COPILOT = "copilot"
    OTHER = "other"
```

### ChromaDB Client

**Arquivo**: `app/services/chroma_client.py`

**Conexão**:
- Host: localhost
- Porta: 8001
- Collections: darwin_conversations

**Operações**:
1. `add()` - Adicionar documentos
2. `query()` - Buscar por similaridade
3. `update()` - Atualizar metadados
4. `delete()` - Remover documentos

---

## Machine Learning e AI

### 1. Thompson Sampling (TS)

**Objetivo**: Exploration vs Exploitation em optimization

**Onde encontrar**:
- Procurar em plugins que fazem optimization
- Provavelmente em Biomaterials (scaffold optimization)
- Ou em Meta-Discovery (hypothesis selection)

**Conceito**:
```
Thompson Sampling:
- Mantém distribuição de probabilidades para cada ação
- Amostra da distribuição para escolher próxima ação
- Atualiza distribuição baseado em resultado
- Balanceia exploration (tentar novo) vs exploitation (usar melhor conhecido)
```

### 2. PUCT (Predictor + UCT)

**UCT** = Upper Confidence Bound for Trees  
**PUCT** = UCT com predictor neural

**Fórmula típica**:
```
PUCT(s,a) = Q(s,a) + c * P(s,a) * sqrt(N(s)) / (1 + N(s,a))

Onde:
- Q(s,a) = valor médio da ação a no estado s
- P(s,a) = probabilidade do predictor neural
- N(s) = visitas ao estado s
- N(s,a) = visitas à ação a no estado s
- c = constante de exploration
```

**Onde encontrar**:
- Algoritmos de search (Discovery plugin)
- Scaffold optimization (Biomaterials)
- Experiment design (Meta-Discovery)

### 3. Multi-Model AI Ensemble

**Arquitetura**:

```
┌────────────────────────────────────────────┐
│         AI ENSEMBLE ORCHESTRATOR            │
├────────────────────────────────────────────┤
│                                             │
│  Query → [Dispatcher]                      │
│              │                              │
│              ├── GPT-4 ────┐               │
│              ├── Claude ───┤               │
│              ├── o3 ───────┼→ [Voter]      │
│              └── Ollama ───┘      │        │
│                                   ↓        │
│                            [Consensus]     │
│                                   │        │
│                                   ↓        │
│                            Final Answer    │
│                                             │
└────────────────────────────────────────────┘
```

**Mecanismos de Consensus**:
1. **Majority Voting**: Resposta mais comum
2. **Confidence Weighted**: Peso por confiança do modelo
3. **Domain Expert**: Modelo especialista tem prioridade
4. **Debate Round**: Modelos argumentam entre si

**Onde implementado**:
- Meta-Discovery: Multi-agent orchestration
- Discovery: Agents ensemble
- Provavelmente em `app/plugins/meta_discovery/services/plugin_orchestrator.py`

---

## Próximos Passos

Este documento está sendo construído progressivamente. Próximas seções:

- [ ] Detalhamento de cada Plugin
- [ ] ML Training Pipelines
- [ ] K8s Architecture
- [ ] Data Flow Diagrams
- [ ] GPU Allocation Strategy

---

**Continue lendo os próximos documentos para entender cada parte do sistema!**

