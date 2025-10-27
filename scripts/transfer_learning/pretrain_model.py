#!/usr/bin/env python3
"""
Pre-train model on large external dataset

Estratégia:
1. Self-supervised pre-training: Masked embedding reconstruction
2. Supervised pre-training: Multi-task learning em propriedades ADMET
3. Fine-tuning: Nosso dataset específico (fu, vd, cl)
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
from typing import Dict, List, Tuple
import yaml
from sklearn.model_selection import train_test_split

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MaskedEmbeddingDataset(Dataset):
    """Dataset para self-supervised learning com masked embeddings"""
    
    def __init__(self, embeddings: np.ndarray, mask_prob: float = 0.15):
        self.embeddings = torch.FloatTensor(embeddings)
        self.mask_prob = mask_prob
    
    def __len__(self):
        return len(self.embeddings)
    
    def __getitem__(self, idx):
        original = self.embeddings[idx]
        
        # Criar máscara aleatória
        mask = torch.rand(original.shape) < self.mask_prob
        
        # Embeddings mascarados (zerar dimensões)
        masked = original.clone()
        masked[mask] = 0.0
        
        return masked, original, mask


class SupervisedPretrainDataset(Dataset):
    """Dataset para supervised pre-training"""
    
    def __init__(self, embeddings: np.ndarray, labels: np.ndarray):
        self.embeddings = torch.FloatTensor(embeddings)
        self.labels = torch.FloatTensor(labels)
    
    def __len__(self):
        return len(self.embeddings)
    
    def __getitem__(self, idx):
        return self.embeddings[idx], self.labels[idx]


class PretrainEncoder(nn.Module):
    """
    Encoder para pre-training
    
    Arquitetura:
    - Input: ChemBERTa embeddings (768d)
    - Hidden layers com residual connections
    - Output: Latent representation (256d)
    """
    
    def __init__(self, input_dim=768, hidden_dim=512, latent_dim=256, n_layers=4):
        super().__init__()
        
        self.input_proj = nn.Linear(input_dim, hidden_dim)
        
        # Residual blocks
        self.blocks = nn.ModuleList([
            self._make_block(hidden_dim) for _ in range(n_layers)
        ])
        
        self.output_proj = nn.Linear(hidden_dim, latent_dim)
        
        self.layer_norm = nn.LayerNorm(latent_dim)
    
    def _make_block(self, dim):
        return nn.Sequential(
            nn.Linear(dim, dim * 2),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(dim * 2, dim),
            nn.LayerNorm(dim),
        )
    
    def forward(self, x):
        # Input projection
        h = self.input_proj(x)
        h = F.gelu(h)
        
        # Residual blocks
        for block in self.blocks:
            h = h + block(h)
        
        # Output projection
        z = self.output_proj(h)
        z = self.layer_norm(z)
        
        return z


class SelfSupervisedPretrainer(nn.Module):
    """
    Self-supervised pre-training via masked embedding reconstruction
    """
    
    def __init__(self, encoder: PretrainEncoder, embedding_dim=768):
        super().__init__()
        
        self.encoder = encoder
        
        # Decoder: latent → original embedding
        self.decoder = nn.Sequential(
            nn.Linear(encoder.output_proj.out_features, 512),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(512, embedding_dim),
        )
    
    def forward(self, masked_embeddings, mask):
        # Encode
        z = self.encoder(masked_embeddings)
        
        # Decode
        reconstructed = self.decoder(z)
        
        return reconstructed
    
    def compute_loss(self, reconstructed, original, mask):
        """
        Loss apenas nas posições mascaradas
        (similar a BERT masked language modeling)
        """
        # MSE apenas onde foi mascarado
        loss = F.mse_loss(
            reconstructed[mask],
            original[mask],
            reduction='mean'
        )
        
        return loss


class SupervisedPretrainer(nn.Module):
    """
    Supervised pre-training em múltiplas propriedades ADMET
    """
    
    def __init__(self, encoder: PretrainEncoder, n_properties: int = 10):
        super().__init__()
        
        self.encoder = encoder
        
        # Multi-task heads
        self.property_heads = nn.ModuleList([
            nn.Sequential(
                nn.Linear(encoder.output_proj.out_features, 128),
                nn.GELU(),
                nn.Dropout(0.1),
                nn.Linear(128, 1)
            )
            for _ in range(n_properties)
        ])
    
    def forward(self, x):
        # Encode
        z = self.encoder(x)
        
        # Predict each property
        predictions = []
        for head in self.property_heads:
            pred = head(z)
            predictions.append(pred)
        
        return torch.cat(predictions, dim=1)
    
    def compute_loss(self, predictions, targets, valid_mask):
        """
        Multi-task loss com máscara para valores missing
        
        Args:
            predictions: (batch, n_properties)
            targets: (batch, n_properties)
            valid_mask: (batch, n_properties) - True onde temos label
        """
        # Compute loss apenas onde temos labels válidos
        losses = []
        
        for i in range(predictions.shape[1]):
            pred_i = predictions[:, i]
            target_i = targets[:, i]
            mask_i = valid_mask[:, i]
            
            if mask_i.sum() > 0:  # Se temos pelo menos um label válido
                loss_i = F.mse_loss(
                    pred_i[mask_i],
                    target_i[mask_i],
                    reduction='mean'
                )
                losses.append(loss_i)
        
        if len(losses) > 0:
            return torch.stack(losses).mean()
        else:
            return torch.tensor(0.0, device=predictions.device)


def self_supervised_pretrain(
    embeddings: np.ndarray,
    epochs: int = 50,
    batch_size: int = 256,
    lr: float = 1e-3,
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
) -> PretrainEncoder:
    """
    Self-supervised pre-training
    """
    logger.info("=" * 60)
    logger.info("SELF-SUPERVISED PRE-TRAINING")
    logger.info("=" * 60)
    logger.info(f"Dataset size: {len(embeddings)}")
    logger.info(f"Embedding dim: {embeddings.shape[1]}")
    logger.info(f"Epochs: {epochs}")
    logger.info(f"Batch size: {batch_size}")
    logger.info(f"Device: {device}")
    
    # Dataset
    dataset = MaskedEmbeddingDataset(embeddings, mask_prob=0.15)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    # Model
    encoder = PretrainEncoder(input_dim=embeddings.shape[1])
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
            pbar.set_postfix({'loss': loss.item()})
        
        scheduler.step()
        
        avg_loss = epoch_loss / len(loader)
        logger.info(f"Epoch {epoch+1}: Loss = {avg_loss:.4f}")
    
    logger.info("✅ Self-supervised pre-training complete!")
    
    return model.encoder


def supervised_pretrain(
    embeddings: np.ndarray,
    labels: np.ndarray,
    valid_mask: np.ndarray,
    encoder: PretrainEncoder,
    epochs: int = 100,
    batch_size: int = 128,
    lr: float = 3e-4,
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
) -> SupervisedPretrainer:
    """
    Supervised pre-training on multiple ADMET properties
    """
    logger.info("=" * 60)
    logger.info("SUPERVISED PRE-TRAINING")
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
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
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
        
        logger.info(f"Epoch {epoch+1}: Train Loss = {train_loss:.4f}, Val Loss = {val_loss:.4f}")
        
        scheduler.step(val_loss)
        
        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), 'checkpoints/pretrained_model_best.pt')
            logger.info(f"  ✅ New best model saved!")
    
    logger.info("✅ Supervised pre-training complete!")
    
    return model


def main():
    """Main pre-training pipeline"""
    logger.info("=" * 60)
    logger.info("TRANSFER LEARNING - PRE-TRAINING PIPELINE")
    logger.info("=" * 60)
    
    # Configuração
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Device: {device}")
    
    # TODO: Carregar embeddings de dataset externo
    # Por enquanto, vamos usar dados mock
    logger.info("\n📊 Loading external data...")
    
    # Mock data (substituir por dados reais)
    n_samples = 50000
    embedding_dim = 768
    n_properties = 10
    
    embeddings = np.random.randn(n_samples, embedding_dim).astype(np.float32)
    labels = np.random.randn(n_samples, n_properties).astype(np.float32)
    
    # Simular valores missing (30% NaN)
    mask = np.random.rand(n_samples, n_properties) > 0.3
    labels[~mask] = np.nan
    
    logger.info(f"  Embeddings: {embeddings.shape}")
    logger.info(f"  Labels: {labels.shape}")
    logger.info(f"  Valid labels: {mask.sum() / mask.size * 100:.1f}%")
    
    # Phase 1: Self-supervised pre-training
    logger.info("\n" + "=" * 60)
    logger.info("PHASE 1: SELF-SUPERVISED PRE-TRAINING")
    logger.info("=" * 60)
    
    encoder = self_supervised_pretrain(
        embeddings,
        epochs=20,  # Menos epochs para teste rápido
        batch_size=256,
        lr=1e-3,
        device=device
    )
    
    # Save encoder
    torch.save(encoder.state_dict(), 'checkpoints/pretrained_encoder_ssl.pt')
    logger.info("✅ Encoder saved: checkpoints/pretrained_encoder_ssl.pt")
    
    # Phase 2: Supervised pre-training
    logger.info("\n" + "=" * 60)
    logger.info("PHASE 2: SUPERVISED PRE-TRAINING")
    logger.info("=" * 60)
    
    model = supervised_pretrain(
        embeddings,
        labels,
        mask,
        encoder,
        epochs=50,  # Menos epochs para teste
        batch_size=128,
        lr=3e-4,
        device=device
    )
    
    # Save complete model
    torch.save(model.state_dict(), 'checkpoints/pretrained_model_supervised.pt')
    logger.info("✅ Model saved: checkpoints/pretrained_model_supervised.pt")
    
    logger.info("\n" + "=" * 60)
    logger.info("PRE-TRAINING COMPLETE!")
    logger.info("=" * 60)
    logger.info("Próximo passo: Fine-tune no nosso dataset específico")
    logger.info("  → scripts/transfer_learning/finetune_model.py")


if __name__ == '__main__':
    main()

