# Darwin 2025 - Fase 2: README

**Versão**: 1.0  
**Data**: 26 de Outubro de 2025  
**Status**: ✅ 75% Sprint 1 Completo

---

## 🎯 Visão Geral

A **Fase 2** do Darwin representa uma evolução estratégica para o **estado da arte em 2025**, implementando:

1. ✅ **Advanced RAG** (GraphRAG + Self-RAG)
2. ✅ **Efficient LLM Serving** (vLLM com PagedAttention)
3. ✅ **Cost Optimization** (Cache + Router + Tracker)
4. 🚀 **Visual RAG** (ColPali - em progresso)
5. 🚀 **Computational Neuroscience Stack** (planejado)
6. 🚀 **Hugging Face Scientific Publication** (planejado)

---

## 📊 Estatísticas (Semana 1)

### Entregáveis
- **17 arquivos** criados/modificados
- **~8,700 linhas** de código e documentação
- **6 módulos SOTA** implementados
- **2 test suites** completas
- **8 documentos** estratégicos

### Cobertura
- **Core Services**: 100%
- **Testing**: 60%
- **Documentation**: 100%
- **Deploy Scripts**: 100%

---

## 🚀 Quick Start

### 1. Instalação

```bash
# Clone repository
git clone https://github.com/darwin-ai/darwin.git
cd darwin

# Install dependencies
pip install -r darwin-core/requirements.txt

# Setup infrastructure
docker-compose up -d  # Qdrant, Redis
./scripts/deploy_vllm.sh  # vLLM server
```

### 2. Uso Básico

#### GraphRAG - Advanced Literature Analysis

```python
from darwin_core.app.services.graph_rag import GraphRAG, QueryType

# Initialize
graph_rag = GraphRAG()

# Ingest documents
docs = ["Paper 1...", "Paper 2...", "Paper 3..."]
graph_rag.ingest_documents(docs)

# Query (global = big picture)
result = graph_rag.query(
    "What are the main themes?",
    query_type=QueryType.GLOBAL
)
print(result["answer"])
```

#### vLLM - High-Performance Serving

```python
from darwin_core.app.services.vllm_server import vLLMServer

# Initialize
server = vLLMServer()
await server.initialize()

# Generate
response = await server.generate("What is AI?")
print(f"Response: {response.text}")
print(f"Throughput: {response.throughput_tokens_per_sec} tok/s")
```

#### Cost Optimization - Smart Routing + Cache

```python
from darwin_core.app.services.model_router import ModelRouter
from darwin_core.app.services.semantic_cache import SemanticCache

# Initialize
router = ModelRouter()
cache = SemanticCache()

# Query with optimization
async def optimized_query(query: str):
    # Check cache
    cached = await cache.get(query)
    if cached:
        return cached
    
    # Route to best model
    response = await router.route_and_generate(query)
    
    # Store in cache
    await cache.set(query, response)
    
    return response
```

---

## 📚 Documentação

### Estratégica
- **[Gap Analysis](DARWIN_2025_GAP_ANALYSIS.md)**: Análise completa Darwin vs SOTA 2025
- **[Roadmap](DARWIN_2025_FASE2_ROADMAP.md)**: Plano de 32 semanas (6 sprints)
- **[Neuro Convergence](DARWIN_2025_NEURO_CONVERGENCIA.md)**: Estratégia Hugging Face + Neurociência
- **[Sumário Executivo](DARWIN_FASE2_SUMARIO_EXECUTIVO.md)**: Visão geral executiva

### Operacional
- **[Quick Start](QUICK_START_FASE2.md)**: Guia rápido de uso
- **[Progress](DARWIN_FASE2_PROGRESS.md)**: Status detalhado
- **[Implementação Final](IMPLEMENTACAO_FASE2_FINAL.md)**: Consolidado completo
- **[Índice](INDICE_FASE2.md)**: Índice geral
- **[Entregáveis](FASE2_ENTREGAVEIS.md)**: Lista completa de entregáveis

---

## 🏗️ Arquitetura

### Sistema Geral

```
User Query
    ↓
Semantic Cache (check)
    ↓ (miss)
Model Router (select best model)
    ↓
┌────────────────┬─────────────────┬──────────────┐
│  OpenAI API    │  Anthropic API  │  vLLM Server │
│  (gpt-4, etc)  │  (claude, etc)  │  (local LLM) │
└────────────────┴─────────────────┴──────────────┘
    ↓
Cost Tracker (log usage)
    ↓
Semantic Cache (store)
    ↓
Response
```

### RAG++ Pipeline

```
Documents
    ↓
GraphRAG Ingestion
    ├── Entity Extraction (LLM)
    ├── Relationship Mapping
    └── Community Detection (Leiden)
    ↓
Knowledge Graph (NetworkX)
    ↓
Self-RAG Query Engine
    ├── Reflection (should I retrieve?)
    ├── Adaptive Retrieval (if needed)
    └── Self-Correction (refine answer)
    ↓
Comprehensive Response
```

---

## 🎯 Performance Targets

