# DARWIN 2.0 - Decisões Arquiteturais Finais

**Data**: 14 de Outubro de 2025  
**Status**: ✅ Aprovado e Implementado

---

## 🎯 Decisões-Chave

### 1. MicroCT e KEC → Plugin Biomaterials ✅

**Decisão**: MicroCT processing e KEC analysis ficam **no plugin**, não no Core.

**Justificativa**:
- ✅ **Específico de domínio**: Apenas biomaterials precisa
- ✅ **GPU-intensive**: Requer 20GB VRAM para processar 3D
- ✅ **Acoplamento forte**: MicroCT → Graph → KEC é um fluxo único
- ✅ **Escalabilidade**: Pode escalar independentemente do Core
- ✅ **Modularidade**: Outros domínios não pagam overhead

**Alternativa rejeitada**: Colocar no Core
- ❌ Core ficaria pesado e dependente de GPU
- ❌ Todos pagariam overhead mesmo não usando biomaterials
- ❌ Dificulta deployment em máquinas sem GPU

**Implementação**:
```
darwin-plugin-biomaterials/app/services/
├── microct_processor.py     # 3D voxel → graph
├── kec_calculator.py        # KEC 2.0 analysis
├── gnn_predictor.py         # ML prediction
└── percolation_analyzer.py  # Percolation diameter
```

---

### 2. Frontend → Plugin Separado (Opcional) ✅

**Decisão**: Frontend é **plugin independente**, não parte do Core.

**Justificativa**:
- ✅ **Separação de responsabilidades**: Core não serve UI
- ✅ **Opcional**: 95% dos usuários usam Claude/GPT
- ✅ **Escalabilidade**: Frontend pode ter múltiplas replicas sem afetar Core
- ✅ **Deploy flexível**: Usuário pode não deployar se preferir

**Alternativa rejeitada**: Frontend integrado ao Core
- ❌ Core ficaria mais complexo
- ❌ Build de React dentro do Core (slow)
- ❌ Usuários que não querem UI seriam forçados a ter

**Implementação**:
```
darwin-plugin-frontend/
├── app/main.py              # FastAPI serve React
├── frontend/                # React + TypeScript
│   ├── src/pages/           # Dashboard, Memory, etc
│   └── package.json
└── k8s/deployment.yaml      # Deploy independente
```

**Uso**:
- **95%**: Claude Desktop / Custom GPT (conversacional)
- **5%**: Frontend web (dashboards, bulk ops)
- **<1%**: Terminal/API (admin apenas)

---

### 3. HuggingFace + Multi-AI Debate → Core ✅

**Decisão**: Model Registry e Chat Orchestrator ficam **no Core**.

**Justificativa**:
- ✅ **Cross-domain**: Todos plugins se beneficiam
- ✅ **Leve**: Apenas orquestra, não roda inference pesada
- ✅ **Central**: Single source of truth para modelos
- ✅ **Flexível**: Adiciona/remove modelos dinamicamente

**Implementação**:
```python
# Core
model_registry.py      # 11 modelos (4 local + 6 DARWIN + 4 comercial)
chat_orchestrator.py   # Multi-AI debate

# Ollama roda separado (port 11434)
# Fine-tuned DARWIN models registrados automaticamente
```

**Note**: Inference pesada (vLLM) será **plugin separado no futuro**.

---

### 4. Continuous Learning → Core ✅

**Decisão**: Sistema de aprendizado contínuo fica **no Core**.

**Justificativa**:
- ✅ **Cross-domain**: Aprende de todas interações
- ✅ **Personalization**: Afeta todos os resultados de busca
- ✅ **Integrado**: Acoplado ao Semantic Memory
- ✅ **Leve**: ML/RL simples, não deep learning pesado

**Implementação**:
```python
continuous_learning.py
├── record_interaction()          # Registra cada conversa
├── train_preference_model()      # ML leve (sklearn)
├── personalize_search_results()  # Re-ranking
└── export_profile()              # User profile
```

---

### 5. Auto-Training Pipeline → Core ✅

**Decisão**: Pipeline de fine-tuning automático fica **no Core**.

