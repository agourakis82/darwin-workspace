# DARWIN 2.0 - Índice de Documentação

**Última Atualização**: 14 de Outubro de 2025  
**Versão**: 2.0.0  
**Status**: ✅ Production Ready

---

## 📚 Documentação Principal (Leia Nesta Ordem)

### 1. Início Rápido

| Arquivo | Descrição | Tempo de Leitura |
|---------|-----------|------------------|
| **[README.md](README.md)** | Overview do projeto completo | 5 min |
| **[QUICK_START_GUIDE.md](QUICK_START_GUIDE.md)** | Como começar a usar | 10 min |
| **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** | Comandos e referências rápidas | 5 min |

### 2. Arquitetura e Decisões

| Arquivo | Descrição | Tempo de Leitura |
|---------|-----------|------------------|
| **[DARWIN_2.0_PRODUCTION_READY.md](DARWIN_2.0_PRODUCTION_READY.md)** | Sistema completo production-ready | 30 min |
| **[DARWIN_2.0_FINAL_ARCHITECTURE.md](DARWIN_2.0_FINAL_ARCHITECTURE.md)** | Arquitetura detalhada de 3 camadas | 20 min |
| **[ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md)** | Diagramas visuais completos | 15 min |
| **[DECISOES_ARQUITETURAIS.md](DECISOES_ARQUITETURAIS.md)** | Todas decisões e justificativas | 25 min |

### 3. Roadmap e Próximos Passos

| Arquivo | Descrição | Tempo de Leitura |
|---------|-----------|------------------|
| **[PROXIMOS_PASSOS.md](PROXIMOS_PASSOS.md)** | Plano completo de deploy e expansão | 20 min |
| **[STATUS_ATUAL_SISTEMA.md](STATUS_ATUAL_SISTEMA.md)** | Status atual de implementação | 10 min |

---

## 🧬 Documentação Técnica por Componente

### Core (darwin-core/)

| Arquivo | Descrição |
|---------|-----------|
| [darwin-core/README.md](darwin-core/README.md) | Core overview |
| [darwin-core/app/services/README.md](darwin-core/app/services/README.md) | Services documentation |
| [darwin-core/protos/README.md](darwin-core/protos/README.md) | gRPC protocols |

**Services**:
- `semantic_memory.py` - ChromaDB + RAG++
- `continuous_learning.py` - ML/RL personalização
- `model_registry.py` - 11+ modelos AI
- `auto_training_pipeline.py` - Fine-tuning automático
- `agentic_orchestrator.py` - Self-healing
- `chat_orchestrator.py` - Multi-AI debate
- `corpus_ingestion.py` - Papers ingestion
- `pulsar_client.py` - Event bus

### Plugin Biomaterials (darwin-plugin-biomaterials/)

| Arquivo | Descrição |
|---------|-----------|
| [darwin-plugin-biomaterials/README.md](darwin-plugin-biomaterials/README.md) | Plugin overview |
| [darwin-plugin-biomaterials/ARCHITECTURE.md](darwin-plugin-biomaterials/ARCHITECTURE.md) | Internal architecture |

**Services**:
- `microct_processor.py` - 3D image processing
- `kec_calculator.py` - KEC 2.0 analysis
- `gnn_predictor.py` - Graph Neural Network
- `percolation_analyzer.py` - Percolation diameter

### Plugin Frontend (darwin-plugin-frontend/)

| Arquivo | Descrição |
|---------|-----------|
| [darwin-plugin-frontend/README.md](darwin-plugin-frontend/README.md) | Frontend plugin (opcional) |

**Features**:
- React + TypeScript UI
- Dashboards interativos
- KEC 3D visualization
- Model management UI

---

## 🔬 Documentação Científica (KEC)

### Validação Científica

