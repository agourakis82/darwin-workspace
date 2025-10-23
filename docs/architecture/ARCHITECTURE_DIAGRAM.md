# DARWIN 2.0 - Diagrama Arquitetural

## 🏗️ Visão Completa

```
┌────────────────────────────────────────────────────────────────────────┐
│                      VOCÊ (Usuário Final)                               │
│                                                                         │
│  💬 "Salve no DARWIN: descobri que..."                                 │
│  🔍 "Busque tudo sobre small-world networks"                           │
│  📚 "Adicione este paper: [cola PDF]"                                  │
│  🤖 "Quais modelos tenho disponíveis?"                                 │
│  📊 "Analise esse scaffold [upload .tif]"                              │
└────────────────────────────────────────────────────────────────────────┘
            │
            │ HTTPS (HTTP/3 + QUIC)
            │
            ↓
┌────────────────────────────────────────────────────────────────────────┐
│                    CLOUDFLARE TUNNEL                                    │
│                                                                         │
│  ├─ mcp-public.agourakis.med.br                                        │
│  ├─ DDoS protection                                                    │
│  ├─ Auto HTTPS                                                         │
│  └─ Edge caching                                                       │
└────────────────────────────────────────────────────────────────────────┘
            │
            ↓
┌────────────────────────────────────────────────────────────────────────┐
│                      KUBERNETES CLUSTER                                 │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                    ENVOY GATEWAY                                  │  │
│  │  ├─ HTTP/2 + gRPC ingress                                        │  │
│  │  ├─ Rate limiting                                                 │  │
│  │  └─ Routing rules                                                 │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│            │                                                            │
│            ↓                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                     DARWIN CORE                                   │  │
│  │                    (Replicas: 2)                                  │  │
│  │                                                                   │  │
│  │  1. Semantic Memory + RAG++                                      │  │
│  │     ├─ ChromaDB (vector DB)                                      │  │
│  │     ├─ Sentence Transformers                                     │  │
│  │     └─ Busca personalizada                                       │  │
│  │                                                                   │  │
│  │  2. Continuous Learning (ML/RL)                                  │  │
│  │     ├─ Registra interações                                       │  │
│  │     ├─ Treina modelos ML                                         │  │
│  │     └─ Personaliza resultados                                    │  │
│  │                                                                   │  │
│  │  3. Multi-AI Debate                                              │  │
│  │     ├─ Model Registry                                            │  │
│  │     │   ├─ 4 Local (Ollama): llama3.1, qwen2.5, etc            │  │
│  │     │   ├─ 6 DARWIN: biomaterials, medical, etc                 │  │
│  │     │   └─ 4 Commercial: GPT-4, Claude, Gemini, o3             │  │
│  │     └─ Chat Orchestrator                                         │  │
│  │                                                                   │  │
│  │  4. Auto-Training Pipeline                                       │  │
│  │     ├─ Monitora conversas (100 = fine-tune)                     │  │
│  │     ├─ Corpus ingestion                                          │  │
│  │     └─ Deploy automático                                         │  │
│  │                                                                   │  │
│  │  5. MCP Server                                                   │  │
│  │     ├─ darwinSaveMemory                                          │  │
│  │     ├─ darwinSearchMemory                                        │  │
│  │     └─ Legacy endpoints                                          │  │
│  │                                                                   │  │
│  │  6. AI Agentic Layer                                             │  │
│  │     ├─ Self-healing (restart pods)                               │  │
│  │     ├─ Predictive scaling                                        │  │
│  │     └─ K8s API integration                                       │  │
│  │                                                                   │  │
│  │  Recursos: 16-32 GB RAM, 4-8 cores, NO GPU                      │  │
│  │  Ports: 8090 (REST), 50051 (gRPC)                               │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│            │                                                            │
│            │ gRPC (port 50052)                                          │
│            ↓                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │              DARWIN PLUGIN: BIOMATERIALS                          │  │
│  │                    (Replicas: 1)                                  │  │
│  │                                                                   │  │
│  │  Services:                                                        │  │
│  │  ├─ MicroCT Processor (3D images → voxel graph)                 │  │
│  │  ├─ KEC Calculator (H/κ/σ/ϕ/d_perc)                             │  │
│  │  ├─ GNN Predictor (scaffold optimization)                        │  │
│  │  └─ Percolation Analyzer                                         │  │
│  │                                                                   │  │
│  │  Recursos: 16-32 GB RAM, 1 GPU (20GB VRAM)                      │  │
│  │  Port: 50052 (gRPC)                                              │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│            │                                                            │
│            │ Apache Pulsar (events)                                     │
│            ↓                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │              DARWIN PLUGIN: FRONTEND (Opcional)                   │  │
│  │                    (Replicas: 2)                                  │  │
│  │                                                                   │  │
│  │  Pages:                                                           │  │
│  │  ├─ Dashboard (system health)                                    │  │
│  │  ├─ Memory Browser                                               │  │
│  │  ├─ KEC Visualization (3D)                                       │  │
│  │  ├─ Model Manager                                                │  │
│  │  ├─ Training Monitor                                             │  │
│  │  └─ Corpus Library                                               │  │
│  │                                                                   │  │
│  │  Stack: React + TypeScript + TailwindCSS                         │  │
│  │  Recursos: 512MB RAM, NO GPU                                     │  │
│  │  Port: 8002 (HTTP)                                               │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                   INFRAESTRUTURA                                  │  │
│  ├──────────────────────────────────────────────────────────────────┤  │
│  │                                                                   │  │
│  │  ChromaDB                   Apache Pulsar                         │  │
│  │  ├─ Vector DB               ├─ Event broker                      │  │
│  │  ├─ 100GB storage            ├─ 3 brokers                        │  │
│  │  └─ 4-8 GB RAM               └─ 8-12 GB RAM                      │  │
│  │                                                                   │  │
│  │  Prometheus + Grafana       Ollama                               │  │
│  │  ├─ Metrics                  ├─ Local models                     │  │
│  │  ├─ Alerts                   ├─ 4 base + 6 DARWIN               │  │
│  │  └─ Dashboards               └─ 20GB VRAM                        │  │
│  │                                                                   │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Fluxos de Dados

### 1. Salvar Memória

```
Claude: "Salve no DARWIN: descoberta importante..."
  ↓ HTTPS
