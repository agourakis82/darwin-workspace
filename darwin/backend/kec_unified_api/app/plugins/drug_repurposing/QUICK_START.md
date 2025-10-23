# 🚀 DARWIN Drug Repurposing - Quick Start Guide

**Author:** Dr. Demetrios Chiuratto Agourakis  
**Date:** 2025-10-19  
**Version:** 1.0.0-alpha

---

## 📋 Pre-requisitos

### Hardware
- **GPU**: NVIDIA RTX 4000 Ada (16GB) + L4 (24GB) = **40GB VRAM** (treinamento GNN)
- **RAM**: 192GB (Dell Precision 5860)
- **Storage**: 
  - Samsung 990 PRO 4TB NVMe (chega em 1 semana) → `/mnt/e`
  - Datasets: ~100GB
  - Models: ~10GB
  - Results: ~50GB

### Software
- Python 3.10+
- PyTorch 2.0+ (CUDA 11.8+)
- R 4.3+ (para PBPK integration)
- Docker (opcional, para deploy)
- Kubernetes (opcional, para produção)

---

## ⚡ Instalação Rápida

### 1. Install dependencies

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Python dependencies
pip install -r requirements.txt

# PyTorch with CUDA (se ainda não instalado)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# PyTorch Geometric
pip install torch-geometric torch-scatter torch-sparse -f https://data.pyg.org/whl/torch-2.0.0+cu118.html
```

### 2. Download datasets

```bash
# Download todos os datasets (mock data por enquanto)
python scripts/download_drug_repurposing_datasets.py --all \
    --output-dir /mnt/f/datasets/drug-repurposing

# Ou datasets individuais
python scripts/download_drug_repurposing_datasets.py \
    --drugbank --lincs --faers --string --disgenet --repodb \
    --output-dir /mnt/f/datasets/drug-repurposing
```

**Nota:** Com a chegada do NVMe, mudar para `/mnt/e/datasets/drug-repurposing`

---

## 🎯 Exemplos de Uso

### Exemplo 1: Predição Rápida (sem treinar modelo)

```bash
python scripts/run_drug_repurposing_pipeline.py \
    --mode predict \
    --drug "Citalopram" \
    --top-k 50
```

**Output:** Top 50 candidatos para reposicionamento de Citalopram

---

### Exemplo 2: Pipeline Completo (com treinamento)

```bash
python scripts/run_drug_repurposing_pipeline.py \
    --mode full \
    --drug "Aspirin" \
    --model graphsage \
    --epochs 100 \
    --top-k 200
```

**Fases executadas:**
1. ✅ Treina GNN (GraphSAGE) por 100 epochs
2. ✅ Prediz top 200 candidatos
3. ✅ Valida predictions (retrospective + literature + clinical trials)
4. ✅ Identifica novel discoveries (score > 0.7)
5. ✅ Gera report completo em `/mnt/f/results/drug-repurposing/`

---

### Exemplo 3: Apenas Treinamento

```bash
# GraphSAGE
python scripts/run_drug_repurposing_pipeline.py \
    --mode train \
    --model graphsage \
    --epochs 200

# R-GCN (melhor para relações heterogêneas)
python scripts/run_drug_repurposing_pipeline.py \
    --mode train \
    --model rgcn \
    --epochs 150

# GAT (Graph Attention Networks - explainability)
python scripts/run_drug_repurposing_pipeline.py \
    --mode train \
    --model gat \
    --epochs 100
```

---

### Exemplo 4: Via API REST

```bash
# Start backend
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
uvicorn app.main:app --host 0.0.0.0 --port 8091 --reload

# Em outro terminal
curl -X POST "http://localhost:8091/drug-repurposing/find-candidates" \
    -H "Content-Type: application/json" \
    -d '{
        "drug_id": "DB00215",
        "drug_name": "Citalopram",
        "methods": ["network_medicine", "signature_matching", "ml_prediction"],
        "min_score": 0.6,
        "max_candidates": 20,
        "include_pbpk": false,
        "include_toxicity": true
    }'
