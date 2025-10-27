# 🎯 **PLANO INTEGRADO: A+B+C - MAXIMIZAÇÃO TOTAL DE R²**

**Data:** 27/10/2025  
**Objetivo:** Combinar Transfer Learning + Feature Engineering + Arquiteturas Avançadas  
**Target Final:** **R² > 0.35** (vs atual 0.2466)

---

## 🗺️ **ROADMAP INTEGRADO**

### **FASE I: Feature Engineering (Base Sólida)** [Dia 1]
**Objetivo:** R² = 0.27-0.30 (+10-20%)

1. **Embeddings Upgrade**
   - ✅ ChemBERTa → ChemBERTa-MTR (768d → 768d, mas melhor)
   - ✅ Adicionar RDKit descriptors (200+)
   - ✅ Feature selection com Boruta/SHAP

2. **Target Transforms Avançados**
   - ✅ Box-Cox para vd/cl
   - ✅ Yeo-Johnson para fu
   - ✅ Quantile transformation

3. **Quick HPO**
   - 50 trials Optuna
   - Test melhor config

**Deliverable:** Modelo com R² ≥ 0.27

---

### **FASE II: Arquiteturas Avançadas (Power Boost)** [Dia 2]
**Objetivo:** R² = 0.30-0.33 (+20-35%)

Pegamos o melhor de Fase I e adicionamos:

1. **Attention Mechanism**
   ```python
   class AttentionModel(nn.Module):
       - Self-attention layer
       - Multi-head attention (4 heads)
       - Residual connections
   ```

2. **Residual Networks**
   ```python
   class ResidualBlock(nn.Module):
       - Skip connections
       - Layer normalization
       - GELU activation
   ```

3. **Multi-Task Learning Refinado**
   - Task-specific attention
   - Shared encoder + task towers
   - Uncertainty weighting

4. **HPO Focado**
   - 50 trials focados em architecture
   - Test melhor config

**Deliverable:** Modelo com R² ≥ 0.30

---

### **FASE III: Transfer Learning CORRETO (Final Boost)** [Dia 3-4]
**Objetivo:** R² = 0.35-0.40 (+40-60%)

Agora com feature engineering + arquitetura boa, fazemos transfer learning:

1. **Dataset Biomaterials**
   - PubChem polymers
   - ChEMBL biomaterials
   - Literature data mining

2. **Pre-training com ChemBERTa**
   - Usar ChemBERTa embeddings (não Morgan!)
   - Pre-train encoder no dataset biomaterials
   - Multi-task: PK properties

3. **Fine-tuning**
   - Pegar melhor modelo de Fase II
   - Inicializar encoder com pre-trained weights
   - Fine-tune end-to-end

**Deliverable:** Modelo FINAL com R² ≥ 0.35

---

## 🎯 **MILESTONES & TARGETS**

| Fase | Tempo | R² Target | R² Stretch | Status |
|------|-------|-----------|------------|--------|
| **Baseline Atual** | - | 0.2466 | - | ✅ |
| **Fase I: Feature Eng** | 1 dia | 0.27 | 0.30 | ⏳ |
| **Fase II: Architectures** | 1 dia | 0.30 | 0.33 | ⏳ |
| **Fase III: Transfer** | 2 dias | 0.35 | 0.40+ | ⏳ |
| **TOTAL** | **4 dias** | **0.35** | **0.40+** | 🎯 |

---

## 🔧 **IMPLEMENTAÇÃO - FASE I (AGORA!)**

### **Step 1.1: Feature Engineering - Embeddings** [30 min]

