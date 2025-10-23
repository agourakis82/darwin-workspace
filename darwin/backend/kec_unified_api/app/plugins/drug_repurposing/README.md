# DARWIN DRUG REPURPOSING SYSTEM

**Estado da Arte em Reposicionamento de Fármacos**

Author: Dr. Demetrios Chiuratto Agourakis  
Version: 0.1.0-alpha  
Status: Foundation Complete - Expandindo  
Date: 2025-10-19

---

## 🎯 VISÃO GERAL

Sistema completo de reposicionamento de fármacos integrado ao DARWIN PBPK, usando:

1. ✅ **Network Medicine** - Medicina de redes (proximidade de rede, RWR)
2. ✅ **Signature Matching** - Matching de assinaturas gênicas (LINCS L1000)
3. ✅ **ML/DL Prediction** - Predição com GNN e modelos deep learning
4. 🔄 **Multi-Omics** (Em desenvolvimento)
5. 🔄 **Real-World Evidence** (Em desenvolvimento)
6. ✅ **PBPK Integration** (Integração pronta - otimização de dose)
7. ✅ **Toxicology** (17K compounds já integrados)

---

## 📊 MÓDULOS IMPLEMENTADOS

### ✅ 1. Network Medicine (`services/network_medicine.py`)

**Algoritmos:**
- Shortest path proximity (Guney et al. 2016)
- Random Walk with Restart (RWR)
- Network diffusion (TODO)
- Graph embeddings (Node2Vec) (TODO)

**Datasets integrados:**
- DrugBank (drug-target)
- STRING PPI network
- DisGeNET (disease-gene)
- OpenTargets (validation)

**Status:** CORE COMPLETO ✅

---

### ✅ 2. Signature Matching (`services/signature_matching.py`)

**Metodologia:**
- Connectivity Map (CMap) approach
- Spearman correlation
- Kolmogorov-Smirnov test
- GSEA (Gene Set Enrichment Analysis) (TODO)

**Datasets:**
- LINCS L1000 (1.3M profiles)
- GEO/ArrayExpress
- CCLE (cancer cell lines)

**Status:** CORE COMPLETO ✅

---

### ✅ 3. ML/DL Predictor (`services/ml_predictor.py`)

**Modelos:**
- Graph Neural Networks (GNN)
- GraphSAGE
- R-GCN (Relational GCN) (TODO)
- HetGNN (Heterogeneous GNN) (TODO)

**Features:**
- Molecular fingerprints
- Network embeddings
- Clinical trial data
- Literature co-occurrence

**Status:** ESTRUTURA COMPLETA - Modelo placeholder ✅

---

### ✅ 4. Orchestrator (`services/repurposing_orchestrator.py`)

**Funcionalidades:**
- Executa múltiplos métodos em paralelo
- Agrega scores de diferentes fontes
- Determina evidence level (strong/moderate/weak)
- Integra com PBPK para dose optimization
- Avalia toxicidade

**Status:** CORE COMPLETO ✅

---

## 🚀 USO DA API

### Endpoint Principal

```bash
POST /drug-repurposing/find-candidates

{
  "drug_id": "DB00215",
  "drug_name": "Citalopram",
  "methods": [
    "network_medicine",
    "signature_matching",
    "ml_prediction"
  ],
  "min_score": 0.5,
  "max_candidates": 10,
  "include_pbpk": false,
  "include_toxicity": true
}
```

### Response

```json
{
  "drug_id": "DB00215",
  "drug_name": "Citalopram",
  "n_candidates": 10,
  "candidates": [
    {
      "drug": {...},
      "disease": {
        "disease_id": "alzheimers_disease",
        "name": "Alzheimer's Disease"
      },
      "score": 0.85,
      "evidence_level": "strong",
      "methods_used": [
        "network_medicine",
        "signature_matching",
        "ml_prediction"
      ],
      "network_proximity": 0.82,
      "signature_correlation": -0.75,
      "ml_probability": 0.88,
      "shared_targets": ["MAPT", "APP", "PSEN1"],
      "predicted_toxicity": {...},
      "optimal_dose": 20.0,
      "dose_unit": "mg",
      "route": "oral"
    }
  ]
}
```