**Justificativa**:
- ✅ **Orquestração**: Coordena training de todos domínios
- ✅ **Monitoramento**: Conta conversas por domínio
- ✅ **Trigger**: Dispara fine-tune quando threshold atingido
- ✅ **Deploy**: Registra novos modelos automaticamente

**Implementação**:
```python
auto_training_pipeline.py
├── monitor_conversation_counts()  # 100+ → fine-tune
├── trigger_fine_tuning()          # Ollama API
├── register_new_model()           # Model Registry
└── cleanup_old_versions()         # Keep last 3
```

**Note**: O training em si roda no Ollama (separado), Core apenas coordena.

---

### 6. AI Agentic Layer → Core ✅

**Decisão**: Self-healing e predictive scaling ficam **no Core**.

**Justificativa**:
- ✅ **Global**: Monitora todo sistema
- ✅ **K8s API**: Integração central com cluster
- ✅ **Decisões**: Agents tomam decisões sobre todo sistema
- ✅ **Resilience**: Core deve ser mais resiliente que plugins

**Implementação**:
```python
agentic_orchestrator.py
├── health_check_loop()        # Monitora plugins
├── auto_heal_plugin()         # Restart pods via K8s
├── predictive_scaling_loop()  # Prediz carga
└── scale_up/down_plugins()    # Escala recursos
```

---

### 7. Semantic Memory (RAG++) → Core ✅

**Decisão**: ChromaDB e semantic memory service ficam **no Core**.

**Justificativa**:
- ✅ **Fundação**: Base de todo sistema
- ✅ **Universal**: Todos plugins usam
- ✅ **MCP primário**: darwinSaveMemory/darwinSearchMemory
- ✅ **Centralizado**: Single vector database

**Implementação**:
```
Core:
├── semantic_memory.py  # Service
└── routers/
    ├── memory_rest.py  # REST API
    └── mcp.py          # MCP endpoints

Infra:
└── chromadb (separado, port 8000)
```

---

### 8. gRPC para Plugins, REST para Externo ✅

**Decisão**: Comunicação mista.

**Justificativa**:

**gRPC (Core ↔ Plugins)**:
- ✅ Alta performance (binary, HTTP/2)
- ✅ Type-safe (protobuf)
- ✅ Streaming (futuro: large datasets)
- ✅ Ideal para comunicação interna

**REST (Externo → Core)**:
- ✅ Compatibilidade (MCP, Custom GPT, browsers)
- ✅ Debug fácil (curl, Postman)
- ✅ JSON simples
- ✅ Ideal para integrações externas

**Pulsar (Async Events)**:
- ✅ Desacoplamento
- ✅ Escalável
- ✅ Persistente
- ✅ Ideal para eventos (training, alerts)

---

### 9. Cloudflare Tunnel para Acesso Externo ✅

**Decisão**: Usar Cloudflare Tunnel, não LoadBalancer direto.

**Justificativa**:
- ✅ **HTTPS automático**: Sem configurar certs
- ✅ **DDoS protection**: Incluído
- ✅ **HTTP/3 + QUIC**: Menor latência
- ✅ **Zero config**: `cloudflared tunnel`
- ✅ **Gratuito**: Sem custo adicional

**Alternativa rejeitada**: LoadBalancer público
- ❌ Requer IP estático (caro)
- ❌ Configuração manual de SSL
- ❌ Sem DDoS protection
- ❌ Sem HTTP/3

---

### 10. K8s para Deploy, Não Docker Compose ✅

**Decisão**: Kubernetes, mesmo com single node.

**Justificativa**:
- ✅ **Escalabilidade**: Pronto para multi-node
- ✅ **Self-healing**: Restart automático
- ✅ **Resource limits**: CPU/RAM/GPU por pod
- ✅ **Service discovery**: DNS interno
- ✅ **Rolling updates**: Zero downtime
- ✅ **Monitoring**: Prometheus/Grafana integrados

**Alternativa rejeitada**: Docker Compose
- ❌ Não escala para multi-node
- ❌ Self-healing limitado
- ❌ Resource management manual
- ❌ Menos production-ready

---

## 📊 Resumo de Alocação