| Arquivo | Descrição | Tempo de Leitura |
|---------|-----------|------------------|
| **[KEC_VALIDATION_FINAL_STATUS.md](KEC_VALIDATION_FINAL_STATUS.md)** | Status final de validação | 10 min |
| **[KEC_VALIDATION_IMPLEMENTATION_SUMMARY.md](KEC_VALIDATION_IMPLEMENTATION_SUMMARY.md)** | Implementação completa | 15 min |
| **[KEC_COMPLETE_IMPLEMENTATION_FINAL.md](KEC_COMPLETE_IMPLEMENTATION_FINAL.md)** | KEC 2.0 completo | 20 min |
| **[PLANO_VALIDACAO_KEC_SCAFFOLDS.md](PLANO_VALIDACAO_KEC_SCAFFOLDS.md)** | Plano de validação | 15 min |

### Papers de Referência

1. **Forman Curvature**: Sreejith et al. (2016) - Forman curvature for complex networks
2. **Ollivier-Ricci**: Ni et al. (2015) - Ricci curvature of the Internet topology
3. **Small-World**: Humphries & Gurney (2008) - Network small-world-ness
4. **Small-World Propensity**: Muldoon et al. (2016) - Small-world propensity
5. **Percolation**: Hunt et al. (2014) - Percolation diameter

---

## 🧪 Documentação de Testes

### Test Reports

| Arquivo | Descrição |
|---------|-----------|
| [TEST_RESULTS_REPORT.md](TEST_RESULTS_REPORT.md) | Resultados de testes |
| [tests/PHASE7_TEST_SUMMARY.md](tests/PHASE7_TEST_SUMMARY.md) | Sumário Phase 7 |
| [tests/FINAL_TEST_REPORT.md](tests/FINAL_TEST_REPORT.md) | Report final |

### Test Coverage

```
Total Tests: 47
- Unit Tests: 31
- Integration Tests: 13
- API Tests: 3

Coverage: ~75%
Status: ✅ PASS
```

---

## 🔧 Documentação Operacional

### Deploy e Infraestrutura

| Arquivo | Descrição |
|---------|-----------|
| [k8s/README.md](k8s/README.md) | Kubernetes setup |
| [k8s/chromadb/README.md](k8s/chromadb/README.md) | ChromaDB deploy |
| [k8s/pulsar/README.md](k8s/pulsar/README.md) | Pulsar cluster |
| [k8s/monitoring/README.md](k8s/monitoring/README.md) | Prometheus + Grafana |

### Scripts

| Script | Descrição |
|--------|-----------|
| `deploy.sh` | Deploy completo K8s |
| `setup_cloudflare.sh` | Configura Cloudflare Tunnel |
| `test_mcp_integration.py` | Testa MCP endpoints |

---

## 📋 Documentação Legacy (Referência Histórica)

| Arquivo | Descrição | Status |
|---------|-----------|--------|
| [FINAL_SYSTEM_SUMMARY.md](FINAL_SYSTEM_SUMMARY.md) | Sumário sistema antigo | 📦 Archived |
| [PRODUCTION_READY_SUMMARY.md](PRODUCTION_READY_SUMMARY.md) | Production v1 | 📦 Archived |
| [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) | Status antigo | 📦 Archived |
| [PBPK_IMPLEMENTATION_PROGRESS.md](PBPK_IMPLEMENTATION_PROGRESS.md) | PBPK progress | 🔜 Futuro |
| [OPTIMIZATION_SYSTEM_FINAL_SUMMARY.md](OPTIMIZATION_SYSTEM_FINAL_SUMMARY.md) | Otimização | 📦 Archived |

---

## 🗂️ Organização por Caso de Uso

### "Quero entender o sistema rapidamente"

1. [README.md](README.md) (5 min)
2. [QUICK_START_GUIDE.md](QUICK_START_GUIDE.md) (10 min)
3. [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) (15 min)

**Total**: 30 minutos

---

### "Quero fazer o deploy"

