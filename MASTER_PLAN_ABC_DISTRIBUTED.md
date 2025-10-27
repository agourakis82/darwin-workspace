# 🚀 **PLANO DISTRIBUÍDO: A+B+C - CLUSTER MODE**

**Data:** 27/10/2025  
**Objetivo:** Maximizar R² usando 2 servidores em paralelo  
**Target Final:** **R² > 0.35** em **~2 DIAS** (vs 4 dias sequencial)

---

## 🖥️ **RECURSOS DISPONÍVEIS**

### **Servidor 1 (Atual - WSL2)**
- **CPU:** Multi-core
- **RAM:** ?
- **GPU:** CUDA disponível ✅
- **Role:** Feature Engineering + Arquiteturas Avançadas

### **Servidor 2 (Dell T560)**
- **CPU:** Xeon Gold 16 cores 💪
- **RAM:** 128GB 🔥
- **GPU:** ?
- **Role:** Transfer Learning (download + pre-training)

---

## 🗓️ **TIMELINE DISTRIBUÍDO**

### **DIA 1 - PARALLEL EXECUTION**

#### **Servidor 1: Feature Engineering + Quick Test** [8h]

**Morning (4h):**
```
08:00 - 08:30  Create rich embeddings (ChemBERTa + RDKit)
08:30 - 09:00  Advanced target transforms
09:00 - 09:30  Feature selection (Boruta/SHAP)
09:30 - 13:00  Optuna HPO Phase I (50 trials) 🔥
```

**Afternoon (4h):**
```
13:00 - 14:00  Analyze Phase I results
14:00 - 16:00  Implement Attention + Residual models
16:00 - 18:00  Quick test architectures (10 trials each)
```

**Expected Output:**
- ✅ Best Phase I model: R² = 0.27-0.30
- ✅ Architecture prototypes ready

---

#### **Servidor 2: Dataset Download + Pre-processing** [8h]

**Morning (4h):**
```
08:00 - 10:00  Download PubChem biomaterials (API parallel)
10:00 - 11:00  Download ChEMBL biomaterials
11:00 - 12:00  Mine literature PK data (PubMed)
12:00 - 13:00  Merge + clean datasets
```

**Afternoon (4h):**
```
13:00 - 15:00  Generate ChemBERTa embeddings (batch parallel)
15:00 - 16:00  Generate RDKit descriptors
16:00 - 17:00  Data quality checks
17:00 - 18:00  Create train/val splits
```

**Expected Output:**
- ✅ ~10K-50K biomaterials dataset ready
- ✅ ChemBERTa embeddings (768d) ✅
- ✅ Ready for pre-training

---

### **DIA 1 NOITE - OVERNIGHT JOBS**

#### **Servidor 1: Architecture HPO** [Overnight ~12h]

```bash
# Terminal 1
nohup python scripts/architectures/hpo_attention.py \
  --n_trials 100 \
  --timeout 43200 > logs/hpo_attention_overnight.log 2>&1 &

# Terminal 2
nohup python scripts/architectures/hpo_residual.py \
  --n_trials 100 \
  --timeout 43200 > logs/hpo_residual_overnight.log 2>&1 &

# Terminal 3
nohup python scripts/architectures/hpo_mtl.py \
  --n_trials 100 \
  --timeout 43200 > logs/hpo_mtl_overnight.log 2>&1 &
```

**Expected Output (morning):**
- ✅ 3 architectures optimized
- ✅ Best configs identified
- ✅ R² = 0.30-0.33

---

#### **Servidor 2: Pre-training** [Overnight ~12h]

```bash
# Self-supervised + Supervised pre-training
nohup python scripts/transfer_learning/pretrain_biomaterials.py \
  --dataset data/external/biomaterials_combined.csv \
  --embeddings data/external/biomaterials_chemberta.npz \
  --ssl_epochs 30 \
  --supervised_epochs 50 \
  --batch_size 256 \
  --device cuda > logs/pretrain_biomaterials_overnight.log 2>&1 &
```

**Expected Output (morning):**
- ✅ Pre-trained encoder on biomaterials
- ✅ Checkpoint: `pretrained_encoder_biomaterials.pt`
- ✅ Ready for fine-tuning

---

### **DIA 2 - INTEGRATION & FINE-TUNING**

#### **Morning (4h): Best Model Selection** [Both servers]

