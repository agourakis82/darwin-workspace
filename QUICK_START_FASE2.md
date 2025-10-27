# Quick Start - Darwin Fase 2

Guia rápido para usar os novos recursos implementados na Fase 2.

---

## 🚀 Setup Inicial

### 1. Instalar Dependências

```bash
# Core dependencies
pip install -r darwin-core/requirements.txt

# Opcional: Neuroscience stack
pip install neurokit2 mne braindecode
```

### 2. Configurar Infraestrutura

```bash
# Qdrant (vector store)
docker run -d -p 6333:6333 qdrant/qdrant

# Redis (cache)
docker run -d -p 6379:6379 redis

# vLLM (LLM serving)
./scripts/deploy_vllm.sh
```

---

## 📚 GraphRAG - Advanced Literature Analysis

### Caso de Uso
Análise compreensiva de literatura científica, conectando conceitos dispersos em múltiplos papers.

### Exemplo Básico

```python
from darwin_core.app.services.graph_rag import GraphRAG, GraphRAGConfig, QueryType

# Inicializar
config = GraphRAGConfig(llm_model="gpt-4-turbo-preview")
graph_rag = GraphRAG(config=config)

# Ingerir documentos
documents = [
    "Paper 1: PCL scaffolds show high biocompatibility...",
    "Paper 2: Scaffold porosity affects cell infiltration...",
    "Paper 3: 3D printing enables precise pore control..."
]

graph_rag.ingest_documents(documents)

# Query LOCAL (entity-specific)
result = graph_rag.query(
    "What factors affect scaffold biocompatibility?",
    query_type=QueryType.LOCAL
)
print(result["answer"])

# Query GLOBAL (big picture)
result = graph_rag.query(
    "Summarize key themes in scaffold design",
    query_type=QueryType.GLOBAL
)
print(result["answer"])
```

### Quando Usar
✅ **Use GraphRAG quando**:
- Literatura científica complexa
- Precisa conectar conceitos dispersos
- "Big picture" questions
- Análise de themes e trends

❌ **Não use para**:
- Queries factuais simples
- Respostas rápidas
- Documentos únicos curtos

### Performance
- Ingestão: ~30-60s por documento (depende do LLM)
- Query Local: ~5-10s
- Query Global: ~15-30s

---

## 🔍 Self-RAG - Adaptive Retrieval

### Caso de Uso
RAG adaptativo que decide quando buscar informação adicional.

### Exemplo Básico

```python
from darwin_core.app.services.self_rag import SelfRAG, SelfRAGConfig
from darwin_core.app.services.qdrant_hybrid_client import get_qdrant_client

# Inicializar
config = SelfRAGConfig(llm_model="gpt-4-turbo-preview")
retriever = get_qdrant_client()
self_rag = SelfRAG(config=config, retriever=retriever)

# Query com self-reflection
result = self_rag.query(
    query="What is the optimal pore size for bone tissue engineering?",
    context="Initial knowledge: Porosity is important.",
    collection_name="scientific_papers",
    max_reflection_rounds=2
)

print(result["final_answer"])
print(f"Retrievals performed: {result['num_retrievals']}")
```

### Quando Usar
✅ **Use Self-RAG quando**:
- Quer otimizar custo de retrieval
- Precisa de accuracy alta
- Tem queries de complexidade variável
- Budget limitado de LLM calls

❌ **Não use para**:
- Sempre precisa de retrieval
- Latência crítica (adiciona overhead)

### Performance
- Reduction em retrievals: 20-30%
- Gain em accuracy: 5-15%
- Latency: +10-20% vs naive RAG

---

## ⚡ vLLM - High-Performance LLM Serving

### Caso de Uso
Servir LLMs localmente com throughput máximo.

### Setup (L4 GPU)

```bash
# Llama 3.1 8B (single L4)
MODEL="meta-llama/Llama-3.1-8B-Instruct" \
TENSOR_PARALLEL=1 \
PORT=8000 \
./scripts/deploy_vllm.sh

# Llama 3.3 70B AWQ (2x L4)
MODEL="hugging-quants/Meta-Llama-3.3-70B-Instruct-AWQ-INT4" \
QUANTIZATION="awq" \
TENSOR_PARALLEL=2 \
PORT=8001 \
./scripts/deploy_vllm.sh
```

### Uso Programático

```python
from darwin_core.app.services.vllm_server import vLLMServer, vLLMConfig, GenerationRequest

# Configurar
config = vLLMConfig(
    model_name="meta-llama/Llama-3.1-8B-Instruct",
    tensor_parallel_size=1,
    max_model_len=32768
)

server = vLLMServer(config=config)
await server.initialize()

# Gerar (sync)
response = await server.generate("What is AI?")
print(response.text)
print(f"Throughput: {response.throughput_tokens_per_sec:.1f} tok/sec")

# Gerar (streaming)
request = GenerationRequest(prompt="Count to 10:", stream=True)
async for chunk in server.generate_stream(request):
    print(chunk, end="", flush=True)

# Batch generation
prompts = ["Q1: ...", "Q2: ...", "Q3: ..."]
responses = await server.batch_generate(prompts)
```

### Performance Esperada

| Model | Hardware | Throughput | Latency (P95) |
|-------|----------|------------|---------------|
| Llama 3.1 8B | 1x L4 | 16-20 tok/s | 50-100ms |
| Llama 3.3 70B AWQ | 2x L4 | 15-25 tok/s | 100-200ms |

---

## 💰 Model Router - Cost Optimization

### Caso de Uso
Rotear queries automaticamente para o modelo mais cost-effective.

### Configuração

