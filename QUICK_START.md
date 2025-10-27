# 🚀 Darwin 2025 - Quick Start Guide

## Instalação e Configuração em 10 Minutos

Este guia permite você começar a usar as novas funcionalidades Darwin 2025 rapidamente.

---

## 📋 Pré-requisitos

### Hardware

- **CPU**: 8+ cores recomendado
- **RAM**: 16GB mínimo, 32GB recomendado
- **GPU** (opcional mas recomendado):
  - NVIDIA com CUDA 11.x ou 12.x
  - 8GB+ VRAM (16GB+ ideal)
  - Compute capability >= 7.0 (Volta+)

### Software

- **Python**: 3.11+
- **CUDA**: 11.x ou 12.x (se usar GPU)
- **Docker**: 20.10+ (para Kubernetes)
- **kubectl**: 1.28+ (para monitoring)

---

## ⚡ Instalação Rápida

### 1. Clone e Setup

```bash
# Clone repository (se ainda não tiver)
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install Darwin Core
cd darwin-core
pip install -r requirements.txt

# Install Biomaterials Plugin
cd ../darwin-plugin-biomaterials
pip install -r requirements.txt
```

### 2. Configurar GPU (Opcional)

```bash
# Para CUDA 11.x
pip install cupy-cuda11x

# Para CUDA 12.x
pip install cupy-cuda12x

# Verificar
python -c "import cupy as cp; print(cp.cuda.is_available())"
# Deve retornar: True
```

### 3. Testar Implementações

```bash
# Test 1: Embedding Manager
python << EOF
from darwin_core.app.services.embedding_manager import get_embedding_manager

manager = get_embedding_manager()
embeddings = manager.encode(["Darwin 2025 is awesome!"])
print(f"✅ Embeddings: shape={embeddings.shape}")
EOF

# Test 2: KEC 3.0
python << EOF
import networkx as nx
from darwin_plugin_biomaterials.app.services.kec_3_gpu_accelerated import get_kec3_engine

G = nx.karate_club_graph()
engine = get_kec3_engine()
results = engine.compute_all_metrics(G)
print(f"✅ KEC 3.0: H_spectral={results.H_spectral:.3f}, time={results.computation_time_ms:.1f}ms")
EOF

# Test 3: Qdrant (requer Qdrant running)
# docker run -p 6333:6333 qdrant/qdrant
python << EOF
from darwin_core.app.services.qdrant_hybrid_client import get_qdrant_client

client = get_qdrant_client()
if client.initialize():
    print("✅ Qdrant connected")
EOF
```

---

## 🎯 Uso Básico

### Embedding Manager

```python
from darwin_core.app.services.embedding_manager import (
    get_embedding_manager,
    EmbeddingModel,
    EmbeddingConfig
)

# Configuração
config = EmbeddingConfig(
    model=EmbeddingModel.JINA_V3,
    use_gpu=True,
    enable_binary_quantization=True
)
manager = get_embedding_manager(config=config)

# 1. Embeddings simples
texts = [
    "Bone scaffolds require 70-90% porosity",
    "Vascularization depends on pore interconnectivity"
]
embeddings = manager.encode(texts)
print(f"Shape: {embeddings.shape}")  # (2, 1024)

# 2. Late chunking (textos longos)
long_text = "..." * 10000  # Texto muito longo
chunked_embeddings = manager.encode_with_late_chunking(
    long_text,
    chunk_size=512,
    chunk_overlap=50
)
print(f"Chunks: {len(chunked_embeddings)}")

# 3. Matryoshka (dimensão reduzida)
embedding_full = manager.encode("text", target_dim=None)  # 1024 dims
embedding_256 = manager.encode("text", target_dim=256)    # 256 dims
print(f"Full: {embedding_full.shape}, Compact: {embedding_256.shape}")

# 4. Cache stats
stats = manager.get_cache_stats()
print(f"Cache: {stats['cached_embeddings']} items, hit rate: {stats['hit_rate']:.1%}")
```

### KEC 3.0

```python
import networkx as nx
from darwin_plugin_biomaterials.app.services.kec_3_gpu_accelerated import (
    get_kec3_engine,
    KEC3Config,
    MetricType
)

# Load graph
G = nx.read_edgelist("scaffold_graph.txt")
print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# Configure engine
config = KEC3Config(
    use_gpu=True,
    use_cache=True,
    approximate_ricci=True,  # 30x faster
    parallel_jobs=-1,
    fp16=False
)
engine = get_kec3_engine(config=config)

# Compute metrics
results = engine.compute_all_metrics(
    G,
    metrics=[
        MetricType.H_SPECTRAL,
        MetricType.K_FORMAN,
        MetricType.K_OLLIVIER,
        MetricType.SIGMA,
        MetricType.PHI,
        MetricType.PERSISTENT_HOMOLOGY,
    ]
)

# Results
print(f"\n✅ Computed in {results.computation_time_ms:.1f}ms (GPU: {results.gpu_used})")
print(f"H_spectral: {results.H_spectral:.3f}")
print(f"k_forman_mean: {results.k_forman_mean:.3f}")
print(f"k_ollivier_mean: {results.k_ollivier_mean:.3f}")
print(f"sigma (small-world): {results.sigma:.3f}")
print(f"phi (SWP): {results.phi:.3f}")

if results.persistent_homology:
    ph = results.persistent_homology
    print(f"Betti_0: {ph['betti_0']} (connected components)")
    print(f"Betti_1: {ph['betti_1']} (loops)")
```