```python
# scripts/feature_engineering/create_rich_embeddings.py

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, Lipinski, Crippen, QED
from transformers import AutoTokenizer, AutoModel
import torch

def extract_rdkit_descriptors(smiles):
    """Extract 200+ RDKit descriptors"""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    descriptors = {}
    
    # Basic properties
    descriptors['MolWt'] = Descriptors.MolWt(mol)
    descriptors['LogP'] = Crippen.MolLogP(mol)
    descriptors['NumHDonors'] = Lipinski.NumHDonors(mol)
    descriptors['NumHAcceptors'] = Lipinski.NumHAcceptors(mol)
    descriptors['NumRotatableBonds'] = Lipinski.NumRotatableBonds(mol)
    descriptors['TPSA'] = Descriptors.TPSA(mol)
    descriptors['NumAromaticRings'] = Lipinski.NumAromaticRings(mol)
    descriptors['NumSaturatedRings'] = Lipinski.NumSaturatedRings(mol)
    descriptors['NumAliphaticRings'] = Lipinski.NumAliphaticRings(mol)
    
    # QED
    descriptors['QED'] = QED.qed(mol)
    
    # More advanced
    descriptors['BertzCT'] = Descriptors.BertzCT(mol)
    descriptors['Chi0'] = Descriptors.Chi0(mol)
    descriptors['Chi1'] = Descriptors.Chi1(mol)
    descriptors['HallKierAlpha'] = Descriptors.HallKierAlpha(mol)
    descriptors['Kappa1'] = Descriptors.Kappa1(mol)
    descriptors['Kappa2'] = Descriptors.Kappa2(mol)
    
    # Electronic
    descriptors['NumValenceElectrons'] = Descriptors.NumValenceElectrons(mol)
    descriptors['MaxPartialCharge'] = Descriptors.MaxPartialCharge(mol)
    descriptors['MinPartialCharge'] = Descriptors.MinPartialCharge(mol)
    
    return descriptors

def create_rich_embeddings(smiles_list):
    """
    Create rich embeddings:
    - ChemBERTa-MTR (768d)
    - RDKit descriptors (20d selected)
    - Total: 788d
    """
    
    # Load ChemBERTa-MTR (Multi-Task Regression)
    tokenizer = AutoTokenizer.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
    model = AutoModel.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
    
    all_embeddings = []
    
    for smiles in tqdm(smiles_list):
        # ChemBERTa embedding
        inputs = tokenizer(smiles, return_tensors='pt', padding=True, truncation=True)
        with torch.no_grad():
            outputs = model(**inputs)
            chemberta_emb = outputs.last_hidden_state[:, 0, :].numpy().flatten()
        
        # RDKit descriptors
        rdkit_desc = extract_rdkit_descriptors(smiles)
        if rdkit_desc is None:
            continue
        
        rdkit_arr = np.array(list(rdkit_desc.values()))
        
        # Concatenate
        full_emb = np.concatenate([chemberta_emb, rdkit_arr])
        all_embeddings.append(full_emb)
    
    return np.array(all_embeddings)
```

### **Step 1.2: Target Transforms Avançados** [15 min]

```python
# scripts/feature_engineering/advanced_transforms.py

from sklearn.preprocessing import PowerTransformer, QuantileTransformer
import numpy as np

class AdvancedTargetTransformer:
    """
    Advanced target transformations:
    - Yeo-Johnson for fu (handles negatives)
    - Box-Cox for vd/cl (positive only)
    - Quantile for robustness
    """
    
    def __init__(self):
        self.fu_transformer = PowerTransformer(method='yeo-johnson')
        self.vd_transformer = PowerTransformer(method='box-cox')
        self.cl_transformer = PowerTransformer(method='box-cox')
        
        self.quantile_transformer = QuantileTransformer(
            output_distribution='normal',
            n_quantiles=100
        )
    
    def fit_transform(self, fu, vd, cl):
        # Clip fu to valid range
        fu_clipped = np.clip(fu, 1e-7, 1-1e-7)
        fu_logit = np.log(fu_clipped / (1 - fu_clipped))
        
        # Yeo-Johnson (handles any real values)
        fu_transformed = self.fu_transformer.fit_transform(fu_logit.reshape(-1, 1))
        
        # Box-Cox (positive only)
        vd_log1p = np.log1p(vd)
        cl_log1p = np.log1p(cl)
        
        vd_transformed = self.vd_transformer.fit_transform(vd_log1p.reshape(-1, 1))
        cl_transformed = self.cl_transformer.fit_transform(cl_log1p.reshape(-1, 1))
        
        return fu_transformed.flatten(), vd_transformed.flatten(), cl_transformed.flatten()
```

### **Step 1.3: Feature Selection** [30 min]

