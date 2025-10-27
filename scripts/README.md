# Darwin 2025 - Scripts

Coleção de scripts utilitários para Darwin 2025.

## Scripts Disponíveis

### 1. test_implementations.py
Testa todas as implementações da Fase 1.

```bash
python scripts/test_implementations.py
```

Testa:
- ✅ Embedding Manager
- ✅ Qdrant Hybrid Client
- ✅ KEC 3.0
- ✅ Semantic Memory v2
- ✅ Agentic Workflows

### 2. benchmark_kec.py
Benchmark completo KEC 3.0 vs KEC 2.0.

```bash
python scripts/benchmark_kec.py
```

Compara:
- Performance (CPU vs GPU)
- Accuracy
- Speedup
- Múltiplos tipos de grafos

### 3. validate_agentic_workflows.py
Validação de agentic workflows com casos científicos.

```bash
# Set API key first
export OPENAI_API_KEY="sk-..."

python scripts/validate_agentic_workflows.py
```

Valida:
- 6 casos de teste científicos
- Diferentes domínios (biomaterials, PBPK, heliobiology, etc)
- Qualidade das respostas
- Coverage de tópicos

### 4. deploy_monitoring.sh
Deploy do stack de monitoring no Kubernetes.

```bash
./scripts/deploy_monitoring.sh
```

Deploya:
- Prometheus
- Grafana
- Loki
- AlertManager

## Pré-requisitos

### Python Packages

```bash
pip install -r darwin-core/requirements.txt
pip install -r darwin-plugin-biomaterials/requirements.txt
```

### Services Opcionais

Alguns scripts requerem services rodando:

**Qdrant** (para testes de Qdrant Hybrid):
```bash
docker run -d -p 6333:6333 qdrant/qdrant
```

**ChromaDB** (para testes de Semantic Memory):
```bash
docker run -d -p 8000:8000 chromadb/chroma
```

**Kubernetes** (para deploy de monitoring):
```bash
# kubectl deve estar configurado e apontando para cluster
kubectl cluster-info
```

### API Keys

Para agentic workflows:
```bash
export OPENAI_API_KEY="sk-..."
# ou
export ANTHROPIC_API_KEY="sk-ant-..."
```

## Uso Comum

### Quick Test
Teste rápido de todas implementações:
```bash
python scripts/test_implementations.py
```

### Full Validation
Validação completa com benchmarks:
```bash
# 1. Test implementations
python scripts/test_implementations.py

# 2. Benchmark KEC
python scripts/benchmark_kec.py

# 3. Validate workflows (needs API key)
export OPENAI_API_KEY="sk-..."
python scripts/validate_agentic_workflows.py

# 4. Deploy monitoring (needs k8s)
./scripts/deploy_monitoring.sh
```

## Resultados

Os scripts geram arquivos de resultado:

- `benchmark_results.json` - Resultados de benchmark KEC
- `agentic_validation_results.json` - Resultados de validação de workflows
- Logs no stdout/stderr

## Troubleshooting

### Import errors
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)/darwin-core:$(pwd)/darwin-plugin-biomaterials"
```

### GPU not available
Scripts automaticamente usam CPU fallback.

Para forçar GPU:
```bash
# Verify GPU
nvidia-smi
python -c "import torch; print(torch.cuda.is_available())"
```

### Services not running
Scripts skipam testes que requerem services não disponíveis.

### API costs
Validação de workflows custa ~$0.10-0.50 em API calls (usando gpt-3.5-turbo).

## CI/CD Integration

Para integração CI/CD:

```yaml
# .github/workflows/test.yml
- name: Test implementations
  run: python scripts/test_implementations.py

- name: Benchmark KEC
  run: python scripts/benchmark_kec.py
```

---

**Darwin 2025 - Automated Testing & Validation** 🧪✅