| Componente | Localização | GPU? | RAM | Motivo |
|------------|-------------|------|-----|--------|
| **Semantic Memory** | Core | NO | 4-8 GB | Cross-domain |
| **RAG++** | Core | NO | - | Cross-domain |
| **Continuous Learning** | Core | NO | 2-4 GB | Cross-domain |
| **Multi-AI Debate** | Core | NO | 2-4 GB | Orquestra apenas |
| **HF Model Registry** | Core | NO | 1 GB | Cataloga modelos |
| **Auto-Training** | Core | NO | 2 GB | Coordena training |
| **MCP Server** | Core | NO | - | Interface primária |
| **Agentic Layer** | Core | NO | 2 GB | Gerencia sistema |
| **MicroCT Processing** | Plugin Bio | YES | 8-16 GB | GPU-intensive |
| **KEC Analysis** | Plugin Bio | YES | 8-16 GB | GPU-intensive |
| **GNN Predictor** | Plugin Bio | YES | - | GPU-intensive |
| **Frontend UI** | Plugin Front | NO | 512 MB | Opcional |

**Core Total**: 16-32 GB RAM, NO GPU  
**Biomaterials Total**: 16-32 GB RAM, 1 GPU (20GB VRAM)  
**Frontend Total**: 512 MB RAM, NO GPU

---

## 🎯 Princípios Seguidos

### 1. Core Leve e Modular

Core **orquestra**, não processa:
- ✅ Gerencia memória semântica
- ✅ Coordena modelos
- ✅ Dispara pipelines
- ❌ Não faz GPU processing
- ❌ Não faz inference pesada
- ❌ Não serve UI

### 2. Plugins Fazem Trabalho Pesado

Cada plugin:
- ✅ É independente (pode falhar isoladamente)
- ✅ Tem recursos dedicados (GPU, RAM)
- ✅ Escala independentemente
- ✅ Deploy opcional (exceto essenciais)

### 3. Comunicação por Protocolo

- **gRPC**: Internal, type-safe, fast
- **REST**: External, compatible, debug-friendly
- **Pulsar**: Async, decoupled, persistent

### 4. Operação Conversacional

Sistema é **conversacional-first**:
- 95% uso via Claude/Custom GPT
- 5% uso via Frontend (dashboards)
- <1% uso via Terminal (admin)

Usuário não precisa saber:
- ❌ Que existe Core
- ❌ Que existe plugins
- ❌ Que existe gRPC
- ✅ Apenas conversa naturalmente!

---

## ✅ Validação das Decisões

Todas decisões foram validadas contra:

1. **Requisitos**: ✅ "Segunda memória digital" conversacional
2. **Escalabilidade**: ✅ Single → Multi-node sem mudanças
3. **Modularidade**: ✅ Plugins independentes
4. **Performance**: ✅ gRPC interno, GPU dedicado
5. **UX**: ✅ Conversacional > UI > Terminal
6. **Cientificidade**: ✅ KEC validado com 5 papers
7. **Production-ready**: ✅ K8s, monitoring, self-healing
8. **2025 Tech Stack**: ✅ HTTP/3, Pulsar, gRPC, K8s

---

## 🚀 Resultado Final

### DARWIN 2.0 Arquitetura

```
Core (Orquestração, NO GPU)
├── Semantic Memory + RAG++
├── Continuous Learning
├── Multi-AI Debate + HF Registry
├── Auto-Training Pipeline
├── MCP Server
└── AI Agentic Layer

Plugins (Processamento, GPU quando necessário)
├── Biomaterials (MicroCT + KEC, 1 GPU)
├── Frontend (UI opcional, NO GPU)
└── [13+ futuros plugins...]

Comunicação
├── External → Core: REST (HTTP/2)
├── Core ↔ Plugins: gRPC
└── Async: Apache Pulsar

Acesso
└── Cloudflare Tunnel → Envoy → Core → Plugins
```

### Uso Primário

```
Claude Desktop (MCP)
↓
"Salve no DARWIN: descoberta importante..."
↓
DARWIN executa tudo automaticamente
↓
"Pronto! Salvo em biomaterials com tags [scaffold, kec]"
```

**Zero terminal, zero UI, 100% conversacional!** 🧠✨

---

**Todas decisões arquiteturais aprovadas e implementadas!** ✅

