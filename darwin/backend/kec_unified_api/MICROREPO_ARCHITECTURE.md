# DARWIN MICROREPO ARCHITECTURE
**Modular Plugin System with Independent Git Repositories**

**Data:** 19 de outubro de 2025  
**Architecture:** Microservices + Monorepo Hybrid  
**Status:** Design & Migration Plan

---

## 🎯 VISÃO GERAL

Transformar o DARWIN em uma **arquitetura modular** com:
- **Core**: Repositório central (engine, APIs, infraestrutura)
- **Plugins**: Repositórios independentes (PBPK, Drug Repurposing, etc.)
- **Git Submodules** ou **Git Subtree** para integração
- **Independent versioning** (semantic versioning por plugin)
- **Independent CI/CD** pipelines
- **Plugin marketplace** (futuro)

---

## 🏗️ ESTRUTURA PROPOSTA

### **Repository Structure:**

```
┌─────────────────────────────────────────────────────────────┐
│                    DARWIN ECOSYSTEM                          │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
         ┌──────▼──────┐            ┌──────▼──────────────┐
         │  CORE REPO  │            │   PLUGINS (N)       │
         │  (Main)     │            │   (Independent)     │
         └─────────────┘            └─────────────────────┘
                │                            │
                │                   ┌────────┼────────┬────────┬────────┐
                │                   │        │        │        │        │
         ┌──────▼──────┐    ┌──────▼──┐ ┌──▼──┐ ┌──▼──┐ ┌──▼──┐ ┌──▼──┐
         │   FastAPI   │    │  PBPK   │ │ Drug │ │ KEC  │ │ Bio  │ │ ... │
         │   Backend   │    │ Plugin  │ │Repos │ │Plugin│ │Plugin│ │     │
         │   Core      │    │         │ │Plugin│ │      │ │      │ │     │
         └─────────────┘    └─────────┘ └──────┘ └──────┘ └──────┘ └─────┘
```

---

## 📦 REPOSITÓRIOS INDEPENDENTES

### **1. darwin-core** (Main Repository)
**URL:** `github.com/darwin-ai/darwin-core`  
**Purpose:** Core engine, APIs, infrastructure  
**Version:** 2.0.0

**Contents:**
```
darwin-core/
├── src/
│   ├── api/              # FastAPI routers, endpoints
│   ├── core/             # Core engine, orchestrator
│   ├── services/         # Shared services (AI, memory, etc.)
│   ├── models/           # Data models, schemas
│   └── utils/            # Common utilities
│
├── config/               # Configuration files
├── docker/               # Docker setup
├── docs/                 # Core documentation
├── tests/                # Core tests
│
├── plugins/              # Plugin system (empty, populated by submodules)
│   ├── .gitkeep
│   └── README.md         # Plugin installation guide
│
├── requirements.txt      # Core dependencies
├── setup.py              # Core installation
├── pyproject.toml        # Modern Python packaging
├── .gitmodules           # Git submodules config
└── README.md
```

**Key Features:**
- Plugin discovery system
- Plugin lifecycle management (load, init, activate, deactivate)
- Plugin dependency resolution
- Plugin versioning & compatibility checks
- Unified API gateway
- Authentication & authorization
- Logging & monitoring
- Database migrations

---

### **2. darwin-plugin-pbpk** (Independent Plugin)
**URL:** `github.com/darwin-ai/darwin-plugin-pbpk`  
**Purpose:** PBPK simulation, validation, optimization  
**Version:** 1.5.0 (80.6% success rate)

**Contents:**
```
darwin-plugin-pbpk/
├── pbpk/
│   ├── core/             # PBPK simulators
│   ├── bayesian/         # Bayesian PBPK
│   ├── spatial/          # Spatial PBPK (PDE)
│   ├── tumor/            # Tumor PK
│   ├── validation/       # Validation metrics
│   ├── r_bridge/         # R integration
│   └── ml/               # ML models (GNN, etc.)
│
├── scripts/              # R scripts
│   ├── pbpk_r_ultimate_90plus.R
│   └── ...
│
├── data/                 # Validation datasets (62 drugs)
├── models/               # Trained ML models
├── docs/                 # Plugin documentation
├── tests/                # Plugin-specific tests
│
├── plugin.yaml           # Plugin metadata
├── requirements.txt      # Plugin dependencies
├── setup.py
└── README.md
```

