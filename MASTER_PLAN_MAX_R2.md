# 🎯 MASTER PLAN: Maximizar R² ao Limite Absoluto

**Objetivo**: R² >> 0.30 (20% acima do target!)  
**Restrições**: NENHUMA - tempo ilimitado  
**Filosofia**: "Se pode ser melhor, não está pronto" - Dr. Agourakis

---

## 📊 **ESTADO ATUAL vs POTENCIAL**

```
Baseline (Trial 37):       R² = 0.240
+ Physics β=0.0001:        R² = 0.247  (+2.7%)
Target Original:           R² = 0.250
──────────────────────────────────────────
NOVO TARGET AMBICIOSO:     R² = 0.30-0.35  🎯🚀
STRETCH GOAL:              R² = 0.40+      🌟
```

---

## 🔬 **FASE 1: HPO COM PHYSICS (Week 3A)** 

**Duração**: 2-3 dias  
**Expectativa**: R² = 0.25-0.27

### **1.1: Optuna Round 2 - Com Physics Integrado**

```python
# scripts/optuna_hpo_with_physics.py

def objective(trial):
    # Hyperparameters expandidos
    hidden_dim = trial.suggest_int('hidden_dim', 64, 512)  # Expandido!
    n_layers = trial.suggest_int('n_layers', 2, 6)  # Mais layers
    dropout = trial.suggest_float('dropout', 0.05, 0.4)
    lr = trial.suggest_float('lr', 5e-5, 5e-3, log=True)  # Range maior
    weight_decay = trial.suggest_float('weight_decay', 1e-6, 1e-3, log=True)
    
    # Novos hiperparâmetros
    activation = trial.suggest_categorical('activation', ['relu', 'gelu', 'silu', 'elu'])
    batch_size = trial.suggest_categorical('batch_size', [16, 32, 64])
    use_batch_norm = trial.suggest_categorical('use_batch_norm', [True, False])
    use_layer_norm = trial.suggest_categorical('use_layer_norm', [True, False])
    
    # Physics SEMPRE ON
    physics_beta = 0.0001
    
    # Loss com physics
    loss = huber_loss(pred, y) + physics_beta * physics_loss(pred)
    
    return val_r2

# Run 100 trials (não 50!)
study.optimize(objective, n_trials=100, n_jobs=4)  # Paralelo!
```

**Expectativa**: R² = 0.25-0.27 (+1-5% sobre atual)

---

## 🧠 **FASE 2: FEATURE ENGINEERING AVANÇADO (Week 3B)**

**Duração**: 2-3 dias  
**Expectativa**: R² = 0.27-0.30

### **2.1: Embeddings Mais Poderosos**

```python
# Testar embeddings maiores/melhores
embeddings_to_test = [
    'ChemBERTa-77M-MLM',      # Atual (768d)
    'ChemBERTa-77M-MTR',      # Multi-task (768d)
    'MolFormer-XL',           # 1024d
    'Uni-Mol',                # 512d (3D-aware)
    'ChemGPT',                # 768d (generativo)
    'MolT5',                  # 1024d (transformer)
]

# Ensemble de embeddings!
combined_embeddings = concatenate([
    chemberta_768d,
    molformer_1024d,
    unimol_512d
])  # Total: 2304d

# PCA para reduzir dimensionalidade
pca = PCA(n_components=1024, whiten=True)
final_embeddings = pca.fit_transform(combined_embeddings)
```

**Expectativa**: +2-5% melhoria

---

### **2.2: Molecular Descriptors Adicionais**

```python
# Além dos 10 KEC features, adicionar:
additional_features = [
    # Topológicos
    'BertzCT',              # Complexidade topológica
    'Chi0', 'Chi1', 'Chi2', # Conectividade molecular
    'Kappa1', 'Kappa2',     # Shape index
    
    # Eletrônicos
    'MaxPartialCharge',
    'MinPartialCharge',
    'TPSA',                 # Área superficial polar
    
    # Hidrofobicidade
    'MolLogP',
    'MolMR',                # Refração molar
    
    # 3D (se disponível)
    'PMI1', 'PMI2', 'PMI3', # Principal moments of inertia
    'Asphericity',
    'Eccentricity',
    
    # Farmacóforo
    'NumHDonors',
    'NumHAcceptors',
    'NumRotatableBonds',
    'NumAromaticRings',
    
    # QED (Drug-likeness)
    'qed',
]

# Total: ~30 features
# Testar com feature selection (LASSO, RF importance)
```

