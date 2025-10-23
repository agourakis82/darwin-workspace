# Changelog

All notable changes to the DARWIN project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- PBPK System with 80.6% success rate (50/62 drugs validated)
- Toxicology integration (17K compounds from TDC)
- Drug-specific priors for 16 therapeutic classes
- R-based optimization (4-parameter: F, ka, Vd, CL)
- Bayesian MCMC for difficult calibrations
- Q1/Nature-level validation metrics (R²=0.859, 83.9% within 2-fold)
- Qdrant semantic memory integration (nomic-embed-text-v1.5)
- BGE Reranker v2 for improved search relevance
- Persistent embedding cache (diskcache)
- vLLM integration for faster inference
- SetFit ML classifier for query routing
- Comprehensive benchmark framework
- A/B testing infrastructure
- Drug Repurposing module (design phase)
- Kubernetes deployment architecture (design complete)
- Microrepo architecture design

### Changed
- Migrated from ChromaDB to Qdrant for vector database
- Enhanced embedding model (all-MiniLM-L6-v2 → nomic-embed-text-v1.5)
- Improved PBPK validation dataset (5 → 62 drugs)
- Updated author attribution to Dr. Demetrios Chiuratto Agourakis

### Fixed
- PBPK parameter estimation for challenging drug classes
- Memory service endpoint validation
- Custom GPT integration issues
- Cloudflare Tunnel configuration

## [1.0.0] - 2024-10-15

### Added
- Initial DARWIN system release
- Basic PBPK simulator
- Biomaterials catalog
- KEC metrics calculator
- Scaffold optimization
- MicroCT integration

---

## Version Scheme

**DARWIN Core:** `MAJOR.MINOR.PATCH`
- **MAJOR**: Breaking changes to API or core functionality
- **MINOR**: New features, backward compatible
- **PATCH**: Bug fixes, minor improvements

**Current versions:**
- Core: `2.0.0-alpha`
- Plugin PBPK: `1.5.0` (80.6% success rate)
- Plugin Drug Repurposing: `0.1.0-alpha` (in development)
- Plugin KEC: `1.0.0`
- Plugin Biomaterials: `1.0.0`

---

**Author:** Dr. Demetrios Chiuratto Agourakis  
**Institution:** KEC Research  
**License:** MIT
