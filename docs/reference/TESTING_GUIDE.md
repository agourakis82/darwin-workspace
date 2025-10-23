# 🧪 DARWIN 2.0 - Guia de Testes

**Guia Completo para Escrever, Executar e Manter Testes no DARWIN**

---

## 📚 **Índice**

1. [Introdução](#introdução)
2. [Configuração do Ambiente](#configuração-do-ambiente)
3. [Estrutura de Testes](#estrutura-de-testes)
4. [Tipos de Testes](#tipos-de-testes)
5. [Escrevendo Testes](#escrevendo-testes)
6. [Executando Testes](#executando-testes)
7. [Boas Práticas](#boas-práticas)
8. [Exemplos](#exemplos)
9. [Troubleshooting](#troubleshooting)

---

## 🎯 **Introdução**

Este guia fornece instruções completas para escrever, executar e manter testes no DARWIN 2.0. O DARWIN utiliza **pytest** como framework principal de testes, com suporte para testes assíncronos, mocking, e medição de cobertura.

### **Por que Testar?**

- ✅ **Qualidade:** Garante que o código funciona conforme esperado
- ✅ **Confiabilidade:** Detecta bugs antes de chegarem à produção
- ✅ **Manutenibilidade:** Facilita refatorações seguras
- ✅ **Documentação:** Serve como documentação viva do código
- ✅ **Regressão:** Previne que bugs resolvidos voltem

---

## 🔧 **Configuração do Ambiente**

### **1. Instalar Dependências**

```bash
# Instalar pytest e ferramentas relacionadas
pip install pytest pytest-asyncio pytest-cov pytest-mock

# Ou usar o arquivo de requisitos
pip install -r requirements-test.txt
```

### **2. Configuração do pytest**

O arquivo `pytest.ini` na raiz do projeto contém configurações globais:

```ini
[pytest]
# Diretórios de teste
testpaths = tests

# Padrões de arquivos de teste
python_files = test_*.py *_test.py
python_classes = Test*
python_functions = test_*

# Marcadores personalizados
markers =
    unit: Unit tests
    integration: Integration tests
    e2e: End-to-end tests
    slow: Tests that take more than 1 second
    biomaterials: Biomaterials plugin tests
    chemistry: Chemistry plugin tests
    # ... outros plugins

# Opções de execução
addopts = 
    -v
    --strict-markers
    --tb=short
    --disable-warnings

# Async tests
asyncio_mode = auto
```

### **3. Variáveis de Ambiente**

```bash
# Para testes locais
export DARWIN_ENV=test
export DARWIN_API_URL=http://localhost:8090
export CHROMA_HOST=localhost
export CHROMA_PORT=8000
```

---

## 📁 **Estrutura de Testes**

```
tests/
├── unit/                           # Testes unitários
│   ├── plugins/                   # Testes de plugins
│   │   ├── biomaterials/
│   │   │   ├── test_microct_processor.py
│   │   │   ├── test_kec_calculator.py
│   │   │   └── ...
│   │   ├── chemistry/
│   │   ├── psychiatry/
│   │   └── ...
│   └── services/                  # Testes de serviços core
│       ├── test_semantic_memory.py
│       └── ...
├── integration/                    # Testes de integração
│   ├── test_api_endpoints.py
│   ├── test_plugin_communication.py
│   └── ...
├── e2e/                           # Testes end-to-end
│   ├── test_biomaterials_workflow.py
│   ├── test_discovery_workflow.py
│   └── ...
├── performance/                    # Testes de performance
│   ├── test_kec_benchmarks.py
│   └── ...
├── conftest.py                    # Fixtures compartilhadas
└── requirements-test.txt          # Dependências de teste
```

---

## 🎨 **Tipos de Testes**

### **1. Testes Unitários**

Testam unidades individuais de código (funções, métodos, classes) em isolamento.

```python
def test_calculate_porosity():
    """Test porosity calculation with known values"""
    scaffold = Scaffold(volume=1000, solid_volume=200)
    assert scaffold.porosity == 0.8
```

**Quando usar:**
- Testar funções puras
- Testar métodos de classes
- Testar validações de dados
- Testar cálculos matemáticos

### **2. Testes de Integração**

Testam a interação entre múltiplos componentes.

```python
@pytest.mark.integration
async def test_kec_service_with_chromadb():
    """Test KEC service integration with ChromaDB"""
    kec_service = KECCalculatorService()
    result = await kec_service.save_to_memory(scaffold_data)
    assert result.stored_at is not None
```

**Quando usar:**
- Testar integração entre serviços
- Testar comunicação com bancos de dados
- Testar APIs internas
- Testar fluxos de dados entre componentes

### **3. Testes End-to-End (E2E)**

Testam fluxos completos do sistema, simulando uso real.

```python
@pytest.mark.e2e
async def test_complete_biomaterials_workflow():
    """Test complete workflow from micro-CT to optimization"""
    # 1. Upload micro-CT data
    upload_response = await client.post("/api/v1/microct/upload", ...)
    
    # 2. Calculate KEC
    kec_response = await client.post("/api/v1/kec/calculate", ...)
    
    # 3. Optimize scaffold
    optimize_response = await client.post("/api/v1/scaffold/optimize", ...)
    
    assert optimize_response["status"] == "success"
```

**Quando usar:**
- Testar workflows completos
- Testar user journeys
- Testar integração com APIs externas
- Testes de aceitação

### **4. Testes de Performance**

Testam performance e escalabilidade do sistema.

```python
@pytest.mark.slow
def test_kec_calculation_performance():
    """Test that KEC calculation completes within 1 second"""
    import time
    
    start = time.time()
    result = calculate_kec(large_graph)
    elapsed = time.time() - start
    
    assert elapsed < 1.0
    assert result is not None
```

**Quando usar:**
- Benchmarks de performance
- Testes de carga
- Testes de stress
- Análise de memory leaks

---

## ✍️ **Escrevendo Testes**

### **Estrutura Básica de um Teste**

```python
"""
Módulo de Testes para ServiceName
Descrição do que está sendo testado
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock

# Imports dos módulos a testar
from darwin.backend.service import ServiceClass


class TestServiceClass:
    """Test suite for ServiceClass"""

    # ===== FIXTURES =====
    
    @pytest.fixture
    def service(self):
        """Create service instance for testing"""
        return ServiceClass(config={"test": True})

    @pytest.fixture
    def sample_data(self):
        """Sample data for testing"""
        return {"key": "value"}

    # ===== INITIALIZATION TESTS =====
    
    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert service.config["test"] is True

    # ===== FUNCTIONALITY TESTS =====
    
    def test_basic_functionality(self, service, sample_data):
        """Test basic functionality with sample data"""
        result = service.process(sample_data)
        assert result is not None
        assert result["status"] == "success"

    # ===== ASYNC TESTS =====
    
    @pytest.mark.asyncio
    async def test_async_method(self, service):
        """Test async method"""
        result = await service.async_process()
        assert result is not None

    # ===== ERROR HANDLING TESTS =====
    
    def test_error_handling(self, service):
        """Test error handling with invalid input"""
        with pytest.raises(ValueError):
            service.process(None)

    # ===== EDGE CASES =====
    
    def test_edge_case_empty_input(self, service):
        """Test handling of empty input"""
        result = service.process({})
        assert result["status"] == "empty"
```

### **Usando Fixtures**

Fixtures são funções que fornecem dados ou configurações reutilizáveis:

```python
@pytest.fixture
def scaffold_data():
    """Fixture providing sample scaffold data"""
    return {
        "porosity": 0.8,
        "pore_size_um": 150,
        "connectivity": 0.7
    }

@pytest.fixture
def mock_chromadb_client():
    """Mock ChromaDB client"""
    client = Mock()
    client.get_collection.return_value = Mock()
    return client

# Usando fixtures
def test_with_fixtures(scaffold_data, mock_chromadb_client):
    assert scaffold_data["porosity"] == 0.8
    assert mock_chromadb_client is not None
```

### **Mocking Dependências**

```python
# Mock simples
def test_with_mock():
    mock_service = Mock()
    mock_service.get_data.return_value = {"result": "success"}
    
    result = mock_service.get_data()
    assert result["result"] == "success"
    mock_service.get_data.assert_called_once()

# Mock async
@pytest.mark.asyncio
async def test_with_async_mock():
    mock_service = AsyncMock()
    mock_service.async_get_data.return_value = {"result": "success"}
    
    result = await mock_service.async_get_data()
    assert result["result"] == "success"

# Patch
def test_with_patch():
    with patch('darwin.backend.service.external_api_call') as mock_api:
        mock_api.return_value = {"status": "ok"}
        
        result = service_that_uses_api()
        assert result is not None
        mock_api.assert_called_once()
```

### **Testes Parametrizados**

```python
@pytest.mark.parametrize("porosity,expected_quality", [
    (0.5, "low"),
    (0.8, "good"),
    (0.95, "excellent")
])
def test_porosity_quality(porosity, expected_quality):
    """Test quality classification for different porosity values"""
    quality = classify_porosity_quality(porosity)
    assert quality == expected_quality
```

---

## 🚀 **Executando Testes**

### **Comandos Básicos**

```bash
# Executar todos os testes
pytest

# Executar testes de um diretório específico
pytest tests/unit/plugins/biomaterials/

# Executar um arquivo específico
pytest tests/unit/plugins/biomaterials/test_kec_calculator.py

# Executar um teste específico
pytest tests/unit/test_file.py::TestClass::test_method

# Executar com saída verbose
pytest -v

# Executar e parar no primeiro erro
pytest -x

# Executar testes em paralelo (requer pytest-xdist)
pytest -n auto
```

### **Executar por Marcador**

```bash
# Executar apenas testes unitários
pytest -m unit

# Executar apenas testes de um plugin
pytest -m biomaterials

# Executar testes rápidos (excluir slow)
pytest -m "not slow"

# Combinar marcadores
pytest -m "unit and biomaterials"
```

### **Medição de Cobertura**

```bash
# Executar com cobertura
pytest --cov=darwin --cov-report=html

# Cobertura de um módulo específico
pytest --cov=darwin.backend.kec_unified_api.app.plugins.biomaterials

# Gerar relatório terminal
pytest --cov=darwin --cov-report=term-missing

# Cobertura mínima requerida (fail se < 80%)
pytest --cov=darwin --cov-fail-under=80
```

### **Modos de Saída**

```bash
# Saída quieta (apenas sumário)
pytest -q

# Saída verbose
pytest -v

# Saída muito verbose (mostra cada assert)
pytest -vv

# Mostrar print statements
pytest -s

# Mostrar traceback longo
pytest --tb=long

# Mostrar apenas falhas
pytest --tb=short
```

---

## 🏆 **Boas Práticas**

### **1. Nomenclatura Clara**

```python
# ✅ BOM
def test_calculate_kec_with_empty_graph_returns_zero():
    """Test KEC calculation with empty graph returns 0"""
    pass

# ❌ RUIM
def test1():
    pass
```

### **2. Testes Independentes**

```python
# ✅ BOM - Cada teste é independente
def test_add_scaffold():
    scaffold = Scaffold()
    assert scaffold.add_pore() is True

def test_remove_scaffold():
    scaffold = Scaffold()
    scaffold.add_pore()
    assert scaffold.remove_pore() is True

# ❌ RUIM - Teste depende do estado de outro
scaffold = Scaffold()  # Global state

def test_add():
    scaffold.add_pore()

def test_remove():  # Depende de test_add
    scaffold.remove_pore()
```

### **3. Arrange-Act-Assert (AAA)**

```python
def test_scaffold_creation():
    # Arrange - Preparar dados e configuração
    porosity = 0.8
    pore_size = 150
    
    # Act - Executar ação que está sendo testada
    scaffold = Scaffold(porosity=porosity, pore_size=pore_size)
    
    # Assert - Verificar resultado
    assert scaffold.porosity == 0.8
    assert scaffold.pore_size == 150
```

### **4. Um Conceito por Teste**

```python
# ✅ BOM - Testa uma coisa
def test_porosity_calculation():
    assert calculate_porosity(1000, 200) == 0.8

def test_pore_size_validation():
    assert validate_pore_size(150) is True

# ❌ RUIM - Testa múltiplas coisas
def test_scaffold_properties():
    assert calculate_porosity(1000, 200) == 0.8
    assert validate_pore_size(150) is True
    assert validate_connectivity(0.7) is True
```

### **5. Testar Comportamento, Não Implementação**

```python
# ✅ BOM - Testa o comportamento
def test_scaffold_quality_is_good_for_high_porosity():
    scaffold = Scaffold(porosity=0.9)
    assert scaffold.quality() == "good"

# ❌ RUIM - Testa implementação interna
def test_scaffold_internal_calculation():
    scaffold = Scaffold(porosity=0.9)
    assert scaffold._internal_score == 0.95  # Detalhe de implementação
```

### **6. Mockar Dependências Externas**

```python
# ✅ BOM - Mocka API externa
@patch('darwin.backend.service.external_api')
def test_with_external_api(mock_api):
    mock_api.get_data.return_value = {"result": "success"}
    result = my_service.process()
    assert result is not None

# ❌ RUIM - Chama API real (lento, não confiável)
def test_with_real_api():
    result = my_service.process()  # Chama API real
    assert result is not None
```

---

## 📖 **Exemplos**

### **Exemplo 1: Teste Unitário Simples**

```python
def test_calculate_scaffold_porosity():
    """Test porosity calculation with known values"""
    # Arrange
    total_volume = 1000.0  # mm³
    solid_volume = 200.0   # mm³
    expected_porosity = 0.8
    
    # Act
    porosity = calculate_porosity(total_volume, solid_volume)
    
    # Assert
    assert porosity == expected_porosity
    assert 0.0 <= porosity <= 1.0
```

### **Exemplo 2: Teste Async**

```python
@pytest.mark.asyncio
async def test_kec_calculation_async():
    """Test asynchronous KEC calculation"""
    # Arrange
    service = KECCalculatorService()
    graph = create_test_graph()
    
    # Act
    result = await service.analyze_scaffold_kec_v2(graph)
    
    # Assert
    assert "H_spectral" in result
    assert result["H_spectral"] > 0
```

### **Exemplo 3: Teste com Mock**

```python
@pytest.mark.asyncio
async def test_save_to_chromadb_with_mock():
    """Test saving data to ChromaDB with mocked client"""
    # Arrange
    mock_client = AsyncMock()
    mock_collection = Mock()
    mock_client.get_collection.return_value = mock_collection
    
    service = SemanticMemoryService(client=mock_client)
    data = {"content": "test"}
    
    # Act
    result = await service.save_memory(data)
    
    # Assert
    assert result["status"] == "success"
    mock_collection.add.assert_called_once()
```

### **Exemplo 4: Teste Parametrizado**

```python
@pytest.mark.parametrize("porosity,pore_size,expected_quality", [
    (0.5, 100, "poor"),
    (0.7, 150, "good"),
    (0.9, 200, "excellent")
])
def test_scaffold_quality_rating(porosity, pore_size, expected_quality):
    """Test quality rating for different scaffold properties"""
    scaffold = Scaffold(porosity=porosity, pore_size=pore_size)
    quality = scaffold.get_quality_rating()
    assert quality == expected_quality
```

---

## 🔍 **Troubleshooting**

### **Problema: Testes Async Não Rodam**

```bash
# Solução: Instalar pytest-asyncio
pip install pytest-asyncio

# Adicionar marcador ao teste
@pytest.mark.asyncio
async def test_async_function():
    pass
```

### **Problema: Imports Não Encontrados**

```bash
# Solução 1: Adicionar raiz do projeto ao PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Solução 2: Instalar projeto em modo editável
pip install -e .
```

### **Problema: Testes Lentos**

```bash
# Identificar testes lentos
pytest --durations=10

# Marcar testes lentos
@pytest.mark.slow
def test_slow_operation():
    pass

# Pular testes lentos
pytest -m "not slow"
```

### **Problema: Falhas Intermitentes**

```python
# Solução: Usar seeds para aleatoriedade
import random
random.seed(42)

# Ou usar pytest-randomly
pip install pytest-randomly
pytest --randomly-seed=42
```

---

## 📚 **Recursos Adicionais**

### **Documentação Oficial**
- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest-asyncio](https://pytest-asyncio.readthedocs.io/)
- [Unittest.mock](https://docs.python.org/3/library/unittest.mock.html)

### **Guias Relacionados**
- [TEST_COVERAGE_SUMMARY.md](TEST_COVERAGE_SUMMARY.md) - Resumo de cobertura de testes
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) - Arquitetura do sistema
- [CONTRIBUTING.md](CONTRIBUTING.md) - Guia de contribuição

---

**Atualizado em:** 16/10/2025  
**Versão:** 2.0.0  
**Mantido por:** DARWIN Team