**Expectativa**: +1-3% melhoria

---

### **2.3: Target Engineering**

```python
# Testar transformações alternativas para targets

# fu: Além de logit, testar
fu_transforms = [
    'logit',           # Atual
    'arcsin_sqrt',     # Binomial
    'log_odds',        # Alternativo
    'beta_transform',  # Beta distribution
]

# vd, cl: Além de log1p, testar
other_transforms = [
    'log1p',          # Atual
    'log10',          # Base 10
    'box_cox',        # Automaticamente otimizado
    'yeo_johnson',    # Permite negativos
    'quantile',       # Gaussianização
]

# Grid search para melhor combinação
best_combo = grid_search_transforms(fu_transforms, other_transforms)
```

**Expectativa**: +0.5-2% melhoria

---

## 🏗️ **FASE 3: ARQUITETURAS AVANÇADAS (Week 3C)**

**Duração**: 3-4 dias  
**Expectativa**: R² = 0.30-0.33

### **3.1: Attention Mechanisms**

```python
class AttentionPKPredictor(nn.Module):
    def __init__(self, input_dim=768, hidden_dim=256):
        super().__init__()
        
        # Multi-head self-attention
        self.attention = nn.MultiheadAttention(
            embed_dim=input_dim,
            num_heads=8,
            dropout=0.1
        )
        
        # Feed-forward network
        self.ffn = nn.Sequential(
            nn.Linear(input_dim, hidden_dim * 4),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim * 4, hidden_dim),
        )
        
        # Residual + LayerNorm
        self.layer_norm1 = nn.LayerNorm(input_dim)
        self.layer_norm2 = nn.LayerNorm(hidden_dim)
        
        # Output heads (per-target)
        self.fu_head = nn.Linear(hidden_dim, 1)
        self.vd_head = nn.Linear(hidden_dim, 1)
        self.cl_head = nn.Linear(hidden_dim, 1)
    
    def forward(self, x):
        # x: (batch, 768)
        x = x.unsqueeze(0)  # (1, batch, 768)
        
        # Self-attention
        attn_out, _ = self.attention(x, x, x)
        x = self.layer_norm1(x + attn_out)
        
        # Feed-forward
        x = x.squeeze(0)  # (batch, 768)
        x = self.ffn(x)
        x = self.layer_norm2(x)
        
        # Per-target predictions
        fu = self.fu_head(x)
        vd = self.vd_head(x)
        cl = self.cl_head(x)
        
        return torch.cat([fu, vd, cl], dim=1)
```

**Expectativa**: +3-5% melhoria

---

### **3.2: Residual Connections & Skip Paths**

```python
class ResidualPKPredictor(nn.Module):
    def __init__(self, input_dim=768, hidden_dim=256, n_blocks=4):
        super().__init__()
        
        self.input_proj = nn.Linear(input_dim, hidden_dim)
        
        # Residual blocks
        self.blocks = nn.ModuleList([
            ResidualBlock(hidden_dim) for _ in range(n_blocks)
        ])
        
        # Skip connection from input to output
        self.skip_proj = nn.Linear(input_dim, hidden_dim)
        
        self.output = nn.Linear(hidden_dim, 3)
    
    def forward(self, x):
        # Main path
        h = self.input_proj(x)
        for block in self.blocks:
            h = block(h)
        
        # Skip path
        skip = self.skip_proj(x)
        
        # Combine
        h = h + skip
        
        return self.output(h)

class ResidualBlock(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(dim, dim * 2),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(dim * 2, dim),
        )
        self.norm = nn.LayerNorm(dim)
    
    def forward(self, x):
        return self.norm(x + self.net(x))
```