**plugin.yaml:**
```yaml
name: darwin-plugin-pbpk
version: 1.5.0
darwin_core_version: ">=2.0.0"
author: Dr. Demetrios Chiuratto Agourakis
license: MIT
description: >
  World-class PBPK system with 80.6% success rate,
  toxicology integration, and population PK.

entry_point: pbpk.plugin:PBPKPlugin
api_routes:
  - path: /api/v1/pbpk
    router: pbpk.api.routes:router

dependencies:
  python:
    - torch>=2.0.0
    - rdkit-pypi>=2022.9.5
    - rpy2>=3.5.0
  r:
    - optimx
    - jsonlite

datasets:
  - name: tdc_toxicology
    path: /mnt/f/datasets/pbpk/tdc/
  - name: validation_drugs
    path: data/validation_drugs_62.json

models:
  - name: gnn_kp_predictor
    path: models/gnn_kp.pt
    
features:
  - name: simulate
    description: Run PBPK simulation
  - name: validate
    description: Validate against literature
  - name: optimize_dose
    description: Optimize dosing regimen
  - name: population_pk
    description: Generate virtual population
```

---

### **3. darwin-plugin-drug-repurposing** (Independent Plugin)
**URL:** `github.com/darwin-ai/darwin-plugin-drug-repurposing`  
**Purpose:** Network-based drug repurposing  
**Version:** 0.1.0-alpha

**Contents:**
```
darwin-plugin-drug-repurposing/
├── repurposing/
│   ├── core/             # Core engine
│   ├── networks/         # Network medicine (GNN)
│   ├── ml/               # ML models
│   ├── signature/        # LINCS L1000
│   ├── pbpk_integration/ # PBPK dose optimization
│   ├── omics/            # Multi-omics
│   ├── rwe/              # Real-world evidence
│   └── validation/       # Scoring & prioritization
│
├── data/                 # Datasets (DrugBank, etc.)
├── models/               # Trained models
├── docs/
├── tests/
│
├── plugin.yaml
├── requirements.txt
└── README.md
```

**plugin.yaml:**
```yaml
name: darwin-plugin-drug-repurposing
version: 0.1.0-alpha
darwin_core_version: ">=2.0.0"
dependencies:
  plugins:
    - darwin-plugin-pbpk>=1.5.0  # Requires PBPK plugin!
  python:
    - torch-geometric>=2.4.0
    - neo4j>=5.0.0
    - networkx>=3.0.0
```

---

### **4. darwin-plugin-kec** (Independent Plugin)
**URL:** `github.com/darwin-ai/darwin-plugin-kec`  
**Purpose:** KEC metrics, scaffold optimization  
**Version:** 1.0.0

---

### **5. darwin-plugin-biomaterials** (Independent Plugin)
**URL:** `github.com/darwin-ai/darwin-plugin-biomaterials`  
**Purpose:** Biomaterials catalog, properties  
**Version:** 1.0.0

---

## 🔧 PLUGIN SYSTEM ARCHITECTURE

### **Plugin Interface (Base Class):**

```python
# darwin-core/src/core/plugin.py

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import yaml

@dataclass
class PluginMetadata:
    name: str
    version: str
    darwin_core_version: str
    author: str
    license: str
    description: str
    entry_point: str
    api_routes: List[Dict[str, Any]]
    dependencies: Dict[str, Any]

class BasePlugin(ABC):
    """Base class for all DARWIN plugins"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.metadata = self._load_metadata()
        self._initialized = False
    
    def _load_metadata(self) -> PluginMetadata:
        """Load plugin.yaml"""
        with open(self.plugin_path / "plugin.yaml") as f:
            data = yaml.safe_load(f)
        return PluginMetadata(**data)
    
    @abstractmethod
    def initialize(self):
        """Initialize plugin resources"""
        pass
    
    @abstractmethod
    def shutdown(self):
        """Cleanup plugin resources"""
        pass
    
    @abstractmethod
    def health_check(self) -> bool:
        """Check if plugin is healthy"""
        pass
    
    def get_routes(self):
        """Return FastAPI routes"""
        return []
    
    def get_capabilities(self) -> List[str]:
        """Return list of capabilities"""
        return []
```

### **Plugin Manager:**

```python
# darwin-core/src/core/plugin_manager.py

class PluginManager:
    """Manages plugin lifecycle"""
    
    def __init__(self):
        self.plugins: Dict[str, BasePlugin] = {}
        self.plugin_paths = Path("plugins")
    
    def discover_plugins(self):
        """Auto-discover plugins in plugins/ directory"""
        for plugin_dir in self.plugin_paths.iterdir():
            if (plugin_dir / "plugin.yaml").exists():
                self.load_plugin(plugin_dir)
    
    def load_plugin(self, plugin_path: Path):
        """Load a plugin"""
        # 1. Load plugin.yaml
        # 2. Check dependencies
        # 3. Import entry point
        # 4. Initialize plugin
        # 5. Register routes
        pass
    
    def check_dependencies(self, plugin: BasePlugin) -> bool:
        """Check if plugin dependencies are satisfied"""
        # Check darwin_core_version
        # Check required plugins
        # Check Python packages
        pass
    
    def enable_plugin(self, plugin_name: str):
        """Enable a plugin"""
        pass
    
    def disable_plugin(self, plugin_name: str):
        """Disable a plugin"""
        pass
```