```

---

## 📊 Interpretando Resultados

### Scores

- **score** (0-1): Agregado final (combina todos os métodos)
- **evidence_level**: 
  - `strong`: score > 0.75, múltiplos métodos concordam
  - `moderate`: score 0.5-0.75
  - `weak`: score < 0.5
- **network_proximity**: Proximidade no PPI network (Guney et al. 2016)
- **signature_correlation**: Correlação com assinatura gênica da doença
- **ml_probability**: Predição do GNN

### Métricas de Validação

- **AUC-ROC** > 0.85: Excelente performance
- **Precision@10** > 0.7: 70% dos top 10 são válidos
- **Recall@50**: % de repurposings conhecidos recuperados no top 50

### Novel Candidates

- **Novel = TRUE**: Não está em RepoDB (candidato genuinamente novo)
- **Score > 0.7**: Alta confiança
- **RWE support**: Evidência em FAERS/PubMed/ClinicalTrials

---

## 🔬 Validação Científica

### Retrospective Validation

```python
from app.plugins.drug_repurposing.validation.repurposing_validator import RepurposingValidator

validator = RepurposingValidator()
results = validator.retrospective_validation(
    predictions,
    known_cutoff_year=2020
)

print(f"AUC-ROC: {results.auc_roc:.3f}")
print(f"Precision@10: {results.precision_at_10:.3f}")
```

### Literature Validation

```python
from app.plugins.drug_repurposing.rwe.evidence_miner import PubMedMiner

pubmed = PubMedMiner()
evidence = pubmed.search_drug_disease("Aspirin", "Alzheimer's Disease")
print(f"Found {len(evidence)} PubMed articles")
```

---

## 🐳 Deployment com Docker

### Build image

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
docker build -t darwin-repurposing:latest \
    -f docker/Dockerfile.repurposing .
```

### Run container

```bash
docker run -d \
    --name darwin-repurposing \
    --gpus all \
    -v /mnt/e/datasets:/data \
    -v /mnt/e/ml-models:/models \
    -p 8091:8091 \
    darwin-repurposing:latest
```

---

## ☸️ Deployment com Kubernetes

```bash
# Deploy no k3s cluster
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/k8s

# Create namespace
kubectl apply -f manifests/namespaces.yaml

# Deploy drug repurposing plugin
kubectl apply -f manifests/repurposing-deployment.yaml
kubectl apply -f manifests/repurposing-service.yaml

# Check status
kubectl get pods -n darwin-plugins
kubectl logs -f deployment/drug-repurposing -n darwin-plugins
```

---

## 📈 Benchmarking

### Compare to baselines

```python
from app.plugins.drug_repurposing.validation.repurposing_validator import BenchmarkComparison

benchmark = BenchmarkComparison()

# Compare to random
random_comparison = benchmark.compare_to_random(darwin_results)
print(f"DARWIN AUC: {random_comparison['darwin_auc']:.3f}")
print(f"Random AUC: {random_comparison['random_mean_auc']:.3f}")
print(f"p-value: {random_comparison['p_value']:.4f}")

# Compare to published methods
published = {
    "Guney et al. 2016": 0.78,
    "Cheng et al. 2018": 0.82,
    "Zitnik et al. 2018": 0.85
}
comparison_table = benchmark.compare_to_published_methods(darwin_results, published)
print(comparison_table)
```

---

## 🔧 Troubleshooting

### GPU not detected

```bash
# Check CUDA
nvidia-smi
python -c "import torch; print(torch.cuda.is_available())"

# If False, reinstall PyTorch with CUDA
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Out of Memory (OOM)

```python
# Reduce batch size
python scripts/run_drug_repurposing_pipeline.py \
    --mode train \
    --model graphsage \
    --batch-size 256  # Default: 512
```

### Datasets not found

```bash
# Re-download
python scripts/download_drug_repurposing_datasets.py --all

# Check paths
ls -lh /mnt/f/datasets/drug-repurposing/
```

---

## 📚 Próximos Passos

1. ✅ **Aguardar NVMe** (Samsung 990 PRO 4TB) - chega em 1 semana
2. 📥 **Download datasets reais** (DrugBank, LINCS L1000, FAERS)
3. 🏋️ **Train GNN models** (GraphSAGE, R-GCN, GAT) - 3 GPUs
4. ✅ **Validation completa** (50+ drugs, literatura Q1)
5. 📄 **Manuscript** para Nature Communications ou Science Translational Medicine

---

## 📞 Support

- **Author:** Dr. Demetrios Chiuratto Agourakis
- **Email:** agourakis@kec.research
- **GitHub:** `/kec-biomaterials-scaffolds`
- **License:** MIT

---

**DARWIN Drug Repurposing - Estado da Arte em Reposicionamento de Fármacos** 🧬🔬