1. [PROXIMOS_PASSOS.md](PROXIMOS_PASSOS.md) - Seção "Deploy Inicial"
2. Execute: `./deploy.sh`
3. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Comandos úteis

**Total**: 40 minutos (incluindo deploy)

---

### "Quero entender as decisões arquiteturais"

1. [DARWIN_2.0_FINAL_ARCHITECTURE.md](DARWIN_2.0_FINAL_ARCHITECTURE.md) (20 min)
2. [DECISOES_ARQUITETURAIS.md](DECISOES_ARQUITETURAIS.md) (25 min)
3. [DARWIN_2.0_PRODUCTION_READY.md](DARWIN_2.0_PRODUCTION_READY.md) (30 min)

**Total**: 75 minutos

---

### "Quero validar cientificamente o KEC"

1. [KEC_VALIDATION_FINAL_STATUS.md](KEC_VALIDATION_FINAL_STATUS.md) (10 min)
2. [KEC_COMPLETE_IMPLEMENTATION_FINAL.md](KEC_COMPLETE_IMPLEMENTATION_FINAL.md) (20 min)
3. [PLANO_VALIDACAO_KEC_SCAFFOLDS.md](PLANO_VALIDACAO_KEC_SCAFFOLDS.md) (15 min)
4. Papers de referência (variável)

**Total**: 45 minutos + leitura de papers

---

### "Quero desenvolver um novo plugin"

1. [darwin-plugin-biomaterials/README.md](darwin-plugin-biomaterials/README.md) (10 min)
2. [darwin-plugin-biomaterials/ARCHITECTURE.md](darwin-plugin-biomaterials/ARCHITECTURE.md) (15 min)
3. [darwin-core/protos/README.md](darwin-core/protos/README.md) (10 min)
4. Copie estrutura de `darwin-plugin-biomaterials`

**Total**: 35 minutos + desenvolvimento

---

### "Quero contribuir com testes"

1. [tests/PHASE7_TEST_SUMMARY.md](tests/PHASE7_TEST_SUMMARY.md) (10 min)
2. [docs/PHASE7_TESTING_PLAN.md](docs/PHASE7_TESTING_PLAN.md) (15 min)
3. Veja exemplos em `tests/unit/plugins/*/`

**Total**: 25 minutos + implementação

---

## 📊 Estatísticas de Documentação

### Total de Arquivos

```
Root: 20 markdown files
darwin-core/: 15 files (code + docs)
darwin-plugin-biomaterials/: 12 files
darwin-plugin-frontend/: 8 files
k8s/: 25 yaml files + READMEs
tests/: 47 test files + reports
docs/: 8 guides

TOTAL: ~135 arquivos de documentação/código
```

### Linhas de Código

```
Core Python: ~8,000 lines
Plugin Biomaterials: ~3,500 lines
Plugin Frontend: ~2,000 lines (Python + React)
K8s YAML: ~2,500 lines
Tests: ~5,000 lines
Protos: ~500 lines

TOTAL: ~21,500 lines de código
```

### Linhas de Documentação

```
Markdown docs: ~15,000 lines
Code comments: ~3,000 lines
README files: ~2,000 lines

TOTAL: ~20,000 lines de documentação
```

### Papers de Referência

```
KEC: 5 papers principais
Continuous Learning: 3 papers
Multi-AI Debate: 2 papers
Auto-Training: 4 papers

TOTAL: 14+ papers científicos
```

---

## 🔍 Como Navegar Este Repositório

### Por Prioridade (Recomendado)

**Nível 1 - Essencial** (1 hora):
1. README.md
2. QUICK_START_GUIDE.md
3. ARCHITECTURE_DIAGRAM.md
4. PROXIMOS_PASSOS.md

**Nível 2 - Importante** (2 horas):
5. DARWIN_2.0_PRODUCTION_READY.md
6. DARWIN_2.0_FINAL_ARCHITECTURE.md
7. DECISOES_ARQUITETURAIS.md
8. darwin-core/README.md