---

## 🔄 INTEGRATION STRATEGIES

### **Option A: Git Submodules** (Recommended)
**Pros:**
- ✅ Clean separation
- ✅ Independent versioning
- ✅ Each plugin has its own git history
- ✅ Easy to add/remove plugins
- ✅ Standard Git feature

**Cons:**
- ⚠️ Requires `git submodule update` after clone
- ⚠️ Slightly more complex for contributors

**Setup:**
```bash
# In darwin-core repo
cd darwin-core

# Add PBPK plugin
git submodule add git@github.com:darwin-ai/darwin-plugin-pbpk.git plugins/pbpk
git submodule add git@github.com:darwin-ai/darwin-plugin-drug-repurposing.git plugins/drug_repurposing

# Commit
git commit -m "Add plugins as submodules"

# Clone with submodules (users)
git clone --recursive git@github.com:darwin-ai/darwin-core.git

# Or update existing clone
git submodule update --init --recursive
```

---

### **Option B: Git Subtree**
**Pros:**
- ✅ Plugins included in main repo
- ✅ Simpler for end users
- ✅ No `submodule update` needed

**Cons:**
- ⚠️ Plugin changes mixed with core history
- ⚠️ More complex for maintainers

---

### **Option C: Package Manager (pip/poetry)**
**Pros:**
- ✅ Standard Python packaging
- ✅ Version constraints (requirements.txt)
- ✅ PyPI publication

**Cons:**
- ⚠️ Requires publishing to PyPI
- ⚠️ Less flexible during development

**Installation:**
```bash
# Install core
pip install darwin-core

# Install plugins
pip install darwin-plugin-pbpk
pip install darwin-plugin-drug-repurposing
```

---

## 🚀 MIGRATION PLAN

### **Phase 1: Core Extraction (Week 1)**
1. Create `darwin-core` repository
2. Extract core functionality:
   - FastAPI app structure
   - Plugin system
   - Shared services (AI, memory, etc.)
   - Database models
3. Setup CI/CD for core
4. Documentation

### **Phase 2: Plugin Extraction (Week 2-3)**
For each plugin:
1. Create independent repository (`darwin-plugin-{name}`)
2. Extract plugin code from monorepo
3. Create `plugin.yaml` metadata
4. Setup plugin-specific CI/CD
5. Write plugin documentation
6. Add as git submodule to core

**Priority Order:**
1. ✅ **darwin-plugin-pbpk** (already complete, high value)
2. 🚧 **darwin-plugin-drug-repurposing** (in development)
3. ⏳ **darwin-plugin-kec**
4. ⏳ **darwin-plugin-biomaterials**

### **Phase 3: Integration & Testing (Week 4)**
1. Test plugin discovery
2. Test plugin loading
3. Test inter-plugin dependencies (repurposing → pbpk)
4. Integration tests
5. Documentation updates

### **Phase 4: CI/CD & Automation (Week 5)**
1. GitHub Actions for each repo
2. Automated testing
3. Version compatibility checks
4. Automated releases
5. Docker images per plugin

---

## 📋 VERSIONING STRATEGY

### **Semantic Versioning (SemVer):**
- **Core:** `MAJOR.MINOR.PATCH` (e.g., 2.0.0)
- **Plugins:** Independent versions (e.g., PBPK 1.5.0, Repurposing 0.1.0)

### **Compatibility Matrix:**
```yaml
# darwin-core 2.0.0 compatible with:
plugins:
  darwin-plugin-pbpk: ">=1.5.0,<2.0.0"
  darwin-plugin-drug-repurposing: ">=0.1.0,<1.0.0"
  darwin-plugin-kec: ">=1.0.0,<2.0.0"
```

### **Breaking Changes:**
- Core MAJOR version bump → plugins may need updates
- Plugin MAJOR version bump → backward incompatible

---

## 🔐 ACCESS CONTROL

### **Repository Visibility:**
- **darwin-core**: Public (open-source)
- **darwin-plugin-pbpk**: Public (open-source)
- **darwin-plugin-drug-repurposing**: Public (open-source)
- **darwin-plugin-proprietary**: Private (for commercial plugins)

