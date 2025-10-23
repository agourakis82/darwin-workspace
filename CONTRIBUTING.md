# Contributing to DARWIN

Thank you for your interest in contributing to DARWIN! This document provides guidelines and instructions for contributing.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Workflow](#development-workflow)
4. [Commit Guidelines](#commit-guidelines)
5. [Pull Request Process](#pull-request-process)
6. [Coding Standards](#coding-standards)
7. [Testing](#testing)
8. [Documentation](#documentation)

---

## Code of Conduct

This project adheres to a Code of Conduct that all contributors are expected to follow. Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

---

## Getting Started

### Prerequisites

- Python 3.11+
- R 4.3+
- Git
- Docker (for containerized development)

### Setting up the development environment

```bash
# Clone the repository
git clone https://github.com/darwin-ai/kec-biomaterials-scaffolds.git
cd kec-biomaterials-scaffolds

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd darwin/backend/kec_unified_api
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Install R dependencies
R -e "install.packages(c('optimx', 'jsonlite', 'ggplot2', 'dplyr'))"

# Install pre-commit hooks
pre-commit install
```

---

## Development Workflow

We use **Gitflow** for branch management:

```
main          # Production-ready code
  ↑
develop       # Integration branch
  ↑
feature/*     # New features
fix/*         # Bug fixes
release/*     # Release preparation
hotfix/*      # Emergency fixes
```

### Creating a new feature

```bash
# Start from develop
git checkout develop
git pull origin develop

# Create feature branch
git checkout -b feature/your-feature-name

# Make changes, commit, push
git add .
git commit -m "feat(pbpk): add new functionality"
git push origin feature/your-feature-name

# Create Pull Request to develop
```

---

## Commit Guidelines

We follow **Conventional Commits** specification:

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `build`: Build system changes
- `ci`: CI/CD changes
- `chore`: Maintenance tasks

### Scopes

- `pbpk`: PBPK system
- `repurposing`: Drug repurposing module
- `kec`: KEC metrics
- `biomaterials`: Biomaterials catalog
- `core`: Core API
- `memory`: Semantic memory
- `ai`: AI orchestration
- `k8s`: Kubernetes deployment

### Examples

```bash
# Good commits
git commit -m "feat(pbpk): add Bayesian parameter estimation"
git commit -m "fix(memory): correct Qdrant point ID generation"
git commit -m "docs(pbpk): update validation results in README"
git commit -m "perf(ai): optimize vLLM inference latency"

# Breaking change
git commit -m "feat(core)!: change API endpoint structure

BREAKING CHANGE: /api/v1/pbpk moved to /api/v2/pbpk"
```

### Commit Message Rules

- Use imperative mood ("add" not "added")
- First line max 72 characters
- Body wraps at 72 characters
- Reference issues: `Fixes #123`, `Closes #456`

---

## Pull Request Process

1. **Ensure all tests pass**
   ```bash
   pytest tests/
   ```

2. **Update documentation**
   - Update `CHANGELOG.md` with your changes
   - Add docstrings to new functions/classes
   - Update relevant README files

3. **Lint your code**
   ```bash
   black .
   flake8 .
   mypy app/
   ```

4. **Create PR**
   - Use a descriptive title following Conventional Commits
   - Fill out the PR template
   - Link related issues
   - Request review from maintainers

5. **Address review comments**
   - Make requested changes
   - Push to the same branch
   - Respond to comments

6. **Merge**
   - Maintainers will merge after approval
   - Delete feature branch after merge

---

## Coding Standards

### Python

- **Style Guide**: PEP 8
- **Formatter**: Black (line length: 100)
- **Linter**: Flake8 + Ruff
- **Type Hints**: Required for all functions
- **Docstrings**: Google style

```python
def calculate_pk_parameters(
    time: np.ndarray, 
    concentration: np.ndarray
) -> Dict[str, float]:
    """
    Calculate pharmacokinetic parameters from concentration-time data.
    
    Args:
        time: Array of time points (hours)
        concentration: Array of plasma concentrations (mg/L)
    
    Returns:
        Dictionary containing Cmax, Tmax, AUC, etc.
    
    Raises:
        ValueError: If arrays have different lengths
    """
    pass
```

### R

- **Style Guide**: tidyverse style
- **Formatter**: styler
- **Documentation**: roxygen2 comments

### File Organization

#### Where to Place New Files

**Documentation:**
- User guides: `docs/`
- Architecture docs: `docs/architecture/`
- Integration guides: `docs/guides/integration/`
- API reference: `docs/reference/`
- Security docs: `docs/security/`
- Progress/status: `docs/archive/progress/` (don't commit to root!)

**Scripts:**
- Deployment scripts: `scripts/deployment/` (e.g., `deploy-production.sh`)
- Test scripts: `scripts/testing/` (e.g., `run-e2e-tests.sh`)
- Infrastructure: `scripts/infrastructure/` (e.g., `setup-k8s.sh`)
- Utilities: `scripts/utilities/` (e.g., `backup-database.sh`)

**Tests:**
- Unit tests: `tests/unit/`
- Integration tests: `tests/integration/`
- End-to-end: `tests/e2e/`
- Performance: `tests/performance/`
- Scientific validation: `tests/scientific/`

**Code:**
- Backend: `darwin/backend/kec_unified_api/`
- Frontend: `darwin/frontend/ui/`
- Plugins: `darwin/backend/kec_unified_api/app/plugins/`

**Infrastructure:**
- Kubernetes: `infra/k8s/` or `k8s/`
- Docker: `infra/docker/` or `docker/`
- Cloudflare: `infra/cloudflare/`

**❌ Do NOT place in root:**
- Progress docs (`*_COMPLETE*.md`, `*_STATUS*.md`)
- Session docs (`SESSION_*.md`, `WORK_SESSION_*.md`)
- Deploy/test scripts (`deploy*.sh`, `test*.sh`)
- Test files (`test_*.py`)
- Logs (`*.log`)
- Temporary files (`*.tmp`)

See [docs/REPOSITORY_STRUCTURE.md](docs/REPOSITORY_STRUCTURE.md) for complete details.

#### Maintenance Scripts

Check organization:
```bash
./scripts/utilities/check-organization.sh
```

Auto-archive progress docs:
```bash
./scripts/utilities/archive-progress-docs.sh
```

#### Directory Structure

```
darwin/
├── backend/
│   ├── kec_unified_api/
│   │   ├── app/
│   │   │   ├── plugins/
│   │   │   │   ├── chemistry/
│   │   │   │   │   └── services/
│   │   │   │   │       └── pbpk/  # PBPK module
│   │   │   │   └── drug_repurposing/  # New modules
│   │   │   ├── core/
│   │   │   ├── services/
│   │   │   └── routers/
│   │   ├── tests/
│   │   ├── scripts/
│   │   └── docs/
```

---

## Testing

### Running Tests

```bash
# All tests
pytest

# Specific module
pytest tests/test_pbpk.py

# With coverage
pytest --cov=app --cov-report=html

# Integration tests
pytest tests/integration/
```

### Writing Tests

- Place tests in `tests/` directory
- Mirror source structure: `app/plugins/pbpk/` → `tests/plugins/pbpk/`
- Use descriptive names: `test_pbpk_simulator_calculates_correct_cmax()`
- Include docstrings
- Use fixtures for common setup

```python
import pytest
from app.plugins.chemistry.services.pbpk import PBPKSimulator

def test_pbpk_simulator_calculates_correct_cmax():
    """Test that PBPK simulator correctly calculates Cmax."""
    simulator = PBPKSimulator(compartment_model="two_compartment")
    result = simulator.simulate(dose=100, route="oral")
    
    assert result["pk_parameters"]["cmax"] > 0
    assert result["pk_parameters"]["cmax"] < 1000
```

### Test Coverage

- Aim for >80% code coverage
- Critical modules (PBPK, memory) require >90%
- All new features must include tests

---

## Documentation

### Code Documentation

- **Python**: Google-style docstrings
- **R**: roxygen2 comments
- **Markdown**: For guides and README files

### User Documentation

Located in `docs/`:
- `architecture/`: System design documents
- `guides/`: User and developer guides
- `api/`: API documentation
- `deployment/`: Deployment guides

### Updating Documentation

- Update relevant docs when changing functionality
- Add examples for new features
- Keep README files current
- Update CHANGELOG.md

---

## Questions?

- Open an issue for bugs or feature requests
- Join discussions in GitHub Discussions
- Contact: Dr. Demetrios Chiuratto Agourakis (agourakis@kec.research)

---

**Thank you for contributing to DARWIN!** 🚀

**Author:** Dr. Demetrios Chiuratto Agourakis  
**Institution:** KEC Research  
**License:** MIT