### Qdrant Hybrid

```python
import numpy as np
from darwin_core.app.services.qdrant_hybrid_client import (
    get_qdrant_client,
    HybridSearchConfig
)

# Initialize
client = get_qdrant_client(host="localhost", port=6333)

# Create collection
client.create_collection(
    collection_name="darwin_research",
    vector_size=1024,
    enable_sparse=True,
    enable_quantization=True,
    quantization_type="binary"
)

# Insert points
points = []
for i in range(100):
    points.append({
        "id": i,
        "vector": {
            "dense": np.random.rand(1024).tolist(),
            "sparse": np.random.rand(1024).tolist()
        },
        "payload": {
            "title": f"Document {i}",
            "domain": "biomaterials"
        }
    })

client.upsert_points("darwin_research", points)

# Hybrid search
query_dense = np.random.rand(1024)
query_sparse = np.random.rand(1024)

results = client.hybrid_search(
    collection_name="darwin_research",
    query_vector={
        "dense": query_dense,
        "sparse": query_sparse
    },
    config=HybridSearchConfig(
        dense_weight=0.7,
        sparse_weight=0.3,
        use_rrf=True,
        top_k=10
    )
)

for result in results[:5]:
    print(f"ID: {result['id']}, Score: {result['score']:.3f}")
    print(f"  Title: {result['payload']['title']}")
```

### Agentic Workflows

```python
from darwin_core.app.agents.agentic_workflow import create_research_workflow

# Create workflow
workflow = create_research_workflow(
    model="gpt-4-turbo-preview",
    max_iterations=3
)

# Run research task
result = workflow.run(
    "What is the optimal porosity range for bone scaffolds "
    "that balances mechanical strength and vascularization?"
)

# Results
print(f"✅ Completed in {result['iterations']} iterations")
print(f"\nFinal Synthesis:")
print(result['synthesis'])

print(f"\nTools Used:")
for tool_result in result['tool_results']:
    print(f"  - {tool_result['tool']}: {'✅' if tool_result['success'] else '❌'}")

print(f"\nValidations:")
for validation in result['validations']:
    print(f"  - Confidence: {validation['confidence']}")
```

---

## 📊 Deploy Monitoring

### Kubernetes Stack

```bash
# 1. Apply monitoring configs
kubectl create namespace monitoring
kubectl apply -f k8s/monitoring/

# 2. Wait for pods
kubectl wait --for=condition=ready pod -l app=prometheus -n monitoring --timeout=300s
kubectl wait --for=condition=ready pod -l app=grafana -n monitoring --timeout=300s

# 3. Port-forward services
# Terminal 1: Grafana
kubectl port-forward -n monitoring svc/grafana 3000:3000

# Terminal 2: Prometheus
kubectl port-forward -n monitoring svc/prometheus 9090:9090

# Terminal 3: Loki
kubectl port-forward -n monitoring svc/loki 3100:3100
```

### Access Dashboards

- **Grafana**: http://localhost:3000 (admin/admin)
  - Dashboard: "Darwin - Overview Dashboard"
- **Prometheus**: http://localhost:9090
- **Loki**: http://localhost:3100

---

## 🐛 Troubleshooting

### GPU não detectada

```bash
# Verificar CUDA
nvidia-smi

# Verificar CuPy
python -c "import cupy; print(cupy.cuda.runtime.getDeviceCount())"

# Reinstalar CuPy
pip uninstall cupy-cuda11x cupy-cuda12x
pip install cupy-cuda11x  # ou cupy-cuda12x
```

### Qdrant connection failed

```bash
# Start Qdrant with Docker
docker run -d -p 6333:6333 -p 6334:6334 \
  -v $(pwd)/qdrant_storage:/qdrant/storage:z \
  qdrant/qdrant

# Verify
curl http://localhost:6333
```

### LangGraph errors

```bash
# Install missing dependencies
pip install langgraph langchain langchain-openai

# Set API key
export OPENAI_API_KEY="sk-..."
```

### Out of GPU memory

```python
# Use FP16
config = KEC3Config(use_gpu=True, fp16=True)

# Reduce batch size
config = KEC3Config(batch_size=500)

# Fallback to CPU
config = KEC3Config(use_gpu=False)
```

---

## 📚 Próximos Passos

1. **Explorar exemplos**: Ver `DARWIN_2025_SUMARIO_EXECUTIVO.md`
2. **Ler roadmap**: Ver `DARWIN_2025_ROADMAP_MELHORIAS.md`
3. **Deploy em produção**: Seguir guia de deployment
4. **Contribuir**: Melhorias e feedback são bem-vindos!

---

## 🤝 Suporte

- **Documentação**: Ver arquivos `.md` na raiz do projeto
- **Issues**: Reportar bugs no repositório
- **Discussões**: Abrir discussion para dúvidas

---

**Darwin 2025: Get Started in 10 Minutes** ⚡🚀