### **Plugin Marketplace (Future):**
```
darwin plugin search
darwin plugin install pbpk
darwin plugin install drug-repurposing --version 0.2.0
darwin plugin list
darwin plugin update pbpk
```

---

## 🎯 BENEFITS

### **For Developers:**
1. ✅ **Modular development**: Work on plugins independently
2. ✅ **Clear boundaries**: Plugin scope well-defined
3. ✅ **Independent testing**: CI/CD per plugin
4. ✅ **Easier contribution**: Contributors focus on specific plugins
5. ✅ **Parallel development**: Multiple teams work simultaneously

### **For Users:**
1. ✅ **Lightweight installation**: Install only needed plugins
2. ✅ **Easy updates**: Update plugins independently
3. ✅ **Custom configurations**: Mix & match plugins
4. ✅ **Performance**: Load only required functionality
5. ✅ **Transparent dependencies**: Clear plugin requirements

### **For Project:**
1. ✅ **Scalability**: Easy to add new plugins
2. ✅ **Maintainability**: Isolated codebases
3. ✅ **Quality**: Focused testing per plugin
4. ✅ **Documentation**: Plugin-specific docs
5. ✅ **Community**: Plugin ecosystem

---

## 📊 EXAMPLE: User Workflow

### **Researcher using PBPK only:**
```bash
# Clone core
git clone --recursive https://github.com/darwin-ai/darwin-core.git
cd darwin-core

# Core already includes pbpk submodule
python setup.py install

# Or via pip
pip install darwin-core darwin-plugin-pbpk

# Run
darwin-core start --plugins pbpk
```

### **Pharma company using Full Suite:**
```bash
# Clone with all plugins
git clone --recursive https://github.com/darwin-ai/darwin-core.git

# Install all
pip install darwin-core[all]  # Installs all official plugins

# Run
darwin-core start --plugins pbpk,drug-repurposing,kec
```

### **Plugin Developer:**
```bash
# Fork plugin repo
git clone https://github.com/YOU/darwin-plugin-pbpk.git

# Develop
cd darwin-plugin-pbpk
python -m pytest tests/

# Submit PR to darwin-plugin-pbpk
```

---

## 🛠️ IMPLEMENTATION CHECKLIST

### **Core Repository:**
- [ ] Create `darwin-core` GitHub repo
- [ ] Extract core code
- [ ] Implement `BasePlugin` class
- [ ] Implement `PluginManager`
- [ ] Setup plugin discovery
- [ ] Write core documentation
- [ ] Setup CI/CD (GitHub Actions)
- [ ] Create Docker image

### **PBPK Plugin:**
- [ ] Create `darwin-plugin-pbpk` GitHub repo
- [ ] Extract PBPK code
- [ ] Create `plugin.yaml`
- [ ] Implement `PBPKPlugin(BasePlugin)`
- [ ] Write plugin documentation
- [ ] Setup CI/CD
- [ ] Add as submodule to core
- [ ] Publish to PyPI

### **Drug Repurposing Plugin:**
- [ ] Create `darwin-plugin-drug-repurposing` GitHub repo
- [ ] Develop plugin code (14-week sprint)
- [ ] Create `plugin.yaml`
- [ ] Implement `DrugRepurposingPlugin(BasePlugin)`
- [ ] Document inter-plugin dependency (pbpk)
- [ ] Setup CI/CD
- [ ] Add as submodule to core

---

## 🎓 REFERENCES & INSPIRATION

### **Similar Architectures:**
1. **Kubernetes** - Plugin-based container orchestration
2. **VSCode** - Extension marketplace
3. **WordPress** - Plugin ecosystem
4. **Jenkins** - Plugin architecture
5. **Grafana** - Datasource & panel plugins

### **Tools & Libraries:**
- **pluggy** (pytest's plugin system)
- **stevedore** (OpenStack's plugin manager)
- **python-poetry** (dependency management)

---

## ✅ DECISION NEEDED

**Qual estratégia de integração prefere?**

**A) Git Submodules** (Recomendado)
- Standard, clean, independent repos
- Requires `git submodule update`

**B) Git Subtree**
- Simpler for users, mais complexo para maintainers

**C) Package Manager (pip)**
- Most standard for Python, requires PyPI

**D) Hybrid** (Submodules + pip)
- Development: submodules
- Production: pip install

---

**Minha recomendação: D) HYBRID** 🎯
- Desenvolvimento: Git submodules
- Produção: PyPI packages
- Best of both worlds!

**Quer que eu comece a implementação?** 🚀