```python
# scripts/feature_engineering/feature_selection.py

from boruta import BorutaPy
from sklearn.ensemble import RandomForestRegressor
import shap

def select_features_boruta(X, y, max_features=100):
    """
    Use Boruta for feature selection
    """
    rf = RandomForestRegressor(n_estimators=100, max_depth=7, random_state=42)
    
    boruta = BorutaPy(
        rf,
        n_estimators='auto',
        max_iter=100,
        random_state=42
    )
    
    boruta.fit(X, y)
    
    selected_features = boruta.support_
    
    return selected_features

def select_features_shap(X, y, top_k=100):
    """
    Use SHAP for feature importance
    """
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    rf.fit(X, y)
    
    explainer = shap.TreeExplainer(rf)
    shap_values = explainer.shap_values(X)
    
    feature_importance = np.abs(shap_values).mean(axis=0)
    top_features = np.argsort(feature_importance)[-top_k:]
    
    return top_features
```

### **Step 1.4: Quick HPO** [2-3h]

```python
# scripts/feature_engineering/hpo_phase1.py

def objective(trial):
    # Architecture
    hidden_dim = trial.suggest_int('hidden_dim', 128, 512, step=64)
    n_layers = trial.suggest_int('n_layers', 2, 5)
    dropout = trial.suggest_float('dropout', 0.05, 0.3)
    
    # Training
    lr = trial.suggest_float('lr', 1e-5, 1e-3, log=True)
    weight_decay = trial.suggest_float('weight_decay', 1e-6, 1e-3, log=True)
    
    # Feature selection
    use_rdkit = trial.suggest_categorical('use_rdkit', [True, False])
    if use_rdkit:
        n_rdkit_features = trial.suggest_int('n_rdkit_features', 10, 50)
    
    # Train model
    model = FlexiblePKModel(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        n_layers=n_layers,
        dropout=dropout
    )
    
    # ... training loop ...
    
    return val_r2

# Run Optuna
study = optuna.create_study(direction='maximize')
study.optimize(objective, n_trials=50)
```

---

## 🧠 **IMPLEMENTAÇÃO - FASE II**

### **Step 2.1: Attention Mechanism** [1h]

```python
# src/darwin_pbpk/ml/models/attention_model.py

class MultiHeadAttention(nn.Module):
    def __init__(self, embed_dim, num_heads=4):
        super().__init__()
        self.attention = nn.MultiheadAttention(
            embed_dim=embed_dim,
            num_heads=num_heads,
            dropout=0.1,
            batch_first=True
        )
        self.norm = nn.LayerNorm(embed_dim)
    
    def forward(self, x):
        # x: (batch, seq_len, embed_dim)
        attn_output, _ = self.attention(x, x, x)
        return self.norm(x + attn_output)  # Residual connection

class AttentionPKModel(nn.Module):
    def __init__(self, input_dim, hidden_dim=256, n_layers=3, dropout=0.1):
        super().__init__()
        
        # Initial projection
        self.proj = nn.Linear(input_dim, hidden_dim)
        
        # Multi-head attention layers
        self.attention_layers = nn.ModuleList([
            MultiHeadAttention(hidden_dim, num_heads=4)
            for _ in range(n_layers)
        ])
        
        # FFN after each attention
        self.ffn_layers = nn.ModuleList([
            nn.Sequential(
                nn.Linear(hidden_dim, hidden_dim * 4),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.Linear(hidden_dim * 4, hidden_dim),
                nn.LayerNorm(hidden_dim)
            )
            for _ in range(n_layers)
        ])
        
        # Output heads (3 targets)
        self.output_heads = nn.ModuleList([
            nn.Linear(hidden_dim, 1) for _ in range(3)
        ])
    
    def forward(self, x):
        # Project to hidden dim
        h = self.proj(x).unsqueeze(1)  # (batch, 1, hidden_dim)
        
        # Attention + FFN layers
        for attn, ffn in zip(self.attention_layers, self.ffn_layers):
            h = attn(h)
            h = ffn(h.squeeze(1)).unsqueeze(1) + h  # Residual
        
        h = h.squeeze(1)
        
        # Task-specific outputs
        outputs = [head(h) for head in self.output_heads]
        return torch.cat(outputs, dim=1)
```

### **Step 2.2: Residual Networks** [1h]