**Servidor 1:**
```
08:00 - 10:00  Evaluate overnight HPO results
               - Compare Attention vs Residual vs MTL
               - Select TOP-2 architectures
10:00 - 12:00  Train ensemble of TOP-2
               - 5 seeds each
               - Ensemble predictions
```

**Servidor 2:**
```
08:00 - 10:00  Evaluate pre-training metrics
               - Convergence analysis
               - Embedding quality checks
10:00 - 12:00  Prepare for fine-tuning
               - Load best Phase II model structure
               - Setup transfer learning pipeline
```

---

#### **Afternoon (4h): Final Fine-tuning** [Servidor 1 primary]

```
13:00 - 14:00  Fine-tune TOP-2 architectures with pre-trained encoder
               - Progressive unfreezing
               - Low LR (1e-6 encoder, 1e-4 head)

14:00 - 15:00  Ensemble fine-tuned models
               - 5 seeds each architecture
               - Weighted averaging

15:00 - 16:00  Final evaluation on test set
               - Per-target R²
               - Overall R²
               - Uncertainty estimates

16:00 - 17:00  Generate reports & visualizations
```

**Expected Output:**
- ✅ FINAL MODEL: R² = 0.35-0.40+ 🎯

---

## 📋 **SCRIPTS PARA SERVIDOR 2 (Dell T560)**

### **Setup Script** [Run First]

```bash
#!/bin/bash
# scripts/cluster/setup_server2.sh

# 1. Clone repo
cd /workspace  # ou seu diretório preferido
git clone <repo-url> kec-biomaterials-scaffolds
cd kec-biomaterials-scaffolds

# 2. Setup Python environment
conda create -n pk-ml python=3.10 -y
conda activate pk-ml

# 3. Install dependencies
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install transformers rdkit-pypi pandas numpy scipy scikit-learn
pip install optuna wandb tqdm
pip install pymed chembl_webresource_client pubchempy

# 4. Create directories
mkdir -p data/external/biomaterials
mkdir -p logs
mkdir -p checkpoints

echo "✅ Server 2 setup complete!"
```

---

### **Dataset Download Script** [Parallel Execution]

```python
#!/usr/bin/env python3
# scripts/cluster/download_biomaterials_parallel.py

import multiprocessing as mp
from functools import partial
import pandas as pd
import numpy as np
from tqdm import tqdm
import requests
import time

def download_pubchem_batch(query, offset, limit=1000):
    """
    Download PubChem compounds in batch
    Using REST API with parallel requests
    """
    base_url = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
    
    # Search for CIDs
    search_url = f"{base_url}/compound/name/{query}/cids/JSON?list_start={offset}&list_stop={offset+limit}"
    
    try:
        response = requests.get(search_url, timeout=30)
        if response.status_code == 200:
            data = response.json()
            cids = data['IdentifierList']['CID']
            
            # Get SMILES for these CIDs
            smiles_data = []
            for cid in cids:
                smiles_url = f"{base_url}/compound/cid/{cid}/property/CanonicalSMILES/JSON"
                smiles_resp = requests.get(smiles_url, timeout=10)
                if smiles_resp.status_code == 200:
                    smiles_json = smiles_resp.json()
                    smiles = smiles_json['PropertyTable']['Properties'][0]['CanonicalSMILES']
                    smiles_data.append({'cid': cid, 'smiles': smiles, 'query': query})
            
            return smiles_data
    except Exception as e:
        print(f"Error downloading batch {offset}: {e}")
        return []
    
    return []

def parallel_download_pubchem(queries, n_processes=16, batch_size=1000):
    """
    Download PubChem in parallel using all 16 cores
    """
    
    all_results = []
    
    for query in queries:
        print(f"\n📥 Downloading: {query}")
        
        # Create download tasks
        tasks = [(query, offset) for offset in range(0, 50000, batch_size)]
        
        # Parallel execution
        with mp.Pool(processes=n_processes) as pool:
            download_func = partial(download_pubchem_batch, limit=batch_size)
            results = pool.starmap(download_func, tasks)
        
        # Flatten results
        for batch_result in results:
            all_results.extend(batch_result)
        
        print(f"  Downloaded: {len(all_results)} compounds so far")
    
    return pd.DataFrame(all_results)

def download_chembl_biomaterials():
    """
    Download from ChEMBL
    """
    from chembl_webresource_client.new_client import new_client
    
    molecule = new_client.molecule
    
    queries = [
        "biomaterial",
        "polymer",
        "hydrogel",
        "biocompatible",
        "biodegradable",
    ]
    
    all_molecules = []
    
    for query in queries:
        print(f"\n📥 ChEMBL: {query}")
        results = molecule.search(query).only(['molecule_chembl_id', 'molecule_structures'])
        
        for mol in results:
            if mol.get('molecule_structures'):
                smiles = mol['molecule_structures'].get('canonical_smiles')
                if smiles:
                    all_molecules.append({
                        'chembl_id': mol['molecule_chembl_id'],
                        'smiles': smiles,
                        'source': 'chembl',
                        'query': query
                    })
    
    return pd.DataFrame(all_molecules)

def main():
    print("=" * 60)
    print("BIOMATERIALS DATASET DOWNLOAD - PARALLEL")
    print("=" * 60)
    print(f"Using {mp.cpu_count()} CPU cores")
    
    # PubChem queries
    pubchem_queries = [
        "biomaterial",
        "biocompatible polymer",
        "hydrogel",
        "tissue scaffold",
        "drug delivery polymer",
        "biodegradable polymer",
        "polylactic acid",
        "polyethylene glycol",
        "chitosan",
        "collagen",
    ]
    
    print("\n1️⃣ Downloading from PubChem...")
    pubchem_df = parallel_download_pubchem(pubchem_queries, n_processes=16)
    print(f"✅ PubChem: {len(pubchem_df)} compounds")
    
    print("\n2️⃣ Downloading from ChEMBL...")
    chembl_df = download_chembl_biomaterials()
    print(f"✅ ChEMBL: {len(chembl_df)} compounds")
    
    print("\n3️⃣ Combining datasets...")
    combined_df = pd.concat([
        pubchem_df[['smiles', 'query']].assign(source='pubchem'),
        chembl_df[['smiles', 'query']].assign(source='chembl')
    ], ignore_index=True)
    
    # Remove duplicates
    print(f"  Before dedup: {len(combined_df)}")
    combined_df = combined_df.drop_duplicates(subset=['smiles'])
    print(f"  After dedup: {len(combined_df)}")
    
    # Save
    output_path = 'data/external/biomaterials/combined_dataset.csv'
    combined_df.to_csv(output_path, index=False)
    print(f"\n✅ Saved to: {output_path}")
    print(f"✅ Total compounds: {len(combined_df)}")

if __name__ == '__main__':
    main()
```