**Expectativa**: +2-4% melhoria

---

### **3.3: Multi-Task Learning Refinado**

```python
class MTLWithUncertaintyWeighting(nn.Module):
    """
    Multi-task learning com uncertainty weighting
    (Kendall et al., 2018)
    """
    def __init__(self, backbone):
        super().__init__()
        self.backbone = backbone
        
        # Learnable task uncertainties (log variance)
        self.log_var_fu = nn.Parameter(torch.zeros(1))
        self.log_var_vd = nn.Parameter(torch.zeros(1))
        self.log_var_cl = nn.Parameter(torch.zeros(1))
    
    def forward(self, x, y_true=None):
        pred = self.backbone(x)
        
        if y_true is not None:
            # Compute loss per target
            loss_fu = F.mse_loss(pred[:, 0], y_true[:, 0])
            loss_vd = F.mse_loss(pred[:, 1], y_true[:, 1])
            loss_cl = F.mse_loss(pred[:, 2], y_true[:, 2])
            
            # Uncertainty weighting
            precision_fu = torch.exp(-self.log_var_fu)
            precision_vd = torch.exp(-self.log_var_vd)
            precision_cl = torch.exp(-self.log_var_cl)
            
            loss = (
                precision_fu * loss_fu + self.log_var_fu +
                precision_vd * loss_vd + self.log_var_vd +
                precision_cl * loss_cl + self.log_var_cl
            )
            
            return pred, loss
        
        return pred
```

**Expectativa**: +1-3% melhoria

---

## 🎨 **FASE 4: DATA AUGMENTATION (Week 3D)**

**Duração**: 1-2 dias  
**Expectativa**: R² = 0.33-0.35

### **4.1: SMILES Augmentation**

```python
def augment_smiles(smiles, n_augmentations=5):
    """
    Gerar SMILES canonicamente equivalentes
    mas sintaticamente diferentes
    """
    mol = Chem.MolFromSmiles(smiles)
    augmented = []
    
    for _ in range(n_augmentations):
        # Randomizar ordem dos átomos
        new_mol = Chem.RenumberAtoms(mol, 
            list(np.random.permutation(mol.GetNumAtoms()))
        )
        new_smiles = Chem.MolToSmiles(new_mol, canonical=False)
        augmented.append(new_smiles)
    
    return augmented

# Durante treinamento:
for epoch in range(100):
    for smiles, y in train_loader:
        # Augmentar SMILES
        aug_smiles = [augment_smiles(s, n=3) for s in smiles]
        
        # Gerar embeddings para cada augmentação
        aug_embeddings = [get_embedding(s) for s in aug_smiles]
        
        # Treinar com todos
        for emb in aug_embeddings:
            loss = model(emb, y)
            loss.backward()
```

**Expectativa**: +2-4% melhoria

---

### **4.2: Mixup & Manifold Mixup**

```python
def mixup(x1, x2, y1, y2, alpha=0.4):
    """Mixup augmentation (Zhang et al., 2018)"""
    lam = np.random.beta(alpha, alpha)
    x = lam * x1 + (1 - lam) * x2
    y = lam * y1 + (1 - lam) * y2
    return x, y

# Durante treinamento:
for batch_x, batch_y in train_loader:
    # Shuffle batch
    indices = torch.randperm(batch_x.size(0))
    x2 = batch_x[indices]
    y2 = batch_y[indices]
    
    # Mixup
    x_mixed, y_mixed = mixup(batch_x, x2, batch_y, y2)
    
    # Train
    pred = model(x_mixed)
    loss = criterion(pred, y_mixed)
```

**Expectativa**: +1-2% melhoria

---

## 🤖 **FASE 5: ENSEMBLE ULTRA-SOFISTICADO (Week 4A)**

**Duração**: 2-3 dias  
**Expectativa**: R² = 0.35-0.38

### **5.1: Stacked Generalization**