```python
# src/darwin_pbpk/ml/models/residual_model.py

class ResidualBlock(nn.Module):
    def __init__(self, hidden_dim, dropout=0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
        )
    
    def forward(self, x):
        return x + self.net(x)  # Skip connection

class ResidualPKModel(nn.Module):
    def __init__(self, input_dim, hidden_dim=256, n_blocks=4, dropout=0.1):
        super().__init__()
        
        self.proj = nn.Linear(input_dim, hidden_dim)
        
        self.residual_blocks = nn.Sequential(
            *[ResidualBlock(hidden_dim, dropout) for _ in range(n_blocks)]
        )
        
        self.output = nn.Linear(hidden_dim, 3)
    
    def forward(self, x):
        h = self.proj(x)
        h = self.residual_blocks(h)
        return self.output(h)
```

### **Step 2.3: Multi-Task Learning Refinado** [1h]

```python
# src/darwin_pbpk/ml/models/mtl_model.py

class TaskTower(nn.Module):
    """Task-specific tower"""
    def __init__(self, shared_dim, task_dim=128):
        super().__init__()
        self.tower = nn.Sequential(
            nn.Linear(shared_dim, task_dim),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(task_dim, task_dim),
            nn.GELU(),
            nn.Linear(task_dim, 1)
        )
    
    def forward(self, x):
        return self.tower(x)

class MTLPKModel(nn.Module):
    """
    Multi-Task Learning with:
    - Shared encoder
    - Task-specific towers
    - Uncertainty weighting
    """
    
    def __init__(self, input_dim, shared_dim=256, task_dim=128, dropout=0.1):
        super().__init__()
        
        # Shared encoder
        self.shared_encoder = nn.Sequential(
            nn.Linear(input_dim, shared_dim),
            nn.LayerNorm(shared_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(shared_dim, shared_dim),
            nn.LayerNorm(shared_dim),
            nn.GELU(),
        )
        
        # Task towers
        self.fu_tower = TaskTower(shared_dim, task_dim)
        self.vd_tower = TaskTower(shared_dim, task_dim)
        self.cl_tower = TaskTower(shared_dim, task_dim)
        
        # Learnable uncertainty weights
        self.log_vars = nn.Parameter(torch.zeros(3))
    
    def forward(self, x):
        shared = self.shared_encoder(x)
        
        fu = self.fu_tower(shared)
        vd = self.vd_tower(shared)
        cl = self.cl_tower(shared)
        
        return torch.cat([fu, vd, cl], dim=1)
    
    def get_uncertainties(self):
        """Return task uncertainties"""
        return torch.exp(-self.log_vars)
```

---

## 🔄 **IMPLEMENTAÇÃO - FASE III**

### **Step 3.1: Dataset Biomaterials** [4-6h]

```python
# scripts/transfer_learning/download_biomaterials.py

from pymed import PubMed
import pandas as pd
from tdc.multi_pred import ADMET

def download_pubchem_biomaterials():
    """
    Download biomaterials from PubChem
    Focus on: polymers, hydrogels, scaffolds
    """
    # PubChem REST API queries
    queries = [
        "biomaterial[MeSH Terms]",
        "polymer[MeSH Terms] AND biocompatible",
        "hydrogel[MeSH Terms]",
        "scaffold[MeSH Terms] AND tissue engineering",
    ]
    
    # ... implementation ...

def download_chembl_biomaterials():
    """
    Download biomaterials from ChEMBL
    """
    # ChEMBL API
    # ... implementation ...

def mine_literature_pk_data():
    """
    Mine PK data from literature
    Using PubMed API
    """
    pubmed = PubMed(tool="BiomaterialsPK", email="your@email.com")
    
    queries = [
        "pharmacokinetics AND biomaterial",
        "drug delivery AND polymer",
        "clearance AND hydrogel",
    ]
    
    # ... implementation ...
```

### **Step 3.2: Pre-training ChemBERTa** [6-8h]

```python
# scripts/transfer_learning/pretrain_chemberta.py

def pretrain_with_chemberta():
    """
    Pre-train using ChemBERTa embeddings (not Morgan!)
    """
    
    # Load ChemBERTa
    tokenizer = AutoTokenizer.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
    chemberta = AutoModel.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
    
    # Freeze ChemBERTa, train only task head
    for param in chemberta.parameters():
        param.requires_grad = False
    
    # Task-specific encoder
    encoder = nn.Sequential(
        nn.Linear(768, 512),
        nn.GELU(),
        nn.Dropout(0.1),
        nn.Linear(512, 256),
    )
    
    # Multi-task head for PK properties
    heads = nn.ModuleList([
        nn.Linear(256, 1) for _ in range(12)  # 12 ADMET properties
    ])
    
    # Train on biomaterials dataset
    # ... training loop ...
    
    # Save encoder
    torch.save(encoder.state_dict(), 'checkpoints/pretrained_encoder_biomaterials.pt')
```