Cloudflare Tunnel
  ↓
Envoy Gateway
  ↓
Core: MCP endpoint /darwinSaveMemory
  ↓
Semantic Memory Service
  ↓
ChromaDB (vector storage)
  ↓
Continuous Learning (registra interação)
  ↓
Pulsar event (memory_saved)
  ↓
Auto-Training Pipeline (conta: +1 conversa)
  ↓
Response: {"conversation_id": "mem_abc123", "status": "success"}
```

### 2. Buscar Memória

```
Claude: "Busque tudo sobre small-world networks"
  ↓
Core: /darwinSearchMemory
  ↓
Semantic Memory (vector search)
  ↓
Continuous Learning (personaliza resultados)
  ↓
Response: [5 resultados relevantes, rankeados por preferência]
```

### 3. Análise KEC (MicroCT)

```
Claude: "Analise este scaffold" + upload scaffold_001.tif
  ↓
Core: recebe arquivo
  ↓ gRPC
Biomaterials Plugin: kec_stub.Analyze(dataset_id="scaffold_001.tif")
  ↓
MicroCT Processor (3D → voxel graph)
  ↓
KEC Calculator (H/κ/σ/ϕ/d_perc)
  ↓ gRPC response
Core: recebe resultados
  ↓
Response: {
  "H_spectral": 2.345,
  "k_forman_mean": 0.012,
  "sigma": 1.89,
  "phi": 0.65,
  "d_perc_um": 12.4
}
```

### 4. Auto-Training (Background)

```
Loop contínuo (a cada 1 hora):

Auto-Training Pipeline
  ↓
Conta conversas por domínio (ex: biomaterials = 150)
  ↓
Threshold atingido? (100+)
  ↓ SIM
Publica evento: training_request
  ↓ Pulsar
Training Worker
  ↓
Fine-tune qwen2.5:32b com 150 conversas
  ↓
Cria darwin-biomaterials-v2
  ↓
Registra no Model Registry
  ↓
Publica evento: model_updated
  ↓
Chat Orchestrator passa a usar novo modelo!
```

### 5. Self-Healing (Agentic Layer)

```
Loop contínuo (a cada 10 segundos):

Agentic Orchestrator
  ↓
Health check de todos plugins (gRPC)
  ↓
Biomaterials: 3 falhas consecutivas
  ↓
Decision: restart pod
  ↓
K8s API: delete pod darwin-plugin-biomaterials-abc
  ↓
K8s: cria novo pod automaticamente
  ↓
Health check: ✅ OK
  ↓
Publica evento: plugin_healed
```

---

## 📊 Recursos por Componente

| Componente | CPU | RAM | GPU | Storage | Replicas |
|------------|-----|-----|-----|---------|----------|
| **Core** | 4-8 cores | 16-32 GB | NO | 10 GB | 2 |
| **ChromaDB** | 2 cores | 4-8 GB | NO | 100 GB | 1 |
| **Pulsar** | 4 cores | 8-12 GB | NO | 50 GB | 3 |
| **Biomaterials** | 4 cores | 16-32 GB | 1 (20GB) | 20 GB | 1 |
| **Frontend** | 0.5 core | 512 MB | NO | 1 GB | 2 |
| **Monitoring** | 2 cores | 3.5-7 GB | NO | 20 GB | 2 |
| **Ollama** | 4 cores | 8-16 GB | 1 (20GB) | 50 GB | 1 |
| **Cloudflared** | 0.25 core | 256 MB | NO | 100 MB | 1 |
| **TOTAL** | ~20-30 | ~56-108 GB | 2 | ~251 GB | 13 |

**Node 1 atual (192GB RAM, 20GB VRAM)**: ✅ Suporta tudo!

---

## 🎯 Pontos-Chave

### Core É Simples

Orquestra, não processa:
- ❌ Não faz análise pesada
- ❌ Não processa imagens
- ✅ Gerencia memória semântica
- ✅ Orquestra modelos
- ✅ Coordena plugins

### Plugins Fazem o Trabalho Pesado

- **Biomaterials**: GPU, KEC, MicroCT
- **Chemistry** (futuro): GPU, simulações
- **HF vLLM** (futuro): GPU, inference

### Usuário Nem Sabe Que Existe Arquitetura

```
"Analise este scaffold"
↓
DARWIN executa tudo (Core → Plugin → gRPC → GPU)
↓
"Pronto! H=2.34, κ=0.012, σ=1.89..."
```

---

**DARWIN 2.0: Arquitetura modular, escalável, e invisível ao usuário!** ✨

