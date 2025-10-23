#!/usr/bin/env python3
"""
Transformer-based Clearance and Vd predictor for PBPK
Uses SMILES sequences with positional encoding

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21

Architecture:
- Character-level SMILES tokenization
- Transformer encoder
- Multi-task heads for CL and Vd
- MC Dropout for uncertainty
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import json
import math

class SMILESTransformer(nn.Module):
    """
    Transformer encoder for SMILES sequences
    
    Multi-task prediction:
    - Clearance (CL, L/h)
    - Volume of distribution (Vd, L)
    """
    
    # SMILES vocabulary (common characters)
    SMILES_VOCAB = list("CNOSFPIBrClc()[]123456789=#@+-/\\n ")
    
    def __init__(
        self,
        vocab_size: int = None,
        max_seq_length: int = 200,
        d_model: int = 256,
        nhead: int = 8,
        num_encoder_layers: int = 4,
        dim_feedforward: int = 1024,
        dropout: float = 0.2
    ):
        super().__init__()
        
        if vocab_size is None:
            vocab_size = len(self.SMILES_VOCAB) + 3  # +3 for PAD, UNK, CLS
        
        self.vocab_size = vocab_size
        self.max_seq_length = max_seq_length
        self.d_model = d_model
        self.dropout_p = dropout
        
        # Special tokens
        self.PAD_IDX = 0
        self.UNK_IDX = 1
        self.CLS_IDX = 2
        
        # Token-to-index mapping
        self.char_to_idx = {char: idx + 3 for idx, char in enumerate(self.SMILES_VOCAB)}
        self.char_to_idx['<PAD>'] = self.PAD_IDX
        self.char_to_idx['<UNK>'] = self.UNK_IDX
        self.char_to_idx['<CLS>'] = self.CLS_IDX
        
        # Embedding layer
        self.embedding = nn.Embedding(vocab_size, d_model, padding_idx=self.PAD_IDX)
        
        # Positional encoding
        self.pos_encoder = PositionalEncoding(d_model, dropout, max_seq_length)
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=True
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_encoder_layers)
        
        # Multi-task prediction heads
        self.clearance_head = nn.Sequential(
            nn.Linear(d_model, 128),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 1)  # log10(CL)
        )
        
        self.vd_head = nn.Sequential(
            nn.Linear(d_model, 128),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 1)  # log10(Vd)
        )
    
    def forward(
        self,
        src: torch.Tensor,  # [batch_size, seq_length]
        src_key_padding_mask: Optional[torch.Tensor] = None,
        mc_dropout: bool = False
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass
        
        Args:
            src: Input token indices
            src_key_padding_mask: Mask for padding tokens (True = mask)
            mc_dropout: Enable dropout during inference for uncertainty
        
        Returns:
            log10_cl: [batch_size, 1]
            log10_vd: [batch_size, 1]
        """
        # Embedding
        x = self.embedding(src) * math.sqrt(self.d_model)  # Scale embeddings
        
        # Positional encoding
        x = self.pos_encoder(x)
        
        # Transformer encoder
        x = self.transformer_encoder(x, src_key_padding_mask=src_key_padding_mask)
        
        # Use CLS token representation (first token)
        cls_repr = x[:, 0, :]  # [batch_size, d_model]
        
        # Multi-task predictions
        if mc_dropout:
            log10_cl = self.clearance_head(F.dropout(cls_repr, p=self.dropout_p, training=True))
            log10_vd = self.vd_head(F.dropout(cls_repr, p=self.dropout_p, training=True))
        else:
            log10_cl = self.clearance_head(cls_repr)
            log10_vd = self.vd_head(cls_repr)
        
        return log10_cl, log10_vd
    
    def predict_with_uncertainty(
        self,
        src: torch.Tensor,
        src_key_padding_mask: Optional[torch.Tensor] = None,
        num_samples: int = 50
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        MC Dropout for uncertainty quantification
        
        Returns:
            cl_mean, cl_std, vd_mean, vd_std (all in log10 scale)
        """
        self.train()  # Enable dropout
        
        cl_predictions = []
        vd_predictions = []
        
        for _ in range(num_samples):
            with torch.no_grad():
                log10_cl, log10_vd = self.forward(src, src_key_padding_mask, mc_dropout=True)
                cl_predictions.append(log10_cl.cpu().numpy())
                vd_predictions.append(log10_vd.cpu().numpy())
        
        cl_predictions = np.stack(cl_predictions, axis=0)  # [num_samples, batch_size, 1]
        vd_predictions = np.stack(vd_predictions, axis=0)
        
        cl_mean = cl_predictions.mean(axis=0).squeeze()
        cl_std = cl_predictions.std(axis=0).squeeze()
        vd_mean = vd_predictions.mean(axis=0).squeeze()
        vd_std = vd_predictions.std(axis=0).squeeze()
        
        return cl_mean, cl_std, vd_mean, vd_std

class PositionalEncoding(nn.Module):
    """
    Positional encoding for Transformer
    """
    
    def __init__(self, d_model: int, dropout: float = 0.1, max_len: int = 200):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)
        
        position = torch.arange(max_len).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))
        pe = torch.zeros(1, max_len, d_model)
        pe[0, :, 0::2] = torch.sin(position * div_term)
        pe[0, :, 1::2] = torch.cos(position * div_term)
        self.register_buffer('pe', pe)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [batch_size, seq_len, embedding_dim]
        """
        x = x + self.pe[:, :x.size(1), :]
        return self.dropout(x)

class TransformerCLVdPredictor:
    """
    High-level wrapper for Transformer CL/Vd predictor
    """
    
    def __init__(
        self,
        model_path: Optional[Path] = None,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        self.device = device
        self.model = SMILESTransformer().to(device)
        
        if model_path and model_path.exists():
            self.model.load_state_dict(torch.load(model_path, map_location=device))
            print(f"✅ Loaded Transformer CL/Vd model from {model_path}")
        else:
            print("⚠️  No pretrained model found, using random initialization")
    
    def smiles_to_tensor(self, smiles: str) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Convert SMILES to token tensor
        
        Returns:
            src: [1, seq_length] token indices
            mask: [1, seq_length] padding mask
        """
        # Tokenize (character-level)
        tokens = ['<CLS>'] + list(smiles[:self.model.max_seq_length - 1])
        
        # Convert to indices
        indices = [self.model.char_to_idx.get(char, self.model.UNK_IDX) for char in tokens]
        
        # Pad to max length
        seq_length = len(indices)
        padding_length = self.model.max_seq_length - seq_length
        indices += [self.model.PAD_IDX] * padding_length
        
        # Create mask (True = padded)
        mask = [False] * seq_length + [True] * padding_length
        
        # Convert to tensors
        src = torch.tensor([indices], dtype=torch.long, device=self.device)
        mask = torch.tensor([mask], dtype=torch.bool, device=self.device)
        
        return src, mask
    
    def predict(
        self,
        smiles: str,
        uncertainty: bool = False,
        num_samples: int = 50
    ) -> Dict[str, float]:
        """
        Predict CL and Vd
        
        Returns:
            {
                "clearance_l_h": 12.3,
                "log10_clearance": 1.09,
                "clearance_uncertainty": 0.05,
                "vd_l": 150.0,
                "log10_vd": 2.18,
                "vd_uncertainty": 0.03
            }
        """
        # Convert to tensor
        src, mask = self.smiles_to_tensor(smiles)
        
        # Predict
        self.model.eval()
        
        if uncertainty:
            cl_mean, cl_std, vd_mean, vd_std = self.model.predict_with_uncertainty(
                src, mask, num_samples=num_samples
            )
            log10_cl = float(cl_mean)
            log10_vd = float(vd_mean)
            cl_uncertainty = float(cl_std)
            vd_uncertainty = float(vd_std)
        else:
            with torch.no_grad():
                log10_cl_tensor, log10_vd_tensor = self.model(src, mask)
                log10_cl = float(log10_cl_tensor.cpu().item())
                log10_vd = float(log10_vd_tensor.cpu().item())
                cl_uncertainty = 0.0
                vd_uncertainty = 0.0
        
        # Convert from log10 to linear scale
        cl = 10 ** log10_cl
        vd = 10 ** log10_vd
        
        return {
            "clearance_l_h": cl,
            "log10_clearance": log10_cl,
            "clearance_uncertainty": cl_uncertainty,
            "vd_l": vd,
            "log10_vd": log10_vd,
            "vd_uncertainty": vd_uncertainty
        }

# Demo
if __name__ == "__main__":
    print("="*80)
    print("TRANSFORMER CL/Vd PREDICTOR - DEMO")
    print("="*80)
    
    # Initialize model
    predictor = TransformerCLVdPredictor()
    
    # Test molecules
    test_molecules = {
        "Caffeine": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
        "Aspirin": "CC(=O)Oc1ccccc1C(=O)O",
        "Warfarin": "CC(=O)CC(C1=CC=CC=C1)C1=C(O)C2=CC=CC=C2OC1=O",
        "Atorvastatin": "CC(C)c1c(C(=O)Nc2ccccc2)c(-c2ccccc2)c(-c2ccc(F)cc2)n1CC[C@@H](O)C[C@@H](O)CC(=O)O"
    }
    
    for drug_name, smiles in test_molecules.items():
        print(f"\n{'='*80}")
        print(f"Drug: {drug_name}")
        print(f"SMILES: {smiles}")
        print(f"{'='*80}")
        
        try:
            results = predictor.predict(smiles, uncertainty=True, num_samples=20)
            
            print(f"\nPHARMACOKINETIC PARAMETERS:")
            print(f"  Clearance (CL): {results['clearance_l_h']:.2f} L/h  (log10: {results['log10_clearance']:.3f} ±{results['clearance_uncertainty']:.3f})")
            print(f"  Volume of distribution (Vd): {results['vd_l']:.2f} L  (log10: {results['log10_vd']:.3f} ±{results['vd_uncertainty']:.3f})")
            
            # Calculate half-life
            t_half = 0.693 * results['vd_l'] / results['clearance_l_h']
            print(f"  Estimated half-life (t½): {t_half:.2f} hours")
        
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n✅ Transformer CL/Vd Predictor demo complete!")








