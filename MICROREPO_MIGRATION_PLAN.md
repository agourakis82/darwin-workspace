# DARWIN Microrepo Migration - Implementation Plan
**Start Date:** October 23, 2025  
**Timeline:** 5 weeks  
**Strategy:** Hybrid (Git Submodules + PyPI)

---

## 🎯 CURRENT STATUS

✅ **Repository cleaned and organized** (262MB, from 18GB)  
✅ **Plugin system implemented** (`app/core/plugin_system.py`)  
✅ **Documentation complete** (MICROREPO_ARCHITECTURE.md, MICROREPO_EXECUTIVE_SUMMARY.md)  
🚀 **Ready to start migration!**

---

## 📅 WEEK-BY-WEEK PLAN

### **WEEK 1: Core Extraction** (Oct 23-29, 2025)

#### Day 1-2: Repository Setup
- [x] Create `MICROREPO_MIGRATION_PLAN.md`
- [ ] Create new GitHub repository: `darwin-core`
- [ ] Setup repository structure
- [ ] Configure GitHub Actions CI/CD

#### Day 3-4: Core Code Extraction
- [ ] Extract core FastAPI application
  - [ ] `app/main.py`
  - [ ] `app/api/` (core routes)
  - [ ] `app/core/` (all core modules)
  - [ ] `app/models/` (shared models)
  - [ ] `app/services/` (shared services)
- [ ] Extract plugin system
  - [ ] `app/core/plugin_system.py`
  - [ ] `app/plugins/base.py`
  - [ ] `app/plugins/__init__.py`
- [ ] Create `plugins/` directory (empty, for submodules)

#### Day 5: Documentation & Testing
- [ ] Setup pytest for core tests
- [ ] Write core documentation
- [ ] Test plugin discovery mechanism
- [ ] Create Docker setup for core

**Deliverable:** `darwin-core` repository with core functionality

---

### **WEEK 2: PBPK Plugin Extraction** (Oct 30 - Nov 5, 2025)

#### Day 1-2: Repository Setup
- [ ] Create new GitHub repository: `darwin-plugin-pbpk`
- [ ] Setup plugin structure:
  ```
  darwin-plugin-pbpk/
  ├── pbpk/
  │   ├── __init__.py
  │   ├── plugin.py        # PBPKPlugin(BasePlugin)
  │   ├── core/            # PBPK simulators
  │   ├── bayesian/
  │   ├── spatial/
  │   ├── validation/
  │   └── ml/
  ├── plugin.yaml
  ├── requirements.txt
  ├── setup.py
  └── README.md
  ```

#### Day 3: Code Extraction
- [ ] Extract PBPK code from current monorepo:
  - [ ] All PBPK modules
  - [ ] R scripts (`pbpk_r_ultimate_90plus.R`)
  - [ ] Validation data (62 drugs)
  - [ ] ML models (GNN Kp predictor)
  - [ ] Tests

#### Day 4: Plugin Integration
- [ ] Create `plugin.yaml` with metadata
- [ ] Implement `PBPKPlugin(BasePlugin)` class
- [ ] Define API routes
- [ ] Write plugin documentation

#### Day 5: Testing & CI/CD
- [ ] Setup GitHub Actions for PBPK plugin
- [ ] Run validation tests (80.6% success rate)
- [ ] Add as git submodule to darwin-core:
  ```bash
  cd darwin-core
  git submodule add git@github.com:agourakis82/darwin-plugin-pbpk.git plugins/pbpk
  ```
- [ ] Publish to PyPI (optional)

**Deliverable:** `darwin-plugin-pbpk` repository, integrated with darwin-core

---

### **WEEK 3: Drug Repurposing Plugin** (Nov 6-12, 2025)

#### Day 1-2: Repository Setup
- [ ] Create new GitHub repository: `darwin-plugin-drug-repurposing`
- [ ] Setup plugin structure (similar to PBPK)
- [ ] Create `plugin.yaml` with PBPK dependency:
  ```yaml
  dependencies:
    plugins:
      - darwin-plugin-pbpk>=1.5.0
  ```

