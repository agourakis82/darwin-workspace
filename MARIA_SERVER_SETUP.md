# 🖥️ SETUP SERVIDOR MARIA (192.168.3.50)

## ⚡ **QUICK START (Copy-Paste)**

### **1. Transferir scripts do servidor principal**

**Executar no servidor PRINCIPAL:**
```bash
# Copiar todos os scripts
scp scripts/cluster/*.{py,sh} maria@192.168.3.50:~/
scp scripts/cluster/*.py maria@192.168.3.50:~/
```

### **2. SSH para o servidor Maria**
```bash
ssh maria@192.168.3.50
```

### **3. Executar setup (uma vez apenas)**
```bash
bash setup_maria.sh
```

Isso irá:
- Instalar Python 3.10+
- Criar virtualenv em `~/kec-cluster/venv`
- Instalar dependências (RDKit, transformers, torch-CPU)
- Criar diretórios

### **4. Ativar ambiente**
```bash
source ~/kec-cluster/venv/bin/activate
```

### **5. Mover scripts para o workspace**
```bash
mv *.py ~/kec-cluster/
mv *.sh ~/kec-cluster/
cd ~/kec-cluster
```

---

## 🚀 **EXECUTAR FASE II (PubChem Download + Embeddings)**

### **Passo 1: Download PubChem (1-2h)**
```bash
cd ~/kec-cluster
source venv/bin/activate

# Executar em background
nohup python download_pubchem_cpu.py > logs/pubchem_download.log 2>&1 &

# Monitorar progresso
tail -f logs/pubchem_download.log

# Verificar processo
ps aux | grep download_pubchem
```

**Output esperado:**
- `data/pubchem/downloads/pubchem_biomaterials.parquet` (~5-10GB)
- `data/pubchem/downloads/smiles_for_embedding.txt`

### **Passo 2: Generate Embeddings (2-4h, CPU)**
```bash
# Executar em background
nohup python generate_embeddings_cpu.py > logs/embedding_generation.log 2>&1 &

# Monitorar progresso
tail -f logs/embedding_generation.log

# Checkpoints salvos a cada 10k compostos:
ls -lh data/pubchem/embeddings/checkpoints/
```

**Output esperado:**
- `data/pubchem/embeddings/pubchem_chemberta_768d.npz` (~2-5GB)

---

## 🔄 **TRANSFERIR EMBEDDINGS DE VOLTA PARA SERVIDOR PRINCIPAL**

**Executar no servidor PRINCIPAL (após embeddings completarem):**
```bash
# Copiar embeddings
scp maria@192.168.3.50:~/kec-cluster/data/pubchem/embeddings/pubchem_chemberta_768d.npz \
    data/embeddings/

# Verificar
ls -lh data/embeddings/pubchem_chemberta_768d.npz
```

---

## 📊 **MONITORAMENTO REMOTO (do servidor principal)**

```bash
# Ver download progress
ssh maria@192.168.3.50 "tail -30 ~/kec-cluster/logs/pubchem_download.log"

# Ver embedding progress
ssh maria@192.168.3.50 "tail -30 ~/kec-cluster/logs/embedding_generation.log"

# Verificar uso de CPU/memória
ssh maria@192.168.3.50 "top -bn1 | head -20"

# Espaço em disco
ssh maria@192.168.3.50 "df -h ~"
```

---

## 🛠️ **TROUBLESHOOTING**

### **Problema: Conexão recusada**
```bash
# Testar conectividade
ping 192.168.3.50

# Testar SSH
ssh maria@192.168.3.50 echo "OK"

# Verificar se SSH está ativo no servidor maria
ssh maria@192.168.3.50 "systemctl status sshd"
```

### **Problema: Dependências faltando**
```bash
ssh maria@192.168.3.50 "source ~/kec-cluster/venv/bin/activate && pip list"

# Reinstalar
ssh maria@192.168.3.50 "source ~/kec-cluster/venv/bin/activate && pip install -r ~/kec-cluster/requirements.txt"
```

### **Problema: Processo travou**
```bash
# Matar processo
ssh maria@192.168.3.50 "pkill -f download_pubchem"
ssh maria@192.168.3.50 "pkill -f generate_embeddings"

# Reexecutar (embeddings retomam do último checkpoint!)
ssh maria@192.168.3.50 "cd ~/kec-cluster && source venv/bin/activate && nohup python generate_embeddings_cpu.py > logs/embedding_generation_retry.log 2>&1 &"
```

### **Problema: Espaço em disco insuficiente**
```bash
# Verificar espaço
ssh maria@192.168.3.50 "df -h ~"

# Limpar checkpoints antigos (após sucesso)
ssh maria@192.168.3.50 "rm ~/kec-cluster/data/pubchem/embeddings/checkpoints/*.npz"
```

---

## ⏱️ **TIMELINE ESTIMADO**

| Etapa | Tempo | CPU Usage |
|-------|-------|-----------|
| Setup | 5-10 min | Baixo |
| Download PubChem | 1-2h | 50% (8 threads) |
| Generate Embeddings | 2-4h | 87% (14 workers) |
| **TOTAL** | **3-6h** | - |

---

## 📈 **PROGRESSO ATUAL**

- [x] Scripts criados no servidor principal
- [ ] Scripts transferidos para Maria
- [ ] Setup executado
- [ ] Download PubChem iniciado
- [ ] Embeddings gerados
- [ ] Embeddings transferidos de volta

---

## 🎯 **APÓS CONCLUSÃO**

Quando os embeddings estiverem no servidor principal (`data/embeddings/pubchem_chemberta_768d.npz`), executar:

```bash
# No servidor principal
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds

# Pre-training (será criado)
python scripts/transfer_learning/pretrain_with_pubchem.py

# Fine-tuning (será criado)
python scripts/transfer_learning/finetune_pubchem_model.py
```

---

**Status:** 🟢 PRONTO para transferir scripts
**Próxima ação:** `scp scripts/cluster/*.py maria@192.168.3.50:~/`