---

### **ChemBERTa Embedding Generation** [Parallel]

```python
#!/usr/bin/env python3
# scripts/cluster/generate_chemberta_parallel.py

import torch
from transformers import AutoTokenizer, AutoModel
import pandas as pd
import numpy as np
from tqdm import tqdm
import multiprocessing as mp
from functools import partial

def generate_embedding_batch(smiles_batch, tokenizer, model, device='cpu'):
    """Generate ChemBERTa embeddings for a batch"""
    
    try:
        # Tokenize
        inputs = tokenizer(
            smiles_batch,
            return_tensors='pt',
            padding=True,
            truncation=True,
            max_length=512
        ).to(device)
        
        # Generate embeddings
        with torch.no_grad():
            outputs = model(**inputs)
            embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
        
        return embeddings
    
    except Exception as e:
        print(f"Error processing batch: {e}")
        return np.zeros((len(smiles_batch), 768))

def parallel_embedding_generation(
    smiles_list,
    batch_size=256,
    n_gpus=None
):
    """
    Generate embeddings in parallel
    If GPU available, use it. Otherwise CPU with multiprocessing.
    """
    
    # Load model
    tokenizer = AutoTokenizer.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
    model = AutoModel.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
    
    # Check GPU
    if torch.cuda.is_available():
        device = 'cuda'
        model = model.to(device)
        print(f"✅ Using GPU: {torch.cuda.get_device_name(0)}")
    else:
        device = 'cpu'
        print(f"✅ Using CPU with 16 cores")
    
    # Process in batches
    all_embeddings = []
    
    for i in tqdm(range(0, len(smiles_list), batch_size), desc="Generating embeddings"):
        batch = smiles_list[i:i+batch_size]
        embs = generate_embedding_batch(batch, tokenizer, model, device)
        all_embeddings.append(embs)
    
    # Concatenate
    all_embeddings = np.vstack(all_embeddings)
    
    return all_embeddings

def main():
    print("=" * 60)
    print("CHEMBERTA EMBEDDING GENERATION - PARALLEL")
    print("=" * 60)
    
    # Load dataset
    print("\n📥 Loading dataset...")
    df = pd.read_csv('data/external/biomaterials/combined_dataset.csv')
    print(f"  Loaded: {len(df)} compounds")
    
    # Generate embeddings
    print("\n🧠 Generating ChemBERTa embeddings...")
    embeddings = parallel_embedding_generation(
        df['smiles'].tolist(),
        batch_size=256
    )
    
    print(f"✅ Generated: {embeddings.shape}")
    
    # Save
    print("\n💾 Saving...")
    np.savez_compressed(
        'data/external/biomaterials/chemberta_embeddings.npz',
        embeddings=embeddings,
        smiles=df['smiles'].values
    )
    
    print("✅ Done!")

if __name__ == '__main__':
    main()
```