```python
# Layer 1: Diverse base models
base_models = [
    AttentionPKPredictor(),     # Attention-based
    ResidualPKPredictor(),      # Residual
    SimpleMLP(),                # Baseline MLP
    TabNet(),                   # Tabular attention
    XGBoost(),                  # Gradient boosting
]

# Train all base models
base_predictions_train = []
base_predictions_val = []

for model in base_models:
    model.fit(X_train, y_train)
    base_predictions_train.append(model.predict(X_train))
    base_predictions_val.append(model.predict(X_val))

# Stack predictions
X_meta_train = np.column_stack(base_predictions_train)
X_meta_val = np.column_stack(base_predictions_val)

# Layer 2: Meta-learner
meta_learner = Ridge(alpha=1.0)  # Simple linear combiner
meta_learner.fit(X_meta_train, y_train)

# Final prediction
final_pred = meta_learner.predict(X_meta_val)
```

**Expectativa**: +3-5% sobre melhor modelo individual

---

### **5.2: Bayesian Model Averaging**

```python
# Treinar múltiplos modelos com seeds diferentes
models = []
weights = []

for seed in range(20):  # 20 seeds!
    set_seed(seed)
    model = train_best_architecture(seed=seed)
    val_r2 = evaluate(model, val_loader)
    
    models.append(model)
    weights.append(val_r2 ** 3)  # Cubic weighting (favorece melhores)

# Normalize weights
weights = np.array(weights)
weights = weights / weights.sum()

# BMA prediction
def bma_predict(x):
    preds = []
    for model, w in zip(models, weights):
        pred = model(x).detach().cpu().numpy()
        preds.append(w * pred)
    return np.sum(preds, axis=0)
```

**Expectativa**: +2-4% sobre single model

---

## 🔬 **FASE 6: TRANSFER LEARNING & SEMI-SUPERVISED (Week 4B)**

**Duração**: 2-3 dias  
**Expectativa**: R² = 0.38-0.40+

### **6.1: Pre-train on Large External Datasets**

```python
# Fase 1: Pre-train em datasets grandes públicos
external_datasets = [
    'ChEMBL_ADMET',      # ~500K compostos
    'PubChem_BioAssay',  # ~1M compostos
    'ZINC15',            # ~10M compostos (propriedades calculadas)
]

# Pre-train com self-supervised + supervised mix
def pretrain(model, large_dataset):
    # Self-supervised: Masked embedding prediction
    for batch in large_dataset:
        # Mask random dimensions of embedding
        masked_emb = mask_random(batch.embedding)
        pred_emb = model.encoder(masked_emb)
        loss_ssl = mse_loss(pred_emb, batch.embedding)
        
        # Supervised (se labels disponíveis)
        if batch.has_labels:
            pred = model(batch.embedding)
            loss_sup = huber_loss(pred, batch.labels)
            loss = loss_ssl + 0.5 * loss_sup
        else:
            loss = loss_ssl
        
        loss.backward()

# Fase 2: Fine-tune no nosso dataset pequeno
model_pretrained = pretrain(model, external_datasets)
model_finetuned = finetune(model_pretrained, our_dataset)
```

**Expectativa**: +5-10% melhoria (GRANDE impacto!)

---

### **6.2: Semi-Supervised com Pseudo-Labels**

```python
# Se temos moléculas sem labels PK
unlabeled_molecules = load_unlabeled_data()  # Ex: 10K moléculas

# Pseudo-labeling iterativo
for iteration in range(10):
    # Gerar pseudo-labels com modelo atual
    pseudo_labels = model.predict(unlabeled_molecules)
    
    # Filtrar por confiança (ensemble std)
    confidence = compute_ensemble_std(pseudo_labels)
    high_conf_mask = confidence < threshold
    
    # Adicionar high-confidence ao training set
    X_train_aug = torch.cat([X_train, unlabeled_molecules[high_conf_mask]])
    y_train_aug = torch.cat([y_train, pseudo_labels[high_conf_mask]])
    
    # Re-train
    model = train(X_train_aug, y_train_aug)
```

**Expectativa**: +2-5% se unlabeled data disponível

---

## 🎯 **FASE 7: NEURAL ARCHITECTURE SEARCH (Week 4C)**

**Duração**: 3-5 dias  
**Expectativa**: R² = 0.40+

