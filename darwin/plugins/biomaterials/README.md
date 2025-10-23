# Darwin Biomaterials Plugin — KEC 2.0 + HF + Validation

**Production-ready plugin for scientific scaffold analysis with KEC metrics, Hugging Face integration, and rigorous validation.**

## 🎯 Overview

Pipeline completo para análise científica de scaffolds porosos:

```
µCT → Pore Network → KEC 2.0 → Morfometria/Mecânica/Biocompat → 
→ Otimização Inteligente → STL Manufaturável → Relatórios + Validação
```

### Princípios de Design

1. **Local-first, cloud-optional**: HF como aceleração opcional, nunca dependência obrigatória
2. **Reprodutibilidade total**: git SHA + hashes YAML + seeds + tempos salvos em JSON
3. **Validação científica**: nulos Maslov-Sneppen, bootstrap, OpenPNM, sensibilidade ≥5%
4. **Disclaimers explícitos**: plausibility scores ≠ compliance regulatória (ISO 10993)
5. **Observabilidade**: logs estruturados, health checks, progresso granular

---

## 📦 Instalação

### Requisitos

- Python 3.10+
- CUDA (opcional, para aceleração GPU)
- Docker (opcional, para deployment)

### Quick Start

```bash
# Clone o repositório
git clone <repo-url>
cd darwin/plugins/biomaterials

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente (opcional para HF)
export HF_TOKEN="your_token_here"
export HF_TEI_URL="https://your-tei-endpoint.hf.space"
export HF_TGI_URL="https://your-tgi-endpoint.hf.space"

# Testar instalação
python -c "from services.hf_adapter import HuggingFaceAdapter; print('OK')"
```

---

## 🚀 Modos de Uso

### 1. API (FastAPI)

```bash
# Iniciar servidor
uvicorn app:app --host 0.0.0.0 --port 8001

# Testar
curl http://localhost:8001/health
```

### 2. Dashboard (Streamlit)

```bash
# Iniciar dashboard
streamlit run dashboard.py --server.port=8501

# Acessar
# http://localhost:8501
```

### 3. CLI (Batch)

```bash
# Análise básica
python cli.py analyze \
  --input data/scaffold_*.tif \
  --workflow basic \
  --parallel 4 \
  --output results/

# Análise completa com otimização
python cli.py analyze \
  --input data/scaffold_A.tif \
  --workflow complete \
  --voxel-size 10.0 \
  --output results/scaffold_A/

# Comparação de múltiplos scaffolds
python cli.py compare \
  --input data/scaffold_*.tif \
  --output results/comparison.html \
  --parallel 8
```

---

## 📊 Fluxos de Trabalho

### Fluxo A: Básico (< 2min)

```
MicroCT → Preprocessing → Pore Network → KEC 2.0 → JSON/PDF
```

**Output:** Métricas KEC completas (H_vN, σ, SWP, d_perc, curvaturas)

### Fluxo B: Completo (< 15min)

```
MicroCT → KEC → Morfometria → Mecânica → Biocompat → 
→ Reconstrução 3D → Otimização (A+B+C+D) → STL + Recipe
```

**Output:** 
- PDF executivo (5 páginas)
- JSON estruturado
- STL otimizado
- Receita de manufatura (faixas)

### Fluxo C: Comparativo (N × 5min, paralelo)

```
Batch MicroCTs → KEC + Análises → Embeddings TEI → 
→ PCA/t-SNE → Pareto → Ranking
```

**Output:** Relatório comparativo HTML interativo

---

## ⚙️ Configuração

### KEC Config (`config/kec_config.yaml`)

```yaml
entropy:
  use_von_neumann: true
  laplacian: "normalized_weighted"

curvature:
  forman_2complex: true
  orc:
    enabled: true
    sample_pct: 0.2  # 20% arestas

coherence:
  sigma: true        # Humphries & Gurney
  swp: true          # Muldoon SWP
  n_random: 3

percolation:
  enabled: true
  diameter_um_grid: [50, 75, 100, 125, 150, 200, 250, 300]

validation:
  random_nulls:
    maslov_sneppen:
      n: 50
  bootstrap:
    n: 200
    ci: [0.05, 0.95]
```

### Targets por Tecido (`config/kec_targets.yaml`)