---

## 📚 PRÓXIMOS PASSOS (14 Sprints)

### Sprint 1-3: Datasets & Knowledge Graph ✅ (Foundation)
- [x] Estrutura base de dados models
- [x] Network Medicine core
- [x] Signature Matching core
- [ ] Download DrugBank completo
- [ ] Download LINCS L1000 completo
- [ ] Construir Knowledge Graph completo

### Sprint 4-6: ML Models
- [ ] Treinar GNN em drug-disease associations
- [ ] Implementar GraphSAGE completo
- [ ] Implementar R-GCN para relações heterogêneas
- [ ] Model explainability (SHAP, GNNExplainer)
- [ ] Uncertainty quantification (MC Dropout)

### Sprint 7-9: Multi-Omics Integration
- [ ] Genomics layer
- [ ] Transcriptomics integration
- [ ] Proteomics integration
- [ ] Metabolomics integration
- [ ] Multi-modal fusion

### Sprint 10-12: Real-World Evidence
- [ ] FDA FAERS integration
- [ ] PubMed co-occurrence mining
- [ ] Clinical trials data (ClinicalTrials.gov)
- [ ] EHR pattern extraction
- [ ] Meta-analysis pipeline

### Sprint 13-14: Production & Validation
- [ ] Full PBPK integration (dose optimizer)
- [ ] Comprehensive toxicity assessment
- [ ] Literature validation (Q1 journals)
- [ ] Clinical expert review
- [ ] Publication-ready validation dataset

---

## 🔬 VALIDAÇÃO CIENTÍFICA

### Benchmarks Planejados
1. **Literature validation**: Top 100 predictions vs known repurposings
2. **Clinical trial validation**: Predictions vs ongoing trials
3. **Expert review**: 10 specialists avaliam top candidates
4. **Q1 publication**: Nature Communications / Science Translational Medicine

### Métricas de Sucesso
- **Precision@10**: >70%
- **Recall@100**: >80%
- **ROC-AUC**: >0.85
- **Novel discoveries**: >=3 validated experimentalmente

---

## 🛠️ INSTALAÇÃO & SETUP

```bash
# Install dependencies
pip install -r requirements.txt

# Download datasets (TODO - scripts)
python scripts/download_drugbank.py
python scripts/download_lincs.py
python scripts/build_knowledge_graph.py

# Initialize engines
python scripts/initialize_repurposing_engines.py

# Start API
uvicorn app.main:app --reload
```

---

## 📖 REFERÊNCIAS CIENTÍFICAS

### Network Medicine
1. Guney et al. (2016) "Network-based in silico drug efficacy screening" *Nature Communications* 7:10331
2. Cheng et al. (2018) "Network-based prediction of drug combinations" *Nature Communications* 9:3012

### Signature Matching
3. Lamb et al. (2006) "The Connectivity Map" *Science* 313(5795):1929-1935
4. Subramanian et al. (2017) "A Next Generation Connectivity Map: L1000" *Cell* 171(6):1437-1452

### ML/DL
5. Zitnik et al. (2018) "Modeling polypharmacy side effects with graph convolutional networks" *Bioinformatics* 34(13):i457-i466
6. Ioannidis et al. (2020) "DRKG - Drug Repurposing Knowledge Graph for COVID-19" *arXiv*

### Multi-Omics
7. Huang et al. (2021) "DrugRepo: Multi-omics drug repurposing" *Briefings in Bioinformatics* 22(4):bbaa332

---

## 🤝 CONTRIBUINDO

Sistema em desenvolvimento ativo. Próximas features:
- [ ] Download automático de datasets
- [ ] GNN training pipeline
- [ ] Multi-omics fusion
- [ ] Real-world evidence mining
- [ ] Interactive visualization dashboard

---

**Author:** Dr. Demetrios Chiuratto Agourakis  
**Institution:** KEC Research  
**License:** MIT  
**Contact:** agourakis@kec.research