```python
from darwin_core.app.services.model_router import ModelRouter, ModelRouterConfig, ModelRoute

routes = [
    ModelRoute(
        model_name="gpt-3.5-turbo",
        provider="openai",
        cost_per_token_input=0.0000005,
        cost_per_token_output=0.0000015,
        capabilities=["general", "fast"]
    ),
    ModelRoute(
        model_name="gpt-4-turbo-preview",
        provider="openai",
        cost_per_token_input=0.00001,
        cost_per_token_output=0.00003,
        capabilities=["general", "scientific", "complex"]
    ),
    ModelRoute(
        model_name="llama-3.1-8b",
        provider="vllm",
        cost_per_token_input=0.00000001,  # Local model, low cost
        cost_per_token_output=0.00000002,
        capabilities=["general", "fast", "local"]
    )
]

config = ModelRouterConfig(routes=routes, default="gpt-3.5-turbo")
router = ModelRouter(config=config)
```

### Uso

```python
# Automatic routing por capabilities
response = await router.route_and_generate(
    "What is 2+2?",  # Simple query
    capabilities_needed=["fast"]  # Will use llama-3.1-8b (cheapest + fast)
)

response = await router.route_and_generate(
    "Explain quantum entanglement in detail",  # Complex query
    capabilities_needed=["scientific", "complex"]  # Will use gpt-4
)
```

### Economia Esperada
- **Baseline**: 100% gpt-4-turbo = $100/dia
- **Com Router**: 40% gpt-3.5, 40% local, 20% gpt-4 = **~$40/dia**
- **Savings**: 60%

---

## 🗄️ Semantic Cache - Response Caching

### Caso de Uso
Cachear respostas de LLM para queries semanticamente similares.

### Configuração

```python
from darwin_core.app.services.semantic_cache import SemanticCache, SemanticCacheConfig, CacheBackend

config = SemanticCacheConfig(
    backend=CacheBackend.QDRANT,  # or REDIS, MEMORY
    similarity_threshold=0.85,  # 85% similarity = cache hit
    ttl_seconds=3600 * 24  # 1 day
)

cache = SemanticCache(config=config)
```

### Uso

```python
# Check cache
query = "What is the capital of France?"
cached = await cache.get(query)

if cached:
    print(f"Cache hit! {cached}")
else:
    # Generate
    response = await llm.generate(query)
    
    # Store in cache
    await cache.set(query, response)
```

### Economia Esperada
- **Cache Hit Rate**: 30-50% (depends on query patterns)
- **Cost Reduction**: 30-50%
- **Latency Reduction**: 90% (cache hit ~10ms vs LLM ~1s)

### Exemplo Integrado

```python
# Wrapper automático
async def generate_with_cache(query: str):
    # Check cache
    cached = await cache.get(query)
    if cached:
        return cached
    
    # Miss: generate
    response = await llm.generate(query)
    
    # Store
    await cache.set(query, response)
    
    return response
```

---

## 💵 Cost Tracker - Monitor LLM Costs

### Configuração

```python
from darwin_core.app.services.cost_tracker import CostTracker, CostTrackerConfig

config = CostTrackerConfig(
    backend="redis",  # or "memory"
    redis_url="redis://localhost:6379/1"
)

tracker = CostTracker(config=config)
```

### Tracking Automático

```python
# Track after generation
await tracker.track_cost(
    model_name="gpt-4-turbo-preview",
    provider="openai",
    input_text=prompt,
    output_text=response,
    duration_ms=1200
)

# Get stats
total_cost = await tracker.get_total_costs()
print(f"Total spent today: ${total_cost:.2f}")

costs_by_model = await tracker.get_costs_by_model()
for model, cost in costs_by_model.items():
    print(f"{model}: ${cost:.4f}")
```

### Dashboard (Grafana)

```bash
# Deploy monitoring stack
./scripts/deploy_monitoring.sh

# Access dashboard
open http://localhost:3000
# Username: admin / Password: darwin2025
```

Metrics:
- Total cost (daily, weekly, monthly)
- Cost by model
- Cost by endpoint
- Token usage
- Request volume

---

## 🧪 Testing

### Run All Tests

```bash
# All tests
pytest tests/phase2/ -v

# Specific module
pytest tests/phase2/test_graph_rag.py -v

# Skip slow tests
pytest tests/phase2/ -v -m "not slow"

# Skip GPU tests (if no GPU)
pytest tests/phase2/ -v -m "not gpu"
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

## 🐛 Troubleshooting

### GraphRAG lento
- **Causa**: LLM calls para entity extraction
- **Solução**: Use modelo mais rápido (gpt-3.5) ou cache

### vLLM out of memory
- **Causa**: GPU memory insuficiente
- **Solução**: Reduzir `max_model_len` ou `gpu_memory_utilization`

### Cache não funcionando
- **Causa**: Threshold muito alto
- **Solução**: Reduzir `similarity_threshold` (ex: 0.85 → 0.80)

### Costs tracking impreciso
- **Causa**: Token counting aproximado
- **Solução**: Instalar `tiktoken` para OpenAI models

---

## 📖 Documentação Completa

- **Gap Analysis**: `DARWIN_2025_GAP_ANALYSIS.md`
- **Roadmap**: `DARWIN_2025_FASE2_ROADMAP.md`
- **Neuro Convergence**: `DARWIN_2025_NEURO_CONVERGENCIA.md`
- **Progress**: `DARWIN_FASE2_PROGRESS.md`

---

## 🆘 Support

**Issues**: GitHub Issues  
**Email**: [your-email]  
**Docs**: https://darwin.docs.io

---

**Última atualização**: 26/10/2025

