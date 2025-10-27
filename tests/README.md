# Darwin 2025 - Tests

## Estrutura de Testes

```
tests/
├── test_embedding_manager.py    # Testes do Embedding Manager
├── test_kec_3_gpu.py            # Testes do KEC 3.0
├── test_qdrant_hybrid.py        # Testes do Qdrant Hybrid
└── README.md                    # Este arquivo
```

## Executar Testes

### Todos os testes

```bash
pytest tests/ -v
```

### Testes específicos

```bash
# Embedding Manager
pytest tests/test_embedding_manager.py -v

# KEC 3.0
pytest tests/test_kec_3_gpu.py -v

# Qdrant
pytest tests/test_qdrant_hybrid.py -v
```

### Testes com GPU

```bash
pytest tests/ -v --gpu
```

### Testes de performance (slow)

```bash
pytest tests/ -v -m slow
```

### Coverage

```bash
pytest tests/ --cov=darwin_core --cov=darwin_plugin_biomaterials --cov-report=html
```

## Pré-requisitos

### Instalar dependências de teste

```bash
pip install pytest pytest-asyncio pytest-cov
```

### Services necessários

Alguns testes requerem services rodando:

#### Qdrant

```bash
docker run -d -p 6333:6333 qdrant/qdrant
```

#### GPU (opcional)

Para testes de GPU, é necessário:
- CUDA 11.x ou 12.x
- CuPy instalado
- GPU disponível

## Categorias de Testes

### Basic Tests

Testes básicos de funcionalidade:
- Inicialização
- Operações simples
- Edge cases

### Performance Tests

Benchmarks e comparações:
- CPU vs GPU
- Cache performance
- Scaling tests

### Integration Tests

Testes de integração:
- Qdrant connection
- Multi-component workflows

### GPU Tests

Testes específicos de GPU (skip se GPU não disponível):
- GPU acceleration
- Memory management
- Performance comparison

## Markers

```python
@pytest.mark.slow          # Teste lento
@pytest.mark.gpu           # Requer GPU
@pytest.mark.integration   # Teste de integração
```

## Fixtures

### Embedding Manager

- `manager`: Embedding manager básico (CPU)
- `manager_gpu`: Embedding manager com GPU

### KEC 3.0

- `small_graph`: Karate club graph (34 nodes)
- `large_graph`: Barabási-Albert graph (1000 nodes)
- `engine_cpu`: KEC engine CPU
- `engine_gpu`: KEC engine GPU

### Qdrant

- `client`: Qdrant client conectado
- `test_collection_name`: Nome de collection para testes
- `populated_collection`: Collection com dados

## Continuous Integration

### GitHub Actions

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r darwin-core/requirements.txt
        pip install pytest pytest-asyncio pytest-cov
    
    - name: Start Qdrant
      run: |
        docker run -d -p 6333:6333 qdrant/qdrant
    
    - name: Run tests
      run: |
        pytest tests/ -v --cov
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

## Troubleshooting

### Import errors

```bash
# Adicionar ao PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/darwin-core:$(pwd)/darwin-plugin-biomaterials"
```

### Qdrant não disponível

Os testes de Qdrant serão skipados se o serviço não estiver disponível.

Para rodar:
```bash
docker run -d -p 6333:6333 qdrant/qdrant
```

### GPU não detectada

Verifique:
```bash
nvidia-smi
python -c "import cupy; print(cupy.cuda.is_available())"
```

Se falhar, testes de GPU serão skipados automaticamente.

## Relatórios

### Coverage HTML

```bash
pytest tests/ --cov --cov-report=html
open htmlcov/index.html
```

### JUnit XML

```bash
pytest tests/ --junitxml=junit.xml
```

### Performance profiling

```bash
pytest tests/ --profile
```

## Estatísticas Esperadas

### Coverage Target

- **Embedding Manager**: >90%
- **KEC 3.0**: >85%
- **Qdrant Hybrid**: >80%

### Performance Baselines

**Embedding Manager**:
- Encode 100 texts: <1s
- Cache hit: <10ms

**KEC 3.0**:
- Small graph (34 nodes): <500ms
- Large graph (1000 nodes): <5s
- GPU speedup: 5-10x

**Qdrant**:
- Insert 1000 points: <2s
- Hybrid search: <100ms

---

**Darwin 2025 - Comprehensive Test Suite** ✅🧪

