# 🚀 KEC PIPELINE - REFERÊNCIA RÁPIDA

**Status**: ✅ 100% Operacional  
**Versão**: 2.0.1  
**Última Atualização**: Outubro 25, 2025

> Para documentação completa, veja [KEC_PIPELINE_COMPLETO.md](KEC_PIPELINE_COMPLETO.md)

---

## ⚡ QUICK START

### Pipeline em 3 Linhas

```python
from darwin.backend.kec_unified_api.app.services.microct_processor import MicroCTProcessor
from darwin.backend.kec_unified_api.app.services.kec_algorithms_v2 import KEC2Algorithms

# 1. Processar MicroCT → Grafo
processor = MicroCTProcessor(voxel_size_um=10.0)
microct_data, pore_network = processor.process_pipeline_complete(raw_image)

# 2. Calcular KEC
kec = KEC2Algorithms()
results = {
    'H': kec.calculate_spectral_entropy(pore_network.graph),
    'forman': kec.calculate_forman_curvature(pore_network.graph),
    'sigma': kec.calculate_small_worldness(pore_network.graph)[0]
}
```

### Via API

```bash
# Upload e processar
curl -X POST "http://localhost:8090/api/v1/kec/microct/process" \
  -F "file=@scaffold.tiff" \
  -F "voxel_size_um=10.0"
```

---

## 📊 FLUXO VISUAL

```
MicroCT (.tiff)
    ↓ [Normalização, Filtro, Segmentação]
Binary 3D
    ↓ [SNOW Partitioning]
Grafo de Poros
    ↓ [Laplaciano, Curvatura, Small-world]
Métricas KEC
    ↓ [Otimização Multi-objetivo]
Scaffold Otimizado
    ↓ [Export: CSV, JSON, STL, PDF]
Resultados (.zip)
```

---

## 🎯 MÉTRICAS KEC (CHEAT SHEET)

| Métrica | Fórmula | Valor Bom | Valor Ruim | Interpreta |
|---------|---------|-----------|------------|------------|
| **H** | -Σ pᵢlog₂(pᵢ) | >1.0 bits | <0.8 bits | Complexidade estrutural |
| **κ_F** | w-d₁-d₂+Δ | <10% neg | >15% neg | Bottlenecks (neg = gargalo) |
| **σ** | (C/Cᵣ)/(L/Lᵣ) | >2.0 | <1.5 | Small-world (clustering+curto) |
| **φ** | SWP | >0.8 | <0.6 | Small-world robusto |
| **d_perc** | Diâmetro mín | >40 μm | <30 μm | Conectividade crítica |

### Interpretação Rápida

```python
# BOM scaffold (osso)
H > 1.0 bits        ✅
σ > 2.0             ✅
d_perc > 40 μm      ✅
Forman neg < 10%    ✅

# RUIM scaffold
H < 0.8 bits        ❌ Estrutura simples
σ < 1.5             ❌ Não small-world
d_perc < 30 μm      ❌ Bottlenecks críticos
Forman neg > 15%    ❌ Muitos gargalos
```

---

## 🔧 PARÂMETROS PRINCIPAIS

### MicroCT Processing

| Parâmetro | Range | Default | Efeito |
|-----------|-------|---------|--------|
| `voxel_size_um` | 5-20 | 10.0 | Resolução espacial |
| `filter_sigma` | 0.5-2.0 | 1.0 | Suavização (↑ = menos ruído) |
| `r_max` | 2-6 | 4 | SNOW granularidade (↑ = poros maiores) |

### Optimization

| Parâmetro | Range | Default | Efeito |
|-----------|-------|---------|--------|
| `max_iterations` | 10-100 | 50 | Iterations limite |
| `population_size` | 20-100 | 50 | NSGA-II população |
| `convergence_tol` | 1e-6 - 1e-3 | 1e-4 | Critério de parada |

---

## 📁 ARQUIVOS ESSENCIAIS

### Core Services
```
darwin/backend/kec_unified_api/app/services/
├── microct_processor.py         ← MicroCT → Grafo
├── kec_algorithms_v2.py          ← Métricas KEC
├── kec_optimization_pipeline.py  ← Pipeline completo
└── results_exporter.py           ← Export resultados
```

### API Endpoints
```
darwin/backend/kec_unified_api/app/routers/
└── kec_metrics.py                ← /api/v1/kec/*
```

### Molecular (NOVEL)
```
src/darwin_pbpk/ml/multimodal/
└── kec_encoder.py                ← KEC para moléculas (15 dim)
```

---

## 🌐 ENDPOINTS MAIS USADOS

### 1. Processar MicroCT
```
POST /api/v1/kec/microct/process
Input:  file (.tiff), voxel_size_um
Output: MicroCTData + PoreNetworkData
```

### 2. Calcular KEC
```
POST /api/v1/kec/analyze
Input:  graph_data (NetworkX JSON)
Output: KECResults
```

### 3. Pipeline Otimização
```
POST /api/v1/geometry/optimize/pipeline
Input:  microct_data, optimization_config
Output: job_id (async)
```

