#!/usr/bin/env python3
"""
Versão ROBUSTA do fine-tuning com tratamento de NaN
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pickle
from tqdm import tqdm
import logging

from scripts.transfer_learning.pretrain_with_tdc import PretrainEncoder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PKFineTuneModel(nn.Module):
    """Model para fine-tuning"""
    
    def __init__(
        self,
        pretrained_encoder: PretrainEncoder,
        latent_dim: int = 256,
        hidden_dim: int = 128,
        n_layers: int = 2,
        dropout: float = 0.1,
        freeze_encoder: bool = True
    ):
        super().__init__()
        
        self.encoder = pretrained_encoder
        
        if freeze_encoder:
            for param in self.encoder.parameters():
                param.requires_grad = False
        
        # Task-specific head
        layers = []
        in_dim = latent_dim
        
        for _ in range(n_layers):
            layers.extend([
                nn.Linear(in_dim, hidden_dim),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.LayerNorm(hidden_dim),
            ])
            in_dim = hidden_dim
        
        self.head = nn.Sequential(*layers)
        self.output = nn.Linear(hidden_dim, 3)
    
    def forward(self, x):
        z = self.encoder(x)
        h = self.head(z)
        pred = self.output(h)
        return pred


class PKDataset(Dataset):
    def __init__(self, embeddings: np.ndarray, labels: np.ndarray):
        self.embeddings = torch.FloatTensor(embeddings)
        self.labels = torch.FloatTensor(labels)
    
    def __len__(self):
        return len(self.embeddings)
    
    def __getitem__(self, idx):
        return self.embeddings[idx], self.labels[idx]


def safe_logit(x: np.ndarray, epsilon: float = 1e-6) -> np.ndarray:
    """
    Safe logit transform with clipping to avoid extreme values
    """
    x_clipped = np.clip(x, epsilon, 1 - epsilon)
    return np.log(x_clipped / (1 - x_clipped))


def main():
    logger.info("=" * 60)
    logger.info("TRANSFER LEARNING - FINE-TUNING ROBUSTO")
    logger.info("=" * 60)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Device: {device}")
    
    # Load pre-trained encoder
    logger.info("\n📥 Loading pre-trained encoder...")
    encoder = PretrainEncoder(input_dim=2048, hidden_dim=512, latent_dim=256, n_layers=4)
    
    try:
        encoder.load_state_dict(torch.load('checkpoints/pretrained_encoder_tdc_ssl.pt'))
        logger.info("✅ Loaded pre-trained encoder")
    except:
        logger.error("❌ Failed to load pre-trained encoder!")
        return
    
    # Load dataset
    logger.info("\n📊 Loading dataset...")
    
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Generate Morgan FPs
    logger.info("\n🧪 Generating Morgan Fingerprints...")
    from rdkit import Chem
    from rdkit.Chem import AllChem
    
    def smiles_to_morgan(smiles_list):
        fps = []
        valid_smiles = []
        
        for smi in smiles_list:
            mol = Chem.MolFromSmiles(smi)
            if mol is not None:
                fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=2048)
                fps.append(np.array(fp))
                valid_smiles.append(smi)
        
        return np.array(fps), valid_smiles
    
    all_smiles = []
    for split in ['train', 'val', 'test']:
        all_smiles.extend(data_splits[split]['dataframe']['smiles'].tolist())
    
    unique_smiles = list(set(all_smiles))
    embeddings, smiles_list = smiles_to_morgan(unique_smiles)
    smiles_to_idx = {s: i for i, s in enumerate(smiles_list)}
    
    logger.info(f"  Generated {len(embeddings)} Morgan FPs")
    
    # Prepare data with SAFE transforms
    def prepare_data(split_name):
        df = data_splits[split_name]['dataframe'].copy()
        
        # CRITICAL: Drop rows with NaN in target variables!
        before_drop = len(df)
        df = df.dropna(subset=['fu', 'vd', 'clearance'])
        after_drop = len(df)
        
        if after_drop < before_drop:
            logger.info(f"  {split_name}: Dropped {before_drop - after_drop} rows with NaN targets")
        
        # Get embeddings for this split
        indices = [smiles_to_idx[s] for s in df['smiles'].values]
        X = embeddings[indices]
        
        # SAFE transformations
        fu_transformed = safe_logit(df['fu'].values, epsilon=1e-6)
        vd_transformed = np.log1p(df['vd'].values)
        cl_transformed = np.log1p(df['clearance'].values)
        
        # Additional clipping para segurança
        fu_transformed = np.clip(fu_transformed, -10, 10)
        vd_transformed = np.clip(vd_transformed, -10, 10)
        cl_transformed = np.clip(cl_transformed, -10, 10)
        
        y = np.column_stack([fu_transformed, vd_transformed, cl_transformed])
        
        logger.info(f"  {split_name}: X={X.shape}, y={y.shape}")
        logger.info(f"    fu range: [{fu_transformed.min():.2f}, {fu_transformed.max():.2f}]")
        logger.info(f"    vd range: [{vd_transformed.min():.2f}, {vd_transformed.max():.2f}]")
        logger.info(f"    cl range: [{cl_transformed.min():.2f}, {cl_transformed.max():.2f}]")
        
        return X, y
    
    X_train, y_train = prepare_data('train')
    X_val, y_val = prepare_data('val')
    X_test, y_test = prepare_data('test')
    
    # Create data loaders
    train_dataset = PKDataset(X_train, y_train)
    val_dataset = PKDataset(X_val, y_val)
    test_dataset = PKDataset(X_test, y_test)
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # Build model
    logger.info("\n🏗️  Building model...")
    
    model = PKFineTuneModel(
        pretrained_encoder=encoder,
        latent_dim=256,
        hidden_dim=128,
        n_layers=2,
        dropout=0.1,
        freeze_encoder=False  # Unfreeze tudo de uma vez
    )
    
    model = model.to(device)
    
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    logger.info(f"  Trainable params: {trainable_params:,}")
    
    # Training
    logger.info("\n🎯 Starting training...")
    
    criterion = nn.HuberLoss(delta=1.93)
    
    # Learning rates MUITO menores para evitar instabilidade
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-5, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='max', factor=0.5, patience=10
    )
    
    best_val_r2 = -float('inf')
    patience_counter = 0
    MAX_PATIENCE = 20
    N_EPOCHS = 100
    
    for epoch in range(N_EPOCHS):
        # Train
        model.train()
        train_loss = 0.0
        
        pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{N_EPOCHS}")
        for batch_x, batch_y in pbar:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)
            
            optimizer.zero_grad()
            
            pred = model(batch_x)
            loss = criterion(pred, batch_y)
            
            # Check for NaN
            if torch.isnan(loss):
                logger.error(f"❌ NaN loss detected at epoch {epoch+1}!")
                logger.error(f"  Pred range: [{pred.min().item():.2f}, {pred.max().item():.2f}]")
                logger.error(f"  Target range: [{batch_y.min().item():.2f}, {batch_y.max().item():.2f}]")
                return
            
            loss.backward()
            
            # GRADIENT CLIPPING agressivo
            torch.nn.utils.clip_grad_norm_(model.parameters(), 0.5)
            
            optimizer.step()
            
            train_loss += loss.item()
            pbar.set_postfix({'loss': loss.item()})
        
        train_loss /= len(train_loader)
        
        # Validation
        model.eval()
        val_loss = 0.0
        all_preds = []
        all_targets = []
        
        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                batch_x = batch_x.to(device)
                batch_y = batch_y.to(device)
                
                pred = model(batch_x)
                loss = criterion(pred, batch_y)
                val_loss += loss.item()
                
                all_preds.append(pred.cpu().numpy())
                all_targets.append(batch_y.cpu().numpy())
        
        val_loss /= len(val_loader)
        
        all_preds = np.vstack(all_preds)
        all_targets = np.vstack(all_targets)
        
        from sklearn.metrics import r2_score
        val_r2 = r2_score(all_targets, all_preds)
        
        logger.info(
            f"Epoch {epoch+1}/{N_EPOCHS}: "
            f"Train Loss = {train_loss:.4f}, "
            f"Val Loss = {val_loss:.4f}, "
            f"Val R² = {val_r2:.4f}"
        )
        
        scheduler.step(val_r2)
        
        # Save best
        if val_r2 > best_val_r2:
            best_val_r2 = val_r2
            torch.save(model.state_dict(), 'checkpoints/finetuned_model_robust_best.pt')
            logger.info(f"  ✅ New best! Val R² = {best_val_r2:.4f}")
            patience_counter = 0
        else:
            patience_counter += 1
        
        if patience_counter >= MAX_PATIENCE:
            logger.info(f"\n⏹️  Early stopping at epoch {epoch+1}")
            break
    
    # Final test evaluation
    logger.info("\n📊 Final test evaluation...")
    
    model.load_state_dict(torch.load('checkpoints/finetuned_model_robust_best.pt'))
    model.eval()
    
    all_preds = []
    all_targets = []
    
    with torch.no_grad():
        for batch_x, batch_y in test_loader:
            batch_x = batch_x.to(device)
            pred = model(batch_x)
            
            all_preds.append(pred.cpu().numpy())
            all_targets.append(batch_y.cpu().numpy())
    
    all_preds = np.vstack(all_preds)
    all_targets = np.vstack(all_targets)
    
    from sklearn.metrics import r2_score
    test_r2 = r2_score(all_targets, all_preds)
    
    logger.info("=" * 60)
    logger.info(f"🎉 FINAL TEST R² = {test_r2:.4f}")
    logger.info("=" * 60)
    
    # Compare with baseline
    baseline_r2 = 0.2466
    improvement = ((test_r2 - baseline_r2) / baseline_r2) * 100
    
    logger.info(f"\nBaseline: R² = {baseline_r2:.4f}")
    logger.info(f"Transfer: R² = {test_r2:.4f}")
    logger.info(f"Improvement: {improvement:+.1f}%")
    
    if improvement > 0:
        logger.info("\n✅ TRANSFER LEARNING FUNCIONOU! 🎉")
    else:
        logger.info("\n⚠️  Sem melhoria vs baseline")


if __name__ == '__main__':
    main()