#### Day 3-4: Code Organization
- [ ] Organize existing drug repurposing code
- [ ] Implement `DrugRepurposingPlugin(BasePlugin)`
- [ ] Setup inter-plugin communication with PBPK
- [ ] Document plugin dependency

#### Day 5: Integration
- [ ] Add as submodule to darwin-core
- [ ] Test plugin loading with dependency resolution
- [ ] Continue development (currently Sprint 1/14)

**Deliverable:** `darwin-plugin-drug-repurposing` repository (alpha)

---

### **WEEK 4: Additional Plugins** (Nov 13-19, 2025)

#### KEC Plugin
- [ ] Create `darwin-plugin-kec` repository
- [ ] Extract KEC calculation code
- [ ] Create plugin structure
- [ ] Add as submodule

#### Biomaterials Plugin
- [ ] Create `darwin-plugin-biomaterials` repository
- [ ] Extract biomaterials catalog
- [ ] Create plugin structure
- [ ] Add as submodule

#### Other Plugins (as needed)
- [ ] Identify other modular components
- [ ] Extract and create plugin repos

**Deliverable:** Multiple plugin repositories integrated

---

### **WEEK 5: Integration, Testing & Release** (Nov 20-26, 2025)

#### Day 1-2: Integration Testing
- [ ] Test plugin discovery across all plugins
- [ ] Test plugin loading order (dependency resolution)
- [ ] Test inter-plugin communication (repurposing → pbpk)
- [ ] Test plugin activation/deactivation
- [ ] Test plugin health checks

#### Day 3: Docker & Deployment
- [ ] Create Docker images per plugin
- [ ] Setup docker-compose with multiple plugins
- [ ] Test deployment scenarios:
  - Core only
  - Core + PBPK
  - Core + All plugins

#### Day 4: Documentation
- [ ] Update all documentation
- [ ] Create migration guide for users
- [ ] Write plugin development guide
- [ ] Update README files

#### Day 5: Release
- [ ] Release `darwin-core` v2.0.0
- [ ] Release `darwin-plugin-pbpk` v1.5.0
- [ ] Release other plugins
- [ ] Publish to PyPI
- [ ] Announcement & communication

**Deliverable:** Complete microrepo ecosystem ready for production

---

## 📦 REPOSITORY STRUCTURE (Final)

### **darwin-core** (Main)
```
darwin-core/
├── src/
│   ├── api/
│   ├── core/
│   │   ├── plugin_system.py  ⭐
│   │   ├── config.py
│   │   └── ...
│   ├── services/
│   └── models/
├── plugins/                    # Git submodules
│   ├── pbpk/                   # → darwin-plugin-pbpk
│   ├── drug_repurposing/       # → darwin-plugin-drug-repurposing
│   ├── kec/                    # → darwin-plugin-kec
│   └── biomaterials/           # → darwin-plugin-biomaterials
├── docker/
├── docs/
├── tests/
├── .gitmodules
├── requirements.txt
├── setup.py
├── pyproject.toml
└── README.md
```

### **darwin-plugin-pbpk** (Independent)
```
darwin-plugin-pbpk/
├── pbpk/
│   ├── plugin.py               # PBPKPlugin class
│   ├── core/
│   ├── bayesian/
│   ├── spatial/
│   └── validation/
├── scripts/                    # R scripts
├── data/                       # Validation datasets
├── models/                     # ML models
├── tests/
├── plugin.yaml                 ⭐
├── requirements.txt
└── README.md
```

---

## 🔄 GIT WORKFLOW

### **Development Workflow (Git Submodules)**