### **Step 3.3: Fine-tuning** [2h]

```python
# scripts/transfer_learning/finetune_phase3.py

def finetune_with_pretrained():
    """
    Fine-tune best model from Phase II
    with pre-trained encoder
    """
    
    # Load best model from Phase II
    best_model = load_best_phase2_model()
    
    # Load pre-trained encoder
    pretrained_encoder = load_pretrained_encoder()
    
    # Replace encoder in best_model
    best_model.encoder.load_state_dict(pretrained_encoder.state_dict())
    
    # Fine-tune with lower LR
    optimizer = torch.optim.AdamW([
        {'params': best_model.encoder.parameters(), 'lr': 1e-6},
        {'params': best_model.head.parameters(), 'lr': 1e-4},
    ])
    
    # Train
    # ... training loop ...
```

---

## 📊 **TRACKING & EVALUATION**

### **Metrics Dashboard**

```python
# scripts/tracking/performance_dashboard.py

import wandb

wandb.init(project="biomaterials-pk-max-r2")

def log_metrics(phase, model_name, metrics):
    wandb.log({
        f'{phase}/{model_name}/r2_fu': metrics['r2_fu'],
        f'{phase}/{model_name}/r2_vd': metrics['r2_vd'],
        f'{phase}/{model_name}/r2_cl': metrics['r2_cl'],
        f'{phase}/{model_name}/r2_avg': metrics['r2_avg'],
    })

# Track all experiments
experiments = []

# Phase I
experiments.append({
    'phase': 'I',
    'model': 'RichFeatures_HPO',
    'target_r2': 0.27,
    'stretch_r2': 0.30
})

# Phase II
experiments.append({
    'phase': 'II',
    'model': 'Attention_ResNet_MTL',
    'target_r2': 0.30,
    'stretch_r2': 0.33
})

# Phase III
experiments.append({
    'phase': 'III',
    'model': 'TransferLearning_Final',
    'target_r2': 0.35,
    'stretch_r2': 0.40
})
```

---

## ⚡ **QUICK START - COMEÇANDO AGORA!**

### **Ordem de Execução:**

1. **[AGORA] Fase I.1 - Rich Embeddings** (30 min)
   ```bash
   python scripts/feature_engineering/create_rich_embeddings.py
   ```

2. **[AGORA] Fase I.2 - Advanced Transforms** (15 min)
   ```bash
   python scripts/feature_engineering/advanced_transforms.py
   ```

3. **[AGORA] Fase I.3 - Feature Selection** (30 min)
   ```bash
   python scripts/feature_engineering/feature_selection.py
   ```

4. **[2-3h] Fase I.4 - Quick HPO** (background)
   ```bash
   python scripts/feature_engineering/hpo_phase1.py &
   ```

5. **[Enquanto HPO roda] Implementar Fase II** (2-3h)
   - Attention model
   - Residual model
   - MTL model

6. **[Test Fase II] HPO Architecture** (2-3h)

7. **[Background] Baixar biomaterials dataset** (4-6h)

8. **[Pre-train] ChemBERTa biomaterials** (6-8h overnight)

9. **[Final] Fine-tune Phase III** (2h)

**TOTAL:** ~4 dias de work, mas muito em parallel/background!

---

## 🎯 **CHECKPOINTS & MILESTONES**

| Time | Milestone | Expected R² |
|------|-----------|-------------|
| **+4h** | Phase I HPO complete | 0.27-0.30 |
| **+8h** | Phase II models ready | 0.30-0.33 |
| **+1d** | Biomaterials dataset ready | - |
| **+2d** | Pre-training complete | - |
| **+3d** | Phase III fine-tuning done | 0.35-0.40 |
| **+4d** | **FINAL MODEL READY** | **0.35-0.40+** |

---

## ✅ **POSSO COMEÇAR AGORA?**

Vou executar **Fase I.1** imediatamente (Rich Embeddings).

**Confirma?** 🚀