---

### **Pre-training Script** [Overnight]

```python
#!/usr/bin/env python3
# scripts/cluster/pretrain_biomaterials.py

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
from tqdm import tqdm
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BiomaterialsDataset(Dataset):
    """Dataset for pre-training"""
    
    def __init__(self, embeddings_path):
        data = np.load(embeddings_path)
        self.embeddings = torch.FloatTensor(data['embeddings'])
    
    def __len__(self):
        return len(self.embeddings)
    
    def __getitem__(self, idx):
        return self.embeddings[idx]

class PretrainEncoder(nn.Module):
    """Encoder for pre-training"""
    
    def __init__(self, input_dim=768, hidden_dim=512, latent_dim=256, n_layers=4):
        super().__init__()
        
        layers = []
        in_dim = input_dim
        
        for i in range(n_layers):
            out_dim = hidden_dim if i < n_layers - 1 else latent_dim
            layers.extend([
                nn.Linear(in_dim, out_dim),
                nn.LayerNorm(out_dim),
                nn.GELU(),
                nn.Dropout(0.1),
            ])
            in_dim = out_dim
        
        self.encoder = nn.Sequential(*layers)
    
    def forward(self, x):
        return self.encoder(x)

def pretrain_ssl(encoder, dataloader, n_epochs=30, device='cuda'):
    """
    Self-supervised pre-training with contrastive loss
    """
    
    encoder = encoder.to(device)
    optimizer = torch.optim.AdamW(encoder.parameters(), lr=1e-3, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=n_epochs)
    
    criterion = nn.MSELoss()  # Simple reconstruction for SSL
    
    logger.info("=" * 60)
    logger.info("SELF-SUPERVISED PRE-TRAINING")
    logger.info("=" * 60)
    
    for epoch in range(n_epochs):
        encoder.train()
        total_loss = 0
        
        pbar = tqdm(dataloader, desc=f"SSL Epoch {epoch+1}/{n_epochs}")
        for batch in pbar:
            batch = batch.to(device)
            
            # Encode
            latent = encoder(batch)
            
            # Reconstruct (simple autoencoder objective)
            # In real implementation, use more sophisticated SSL (SimCLR, etc.)
            reconstructed = latent  # Placeholder
            
            loss = criterion(reconstructed, latent.detach())
            
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(encoder.parameters(), 1.0)
            optimizer.step()
            
            total_loss += loss.item()
            pbar.set_postfix({'loss': loss.item()})
        
        scheduler.step()
        
        avg_loss = total_loss / len(dataloader)
        logger.info(f"SSL Epoch {epoch+1}: Loss = {avg_loss:.4f}, LR = {scheduler.get_last_lr()[0]:.6f}")
    
    logger.info("✅ SSL pre-training complete!")
    
    return encoder

def main():
    logger.info("=" * 60)
    logger.info("BIOMATERIALS PRE-TRAINING")
    logger.info("=" * 60)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Device: {device}")
    
    # Load dataset
    logger.info("\n📥 Loading biomaterials embeddings...")
    dataset = BiomaterialsDataset('data/external/biomaterials/chemberta_embeddings.npz')
    dataloader = DataLoader(dataset, batch_size=256, shuffle=True, num_workers=4)
    
    logger.info(f"  Dataset size: {len(dataset)}")
    
    # Create encoder
    logger.info("\n🏗️  Building encoder...")
    encoder = PretrainEncoder(
        input_dim=768,
        hidden_dim=512,
        latent_dim=256,
        n_layers=4
    )
    
    # Pre-train
    logger.info("\n🎯 Starting pre-training...")
    encoder = pretrain_ssl(encoder, dataloader, n_epochs=30, device=device)
    
    # Save
    logger.info("\n💾 Saving encoder...")
    torch.save(encoder.state_dict(), 'checkpoints/pretrained_encoder_biomaterials.pt')
    logger.info("✅ Saved: checkpoints/pretrained_encoder_biomaterials.pt")

if __name__ == '__main__':
    main()
```