**Nível 3 - Detalhado** (4+ horas):
9. Services documentation
10. Plugin READMEs
11. Test reports
12. Scientific validation docs

---

### Por Componente

```
darwin-core/                    # Core principal
├── app/
│   ├── main.py                 # Start aqui!
│   ├── routers/                # REST endpoints
│   ├── services/               # Business logic
│   └── grpc_services/          # gRPC server
├── protos/                     # Protocol Buffers
└── k8s/                        # Kubernetes yamls

darwin-plugin-biomaterials/     # Plugin GPU
├── app/
│   ├── main.py
│   ├── services/               # KEC, MicroCT, GNN
│   └── grpc_services/
└── k8s/

darwin-plugin-frontend/         # Plugin UI
├── app/main.py
├── frontend/src/               # React app
└── k8s/

k8s/                            # Infra
├── namespace.yaml
├── chromadb/
├── pulsar/
└── monitoring/
```

---

### Por Tópico

**Arquitetura**:
- DARWIN_2.0_FINAL_ARCHITECTURE.md
- ARCHITECTURE_DIAGRAM.md
- DECISOES_ARQUITETURAIS.md

**Deploy**:
- PROXIMOS_PASSOS.md
- QUICK_REFERENCE.md
- k8s/README.md

**Uso**:
- QUICK_START_GUIDE.md
- QUICK_REFERENCE.md
- STATUS_ATUAL_SISTEMA.md

**Científico**:
- KEC_VALIDATION_FINAL_STATUS.md
- KEC_COMPLETE_IMPLEMENTATION_FINAL.md
- PLANO_VALIDACAO_KEC_SCAFFOLDS.md

**Desenvolvimento**:
- darwin-core/app/services/
- darwin-plugin-biomaterials/
- tests/

---

## 🎯 Documentos Mais Importantes

### Top 5 (Leia Primeiro)

1. **[DARWIN_2.0_PRODUCTION_READY.md](DARWIN_2.0_PRODUCTION_READY.md)** - Visão completa
2. **[ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md)** - Visualização clara
3. **[PROXIMOS_PASSOS.md](PROXIMOS_PASSOS.md)** - O que fazer agora
4. **[DECISOES_ARQUITETURAIS.md](DECISOES_ARQUITETURAIS.md)** - Por quê cada decisão
5. **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Comandos úteis

---

## 🆘 Onde Procurar Ajuda

| Problema | Arquivo |
|----------|---------|
| Como fazer deploy? | PROXIMOS_PASSOS.md |
| Comandos úteis? | QUICK_REFERENCE.md |
| Por que essa arquitetura? | DECISOES_ARQUITETURAIS.md |
| Como funciona o KEC? | KEC_COMPLETE_IMPLEMENTATION_FINAL.md |
| Erro no pod X? | QUICK_REFERENCE.md → Troubleshooting |
| Como adicionar plugin? | darwin-plugin-biomaterials/README.md |
| Como rodar testes? | tests/PHASE7_TEST_SUMMARY.md |

---

## 📝 Convenções de Documentação

### Status Badges

- ✅ Implementado e testado
- 🔜 Planejado (futuro)
- 📦 Archived (legado)
- ⚠️ Em desenvolvimento
- ❌ Deprecated

### Tempo de Leitura

Baseado em ~200 palavras/minuto:
- 5 min = ~1000 palavras
- 10 min = ~2000 palavras
- 20 min = ~4000 palavras

---

## 🔄 Atualizações

Esta documentação é **versionada** e **atualizada continuamente**.

**Última atualização**: 14 de Outubro de 2025  
**Próxima revisão**: Após primeiro deploy

---

**DARWIN 2.0 - Documentação Completa e Production-Ready!** 📚✨

**Comece por**: [README.md](README.md) → [QUICK_START_GUIDE.md](QUICK_START_GUIDE.md) → `./deploy.sh`

