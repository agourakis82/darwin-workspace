# DARWIN Plugins Directory

This directory contains DARWIN plugins as **Git submodules**.

---

## 📦 What are Plugins?

DARWIN plugins are **independent repositories** that extend the core functionality. Each plugin:

- Has its own repository
- Has independent versioning
- Can be developed/tested separately
- Can depend on other plugins
- Is loaded dynamically at runtime

---

## 🚀 Quick Start

### **Clone with All Plugins**

```bash
git clone --recursive git@github.com:agourakis82/darwin-core.git
```

### **Update Plugins**

```bash
# Update all plugins to latest
git submodule update --remote --merge

# Update specific plugin
cd plugins/pbpk
git pull origin main
cd ../..
git add plugins/pbpk
git commit -m "chore: update pbpk plugin"
```

---

## 🔌 Adding a Plugin

### **As a Submodule (Development)**

```bash
# Add new plugin
git submodule add git@github.com:agourakis82/darwin-plugin-NAME.git plugins/NAME

# Commit
git commit -m "feat: add NAME plugin"
```

### **Via pip (Production)**

```bash
# Install plugin from PyPI
pip install darwin-plugin-NAME

# Plugin will be auto-discovered in site-packages
```

---

## 📋 Available Plugins

### **Official Plugins**

| Plugin | Repository | Version | Status |
|--------|------------|---------|--------|
| **PBPK** | [darwin-plugin-pbpk](https://github.com/agourakis82/darwin-plugin-pbpk) | 1.5.0 | ✅ Production |
| **Drug Repurposing** | [darwin-plugin-drug-repurposing](https://github.com/agourakis82/darwin-plugin-drug-repurposing) | 0.1.0-alpha | 🚧 Development |
| **KEC** | [darwin-plugin-kec](https://github.com/agourakis82/darwin-plugin-kec) | 1.0.0 | ✅ Stable |
| **Biomaterials** | [darwin-plugin-biomaterials](https://github.com/agourakis82/darwin-plugin-biomaterials) | 1.0.0 | ✅ Stable |

### **Community Plugins**

Coming soon! Plugin marketplace in development.

---

## 🛠️ Plugin Structure

Each plugin follows this structure:

```
darwin-plugin-NAME/
├── NAME/
│   ├── __init__.py
│   ├── plugin.py          # Plugin class (inherits BasePlugin)
│   ├── routes.py          # FastAPI routes
│   └── ...
├── tests/
├── plugin.yaml            # Plugin metadata
├── requirements.txt
├── setup.py
└── README.md
```

---

## 📝 Plugin Metadata (plugin.yaml)

```yaml
name: darwin-plugin-pbpk
version: 1.5.0
darwin_core_version: ">=2.0.0,<3.0.0"
author: Dr. Demetrios Chiuratto Agourakis
license: MIT
description: World-class PBPK simulation system

entry_point: pbpk.plugin:PBPKPlugin

api_routes:
  - path: /api/v1/pbpk
    router: pbpk.routes:router

dependencies:
  python:
    - torch>=2.0.0
    - rdkit-pypi>=2022.9.5
  plugins:
    []  # No plugin dependencies

capabilities:
  - simulate_pbpk
  - validate_against_literature
  - optimize_dose
  - population_pk
```

---

## 🔗 Plugin Dependencies

### **Example: Drug Repurposing depends on PBPK**

```yaml
# darwin-plugin-drug-repurposing/plugin.yaml
dependencies:
  plugins:
    - darwin-plugin-pbpk>=1.5.0
```

DARWIN will:
1. Load PBPK first
2. Verify version compatibility
3. Then load Drug Repurposing

---

## 🧪 Testing Plugins

### **Test Individual Plugin**

```bash
cd plugins/pbpk
pytest tests/
```

### **Test All Plugins**

```bash
# From darwin-core root
pytest tests/ -m plugins
```

---

## 📖 Creating Your Own Plugin

See [Plugin Development Guide](../docs/PLUGIN_DEVELOPMENT_GUIDE.md) for detailed instructions.

### **Quick Template**

```python
# my_plugin/plugin.py
from darwin_core.plugin import BasePlugin

class MyPlugin(BasePlugin):
    def __init__(self, plugin_path, config=None):
        super().__init__(plugin_path, config)
    
    def initialize(self) -> bool:
        """Initialize plugin resources"""
        self._logger.info("MyPlugin initialized")
        return True
    
    def shutdown(self):
        """Cleanup plugin resources"""
        pass
    
    def health_check(self) -> bool:
        """Check plugin health"""
        return True
    
    def get_routes(self):
        """Return FastAPI routes"""
        from .routes import router
        return [("/api/v1/my-plugin", router)]
```

---

## 🚫 .gitignore

This directory is **mostly empty** in the repository. Plugins are:

- Added as **git submodules** (development)
- Or installed via **pip** (production)

The `.gitkeep` file ensures this directory exists.

---

## 📦 Plugin Discovery

DARWIN discovers plugins in multiple locations:

1. **Submodules:** `plugins/` directory
2. **PyPI packages:** `site-packages/darwin_plugin_*/`
3. **Local development:** Paths in `DARWIN_PLUGIN_PATH` env var

---

## 🔄 Workflow Examples

### **Developer Workflow**

```bash
# 1. Fork plugin repo
git clone https://github.com/YOU/darwin-plugin-pbpk.git

# 2. Make changes
cd darwin-plugin-pbpk
# ... edit code ...
pytest tests/

# 3. Commit & push
git commit -m "feat: add new feature"
git push origin feature/new-feature

# 4. Create PR to original repo
```

### **User Workflow**

```bash
# Install from PyPI
pip install darwin-core darwin-plugin-pbpk

# Run
darwin start --plugins pbpk
```

---

## ❓ FAQ

### **Q: Can I use plugins without cloning submodules?**
Yes! Install via pip: `pip install darwin-plugin-NAME`

### **Q: How do I update a plugin?**
```bash
# Via submodule
git submodule update --remote plugins/NAME

# Via pip
pip install --upgrade darwin-plugin-NAME
```

### **Q: Can plugins depend on each other?**
Yes! Declare dependencies in `plugin.yaml`. DARWIN handles loading order.

### **Q: Can I create private plugins?**
Yes! Create your own plugin repo (private or public). Add as submodule or install locally.

---

## 📞 Support

- **Documentation:** https://docs.darwin-ai.org/plugins
- **Issues:** https://github.com/agourakis82/darwin-core/issues
- **Discussions:** https://github.com/agourakis82/darwin-core/discussions

---

**Last Updated:** October 23, 2025