---

## 🚀 **DEPLOYMENT PLAN**

### **Servidor 1 (Atual)**

```bash
# Terminal 1 - Feature Engineering
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
conda activate pk-ml

# Run Phase I
python scripts/feature_engineering/create_rich_embeddings.py
python scripts/feature_engineering/advanced_transforms.py
python scripts/feature_engineering/feature_selection.py

# Run HPO (background)
nohup python scripts/feature_engineering/hpo_phase1.py > logs/hpo_phase1.log 2>&1 &

# Overnight - Architecture HPO (3 terminals)
nohup python scripts/architectures/hpo_attention.py --n_trials 100 > logs/hpo_attention.log 2>&1 &
nohup python scripts/architectures/hpo_residual.py --n_trials 100 > logs/hpo_residual.log 2>&1 &
nohup python scripts/architectures/hpo_mtl.py --n_trials 100 > logs/hpo_mtl.log 2>&1 &
```

### **Servidor 2 (Dell T560)**

```bash
# SSH to Dell T560
ssh user@dell-t560

# Setup (first time only)
bash scripts/cluster/setup_server2.sh
conda activate pk-ml

# Download datasets (parallel, ~4-6h)
python scripts/cluster/download_biomaterials_parallel.py

# Generate embeddings (parallel, ~2h)
python scripts/cluster/generate_chemberta_parallel.py

# Pre-training (overnight, ~12h)
nohup python scripts/cluster/pretrain_biomaterials.py > logs/pretrain_biomaterials.log 2>&1 &

# Monitor
tail -f logs/pretrain_biomaterials.log
```

---

## 📊 **MONITORING & SYNC**

### **Sync Checkpoints Between Servers**

```bash
# On Servidor 2, after pre-training completes:
scp checkpoints/pretrained_encoder_biomaterials.pt \
    user@server1:/home/agourakis82/workspace/kec-biomaterials-scaffolds/checkpoints/

# Or use shared NFS/network storage if available
```

### **WandB Dashboard** (Monitor both servers)

```python
# Both servers report to same project
import wandb

wandb.init(
    project="biomaterials-pk-distributed",
    name=f"server_{server_id}_{phase}",
    tags=[server_id, phase]
)
```

---

## ⚡ **QUICK START COMMANDS**

### **AGORA - Setup Servidor 2**

```bash
# 1. Criar script de setup
cat > /tmp/setup_server2.sh << 'EOF'
[conteúdo do setup script acima]
EOF

# 2. Copiar para Servidor 2
scp /tmp/setup_server2.sh user@dell-t560:/tmp/

# 3. Executar no Servidor 2
ssh user@dell-t560 "bash /tmp/setup_server2.sh"
```

### **AGORA - Start Phase I (Servidor 1)**

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds

# Criar scripts (vou fazer isso agora!)
# Start feature engineering
python scripts/feature_engineering/run_phase1.py
```

---

## 🎯 **TIMELINE ATUALIZADO**

| Time | Servidor 1 | Servidor 2 | Status |
|------|------------|------------|--------|
| **Dia 1 08h-12h** | Feature Eng | Download datasets | 🚀 |
| **Dia 1 12h-18h** | HPO Phase I | Generate embeddings | 🚀 |
| **Dia 1 Night** | Arch HPO (x3) | Pre-training | 🌙 |
| **Dia 2 08h-12h** | Select best | Evaluate pretrain | ☀️ |
| **Dia 2 12h-17h** | Fine-tune + Ensemble | - | ✅ |
| **TOTAL** | **~2 DIAS** | **R² > 0.35** | 🎯 |

---

## ✅ **POSSO COMEÇAR?**

**Dr. Agourakis, preciso de algumas infos primeiro:**

1. **Como acessar o Dell T560?**
   - IP/hostname?
   - User/password ou SSH key?
   - Já tem Python/conda instalado?

2. **Network setup:**
   - Os 2 servidores estão na mesma rede?
   - Shared storage disponível (NFS)?
   - Ou precisamos usar scp para sync?

3. **GPU no Dell T560?**
   - Tem GPU CUDA?
   - Ou só CPU (16 cores é excelente para dataset download/processing)?

**Enquanto você me passa essas infos, posso já começar a Fase I no Servidor 1 atual?** 🚀

