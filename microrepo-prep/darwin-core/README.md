# DARWIN Core

**Modular AI Platform for Scientific Discovery**

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## 🎯 Overview

**DARWIN Core** is the central engine of the DARWIN AI ecosystem - a modular platform for scientific discovery through AI.

### **Key Features:**

✨ **Plugin Architecture** - Modular, extensible, VSCode-like plugin system  
🚀 **Fast API Backend** - High-performance REST API with automatic documentation  
🔌 **Dynamic Plugin Loading** - Discover and load plugins at runtime  
📦 **Independent Versioning** - Each plugin versioned independently  
🔐 **Enterprise Security** - JWT authentication, role-based access control  
📊 **Observability** - Built-in logging, monitoring, health checks

---

## 📦 Architecture

```
DARWIN Ecosystem
│
├── darwin-core (this repo)
│   ├── FastAPI backend
│   ├── Plugin system
│   ├── Shared services (AI, memory, DB)
│   └── API gateway
│
└── Plugins (independent repositories)
    ├── darwin-plugin-pbpk
    ├── darwin-plugin-drug-repurposing
    ├── darwin-plugin-kec
    └── darwin-plugin-biomaterials
```

---

## 🚀 Quick Start

### **Installation**

```bash
# Clone with plugins (development)
git clone --recursive git@github.com:agourakis82/darwin-core.git
cd darwin-core

# Or via pip (production)
pip install darwin-core
```

### **Run with Specific Plugins**

```bash
# Core only
darwin start

# Core + PBPK plugin
darwin start --plugins pbpk

# Core + Multiple plugins
darwin start --plugins pbpk,drug-repurposing,kec
```

### **Development Setup**

```bash
# Install dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run locally
uvicorn src.main:app --reload
```

---

## 🔌 Plugin System

### **Loading Plugins**

DARWIN automatically discovers plugins in the `plugins/` directory:

```python
from src.core.plugin_system import PluginManager

manager = PluginManager(plugin_root=Path("plugins"))
plugins = manager.discover_plugins()

# Load plugin
plugin = manager.load_plugin(plugins[0])

# Initialize
plugin.initialize()

# Get routes
routes = plugin.get_routes()
```

### **Available Plugins**

| Plugin | Description | Status | Version |
|--------|-------------|--------|---------|
| [darwin-plugin-pbpk](https://github.com/agourakis82/darwin-plugin-pbpk) | PBPK simulation & validation | ✅ Production | 1.5.0 |
| [darwin-plugin-drug-repurposing](https://github.com/agourakis82/darwin-plugin-drug-repurposing) | Network-based drug repurposing | 🚧 Alpha | 0.1.0 |
| [darwin-plugin-kec](https://github.com/agourakis82/darwin-plugin-kec) | KEC metrics & scaffold optimization | ✅ Stable | 1.0.0 |
| [darwin-plugin-biomaterials](https://github.com/agourakis82/darwin-plugin-biomaterials) | Biomaterials catalog & properties | ✅ Stable | 1.0.0 |

---

## 📚 Documentation

- **[Plugin Development Guide](docs/PLUGIN_DEVELOPMENT_GUIDE.md)** - Create your own plugin
- **[Architecture Overview](docs/ARCHITECTURE.md)** - System design
- **[API Reference](docs/API_REFERENCE.md)** - REST API documentation
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Production deployment

---

## 🛠️ Development

### **Project Structure**

```
darwin-core/
├── src/
│   ├── api/              # API routes
│   ├── core/             # Core engine
│   │   ├── plugin_system.py  # Plugin manager ⭐
│   │   ├── config.py
│   │   └── security.py
│   ├── models/           # Data models
│   └── services/         # Shared services
│       ├── ai/           # AI services
│       ├── memory/       # Memory/DB
│       └── cache/        # Caching
├── plugins/              # Git submodules (plugins)
│   ├── pbpk/             → darwin-plugin-pbpk
│   ├── drug_repurposing/ → darwin-plugin-drug-repurposing
│   └── ...
├── docker/               # Docker setup
├── docs/                 # Documentation
├── tests/                # Tests
└── .github/              # CI/CD
```

### **Adding a Plugin (Development)**

```bash
# Add as git submodule
git submodule add git@github.com:agourakis82/darwin-plugin-pbpk.git plugins/pbpk
git submodule update --init --recursive

# Plugin is automatically discovered on next startup
```

### **Installing a Plugin (Production)**

```bash
# Via pip
pip install darwin-plugin-pbpk

# Plugin is automatically discovered
```

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test
pytest tests/core/test_plugin_system.py

# With coverage
pytest --cov=src tests/
```

---

## 🐳 Docker

```bash
# Build
docker build -t darwin-core:latest .

# Run
docker run -p 8000:8000 darwin-core:latest

# Docker Compose (with plugins)
docker-compose up
```

---

## 📊 Performance

- **Cold Start:** < 2s
- **Plugin Load:** < 500ms per plugin
- **API Response:** < 50ms (p95)
- **Throughput:** 1000+ req/s

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### **Creating a New Plugin**

1. Fork this repository
2. Follow the [Plugin Development Guide](docs/PLUGIN_DEVELOPMENT_GUIDE.md)
3. Create your plugin repository
4. Submit PR to add as submodule

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details

---

## 🔗 Links

- **Homepage:** https://darwin-ai.org (coming soon)
- **Documentation:** https://docs.darwin-ai.org
- **GitHub:** https://github.com/agourakis82/darwin-core
- **PyPI:** https://pypi.org/project/darwin-core
- **Docker Hub:** https://hub.docker.com/r/agourakis82/darwin-core

---

## 📞 Contact

- **Author:** Dr. Demetrios Chiuratto Agourakis
- **Email:** demetrios@agourakis.med.br
- **GitHub:** [@agourakis82](https://github.com/agourakis82)

---

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Inspired by [VSCode Extension API](https://code.visualstudio.com/api)
- Plugin system inspired by [pluggy](https://pluggy.readthedocs.io/)

---

**Version:** 2.0.0  
**Status:** 🚀 Production Ready  
**Last Updated:** October 23, 2025