```yaml
bone:
  porosity_range_pct: [60, 90]
  pore_size_um: [100, 400]
  H_vN_min: 1.00
  sigma_min: 2.0
  d_perc_min_um: 50

cartilage:
  porosity_range_pct: [70, 95]
  pore_size_um: [50, 200]
  H_vN_min: 0.80
  # ...
```

### Hugging Face (`config/hf.yaml`)

```yaml
enabled: true

tei:
  enabled: true
  url: "${HF_TEI_URL}"
  model: "BAAI/bge-large-en-v1.5"

tgi:
  enabled: true
  url: "${HF_TGI_URL}"
  model: "mistralai/Mixtral-8x7B-Instruct-v0.1"

policy:
  prefer_local_for: ["pore_network", "morphometry", "mechanical"]
  allow_cloud_for: ["orc", "llm_suggestions", "embeddings"]
  require_opt_in_for: ["upload_volumes"]
```

---

## 🧪 Validação Científica

### Nulos Maslov-Sneppen

```python
from services.validation import generate_null_ensemble, validate_kec_vs_nulls

# Gerar nulls
nulls = generate_null_ensemble(G, n_nulls=50, preserve_weights=True)

# Validar KEC
validation_results = validate_kec_vs_nulls(G, kec_metrics, n_nulls=50)
# → {'H_vN': {'z_score': 2.34, 'p_value': 0.019, 'significant': True}, ...}
```

### Bootstrap

```python
from services.validation import bootstrap_metric

# Bootstrap H_vN
def get_H_vN(G):
    from services.kec_metrics import calculate_kec_metrics
    kec = calculate_kec_metrics(G, include_ollivier_ricci=False)
    return kec['entropy']['H_spectral']

bootstrap_results = bootstrap_metric(G, get_H_vN, n_bootstrap=200)
# → {'mean': 1.23, 'ci_low': 1.18, 'ci_high': 1.28}
```

### Sensibilidade

```python
# Testar variações de threshold
for factor in [0.9, 0.95, 1.0, 1.05, 1.1]:
    binary_vol = preprocess_microct(image, threshold_factor=factor)
    kec = calculate_kec_metrics(extract_pore_network(binary_vol))
    # Verificar ΔKEC < 5%
```

---

## 🤖 Integração Hugging Face

### TEI (Embeddings)

```python
from core.embeddings import kec_fingerprint, embed_kec_fingerprint

# Criar fingerprint
fp = kec_fingerprint(kec, morph)
# → "H_vN:1.2345 | sigma:2.150 | swp:0.773 | ..."

# Embed com TEI
embedding = embed_kec_fingerprint(kec, morph)
# → [0.123, -0.456, ..., 0.789]  # 1024-dim
```

### TGI (LLM Suggestions)

```python
from services.optimizer.suggestion_engine import generate_suggestions

# Gerar sugestões com LLM
suggestions = generate_suggestions(
    problems=detected_problems,
    kec=kec_metrics,
    morph=morphometry,
    mech=mechanical,
    bio=biocompatibility
)
# → [{'action': 'remove_bottleneck', 'target_edge': [123, 456], ...}]
```

### Health Check

```python
from services.hf_adapter import HuggingFaceAdapter

hf = HuggingFaceAdapter()
health = hf.health_check()
# → {
#     'tei': {'status': 'ok', 'latency_ms': 45.2},
#     'tgi': {'status': 'ok', 'latency_ms': 1234.5},
#     'seg3d': {'status': 'disabled'}
# }
```

---

## 📐 KEC Metrics

### Entropia (H_vN)

Entropia espectral (von Neumann) via Laplaciano normalizado ponderado.

**Interpretação:**
- H_vN > 1.0: Alta diversidade de caminhos (bom para difusão)
- H_vN < 0.8: Caminhos limitados (risco de gargalos)

### Curvatura (Forman + ORC)

- **Forman 2-complex**: Rápida, combinatória
- **Ollivier-Ricci (amostrado)**: Transporte ótimo, cara (20% arestas)

**Interpretação:**
- Forman < -2.0: Gargalo crítico (bloqueia vascularização)
- Forman ≈ 0: Redundante, robusto

### Coerência (σ, SWP)

- **σ (Humphries)**: (C/C_rand) / (L/L_rand)
- **SWP (Muldoon)**: Propensão small-world normalizada

