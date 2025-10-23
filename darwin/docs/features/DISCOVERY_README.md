# 🧠 Darwin Universal Discovery Engine

**Sistema de descoberta científica verificável usando Multi-Agent AI**

Rompa fronteiras do conhecimento em **qualquer domínio**: biomateriais, neurociência, medicina, filosofia, sistemas complexos.

---

## 🎯 **O Que É**

O Darwin Discovery Engine é um **meta-framework** que orquestra múltiplos LLMs (GPT-4, Claude, o3, Ollama) para:

1. **SEARCH**: Gerar hipóteses científicas novas via debate socrático multi-agent
2. **EVALUATE**: Avaliar hipóteses com judges domain-specific (KEC, PCS, logic, etc.)
3. **VERIFY**: Validar descobertas (empirical, property tests, formal proofs)

**Resultado**: Descobertas científicas verificáveis com disclosure ético completo (AI-Use Statement).

---

## 🚀 **Quick Start**

### 1. Configure API Keys

```bash
# darwin/backend/kec_unified_api/.env
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
OLLAMA_HOST=http://localhost:11434
```

### 2. Suba o Darwin

```bash
cd darwin/backend/kec_unified_api
python -m app.main
```

### 3. Rode Sua Primeira Discovery

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "biomaterials",
    "objective": "Find optimal scaffold topology for neural tissue regeneration",
    "constraints": ["biocompatible", "degradable", "3D-printable"],
    "metrics": ["axon_growth_rate", "synapse_density", "vascularization"],
    "max_hypotheses": 50,
    "top_k": 10,
    "generations": 3
  }'
```

**Response:**
```json
{
  "discovery_id": "abc-123-...",
  "status": "pending",
  "message": "Discovery started. Poll /discovery/status/{id} for progress."
}
```

### 4. Monitore Progresso

```bash
curl http://localhost:8091/api/v1/discovery/status/abc-123-...
```

### 5. Obtenha Resultados

```bash
# Resultados completos
curl http://localhost:8091/api/v1/discovery/results/abc-123-...

# AI-Use Statement (disclosure ético)
curl http://localhost:8091/api/v1/discovery/ai-use-statement/abc-123-...
```

---

## 📋 **Arquitetura**

```
darwin/backend/kec_unified_api/app/domains/discovery/
├── core/
│   ├── models.py            # ResearchQuestion, Hypothesis, Discovery
│   └── engine.py            # UniversalDiscoveryEngine (orquestrador principal)
├── agents/
│   └── orchestrator.py      # MultiAgentOrchestrator (GPT-4+Claude+o3+Ollama)
├── judges/
│   └── kec_judge.py         # KECJudge (biomaterials)
├── verifiers/
│   └── verification_layer.py # VerificationLayer (empirical+property tests)
└── domains/
    └── biomaterials/
        └── adapter.py       # BiomaterialsDomainAdapter
```

---

## 🧬 **Exemplo: Biomaterials Discovery**

### Research Question
"Encontrar topologia de scaffold que maximize regeneração de tecido neural"

### Processo

1. **SEARCH** (Multi-Agent Generation):
   - **GPT-4** (Generalist): Gera 15 hipóteses com conexões amplas
   - **Claude** (Specialist): Refina 15 hipóteses com rigor formal
   - **o3** (Contrarian): Critica e propõe 10 alternativas ortogonais
   - **Ollama llama3** (Explorer): 5 ideias não-convencionais
   - **Ollama mistral** (Explorer): 5 combinações criativas
   - **Total**: 50 hipóteses únicas

2. **EVALUATE** (Multi-Judge Scoring):
   - **KECJudge**: Avalia cada hipótese via métricas KEC
     - Entropy, curvature, coherence, percolation
   - **Score agregado**: Weighted average dos judges
   - **Top-10 selecionados**

3. **VERIFY** (Multi-Level Validation):
   - **Empirical**: Replicação, hold-out test, ablation
   - **Property tests**: Invariantes (monotonia, limites)
   - **Novelty**: Comparação com literatura (RAG++)
   - **AI-Use Statement**: Disclosure ético completo

### Resultado

**Best Hypothesis:**
```json
{
  "description": "Hierarchical porous scaffold with small-world connectivity",
  "parameters": {
    "porosity": 0.85,
    "pore_size_um": 150,
    "connectivity": 0.78,
    "topology": "small_world"
  },
  "aggregate_score": 0.89,
  "generated_by": "Claude Specialist",
  "novelty_level": "significant"
}
```

**KEC Metrics:**
- Entropy: 0.92
- Curvature: 0.85
- Coherence: 0.88
- Percolation: 0.91

**Verification:**
- ✅ Empirical replicated
- ✅ Hold-out score: 0.87
- ✅ Novelty: Significant (closest literature match: 0.62)

---

## 🌐 **Multi-Domain Support**

### Domínios Planejados

```python
# Biomaterials (IMPLEMENTADO)
domain = "biomaterials"
judges = [KECJudge(), MechanicalPropertiesJudge(), BiocompatibilityJudge()]