```bash
# 1. Clone darwin-core with all plugins
git clone --recursive git@github.com:agourakis82/darwin-core.git

# 2. Update all submodules
git submodule update --remote --merge

# 3. Work on a plugin
cd plugins/pbpk
git checkout -b feature/new-feature
# ... make changes ...
git commit -m "feat: add new feature"
git push origin feature/new-feature

# 4. Update core to reference new plugin version
cd ../..
git add plugins/pbpk
git commit -m "chore: update pbpk plugin version"
git push origin main
```

### **Production Workflow (PyPI)**

```bash
# Install core
pip install darwin-core

# Install specific plugins
pip install darwin-plugin-pbpk
pip install darwin-plugin-drug-repurposing

# Or install all
pip install darwin-core[all]

# Run DARWIN
darwin start --plugins pbpk,drug-repurposing
```

---

## 📊 VERSIONING STRATEGY

### **Semantic Versioning (SemVer)**
- **darwin-core**: `2.0.0` → Breaking changes from v1.x (plugin system)
- **darwin-plugin-pbpk**: `1.5.0` → Production-ready, 80.6% success rate
- **darwin-plugin-drug-repurposing**: `0.1.0-alpha` → In development
- **darwin-plugin-kec**: `1.0.0` → Stable
- **darwin-plugin-biomaterials**: `1.0.0` → Stable

### **Compatibility Matrix**
```yaml
# darwin-core 2.0.0 compatible with:
darwin-plugin-pbpk: ">=1.5.0,<2.0.0"
darwin-plugin-drug-repurposing: ">=0.1.0,<1.0.0"
darwin-plugin-kec: ">=1.0.0,<2.0.0"
darwin-plugin-biomaterials: ">=1.0.0,<2.0.0"
```

---

## ✅ SUCCESS CRITERIA

### **Week 1 (Core)**
- [ ] darwin-core repository created
- [ ] Core code extracted and working
- [ ] Plugin system functional
- [ ] CI/CD passing

### **Week 2 (PBPK)**
- [ ] darwin-plugin-pbpk repository created
- [ ] PBPK code extracted
- [ ] Plugin loads successfully in darwin-core
- [ ] Validation tests pass (80.6% success)

### **Week 3 (Drug Repurposing)**
- [ ] darwin-plugin-drug-repurposing repository created
- [ ] Plugin depends on PBPK correctly
- [ ] Inter-plugin communication working

### **Week 4 (Other Plugins)**
- [ ] At least 2 more plugins extracted
- [ ] All plugins load successfully

### **Week 5 (Release)**
- [ ] Integration tests pass
- [ ] Docker images built
- [ ] Documentation complete
- [ ] darwin-core v2.0.0 released
- [ ] PyPI packages published

---

## 🚨 RISKS & MITIGATION

### **Risk 1: Breaking Changes**
- **Mitigation**: Extensive testing, backward compatibility where possible

### **Risk 2: Plugin Dependencies**
- **Mitigation**: Clear dependency documentation, version constraints

### **Risk 3: CI/CD Complexity**
- **Mitigation**: Start simple, iterate

### **Risk 4: Migration Complexity**
- **Mitigation**: Week 5 dedicated to integration and testing

---

## 📞 NEXT IMMEDIATE STEPS

### **TODAY (Oct 23, 2025)**
1. ✅ Create this migration plan
2. [ ] Create `darwin-core` GitHub repository
3. [ ] Setup basic structure in darwin-core
4. [ ] Extract core FastAPI app

### **TOMORROW (Oct 24, 2025)**
1. [ ] Complete core extraction
2. [ ] Test plugin discovery
3. [ ] Setup CI/CD for darwin-core

---

## 📈 PROGRESS TRACKING

**Overall Progress:** 5% (Planning complete)

- **Week 1:** 0% - Core Extraction
- **Week 2:** 0% - PBPK Plugin
- **Week 3:** 0% - Drug Repurposing Plugin
- **Week 4:** 0% - Other Plugins
- **Week 5:** 0% - Integration & Release

---

**Last Updated:** October 23, 2025  
**Status:** 🚀 Migration Started  
**Current Phase:** Week 1 - Core Extraction

