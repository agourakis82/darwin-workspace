# DARWIN Microrepo File Inventory
**Mapping files from monorepo to microrepos**

---

## 🎯 DARWIN-CORE (Main Repository)

### **Core Application Files**
```
darwin/backend/kec_unified_api/
├── app/
│   ├── main.py                     → darwin-core/src/main.py
│   ├── config.py                   → darwin-core/src/config.py
│   │
│   ├── api/                        → darwin-core/src/api/
│   │   ├── __init__.py
│   │   ├── deps.py
│   │   └── routes/
│   │       ├── health.py           # Core routes only
│   │       └── admin.py
│   │
│   ├── core/                       → darwin-core/src/core/
│   │   ├── __init__.py
│   │   ├── plugin_system.py        ⭐ ALREADY IMPLEMENTED
│   │   ├── config.py
│   │   ├── security.py
│   │   └── logging.py
│   │
│   ├── models/                     → darwin-core/src/models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   └── common.py               # Shared models only
│   │
│   └── services/                   → darwin-core/src/services/
│       ├── __init__.py
│       ├── ai/                     # Shared AI services
│       ├── memory/                 # Shared memory/DB
│       └── cache/                  # Shared cache
```

### **Infrastructure & Config**
```
darwin/backend/kec_unified_api/
├── requirements.txt                → darwin-core/requirements.txt (core deps only)
├── pyproject.toml                  → darwin-core/pyproject.toml
├── setup.py                        → darwin-core/setup.py
│
├── docker/                         → darwin-core/docker/
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── .github/workflows/              → darwin-core/.github/workflows/
│   └── ci.yml                      # Core CI/CD
│
└── tests/                          → darwin-core/tests/
    └── core/                       # Core tests only
```

### **Documentation**
```
docs/
├── README.md                       → darwin-core/README.md
├── ARCHITECTURE.md                 → darwin-core/docs/ARCHITECTURE.md
├── MICROREPO_ARCHITECTURE.md       → darwin-core/docs/MICROREPO_ARCHITECTURE.md
└── PLUGIN_DEVELOPMENT_GUIDE.md     → darwin-core/docs/PLUGIN_DEVELOPMENT_GUIDE.md
```

---

## 🧪 DARWIN-PLUGIN-PBPK

### **PBPK Core Code**
```
darwin/backend/kec_unified_api/
└── app/
    └── pbpk/                       → darwin-plugin-pbpk/pbpk/
        ├── __init__.py
        ├── plugin.py               NEW: PBPKPlugin(BasePlugin)
        │
        ├── core/
        │   ├── simulator.py
        │   ├── fourteen_compartment.py
        │   └── absorption.py
        │
        ├── bayesian/
        │   ├── bayesian_pbpk.py
        │   └── mcmc.py
        │
        ├── spatial/
        │   ├── spatial_pbpk.py
        │   └── pde_solver.py
        │
        ├── tumor/
        │   └── tumor_pk.py
        │
        ├── validation/
        │   ├── validator.py
        │   ├── metrics.py
        │   └── literature_comparison.py
        │
        ├── ml/
        │   ├── gnn_kp_predictor.py
        │   └── neural_ode.py
        │
        └── r_bridge/
            └── r_optimization.py
```

### **R Scripts**
```
darwin/backend/kec_unified_api/
└── scripts/
    └── r/                          → darwin-plugin-pbpk/scripts/
        ├── pbpk_r_ultimate_90plus.R
        ├── optimization.R
        └── bayesian_pbpk.R
```

### **Validation Data**
```
darwin/backend/kec_unified_api/
└── data/
    └── pbpk/                       → darwin-plugin-pbpk/data/
        ├── validation_drugs_62.json
        ├── tdc_adme/
        └── clinical_pk/
```

### **ML Models**
```
darwin/backend/kec_unified_api/
└── models/
    └── pbpk/                       → darwin-plugin-pbpk/models/
        ├── gnn_kp.pt
        └── neural_ode.pt
```

### **Plugin Metadata**
```
NEW FILES:
darwin-plugin-pbpk/
├── plugin.yaml                     NEW: Plugin metadata
├── requirements.txt                # PBPK-specific deps
├── setup.py
└── README.md
```

### **Tests**
```
tests/unit/pbpk/                    → darwin-plugin-pbpk/tests/
tests/integration/pbpk/             → darwin-plugin-pbpk/tests/integration/
```

---

## 💊 DARWIN-PLUGIN-DRUG-REPURPOSING

### **Drug Repurposing Code**
```
darwin/backend/kec_unified_api/
└── app/
    └── drug_repurposing/           → darwin-plugin-drug-repurposing/repurposing/
        ├── __init__.py
        ├── plugin.py               NEW: DrugRepurposingPlugin(BasePlugin)
        │
        ├── core/
        │   └── engine.py
        │
        ├── networks/
        │   ├── gnn.py
        │   ├── proximity.py
        │   └── network_medicine.py
        │
        ├── ml/
        │   ├── dti_predictor.py
        │   └── ensemble.py
        │
        ├── signature/
        │   └── lincs_l1000.py
        │
        ├── pbpk_integration/       ⭐ Depends on PBPK plugin
        │   └── dose_optimization.py
        │
        ├── omics/
        │   └── multi_omics.py
        │
        ├── rwe/
        │   └── real_world_evidence.py
        │
        └── validation/
            └── scoring.py
```