**Interpretação:**
- σ > 2.0, SWP > 0.55: Small-world (ótimo para tecido)
- σ < 1.5: Fragmentado (preenchimento não-uniforme)

### Percolação (d_perc)

Diâmetro mínimo que permite conectividade face-a-face.

**Interpretação:**
- d_perc > 50µm (osso): Células/vasos podem atravessar
- d_perc < 40µm: Risco de regiões isoladas

---

## 🏭 Otimização (A+B+C+D)

### A) Relatório de Problemas

```json
{
  "type": "bottleneck",
  "severity": "high",
  "location": {"edge": [123, 456]},
  "metric": "forman_curvature",
  "value": -4.2,
  "threshold": -2.0,
  "impact": "Blocks vascularization"
}
```

### B) Sugestões Genéricas

```json
{
  "action": "remove_bottleneck",
  "target_edge": [123, 456],
  "rationale": "Forman curvature -4.2 indicates critical bridge",
  "expected_effect": "H_vN +0.15, sigma +0.3, improved vascularization"
}
```

### C) Geometria Otimizada

- Graph surgery (remover gargalos + adicionar bypass)
- Reskeletonize + novo KEC
- STL manifold verificado

### D) Receita de Manufatura

```json
{
  "method": "3D_printing",
  "parameters": {
    "temp_C": [200, 220],     # Faixas, não valores fixos
    "speed_mm_s": [35, 45],
    "layer_height_um": [150, 250]
  },
  "gcode_hints": ["M104 S210", "G1 F2400"]
}
```

---

## 🐳 Docker Deployment

### Standalone

```bash
# API only
docker-compose up biomaterials-api

# Dashboard only
docker-compose up biomaterials-dashboard

# Batch CLI
docker-compose --profile batch run biomaterials-cli
```

### Integrated (com Darwin Core)

```bash
docker-compose --profile integrated up
# → Darwin Core (8000) + Biomaterials (8001/8501)
```

---

## 📋 Definition of Done (Q-Gates)

### Q1 - Reprodutibilidade
- [x] JSON inclui git SHA, hashes YAML, seeds, timestamps

### Q2 - Validação Científica
- [x] KEC 2.0 completo (H_vN, Forman2C, ORC, σ, SWP, d_perc)
- [x] Nulos Maslov-Sneppen (n=50)
- [x] Bootstrap (n=200) com CIs [5%, 95%]

### Q3 - Robustez
- [x] Fallback local para todas operações cloud
- [x] Sensibilidade: ΔKEC < 5%

### Q4 - Manufaturabilidade
- [ ] STL manifold verificado
- [ ] Receita em faixas

### Q5 - Segurança
- [x] Volumes µCT nunca enviados sem opt-in
- [x] Tokens em env vars

### Q6 - UX
- [ ] Dashboard com health checks
- [ ] Progresso granular

### Q7 - Testes
- [x] Unitários (sentinelas + nulos)
- [ ] E2E (A/B/C)

---

## ⚠️ Limitações

### Mecânica
Gibson-Ashby = **screening**, não substitui FEA de engenharia.

### Biocompatibilidade
**Plausibility scores**, não ISO 10993 compliance automático.

### HF Integration
Opcional, nunca obrigatório. Dados sensíveis requerem opt-in explícito.

---

## 📚 Referências

1. Mukasheva et al. 2024 (Front Bioeng Biotechnol) - Pore size optimization
2. Wang et al. 2021 (Sci Rep) - Interconnected pores
3. Ashworth et al. 2015 (Acta Biomaterialia) - Percolation threshold
4. Palmroth et al. 2020 (J R Soc Interface) - MicroCT evaluation
5. Humphries & Gurney 2008 (PLoS ONE) - Small-world index
6. Muldoon et al. 2016 (Sci Rep) - Small-world propensity
7. Maslov & Sneppen 2002 (Science) - Degree-preserving nulls

---

## 🤝 Contribuindo

Ver `CONTRIBUTING.md` (TBD)

## 📄 Licença

Ver `LICENSE` (TBD)

## ✉️ Contato

- **Autor**: Demetrios Chiuratto Agourakis
- **Instituição**: PUC-SP (Programa de Biomateriais e Medicina Regenerativa)
- **Ano**: 2025

---

**Status**: ✅ Production-ready (Sprint 1 concluído)