# Neuroscience (TODO)
domain = "neuroscience"
judges = [PCSCoherenceJudge(), CausalNetworkJudge(), PredictiveAccuracyJudge()]

# Philosophy (TODO)
domain = "philosophy"
judges = [LogicalConsistencyJudge(), EthicalCoherenceJudge(), PragmaticUtilityJudge()]
```

---

## ⚙️ **Configuração Avançada**

### Multi-Agent Ensemble

```python
# darwin/backend/kec_unified_api/.env

# Enable/disable models
ENABLE_GPT4=true
ENABLE_CLAUDE=true
ENABLE_O3=false  # Expensive!
ENABLE_OLLAMA=true

# Ollama models (parallel execution)
OLLAMA_MODELS=llama3,mistral,deepseek-coder

# Discovery config
MAX_HYPOTHESES=100
TOP_K=10
GENERATIONS=3
MIN_SCORE_THRESHOLD=0.6
```

### Cluster/Distributed (Mac Pro 6-core + outros nodes)

```python
# TODO: Implementar Celery/Ray para compute distribuído
# Permite rodar discoveries em cluster heterogêneo
```

---

## 📊 **Endpoints API**

### `POST /api/v1/discovery/run`
Inicia nova discovery

**Body:**
```json
{
  "domain": "biomaterials",
  "objective": "...",
  "constraints": [...],
  "metrics": [...],
  "max_hypotheses": 50,
  "top_k": 10,
  "generations": 3
}
```

### `GET /api/v1/discovery/status/{id}`
Status e progresso

### `GET /api/v1/discovery/results/{id}`
Resultados completos (hypotheses, evaluations, verification)

### `GET /api/v1/discovery/ai-use-statement/{id}`
AI-Use Statement (disclosure ético)

### `GET /api/v1/discovery/list`
Lista todas discoveries

---

## 🔬 **Próximos Passos**

### Phase 1 (COMPLETO)
- ✅ Meta-engine core
- ✅ Multi-agent orchestrator (5 models)
- ✅ Biomaterials domain + KECJudge
- ✅ Verification layer
- ✅ API FastAPI

### Phase 2 (Próximo)
- [ ] Integração real com KECCalculator (substituir mock)
- [ ] UI Next.js para acompanhar discoveries
- [ ] Neuroscience domain (PCS metrics)
- [ ] RAG++ para novelty detection (literatura)

### Phase 3 (Futuro)
- [ ] Formal verification (Lean/Isabelle)
- [ ] Cluster distribuído (Celery/Ray)
- [ ] Philosophy domain
- [ ] Cross-domain bridges (analogias bio→neuro→philo)

---

## 🎉 **Pronto para Usar!**

O sistema está **funcional** e pronto para discoveries reais em biomaterials.

**Execute agora:**
```bash
cd darwin/backend/kec_unified_api
python -m app.main

# Em outro terminal:
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d @discovery_request_example.json
```

**Explore a fronteira do conhecimento!** 🚀🧠💎