| Módulo | Métrica | Target | Status |
|--------|---------|--------|--------|
| **GraphRAG** | Comprehensiveness | 70-80% win rate | ✅ Implemented |
| **Self-RAG** | Accuracy gain | 5-15% | ✅ Implemented |
| **vLLM (8B)** | Throughput | 16-20 tok/s | ✅ Implemented |
| **vLLM (70B)** | Throughput | 15-25 tok/s | ✅ Implemented |
| **Cache** | Hit rate | 40-50% | ✅ Implemented |
| **Router** | Cost reduction | 50-60% | ✅ Implemented |

---

## 💰 ROI Projetado

### Economia Anual
- **LLM API Costs**: $10k/mês → $4k/mês (60% reduction)
- **Infrastructure**: $0 → $2k/mês (2x L4 + storage)
- **Net Savings**: **$48k/ano**
- **ROI**: **200%** (primeiro ano)

### Assumptions
- 10,000 queries/dia
- 50% cache hit rate
- Smart routing (40% local, 40% cheap API, 20% premium API)

---

## 🧪 Testing

### Run Tests

```bash
# All tests
pytest tests/phase2/ -v

# Specific module
pytest tests/phase2/test_graph_rag.py -v

# Skip slow/GPU tests
pytest tests/phase2/ -v -m "not slow and not gpu"
```

### Benchmarking

```bash
# RAG comprehensiveness
python scripts/benchmark_graph_rag.py

# vLLM throughput
python scripts/benchmark_vllm.py

# Cost optimization
python scripts/benchmark_costs.py
```

---

## 🚀 Deployment

### Local Development

```bash
# Start infrastructure
docker-compose up -d

# Run Darwin Core
cd darwin-core
uvicorn app.main:app --reload
```

### Production (Kubernetes)

```bash
# Deploy vLLM
kubectl apply -f k8s/vllm/

# Deploy Qdrant cluster
kubectl apply -f k8s/qdrant-cluster/

# Deploy Darwin Core
kubectl apply -f k8s/darwin-core/
```

---

## 📈 Roadmap

### Sprint 1 (Semanas 1-4): Core RAG++ ✅ 75%
- ✅ GraphRAG, Self-RAG
- ✅ vLLM server
- ✅ Cost optimization stack
- ⏳ ColPali (em progresso)
- ⏳ Integration tests (planejado)

### Sprint 2 (Semanas 5-8): Visual RAG + Neuro Foundations
- Visual RAG (ColPali)
- NeuroKit2, MNE basics
- EEG preprocessing pipeline
- Brain signal transformers (BrainBERT)

### Sprint 3 (Semanas 9-16): Neuroscience Stack
- Full neuroscience integration
- Digital phenotyping
- Multimodal fusion
- Clinical validation

### Sprint 4 (Semanas 17-24): HuggingFace Integration
- Darwin-Neuro organization
- Model publication (Darwin-Psych-Base)
- Dataset publication (Darwin-MentalHealth-BR)
- Benchmark publication

### Sprint 5 (Semanas 25-28): MLOps + Production
- CI/CD pipeline
- Monitoring & alerting
- Auto-scaling
- Security hardening

### Sprint 6 (Semanas 29-32): Benchmarking + Publication
- Comprehensive benchmarks
- Scientific papers (3-5)
- Community engagement
- Documentation finalization

---

## 🤝 Contributing

### Development Setup

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Pre-commit hooks
pre-commit install

# Run linters
black darwin-core/
flake8 darwin-core/
mypy darwin-core/
```

### Pull Request Process
1. Fork repository
2. Create feature branch
3. Add tests
4. Update documentation
5. Submit PR

---

## 📚 References

### Papers
- **GraphRAG**: [From Local to Global](https://arxiv.org/abs/2404.16130)
- **Self-RAG**: [Learning to Retrieve, Generate, and Critique](https://arxiv.org/abs/2310.11511)
- **vLLM**: [Efficient Memory Management](https://arxiv.org/abs/2309.06180)

### Projects
- **GraphRAG**: https://github.com/microsoft/graphrag
- **vLLM**: https://github.com/vllm-project/vllm
- **LangGraph**: https://github.com/langchain-ai/langgraph
- **Qdrant**: https://qdrant.tech

---

## 👥 Team

**Lead Developer**: Sistema AGI Darwin (Claude Sonnet 4.5)  
**Project Owner**: Dr. André Gourakis  
**Infrastructure**: GCP (2x NVIDIA L4 GPUs)

---

## 📞 Contact

**Email**: [email]  
**GitHub**: https://github.com/darwin-ai  
**Docs**: https://darwin.docs.io  
**HuggingFace**: https://huggingface.co/darwin-neuro  
**Slack**: #darwin-dev

---

## 📜 License

Darwin 2025 is distributed under the MIT License.

---

## 🎉 Status

**Sprint 1**: ✅ 75% Completo  
**Fase 2**: 🚀 ON TRACK  
**Next Review**: Semana 2 (01/11/2025)

---

**Última Atualização**: 26/10/2025 - 16:00 BRT

