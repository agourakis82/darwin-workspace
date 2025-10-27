#!/usr/bin/env python3
"""
Fine-tune pre-trained model on our specific dataset (fu, vd, cl)

Estratégia:
1. Carregar encoder pre-trained
2. Adicionar task-specific head (3 outputs: fu, vd, cl)
3. Fine-tune com learning rates diferenciados:
   - Encoder: LR baixo (freeze inicial, depois unfreeze gradual)
   - Head: LR normal
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pandas as pd
from tqdm import tqdm
import logging
from typing import Dict, Optional
import pickle

# Import do encoder pre-trained
from scripts.transfer_learning.pretrain_with_tdc import PretrainEncoder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PKFineTuneModel(nn.Module):
    """
    Model para fine-tuning:
    - Pre-trained encoder (frozen inicialmente)
    - Task-specific head para (fu, vd, cl)
    - Physics constraints integrados
    """
    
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
        
        # Freeze encoder inicialmente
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
        
        # Output layer (3 targets)
        self.output = nn.Linear(hidden_dim, 3)
    
    def forward(self, x):
        # Encode (frozen ou trainable)
        z = self.encoder(x)
        
        # Task-specific processing
        h = self.head(z)
        
        # Predictions
        pred = self.output(h)
        
        return pred
    
    def unfreeze_encoder(self, n_layers: Optional[int] = None):
        """
        Unfreeze encoder layers (gradual unfreezing)
        
        Args:
            n_layers: Se None, unfreeze tudo. Caso contrário, unfreeze últimas n layers.
        """
        if n_layers is None:
            # Unfreeze tudo
            for param in self.encoder.parameters():
                param.requires_grad = True
            logger.info("✅ Encoder completamente unfrozen")
        else:
            # Unfreeze gradualmente de trás para frente
            # (últimas n_layers)
            blocks = list(self.encoder.blocks)[-n_layers:]
            for block in blocks:
                for param in block.parameters():
                    param.requires_grad = True
            logger.info(f"✅ Unfrozen últimas {n_layers} layers do encoder")


class PKDataset(Dataset):
    """Dataset para nosso PK data"""
    
    def __init__(self, embeddings: np.ndarray, labels: np.ndarray):
        self.embeddings = torch.FloatTensor(embeddings)
        self.labels = torch.FloatTensor(labels)
    
    def __len__(self):
        return len(self.embeddings)
    
    def __getitem__(self, idx):
        return self.embeddings[idx], self.labels[idx]


def compute_physics_loss(pred: torch.Tensor, beta: float = 0.0001) -> torch.Tensor:
    """
    Physics constraints (reuso do que já implementamos)
    """
    from src.darwin_pbpk.ml.physics.pbpk_constraints import PBPKConstraints
    
    # Inverse transform para espaço original
    fu_pred = torch.sigmoid(pred[:, 0])  # logit → [0, 1]
    vd_pred = torch.expm1(pred[:, 1])    # log1p → R+
    cl_pred = torch.expm1(pred[:, 2])    # log1p → R+
    
    # Compute violations usando o método estático
    penalty = PBPKConstraints.all_constraints(
        fu_pred, vd_pred, cl_pred,
        weights={'bounds': 1.0, 'mass_balance': 0.1}
    )
    
    # Soft penalty
    return beta * penalty


def finetune_progressive(
    model: PKFineTuneModel,
    train_loader: DataLoader,
    val_loader: DataLoader,
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu',
    phases: Dict = None
) -> PKFineTuneModel:
    """
    Fine-tuning progressivo em 3 fases:
    
    Phase 1 (Warmup): Treinar só head, encoder frozen
    Phase 2 (Gradual): Unfreeze últimas layers do encoder
    Phase 3 (Full): Unfreeze encoder completo, fine-tune tudo
    """
    
    if phases is None:
        phases = {
            'phase1': {'epochs': 30, 'unfreeze_layers': 0, 'lr_encoder': 0, 'lr_head': 3e-4},
            'phase2': {'epochs': 30, 'unfreeze_layers': 2, 'lr_encoder': 1e-5, 'lr_head': 1e-4},
            'phase3': {'epochs': 40, 'unfreeze_layers': None, 'lr_encoder': 3e-6, 'lr_head': 3e-5},
        }
    
    model = model.to(device)
    
    # Loss function
    criterion = nn.HuberLoss(delta=1.93)
    
    best_val_r2 = -float('inf')
    
    for phase_name, phase_config in phases.items():
        logger.info("=" * 60)
        logger.info(f"FINE-TUNING {phase_name.upper()}")
        logger.info("=" * 60)
        logger.info(f"  Epochs: {phase_config['epochs']}")
        logger.info(f"  Unfreeze layers: {phase_config['unfreeze_layers']}")
        logger.info(f"  LR encoder: {phase_config['lr_encoder']}")
        logger.info(f"  LR head: {phase_config['lr_head']}")
        
        # Unfreeze encoder conforme fase
        if phase_config['unfreeze_layers'] is not None:
            if phase_config['unfreeze_layers'] == 0:
                # Manter frozen
                pass
            else:
                model.unfreeze_encoder(phase_config['unfreeze_layers'])
        else:
            # Unfreeze tudo
            model.unfreeze_encoder(None)
        
        # Optimizer com learning rates diferenciados
        encoder_params = [p for p in model.encoder.parameters() if p.requires_grad]
        head_params = list(model.head.parameters()) + list(model.output.parameters())
        
        optimizer = torch.optim.AdamW([
            {'params': encoder_params, 'lr': phase_config['lr_encoder']},
            {'params': head_params, 'lr': phase_config['lr_head']},
        ], weight_decay=1e-4)
        
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='max', factor=0.5, patience=5
        )
        
        # Training loop
        for epoch in range(phase_config['epochs']):
            # Train
            model.train()
            train_loss = 0.0
            
            pbar = tqdm(train_loader, desc=f"{phase_name} Epoch {epoch+1}")
            for batch_x, batch_y in pbar:
                batch_x = batch_x.to(device)
                batch_y = batch_y.to(device)
                
                # Forward
                pred = model(batch_x)
                
                # Data fitting loss
                loss_data = criterion(pred, batch_y)
                
                # Physics loss
                loss_physics = compute_physics_loss(pred, beta=0.0001)
                
                # Total loss
                loss = loss_data + loss_physics
                
                # Backward
                optimizer.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                
                train_loss += loss.item()
                pbar.set_postfix({'loss': loss.item()})
            
            # Validation
            model.eval()
            val_loss = 0.0
            val_r2 = 0.0
            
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
            
            # Compute R²
            all_preds = np.vstack(all_preds)
            all_targets = np.vstack(all_targets)
            
            from sklearn.metrics import r2_score
            val_r2 = r2_score(all_targets, all_preds)
            
            train_loss /= len(train_loader)
            val_loss /= len(val_loader)
            
            logger.info(
                f"{phase_name} Epoch {epoch+1}: "
                f"Train Loss = {train_loss:.4f}, "
                f"Val Loss = {val_loss:.4f}, "
                f"Val R² = {val_r2:.4f}"
            )
            
            scheduler.step(val_r2)
            
            # Save best
            if val_r2 > best_val_r2:
                best_val_r2 = val_r2
                torch.save(model.state_dict(), f'checkpoints/finetuned_model_{phase_name}_best.pt')
                logger.info(f"  ✅ New best R² = {best_val_r2:.4f}")
    
    logger.info("=" * 60)
    logger.info(f"✅ FINE-TUNING COMPLETE! Best Val R² = {best_val_r2:.4f}")
    logger.info("=" * 60)
    
    return model


def main():
    """Main fine-tuning pipeline"""
    logger.info("=" * 60)
    logger.info("TRANSFER LEARNING - FINE-TUNING PIPELINE")
    logger.info("=" * 60)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Device: {device}")
    
    # Load pre-trained encoder
    logger.info("\n📥 Loading pre-trained encoder...")
    
    # IMPORTANTE: Usar Morgan FPs (2048d) como no pre-training!
    encoder = PretrainEncoder(input_dim=2048, hidden_dim=512, latent_dim=256, n_layers=4)
    
    try:
        encoder.load_state_dict(torch.load('checkpoints/pretrained_encoder_tdc_ssl.pt'))
        logger.info("✅ Loaded pre-trained encoder from checkpoints/pretrained_encoder_tdc_ssl.pt")
    except FileNotFoundError:
        logger.warning("⚠️  Pre-trained encoder not found. Using random initialization.")
        logger.warning("    Run pretrain_with_tdc.py first for better results!")
    
    # Load our dataset
    logger.info("\n📊 Loading our PK dataset...")
    
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Generate Morgan Fingerprints for our molecules
    logger.info("\n🧪 Generating Morgan Fingerprints...")
    from rdkit import Chem
    from rdkit.Chem import AllChem
    
    def smiles_to_morgan(smiles_list):
        """Generate Morgan FPs (2048 bits, radius 2)"""
        fps = []
        valid_smiles = []
        
        for smi in smiles_list:
            mol = Chem.MolFromSmiles(smi)
            if mol is not None:
                fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=2048)
                fps.append(np.array(fp))
                valid_smiles.append(smi)
            else:
                logger.warning(f"Invalid SMILES: {smi}")
        
        return np.array(fps), valid_smiles
    
    # Get all unique SMILES
    all_smiles = []
    for split in ['train', 'val', 'test']:
        all_smiles.extend(data_splits[split]['dataframe']['smiles'].tolist())
    
    unique_smiles = list(set(all_smiles))
    embeddings, smiles_list = smiles_to_morgan(unique_smiles)
    
    logger.info(f"  Generated {len(embeddings)} Morgan FPs (2048d)")
    
    # Create index mapping
    smiles_to_idx = {s: i for i, s in enumerate(smiles_list)}
    
    # Prepare train/val/test data
    def prepare_data(split_name):
        df = data_splits[split_name]['dataframe']
        
        # Get embeddings for this split
        indices = [smiles_to_idx[s] for s in df['smiles'].values]
        X = embeddings[indices]
        
        # Apply transformations to targets (same as Optuna)
        from scipy.special import logit
        
        fu_transformed = logit(df['fu'].values)
        vd_transformed = np.log1p(df['vd'].values)
        cl_transformed = np.log1p(df['clearance'].values)
        
        y = np.column_stack([fu_transformed, vd_transformed, cl_transformed])
        
        return X, y
    
    X_train, y_train = prepare_data('train')
    X_val, y_val = prepare_data('val')
    X_test, y_test = prepare_data('test')
    
    logger.info(f"  Train: {X_train.shape}")
    logger.info(f"  Val:   {X_val.shape}")
    logger.info(f"  Test:  {X_test.shape}")
    
    # Create data loaders
    train_dataset = PKDataset(X_train, y_train)
    val_dataset = PKDataset(X_val, y_val)
    test_dataset = PKDataset(X_test, y_test)
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # Create fine-tune model
    logger.info("\n🏗️  Building fine-tune model...")
    
    model = PKFineTuneModel(
        pretrained_encoder=encoder,
        latent_dim=256,
        hidden_dim=178,  # Otimizado pelo Optuna
        n_layers=2,
        dropout=0.1022,
        freeze_encoder=True
    )
    
    logger.info(f"  Total params: {sum(p.numel() for p in model.parameters()):,}")
    logger.info(f"  Trainable params: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
    
    # Fine-tune progressivo
    logger.info("\n🎯 Starting progressive fine-tuning...")
    
    model = finetune_progressive(
        model,
        train_loader,
        val_loader,
        device=device
    )
    
    # Final evaluation on test set
    logger.info("\n📊 Final evaluation on test set...")
    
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
    
    # Comparar com baseline
    baseline_r2 = 0.2466  # Nosso melhor até agora (Trial 37 + Physics)
    improvement = ((test_r2 - baseline_r2) / baseline_r2) * 100
    
    logger.info(f"\nBaseline (Trial 37 + Physics): R² = {baseline_r2:.4f}")
    logger.info(f"Transfer Learning:             R² = {test_r2:.4f}")
    logger.info(f"Improvement:                   {improvement:+.1f}%")
    
    if improvement > 0:
        logger.info("\n✅ TRANSFER LEARNING FUNCIONOU! 🎉🎉🎉")
    else:
        logger.info("\n⚠️  Transfer learning não melhorou sobre baseline.")
        logger.info("    Possíveis razões:")
        logger.info("    1. Pre-training dataset não é relevante o suficiente")
        logger.info("    2. Modelo pre-trained é muito diferente da task")
        logger.info("    3. Fine-tuning hiperparâmetros precisam ajuste")
        logger.info("    4. Dataset de fine-tune é muito pequeno")
    
    # Save final model
    torch.save(model.state_dict(), 'checkpoints/finetuned_model_final.pt')
    logger.info("\n✅ Model saved: checkpoints/finetuned_model_final.pt")


if __name__ == '__main__':
    main()

