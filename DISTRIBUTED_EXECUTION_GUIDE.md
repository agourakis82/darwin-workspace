# 🚀 GUIA DE EXECUÇÃO DISTRIBUÍDA

## 📋 **OVERVIEW**

**Objetivo:** Executar A+B+C em paralelo usando 2 servidores

| Servidor | IP | Hardware | Função |
|----------|----|----|--------|
| **Principal** | (local) | GPU + CPU | Fase I + III (local) |
| **Maria** | 192.168.3.50 | 16c Xeon Gold, 128GB RAM | Fase II (PubChem download/embeddings) |

---

## ⚡ **QUICK START**

### **SERVIDOR PRINCIPAL (AGORA!)**

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds

# Fase I.1: Rich Embeddings (ChemBERTa + RDKit)
python scripts/feature_engineering/create_rich_embeddings.py

# Fase I.2: Advanced Transforms (será criado a seguir)
# python scripts/feature_engineering/apply_advanced_transforms.py

# Fase I.3: HPO (será criado a seguir)
# python scripts/feature_engineering/hpo_with_rich_features.py
```

### **SERVIDOR MARIA (Setup)**

```bash
# 1. SSH para o servidor
ssh maria@192.168.3.50

# 2. Executar setup
bash setup_maria.sh

# 3. Ativar ambiente
source ~/kec-cluster/venv/bin/activate

# 4. Transferir scripts
# (executar no servidor principal)
rsync -avz scripts/cluster/*.py maria@192.168.3.50:~/kec-cluster/
rsync -avz scripts/cluster/*.sh maria@192.168.3.50:~/kec-cluster/

# 5. Iniciar download PubChem (no servidor maria)
cd ~/kec-cluster
python download_pubchem_cpu.py > logs/pubchem_download.log 2>&1 &

# 6. Após download, gerar embeddings
python generate_embeddings_cpu.py > logs/embedding_generation.log 2>&1 &
```

---

## 📊 **TIMELINE ESTIMADO**

### **FASE I: Feature Engineering (Servidor Principal)**
- **I.1 Rich Embeddings**: ~5 min ✅ (começando agora)
- **I.2 Advanced Transforms**: ~10 min
- **I.3 HPO (50 trials)**: ~3-4h (overnight)
- **Target**: R² = 0.27-0.30

### **FASE II: Transfer Learning (Servidor Maria - CPU)**
- **II.1 Download PubChem**: ~1-2h (paralelo, 8 threads)
- **II.2 Generate Embeddings**: ~2-4h (CPU, 14 workers)
- **II.3 Pre-train**: ~4-6h (após transferir para servidor principal)
- **II.4 Fine-tune**: ~1h
- **Target**: R² = 0.30-0.33

### **FASE III: Advanced Architectures (Servidor Principal)**
- **III.1 Attention + Residual**: ~1h
- **III.2 HPO**: ~2-3h (50 trials)
- **Target**: R² = 0.33-0.35

**TOTAL WALL TIME**: ~12-16h (com paralelização!)

---

## 🔄 **SINCRONIZAÇÃO ENTRE SERVIDORES**

### **Maria → Principal** (após embeddings)

```bash
# No servidor principal
scp maria@192.168.3.50:~/kec-cluster/data/pubchem/embeddings/pubchem_chemberta_768d.npz \
    data/embeddings/

# Verificar
ls -lh data/embeddings/pubchem_chemberta_768d.npz
```

### **Monitoramento Remoto**

```bash
# Ver progresso do download (servidor maria)
ssh maria@192.168.3.50 "tail -f ~/kec-cluster/logs/pubchem_download.log"

# Ver progresso de embeddings (servidor maria)
ssh maria@192.168.3.50 "tail -f ~/kec-cluster/logs/embedding_generation.log"
```

---

## 📈 **PROGRESSO ATUAL**

- [x] Plano distribuído criado
- [x] Script I.1 (Rich Embeddings) criado
- [ ] Script I.2 (Advanced Transforms) - a criar
- [ ] Script I.3 (HPO) - a criar
- [x] Scripts II.1-II.2 (Maria) criados
- [ ] Scripts II.3-II.4 (Pre-train/Fine-tune) - a criar
- [ ] Scripts III.1-III.2 (Advanced Arch) - a criar

---

## 🎯 **METAS DE R²**

| Fase | Baseline | Meta | Delta |
|------|----------|------|-------|
| **Atual** | 0.2466 | - | - |
| **Fase I** | 0.2466 | 0.27-0.30 | +9-22% |
| **Fase II** | 0.27-0.30 | 0.30-0.33 | +11-19% |
| **Fase III** | 0.30-0.33 | 0.33-0.35 | +10-16% |
| **🏆 FINAL** | 0.2466 | **0.35+** | **+42%** |

---

## ⚙️ **CONFIGURAÇÕES OTIMIZADAS**

### **Servidor Maria (CPU-only)**
```python
# download_pubchem_cpu.py
ThreadPoolExecutor(max_workers=8)  # Parallel downloads

# generate_embeddings_cpu.py
batch_size=16  # CPU-optimized
num_workers=14  # 16 cores - 2 for system
```

### **Servidor Principal (GPU)**
```python
# hpo_with_rich_features.py
batch_size=64
device='cuda'
n_trials=50  # Fast iteration
```

---

## 🆘 **TROUBLESHOOTING**

### **Problema: Maria sem conexão**
```bash
ping 192.168.3.50
ssh maria@192.168.3.50 echo "OK"
```

### **Problema: Dependências faltando**
```bash
# No servidor maria
source ~/kec-cluster/venv/bin/activate
pip install -r requirements.txt
```

### **Problema: Espaço em disco**
```bash
df -h ~/kec-cluster
# PubChem: ~5-10GB
# Embeddings: ~2-5GB
# Total: ~15GB necessário
```

---

## 📞 **NEXT STEPS**

1. ✅ **AGORA**: Executar Fase I.1 no servidor principal
2. ⏳ **Paralelo**: Setup do servidor Maria
3. 🔜 **Criar**: Scripts restantes (I.2, I.3, II.3-4, III.1-2)
4. 🚀 **Executar**: Pipeline completo overnight

---

**Status:** 🟢 PRONTO PARA COMEÇAR!
**Próxima ação:** Executar `python scripts/feature_engineering/create_rich_embeddings.py`

