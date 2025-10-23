# DARWIN Local Models Suite - Testing Guide

## 📋 Complete Testing Documentation

Comprehensive guide for testing the DARWIN Local Models Suite with unit, integration, E2E, and performance tests.

---

## Table of Contents

1. [Overview](#overview)
2. [Test Structure](#test-structure)
3. [Quick Start](#quick-start)
4. [Test Categories](#test-categories)
5. [Running Tests](#running-tests)
6. [Writing Tests](#writing-tests)
7. [CI/CD Integration](#cicd-integration)
8. [Coverage](#coverage)
9. [Troubleshooting](#troubleshooting)

---

## Overview

### Test Suite Statistics

- **Total Test Files**: 6
- **Test Categories**: 4 (Unit, Integration, E2E, Performance)
- **Total Test Cases**: 100+
- **Coverage Target**: 80%+

### Testing Stack

```
pytest           - Testing framework
pytest-asyncio   - Async test support
pytest-cov       - Coverage reporting
pytest-xdist     - Parallel execution
httpx            - Async HTTP client
locust           - Load testing (optional)
```

---

## Test Structure

### Directory Layout

```
tests/
├── conftest.py              # Global fixtures and configuration
├── __init__.py
│
├── unit/                    # Unit tests (fast, isolated)
│   ├── __init__.py
│   ├── test_ollama_client.py       # OllamaClient tests
│   └── test_ai_orchestrator.py     # Orchestrator tests
│
├── integration/             # Integration tests (API level)
│   ├── __init__.py
│   └── test_api_endpoints.py       # API endpoint tests
│
├── e2e/                     # End-to-end tests (full system)
│   ├── __init__.py
│   └── test_complete_flow.py       # Complete user flows
│
└── performance/             # Performance & load tests
    ├── __init__.py
    └── test_load_performance.py    # Load & scalability tests
```

### Test Markers

```python
@pytest.mark.unit           # Unit tests (no external deps)
@pytest.mark.integration    # Integration tests (API required)
@pytest.mark.e2e            # End-to-end tests (full system)
@pytest.mark.performance    # Performance tests
@pytest.mark.slow           # Slow tests (> 5 seconds)
@pytest.mark.requires_ollama # Requires Ollama running
@pytest.mark.requires_gpu   # Requires GPU available
```

---

## Quick Start

### 1. Install Dependencies

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Activate virtual environment
source venv/bin/activate

# Install test dependencies
pip install -r requirements-test.txt
```

### 2. Run All Tests

```bash
# Using test runner script
./run_tests.sh

# Or directly with pytest
pytest tests/ -v
```

### 3. Run Specific Test Categories

```bash
# Unit tests only (fast)
./run_tests.sh -t unit

# Integration tests
./run_tests.sh -t integration

# E2E tests (requires Ollama)
./run_tests.sh -t e2e

# Performance tests
./run_tests.sh -t performance
```

---

## Test Categories

### 1. Unit Tests (tests/unit/)

**Purpose**: Test individual components in isolation

**Characteristics**:
- ✅ Fast execution (< 1s per test)
- ✅ No external dependencies
- ✅ Mocked I/O operations
- ✅ High coverage target (90%+)

**Example**:

```python
@pytest.mark.unit
async def test_ollama_client_initialization(ollama_client):
    """Test client initialization."""
    await ollama_client.initialize()

    assert ollama_client.config is not None
    assert ollama_client.http_client is not None
```

**Files**:
- `test_ollama_client.py` - OllamaClient unit tests (30+ tests)
- `test_ai_orchestrator.py` - AIOrchestrator unit tests (25+ tests)

**Run**:

```bash
./run_tests.sh -t unit
# or
pytest tests/unit/ -v
```

### 2. Integration Tests (tests/integration/)

**Purpose**: Test API endpoints with mocked backends

**Characteristics**:
- ⏱️ Medium speed (1-3s per test)
- 🔌 Requires FastAPI app
- 🎭 Mocked Ollama responses
- 📊 Coverage target (80%+)

**Example**:

```python
@pytest.mark.integration
def test_biomaterials_endpoint(test_client):
    """Test biomaterials expert endpoint."""
    response = test_client.post(
        "/api/v1/ai/biomaterials",
        json={"query": "What are KEC metrics?"}
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
```

**Files**:
- `test_api_endpoints.py` - All API endpoint tests (40+ tests)

**Run**:

```bash
./run_tests.sh -t integration
# or
pytest tests/integration/ -v
```

### 3. End-to-End Tests (tests/e2e/)

**Purpose**: Test complete user workflows with real Ollama

**Characteristics**:
- 🐌 Slow execution (5-30s per test)
- 🔗 Requires Ollama running
- 🤖 Real model inference
- 🎯 User scenario coverage

**Example**:

```python
@pytest.mark.e2e
@pytest.mark.requires_ollama
def test_complete_research_workflow(test_client):
    """Test research workflow: query → response → follow-up."""
    # First query
    response1 = test_client.post(
        "/api/v1/ai/biomaterials",
        json={"query": "Design bone scaffold"}
    )
    assert response1.status_code == 200

    # Follow-up with context
    response2 = test_client.post(
        "/api/v1/ai/pharmacology",
        json={
            "query": "Growth factors?",
            "context": response1.json()["content"]
        }
    )
    assert response2.status_code == 200
```

**Files**:
- `test_complete_flow.py` - Complete user flows (20+ scenarios)

**Run**:

```bash
# Ensure Ollama is running first!
ollama serve

# Run E2E tests
./run_tests.sh -t e2e
# or
pytest tests/e2e/ -v -m e2e
```

### 4. Performance Tests (tests/performance/)

**Purpose**: Test performance, load, and scalability

**Characteristics**:
- ⏳ Very slow (30s-5min per test)
- 🚀 Requires GPU for best results
- 📈 Load testing & benchmarks
- 🎮 Ollama + GPU required

**Example**:

```python
@pytest.mark.performance
@pytest.mark.requires_ollama
def test_concurrent_load(test_client):
    """Test handling 10 concurrent requests."""
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(make_request)
            for _ in range(10)
        ]
        results = [f.result() for f in futures]

    success_rate = sum(results) / len(results)
    assert success_rate >= 0.95  # 95% success
```

**Files**:
- `test_load_performance.py` - Performance & load tests (15+ tests)

**Run**:

```bash
# Ensure Ollama + GPU available
nvidia-smi

# Run performance tests
./run_tests.sh -t performance
# or
pytest tests/performance/ -v --tb=short
```

---

## Running Tests

### Using Test Runner Script (Recommended)

```bash
# All tests
./run_tests.sh

# Specific type
./run_tests.sh -t unit
./run_tests.sh -t integration
./run_tests.sh -t e2e
./run_tests.sh -t performance

# With coverage
./run_tests.sh --coverage

# Parallel execution (faster)
./run_tests.sh --parallel

# Verbose output
./run_tests.sh -v

# Custom markers
./run_tests.sh -m "unit and not slow"
./run_tests.sh -m "e2e or integration"

# Skip Ollama check
./run_tests.sh --no-ollama-check

# Help
./run_tests.sh --help
```

### Using pytest Directly

```bash
# All tests
pytest tests/ -v

# Specific directory
pytest tests/unit/ -v
pytest tests/integration/ -v

# Specific file
pytest tests/unit/test_ollama_client.py -v

# Specific test
pytest tests/unit/test_ollama_client.py::TestOllamaClient::test_initialization -v

# With markers
pytest -m unit
pytest -m "not slow"
pytest -m "e2e and requires_ollama"

# Parallel execution
pytest tests/ -n auto

# With coverage
pytest tests/ --cov=app --cov-report=html

# Stop on first failure
pytest tests/ -x

# Verbose with traceback
pytest tests/ -vv --tb=long

# Show slowest tests
pytest tests/ --durations=10
```

### Advanced Options

```bash
# Only failed tests from last run
pytest --lf

# Failed first, then others
pytest --ff

# Rerun failures
pytest --failed-first

# Custom timeout (requires pytest-timeout)
pytest --timeout=300

# Capture output
pytest --capture=no  # or -s

# Exit after N failures
pytest --maxfail=5

# Keyword filter
pytest -k "test_biomaterials"
```

---

## Writing Tests

### Test Template

```python
"""
Module: test_my_feature.py
Description: Tests for MyFeature
"""

import pytest
from unittest.mock import AsyncMock, patch

@pytest.mark.unit
class TestMyFeature:
    """Unit tests for MyFeature."""

    def test_basic_functionality(self):
        """Test basic feature functionality."""
        # Arrange
        input_data = "test"

        # Act
        result = my_function(input_data)

        # Assert
        assert result == expected_output

    @pytest.mark.asyncio
    async def test_async_functionality(self, ollama_client):
        """Test async feature."""
        # Arrange
        with patch.object(ollama_client, 'method') as mock_method:
            mock_method.return_value = AsyncMock(success=True)

            # Act
            result = await my_async_function(ollama_client)

            # Assert
            assert result.success is True
            mock_method.assert_called_once()
```

### Using Fixtures

```python
@pytest.fixture
def my_custom_fixture():
    """Custom fixture for tests."""
    setup_data = create_test_data()
    yield setup_data
    # Cleanup if needed
    cleanup(setup_data)

def test_with_custom_fixture(my_custom_fixture):
    """Test using custom fixture."""
    result = process(my_custom_fixture)
    assert result is not None
```

### Parametrized Tests

```python
@pytest.mark.parametrize("input,expected", [
    ("query1", "result1"),
    ("query2", "result2"),
    ("query3", "result3"),
])
def test_multiple_inputs(input, expected):
    """Test with multiple input/output pairs."""
    result = function(input)
    assert result == expected
```

### Async Tests

```python
@pytest.mark.asyncio
async def test_async_operation(ollama_client):
    """Test async operation."""
    response = await ollama_client.generate_text(
        prompt="test",
        model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL
    )

    assert response.success is True
```

---

## CI/CD Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/test.yml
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
          pip install -r requirements.txt
          pip install -r requirements-test.txt

      - name: Run unit tests
        run: pytest tests/unit/ -v --cov=app

      - name: Run integration tests
        run: pytest tests/integration/ -v

      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

### Pre-commit Hook

```bash
# .git/hooks/pre-commit
#!/bin/bash

echo "Running tests before commit..."

# Run unit tests (fast)
pytest tests/unit/ -q

if [ $? -ne 0 ]; then
    echo "❌ Unit tests failed. Commit aborted."
    exit 1
fi

echo "✅ Tests passed. Proceeding with commit."
```

---

## Coverage

### Generate Coverage Report

```bash
# HTML report
pytest tests/ --cov=app --cov-report=html

# Open report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux

# Terminal report
pytest tests/ --cov=app --cov-report=term-missing

# Both
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing
```

### Coverage Configuration

Edit `pyproject.toml` or `.coveragerc`:

```toml
[tool.coverage.run]
source = ["app"]
omit = [
    "*/tests/*",
    "*/venv/*",
    "*/__init__.py"
]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise AssertionError",
    "raise NotImplementedError",
    "if __name__ == .__main__.:"
]
```

### Coverage Targets

- **Unit Tests**: 90%+ coverage
- **Integration Tests**: 80%+ coverage
- **Overall**: 80%+ coverage

---

## Troubleshooting

### Issue: Ollama Not Available

**Error**: `pytest.skip: Ollama not available`

**Solution**:

```bash
# Start Ollama
ollama serve

# Verify it's running
curl http://localhost:11434/api/tags

# Run tests
./run_tests.sh -t e2e
```

### Issue: GPU Not Available

**Error**: `pytest.skip: GPU not available`

**Solution**:

```bash
# Check GPU
nvidia-smi

# If no GPU, skip GPU-required tests
pytest -m "not requires_gpu"
```

### Issue: Import Errors

**Error**: `ModuleNotFoundError: No module named 'app'`

**Solution**:

```bash
# Ensure you're in correct directory
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Activate venv
source venv/bin/activate

# Install in editable mode
pip install -e .
```

### Issue: Async Tests Failing

**Error**: `RuntimeError: Event loop is closed`

**Solution**:

```python
# Use pytest-asyncio properly
@pytest.mark.asyncio
async def test_my_async_function():
    ...

# Or configure in pytest.ini
[pytest]
asyncio_mode = auto
```

### Issue: Slow Tests

**Problem**: Tests taking too long

**Solution**:

```bash
# Run only fast tests
pytest -m "not slow"

# Run in parallel
pytest -n auto

# Run specific category
pytest tests/unit/  # Fastest

# Skip E2E and performance
pytest -m "not e2e and not performance"
```

### Issue: Flaky Tests

**Problem**: Tests fail intermittently

**Solution**:

```bash
# Rerun failed tests
pytest --reruns 3

# Increase timeouts
pytest --timeout=300

# Run with specific seed
pytest --randomly-seed=12345
```

---

## Best Practices

### 1. Test Organization

- ✅ One test file per module
- ✅ Group related tests in classes
- ✅ Use descriptive test names
- ✅ Follow AAA pattern (Arrange, Act, Assert)

### 2. Test Independence

- ✅ Tests should not depend on each other
- ✅ Use fixtures for setup/teardown
- ✅ Clean up resources after tests
- ✅ Don't share mutable state

### 3. Mocking

- ✅ Mock external dependencies
- ✅ Use `pytest-mock` or `unittest.mock`
- ✅ Verify mock calls when needed
- ✅ Reset mocks between tests

### 4. Performance

- ✅ Keep unit tests fast (< 1s)
- ✅ Use markers for slow tests
- ✅ Run fast tests in CI
- ✅ Run slow tests nightly

### 5. Coverage

- ✅ Aim for 80%+ overall coverage
- ✅ Don't chase 100% coverage
- ✅ Focus on critical paths
- ✅ Test edge cases and errors

---

## Quick Reference

### Common Commands

```bash
# Run all tests
./run_tests.sh

# Unit tests only
./run_tests.sh -t unit

# With coverage
./run_tests.sh --coverage

# Parallel execution
./run_tests.sh --parallel

# Specific marker
pytest -m "unit and not slow"

# Failed tests only
pytest --lf

# Verbose output
pytest -vv

# Stop on first failure
pytest -x
```

### Test Markers

```bash
-m unit              # Unit tests
-m integration       # Integration tests
-m e2e               # End-to-end tests
-m performance       # Performance tests
-m slow              # Slow tests
-m "not slow"        # Exclude slow tests
-m requires_ollama   # Requires Ollama
```

### Coverage Commands

```bash
# HTML report
pytest --cov=app --cov-report=html

# Terminal report
pytest --cov=app --cov-report=term-missing

# Specific module
pytest --cov=app.services

# Minimum coverage
pytest --cov=app --cov-fail-under=80
```

---

## Summary

### Test Suite Overview

| Category | Count | Speed | Requirements |
|----------|-------|-------|--------------|
| Unit | 55+ | Fast (< 1s) | None |
| Integration | 40+ | Medium (1-3s) | FastAPI |
| E2E | 20+ | Slow (5-30s) | Ollama |
| Performance | 15+ | Very Slow (30s-5min) | Ollama + GPU |

### Quick Start Commands

```bash
# 1. Install dependencies
pip install -r requirements-test.txt

# 2. Run unit tests (fast)
./run_tests.sh -t unit

# 3. Run all tests with coverage
./run_tests.sh --coverage

# 4. View coverage report
open htmlcov/index.html
```

---

**DARWIN Local Models Suite Testing: Complete and Ready!** ✅

For issues or questions, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md) or create an issue on GitHub.