### 4. Status
```
GET /api/v1/geometry/pipeline/status/{job_id}
Output: status, progress, partial_results
```

---

## 💊 CASOS DE USO (1-LINERS)

### Avaliar Scaffold Existente
```bash
curl -X POST http://localhost:8090/api/v1/kec/microct/process -F "file=@scaffold.tiff"
```

### Otimizar Design
```python
result = await pipeline.run_full_pipeline(microct_data, config, max_iterations=100)
```

### Batch de 1000 Scaffolds
```python
processor = BatchProcessor(max_workers=8)
batch_id = await processor.submit_batch(jobs)
```

---

## 📊 BENCHMARKS

| Operação | Input | Tempo | Hardware |
|----------|-------|-------|----------|
| MicroCT Process | 100³ | ~2s | CPU |
| SNOW | 100³ | ~5s | CPU |
| KEC Full | 1000 nodes | ~1s | CPU |
| Optimization | 100 iter | ~30min | 8 cores |

---

## 🔬 VALIDAÇÃO CIENTÍFICA

### Valores Literatura (Osso Trabecular)

| Parâmetro | Valor | Referência |
|-----------|-------|------------|
| Porosidade | 60-80% | Karageorgiou & Kaplan (2005) |
| Pore size | 150-400 μm | Hollister (2005) |
| d_perc | 40-60 μm | Palmroth et al. (2020) |
| H_spectral | 1.0-1.5 bits | Estimativa KEC |

### Teste Validado

```
Hipótese: H_spectral correlaciona com tamanho molecular
Resultado Original: r = 0.916
Auditoria Independente: r = 0.941
Discrepância: 2.5%
Status: ✅ VALIDADO
```

---

## 🆕 NOVEL: KEC MOLECULAR

### Primeira Aplicação em Moléculas!

```python
from src.darwin_pbpk.ml.multimodal.kec_encoder import KECEncoder

encoder = KECEncoder()
kec_features = encoder.encode_smiles("CCO")  # → 15 dim

# Features:
# - Entropia: H_spectral, H_random_walk, lambda_max, spectral_gap (4)
# - Curvatura: forman_mean, forman_std, forman_min, negative_pct, bottleneck (5)
# - Coerência: sigma, phi, clustering, efficiency, modularity, path_length (6)
```

**Status**: 🟡 Aguardando revisão de prior art  
**Arquivo de Auditoria**: `audit_results/NOVELTY_AUDIT_PRELIMINARY.md`

---

## ⚠️ TROUBLESHOOTING

### Erro: "PoreSpy não disponível"
```bash
pip install porespy
```

### Erro: "GraphRicciCurvature não encontrado"
```bash
pip install GraphRicciCurvature
```

### MicroCT muito grande (memory error)
```python
# Processar em chunks
processor.process_in_chunks(image_path, chunk_size=100)
```

### Otimização não converge
```python
# Aumentar iterations ou relaxar tolerance
config = OptimizationConfig(
    max_iterations=200,          # ↑ de 100
    convergence_tolerance=1e-3   # ↑ de 1e-4
)
```

---

## 📚 LINKS RÁPIDOS

- [📖 Documentação Completa](KEC_PIPELINE_COMPLETO.md)
- [🔧 API Documentation](API_DOCUMENTATION.md)
- [👤 User Guide - KEC](USER_GUIDE_KEC.md)
- [🧪 Scientific Validation](USER_GUIDE_SCIENTIFIC_VALIDATION.md)
- [🏗️ Architecture](ARCHITECTURE.md)

---

## 📞 SUPORTE RÁPIDO

### Teste Básico
```bash
# 1. Iniciar backend
cd darwin/backend/kec_unified_api
uvicorn app.minimal_main:app --host 0.0.0.0 --port 8090

# 2. Verificar
curl http://localhost:8090/health
```

### Teste E2E
```bash
python tests/run_microct_kec_pipeline_test.py
```

### Logs
```bash
tail -f darwin/backend/kec_unified_api/logs/kec.log
```

---

## 🎓 COMO CITAR

```bibtex
@software{agourakis2025kec,
  title={KEC 2.0: Entropy-Curvature-Coherence Metrics for Scaffold Analysis},
  author={Agourakis, Demetrios Chiuratto},
  year={2025},
  institution={PUC-SP},
  url={https://github.com/agourakis/kec-biomaterials-scaffolds}
}
```

---

## ✅ CHECKLIST RÁPIDO

### Para Usar KEC:
- [ ] MicroCT image (.tiff, .dcm, .npy)
- [ ] Voxel size conhecido (μm)
- [ ] Backend rodando (porta 8090)
- [ ] Dependências instaladas (porespy, networkx)

### Para Publicar:
- [ ] Validação com dados reais
- [ ] Comparação com literatura
- [ ] Análise estatística (n>30)
- [ ] Figuras publication-quality (300 DPI)
- [ ] Revisão de prior art (se molecular)

---

**FIM DA REFERÊNCIA RÁPIDA**

*Para detalhes completos, veja [KEC_PIPELINE_COMPLETO.md](KEC_PIPELINE_COMPLETO.md)*