### **Plugin Metadata**
```
NEW FILES:
darwin-plugin-drug-repurposing/
├── plugin.yaml                     NEW: With PBPK dependency
│   dependencies:
│     plugins:
│       - darwin-plugin-pbpk>=1.5.0
├── requirements.txt
├── setup.py
└── README.md
```

---

## 📐 DARWIN-PLUGIN-KEC

### **KEC Code**
```
darwin/backend/kec_unified_api/
└── app/
    └── kec/                        → darwin-plugin-kec/kec/
        ├── __init__.py
        ├── plugin.py               NEW: KECPlugin(BasePlugin)
        ├── calculator.py
        ├── algorithms_v2.py
        ├── microct_processor.py
        └── percolation_analyzer.py
```

### **Plugin Metadata**
```
NEW FILES:
darwin-plugin-kec/
├── plugin.yaml
├── requirements.txt
└── README.md
```

---

## 🧬 DARWIN-PLUGIN-BIOMATERIALS

### **Biomaterials Code**
```
darwin/plugins/biomaterials/        → darwin-plugin-biomaterials/biomaterials/
├── __init__.py
├── plugin.py                       NEW: BiomaterialsPlugin(BasePlugin)
├── catalog/
│   └── materials_catalog.py
├── properties/
│   └── material_properties.py
└── scoring/
    └── scaffold_scoring.py
```

### **Plugin Metadata**
```
NEW FILES:
darwin-plugin-biomaterials/
├── plugin.yaml
├── requirements.txt
└── README.md
```

---

## 📦 DEPENDENCIES MAPPING

### **Core Dependencies (requirements.txt)**
```
# Core only (no plugin-specific)
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
pydantic>=2.0.0
python-multipart>=0.0.6
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
pyyaml>=6.0
```

### **PBPK Plugin Dependencies**
```
torch>=2.0.0
rdkit-pypi>=2022.9.5
rpy2>=3.5.0
scipy>=1.11.0
numpy>=1.24.0
pandas>=2.0.0
scikit-learn>=1.3.0
torch-geometric>=2.4.0
```

### **Drug Repurposing Plugin Dependencies**
```
torch-geometric>=2.4.0
neo4j>=5.0.0
networkx>=3.0.0
pyvis>=0.3.0
+ darwin-plugin-pbpk>=1.5.0  # Plugin dependency!
```

---

## 🔄 FILE MOVEMENT COMMANDS

### **Step 1: Extract Core**
```bash
# Create darwin-core repository structure
mkdir -p darwin-core/src/{api,core,models,services}
mkdir -p darwin-core/{docker,docs,tests}

# Copy core files
cp -r darwin/backend/kec_unified_api/app/main.py darwin-core/src/
cp -r darwin/backend/kec_unified_api/app/core/* darwin-core/src/core/
cp -r darwin/backend/kec_unified_api/app/api/routes/health.py darwin-core/src/api/
# ... etc
```

### **Step 2: Extract PBPK Plugin**
```bash
# Create darwin-plugin-pbpk repository structure
mkdir -p darwin-plugin-pbpk/pbpk/{core,bayesian,spatial,validation}
mkdir -p darwin-plugin-pbpk/{scripts,data,models,tests}

# Copy PBPK files
cp -r darwin/backend/kec_unified_api/app/pbpk/* darwin-plugin-pbpk/pbpk/
# ... etc
```

---

## 📊 FILE COUNT ESTIMATION

| Repository | Files | LOC (approx) |
|-----------|-------|--------------|
| darwin-core | ~50 | ~5,000 |
| darwin-plugin-pbpk | ~80 | ~15,000 |
| darwin-plugin-drug-repurposing | ~60 | ~10,000 |
| darwin-plugin-kec | ~20 | ~3,000 |
| darwin-plugin-biomaterials | ~30 | ~5,000 |

**Total:** ~240 files, ~38,000 LOC

---

## ✅ VALIDATION CHECKLIST

After extraction, verify:

### **Core Repository**
- [ ] FastAPI app starts without plugins
- [ ] Plugin discovery works
- [ ] Health check endpoint responds
- [ ] Admin routes work
- [ ] CI/CD passes

### **PBPK Plugin**
- [ ] Plugin loads in darwin-core
- [ ] All PBPK endpoints accessible
- [ ] Validation tests pass (80.6% success)
- [ ] R scripts work
- [ ] ML models load

### **Drug Repurposing Plugin**
- [ ] Plugin loads after PBPK
- [ ] Dependency on PBPK resolved
- [ ] Inter-plugin calls work
- [ ] Network medicine modules work

---

**Status:** 📋 Inventory Complete - Ready for Extraction  
**Next:** Start Week 1 - Core Extraction

