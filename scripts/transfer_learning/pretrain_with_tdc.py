#!/usr/bin/env python3
"""
Pre-train model using TDC data (REAL implementation)

Usa os dados TDC que acabamos de baixar:
- 23,238 compostos únicos
- 12 propriedades ADMET
- Morgan fingerprints (2048d)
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
from sklearn.model_selection import train_test_split

# Import nossos módulos
from scripts.transfer_learning.pretrain_model import (
    PretrainEncoder,
    SelfSupervisedPretrainer,
    SupervisedPretrainer,
    MaskedEmbeddingDataset,
    SupervisedPretrainDataset
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_tdc_data():
    """Load TDC data"""
    logger.info("📥 Loading TDC data...")
    
    # Load combined ADMET data
    df = pd.read_csv('data/external/tdc/combined_admet.csv')
    logger.info(f"  Loaded {len(df)} compounds")
    logger.info(f"  Properties: {list(df.columns[1:])}")  # Skip 'smiles' column
    
    # Load Morgan fingerprints
    embeddings_data = np.load('data/external/tdc/embeddings_morgan.npz', allow_pickle=True)
    embeddings = embeddings_data['embeddings']
    smiles_list = embeddings_data['smiles']
    
    logger.info(f"  Embeddings shape: {embeddings.shape}")
    
    # Ensure alignment
    assert len(df) == len(embeddings), "Mismatch between CSV and embeddings!"
    assert all(df['smiles'].values == smiles_list), "SMILES order mismatch!"
    
    # Extract labels (all properties except smiles)
    property_cols = [col for col in df.columns if col != 'smiles']
    labels = df[property_cols].values.astype(np.float32)
    
    # Create valid mask (non-NaN values)
    valid_mask = ~np.isnan(labels)
    
    logger.info(f"\n  Data coverage:")
    for i, col in enumerate(property_cols):
        n_valid = valid_mask[:, i].sum()
        coverage = n_valid / len(df) * 100
        logger.info(f"    {col:30s}: {n_valid:6d} ({coverage:5.1f}%)")
    
    return embeddings, labels, valid_mask, property_cols


def self_supervised_pretrain_tdc(
    embeddings: np.ndarray,
    epochs: int = 20,
    batch_size: int = 256,
    lr: float = 1e-3,
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
) -> PretrainEncoder:
    """
    Self-supervised pre-training on TDC embeddings
    """
    logger.info("=" * 60)
    logger.info("PHASE 1: SELF-SUPERVISED PRE-TRAINING (TDC)")
    logger.info("=" * 60)
    logger.info(f"Dataset size: {len(embeddings)}")
    logger.info(f"Embedding dim: {embeddings.shape[1]}")
    logger.info(f"Epochs: {epochs}")
    logger.info(f"Batch size: {batch_size}")
    logger.info(f"Device: {device}")
    
    # Dataset
    dataset = MaskedEmbeddingDataset(embeddings, mask_prob=0.15)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True, num_workers=2)
    
    # Model
    encoder = PretrainEncoder(
        input_dim=embeddings.shape[1],  # 2048 para Morgan FPs
        hidden_dim=512,
        latent_dim=256,
        n_layers=4
    )
    model = SelfSupervisedPretrainer(encoder, embedding_dim=embeddings.shape[1])
    model = model.to(device)
    
    # Optimizer
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    
    # Training loop
    for epoch in range(epochs):
        model.train()
        epoch_loss = 0.0
        
        pbar = tqdm(loader, desc=f"Epoch {epoch+1}/{epochs}")
        for masked, original, mask in pbar:
            masked = masked.to(device)
            original = original.to(device)
            mask = mask.to(device)
            
            # Forward
            reconstructed = model(masked, mask)
            loss = model.compute_loss(reconstructed, original, mask)
            
            # Backward
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            
            epoch_loss += loss.item()
            pbar.set_postfix({'loss': f'{loss.item():.4f}'})
        
        scheduler.step()
        
        avg_loss = epoch_loss / len(loader)
        logger.info(f"Epoch {epoch+1}: Loss = {avg_loss:.4f}, LR = {optimizer.param_groups[0]['lr']:.6f}")
    
    logger.info("✅ Self-supervised pre-training complete!")
    
    return model.encoder


def supervised_pretrain_tdc(
    embeddings: np.ndarray,
    labels: np.ndarray,
    valid_mask: np.ndarray,
    encoder: PretrainEncoder,
    epochs: int = 50,
    batch_size: int = 128,
    lr: float = 3e-4,
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
) -> SupervisedPretrainer:
    """
    Supervised pre-training on TDC ADMET properties
    """
    logger.info("=" * 60)
    logger.info("PHASE 2: SUPERVISED PRE-TRAINING (TDC)")
    logger.info("=" * 60)
    logger.info(f"Dataset size: {len(embeddings)}")
    logger.info(f"N properties: {labels.shape[1]}")
    logger.info(f"Epochs: {epochs}")
    
    # Split train/val
    indices = np.arange(len(embeddings))
    train_idx, val_idx = train_test_split(indices, test_size=0.1, random_state=42)
    
    # Datasets
    train_dataset = SupervisedPretrainDataset(
        embeddings[train_idx],
        labels[train_idx]
    )
    val_dataset = SupervisedPretrainDataset(
        embeddings[val_idx],
        labels[val_idx]
    )
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=2)
    
    # Model
    model = SupervisedPretrainer(encoder, n_properties=labels.shape[1])
    model = model.to(device)
    
    # Optimizer
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=0.5, patience=5
    )
    
    # Training loop
    best_val_loss = float('inf')
    patience_counter = 0
    early_stopping_patience = 10
    
    for epoch in range(epochs):
        # Train
        model.train()
        train_loss = 0.0
        
        for batch_x, batch_y in tqdm(train_loader, desc=f"Train {epoch+1}/{epochs}"):
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)
            
            # Valid mask (non-NaN values)
            mask = ~torch.isnan(batch_y)
            batch_y = torch.nan_to_num(batch_y, nan=0.0)
            
            # Forward
            pred = model(batch_x)
            loss = model.compute_loss(pred, batch_y, mask)
            
            # Backward
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            
            train_loss += loss.item()
        
        # Validation
        model.eval()
        val_loss = 0.0
        
        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                batch_x = batch_x.to(device)
                batch_y = batch_y.to(device)
                
                mask = ~torch.isnan(batch_y)
                batch_y = torch.nan_to_num(batch_y, nan=0.0)
                
                pred = model(batch_x)
                loss = model.compute_loss(pred, batch_y, mask)
                
                val_loss += loss.item()
        
        train_loss /= len(train_loader)
        val_loss /= len(val_loader)
        
        logger.info(
            f"Epoch {epoch+1}: "
            f"Train Loss = {train_loss:.4f}, "
            f"Val Loss = {val_loss:.4f}, "
            f"LR = {optimizer.param_groups[0]['lr']:.6f}"
        )
        
        scheduler.step(val_loss)
        
        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), 'checkpoints/pretrained_model_tdc_best.pt')
            logger.info(f"  ✅ New best model saved! (Val Loss = {best_val_loss:.4f})")
            patience_counter = 0
        else:
            patience_counter += 1
        
        # Early stopping
        if patience_counter >= early_stopping_patience:
            logger.info(f"\n⚠️  Early stopping triggered after {epoch+1} epochs")
            break
    
    logger.info("✅ Supervised pre-training complete!")
    
    return model


def main():
    """Main pre-training pipeline with TDC data"""
    logger.info("=" * 60)
    logger.info("TRANSFER LEARNING - PRE-TRAINING WITH TDC DATA")
    logger.info("=" * 60)
    
    # Configuração
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Device: {device}")
    
    # Load TDC data
    embeddings, labels, valid_mask, property_names = load_tdc_data()
    
    logger.info(f"\n📊 Dataset Summary:")
    logger.info(f"  Compounds: {len(embeddings):,}")
    logger.info(f"  Properties: {len(property_names)}")
    logger.info(f"  Embedding dim: {embeddings.shape[1]}")
    logger.info(f"  Total data points: {valid_mask.sum():,} / {valid_mask.size:,} ({valid_mask.sum()/valid_mask.size*100:.1f}%)")
    
    # Phase 1: Self-supervised pre-training
    logger.info("\n" + "=" * 60)
    logger.info("STARTING PHASE 1: SELF-SUPERVISED PRE-TRAINING")
    logger.info("=" * 60)
    
    encoder = self_supervised_pretrain_tdc(
        embeddings,
        epochs=20,
        batch_size=256,
        lr=1e-3,
        device=device
    )
    
    # Save encoder
    torch.save(encoder.state_dict(), 'checkpoints/pretrained_encoder_tdc_ssl.pt')
    logger.info("✅ Encoder saved: checkpoints/pretrained_encoder_tdc_ssl.pt")
    
    # Phase 2: Supervised pre-training
    logger.info("\n" + "=" * 60)
    logger.info("STARTING PHASE 2: SUPERVISED PRE-TRAINING")
    logger.info("=" * 60)
    
    model = supervised_pretrain_tdc(
        embeddings,
        labels,
        valid_mask,
        encoder,
        epochs=50,
        batch_size=128,
        lr=3e-4,
        device=device
    )
    
    # Save complete model
    torch.save(model.state_dict(), 'checkpoints/pretrained_model_tdc_supervised.pt')
    logger.info("✅ Model saved: checkpoints/pretrained_model_tdc_supervised.pt")
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ PRE-TRAINING COMPLETE!")
    logger.info("=" * 60)
    logger.info("\n📁 Checkpoints saved:")
    logger.info("  - checkpoints/pretrained_encoder_tdc_ssl.pt (encoder only)")
    logger.info("  - checkpoints/pretrained_model_tdc_best.pt (best during training)")
    logger.info("  - checkpoints/pretrained_model_tdc_supervised.pt (final)")
    
    logger.info("\n🚀 Next step:")
    logger.info("  python scripts/transfer_learning/finetune_model.py")
    logger.info("  (Porém, precisa adaptar para usar Morgan FPs ao invés de ChemBERTa)")


if __name__ == '__main__':
    main()