### **7.1: AutoML com Ray Tune**

```python
from ray import tune
from ray.tune.schedulers import ASHAScheduler

def train_model_ray(config):
    model = build_model(
        hidden_dims=[config['dim1'], config['dim2'], config['dim3']],
        activations=[config['act1'], config['act2'], config['act3']],
        dropout=config['dropout'],
        use_attention=config['use_attention'],
        use_residual=config['use_residual'],
    )
    
    # Train
    val_r2 = train_and_evaluate(model)
    
    tune.report(r2=val_r2)

# Define search space
config = {
    'dim1': tune.choice([64, 128, 256, 512]),
    'dim2': tune.choice([64, 128, 256, 512]),
    'dim3': tune.choice([32, 64, 128, 256]),
    'act1': tune.choice(['relu', 'gelu', 'silu', 'elu']),
    'act2': tune.choice(['relu', 'gelu', 'silu', 'elu']),
    'act3': tune.choice(['relu', 'gelu', 'silu']),
    'dropout': tune.uniform(0.0, 0.5),
    'use_attention': tune.choice([True, False]),
    'use_residual': tune.choice([True, False]),
}

# Run NAS
analysis = tune.run(
    train_model_ray,
    config=config,
    num_samples=200,  # Test 200 architectures!
    scheduler=ASHAScheduler(),
    resources_per_trial={'gpu': 1}
)

best_config = analysis.best_config
```

**Expectativa**: +5-8% sobre hand-designed architectures

---

## 📊 **ROADMAP COMPLETO**

| Fase | Duração | Técnica | R² Esperado | Ganho |
|------|---------|---------|-------------|-------|
| **Atual** | - | Trial 37 + Physics | 0.247 | - |
| **Fase 1** | 2-3d | HPO com Physics | 0.25-0.27 | +1-5% |
| **Fase 2** | 2-3d | Feature Engineering | 0.27-0.30 | +7-12% |
| **Fase 3** | 3-4d | Arquiteturas Avançadas | 0.30-0.33 | +21-34% |
| **Fase 4** | 1-2d | Data Augmentation | 0.33-0.35 | +34-42% |
| **Fase 5** | 2-3d | Ensemble Sofisticado | 0.35-0.38 | +42-54% |
| **Fase 6** | 2-3d | Transfer + Semi-Sup | 0.38-0.40 | +54-62% |
| **Fase 7** | 3-5d | Neural Architecture Search | **0.40+** | **62%+** |
| **TOTAL** | **16-23 dias** | **ALL OF THE ABOVE** | **0.40-0.45** | **62-82%+** |

---

## 🚀 **COMEÇAR AGORA?**

### **Plano de Execução Imediato**

**Prioridade 1 (High Impact, Quick Win)**:
1. ✅ **Fase 1**: HPO com Physics (2-3 dias, +1-5%)
2. ✅ **Fase 2**: Feature Engineering (2-3 dias, +7-12%)

**Prioridade 2 (High Impact, Moderate Time)**:
3. ✅ **Fase 6**: Transfer Learning (2-3 dias, +54-62%) ← HUGE!
4. ✅ **Fase 3**: Arquiteturas Avançadas (3-4 dias, +21-34%)

**Prioridade 3 (Refinamento)**:
5. ✅ **Fase 5**: Ensemble (2-3 dias, +42-54%)
6. ✅ **Fase 4**: Data Augmentation (1-2 dias, +34-42%)

**Prioridade 4 (Final Push)**:
7. ✅ **Fase 7**: NAS (3-5 dias, +62%+)

---

## ✅ **CONFIRMAÇÃO FINAL**

**Dr. Agourakis, podemos começar com:**

**A)** Fase 1 + 2 (HPO + Features) → Quick wins em 4-6 dias  
**B)** Ir direto para Fase 6 (Transfer Learning) → Maior impacto potencial  
**C)** Fazer TUDO sequencialmente (16-23 dias) → R² = 0.40+  
**D)** Outra estratégia?

**Aguardando ordem de ataque...** 🎯🚀

