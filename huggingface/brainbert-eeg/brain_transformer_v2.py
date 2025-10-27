"""
BrainBERT-EEG: Transformer for EEG Signal Classification

A transformer-based model for analyzing EEG signals in clinical and research settings.
Leverages self-attention mechanisms to capture temporal dependencies in neural signals.

Author: [Your Name]
License: MIT
"""

import torch
import torch.nn as nn
import numpy as np
from dataclasses import dataclass
from typing import Literal, Optional


@dataclass
class BrainTransformerConfig:
    """Configuration for BrainBERT-EEG model"""
    num_channels: int = 64          # Number of EEG channels
    patch_size: int = 64            # Temporal patch size (~250ms @ 256Hz)
    sampling_rate: int = 256        # Sampling rate in Hz
    d_model: int = 128              # Embedding dimension
    nhead: int = 4                  # Number of attention heads
    num_layers: int = 3             # Number of transformer layers
    dropout: float = 0.1            # Dropout rate
    num_classes: int = 4            # Number of output classes
    activation: str = 'gelu'        # Activation function


class PatchEmbed(nn.Module):
    """
    Convert EEG signal into patches and project to embedding dimension.
    
    Similar to ViT (Vision Transformer) but for 1D temporal signals.
    """
    
    def __init__(self, num_channels: int, patch_size: int, d_model: int):
        super().__init__()
        self.patch_size = patch_size
        self.proj = nn.Conv1d(
            num_channels,
            d_model,
            kernel_size=patch_size,
            stride=patch_size
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: EEG signal [batch, channels, time_points]
        
        Returns:
            Patch embeddings [batch, num_patches, d_model]
        """
        x = self.proj(x)  # [batch, d_model, num_patches]
        x = x.transpose(1, 2)  # [batch, num_patches, d_model]
        return x


class Attention(nn.Module):
    """Multi-head self-attention mechanism"""
    
    def __init__(self, d_model: int, nhead: int, dropout: float = 0.1):
        super().__init__()
        self.attention = nn.MultiheadAttention(
            d_model,
            nhead,
            dropout=dropout,
            batch_first=True
        )
        self.norm = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: Input tensor [batch, seq_len, d_model]
        
        Returns:
            Attended tensor [batch, seq_len, d_model]
        """
        # Self-attention with residual connection
        attended, _ = self.attention(x, x, x)
        x = x + self.dropout(attended)
        x = self.norm(x)
        return x


class TransformerBlock(nn.Module):
    """Transformer encoder block: Attention + FFN"""
    
    def __init__(
        self,
        d_model: int,
        nhead: int,
        dim_feedforward: int = 512,
        dropout: float = 0.1,
        activation: str = 'gelu'
    ):
        super().__init__()
        
        # Multi-head attention
        self.attention = Attention(d_model, nhead, dropout)
        
        # Feed-forward network
        self.ffn = nn.Sequential(
            nn.Linear(d_model, dim_feedforward),
            nn.GELU() if activation == 'gelu' else nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(dim_feedforward, d_model),
            nn.Dropout(dropout)
        )
        
        self.norm = nn.LayerNorm(d_model)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: Input tensor [batch, seq_len, d_model]
        
        Returns:
            Output tensor [batch, seq_len, d_model]
        """
        # Attention block
        x = self.attention(x)
        
        # FFN with residual
        x = x + self.ffn(x)
        x = self.norm(x)
        
        return x


class BrainTransformer(nn.Module):
    """
    BrainBERT-EEG: Transformer model for EEG signal classification.
    
    Architecture:
        Input → Patch Embedding → Positional Encoding → 
        Transformer Blocks → Global Pooling → Classification Head
    
    Example:
        >>> config = BrainTransformerConfig()
        >>> model = BrainTransformer(config)
        >>> eeg = torch.randn(8, 64, 2560)  # [batch, channels, time]
        >>> logits = model(eeg, task='classification')
        >>> logits.shape
        torch.Size([8, 4])
    """
    
    def __init__(self, config: BrainTransformerConfig):
        super().__init__()
        self.config = config
        
        # Patch embedding layer
        self.patch_embed = PatchEmbed(
            config.num_channels,
            config.patch_size,
            config.d_model
        )
        
        # Learnable positional encoding
        # Max sequence length = 10 seconds @ 256 Hz / patch_size
        max_seq_len = (10 * config.sampling_rate) // config.patch_size + 1
        self.pos_embed = nn.Parameter(torch.zeros(1, max_seq_len, config.d_model))
        
        # Transformer encoder blocks
        self.blocks = nn.ModuleList([
            TransformerBlock(
                config.d_model,
                config.nhead,
                dim_feedforward=config.d_model * 4,
                dropout=config.dropout,
                activation=config.activation
            )
            for _ in range(config.num_layers)
        ])
        
        # Classification head
        self.norm = nn.LayerNorm(config.d_model)
        self.head = nn.Linear(config.d_model, config.num_classes)
        
        # Initialize weights
        self._init_weights()
    
    def _init_weights(self):
        """Initialize weights using Xavier/Kaiming initialization"""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Conv1d):
                nn.init.kaiming_normal_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
        
        # Initialize positional embeddings
        nn.init.trunc_normal_(self.pos_embed, std=0.02)
    
    def forward(
        self,
        x: torch.Tensor,
        task: Literal['classification', 'embedding'] = 'classification'
    ) -> torch.Tensor:
        """
        Forward pass.
        
        Args:
            x: EEG signal [batch, channels, time_points]
            task: 'classification' returns logits, 'embedding' returns features
        
        Returns:
            Logits [batch, num_classes] or embeddings [batch, d_model]
        """
        # Patch embedding
        x = self.patch_embed(x)  # [batch, num_patches, d_model]
        
        # Add positional encoding
        batch_size, seq_len, _ = x.shape
        x = x + self.pos_embed[:, :seq_len, :]
        
        # Transformer blocks
        for block in self.blocks:
            x = block(x)
        
        # Global average pooling
        x = self.norm(x)
        x = x.mean(dim=1)  # [batch, d_model]
        
        if task == 'embedding':
            return x
        else:
            # Classification
            return self.head(x)
    
    def get_embeddings(self, x: torch.Tensor) -> torch.Tensor:
        """
        Extract embeddings (features) from EEG signal.
        
        Args:
            x: EEG signal [batch, channels, time_points]
        
        Returns:
            Embeddings [batch, d_model]
        """
        return self.forward(x, task='embedding')
    
    def count_parameters(self) -> int:
        """Count number of trainable parameters"""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)


def generate_synthetic_eeg(
    batch_size: int = 8,
    num_channels: int = 64,
    duration: float = 10.0,
    sampling_rate: int = 256
) -> torch.Tensor:
    """
    Generate synthetic EEG data for testing.
    
    Args:
        batch_size: Number of samples
        num_channels: Number of EEG channels
        duration: Duration in seconds
        sampling_rate: Sampling rate in Hz
    
    Returns:
        Synthetic EEG [batch, channels, time_points]
    """
    time_points = int(duration * sampling_rate)
    
    # Generate random noise with EEG-like characteristics
    eeg = torch.randn(batch_size, num_channels, time_points)
    
    # Add some temporal structure (simulate brain rhythms)
    t = torch.linspace(0, duration, time_points)
    
    # Alpha rhythm (8-13 Hz)
    alpha_freq = 10.0
    alpha = torch.sin(2 * np.pi * alpha_freq * t)
    
    # Beta rhythm (13-30 Hz)
    beta_freq = 20.0
    beta = 0.5 * torch.sin(2 * np.pi * beta_freq * t)
    
    # Add rhythms to signal
    for i in range(num_channels):
        eeg[:, i, :] += (alpha + beta).unsqueeze(0)
    
    return eeg


# Example usage
if __name__ == "__main__":
    print("="*70)
    print("BrainBERT-EEG - Test Script")
    print("="*70)
    
    # Check for GPU
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"\nDevice: {device}")
    
    # Create model
    config = BrainTransformerConfig(
        num_channels=64,
        patch_size=64,
        sampling_rate=256,
        d_model=128,
        nhead=4,
        num_layers=3,
        num_classes=4
    )
    
    model = BrainTransformer(config).to(device)
    print(f"\nModel parameters: {model.count_parameters():,}")
    
    # Generate synthetic EEG
    batch_size = 8
    eeg_signal = generate_synthetic_eeg(
        batch_size=batch_size,
        num_channels=64,
        duration=10.0,
        sampling_rate=256
    ).to(device)
    
    print(f"Input shape: {eeg_signal.shape}")
    
    # Test inference
    print("\n" + "="*70)
    print("TEST: Inference")
    print("="*70)
    
    model.eval()
    with torch.no_grad():
        # Classification
        logits = model(eeg_signal, task='classification')
        print(f"Logits shape: {logits.shape}")
        print(f"Sample prediction: {logits[0].cpu().numpy()}")
        
        # Embeddings
        embeddings = model.get_embeddings(eeg_signal)
        print(f"Embeddings shape: {embeddings.shape}")
    
    # Benchmark inference speed
    print("\n" + "="*70)
    print("TEST: Inference Speed")
    print("="*70)
    
    import time
    
    # Warmup
    for _ in range(10):
        with torch.no_grad():
            _ = model(eeg_signal)
    
    # Benchmark
    n_iters = 100
    start = time.time()
    
    with torch.no_grad():
        for _ in range(n_iters):
            _ = model(eeg_signal)
    
    if device == 'cuda':
        torch.cuda.synchronize()
    
    elapsed = time.time() - start
    avg_time = elapsed / n_iters * 1000
    throughput = batch_size * n_iters / elapsed
    
    print(f"Iterations: {n_iters}")
    print(f"Total time: {elapsed:.2f}s")
    print(f"Avg time per sample: {avg_time/batch_size:.2f}ms")
    print(f"Throughput: {throughput:.1f} samples/sec")
    
    print("\n" + "="*70)
    print("✅ BrainBERT-EEG works!")
    print("="*70)

