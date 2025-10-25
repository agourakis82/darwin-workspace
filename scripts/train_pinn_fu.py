#!/usr/bin/env python3
"""
Train PINN for Fraction Unbound (fu) Prediction
================================================

Trains Physics-Informed Neural Network for fu prediction using:
1. Multimodal molecular embeddings (981 dim)
2. Physics constraints (PBPK ODEs)
3. Ensemble baseline comparison

Dataset: fu_curated.csv (1,664 compounds)
Target: R² > 0.50 (vs 0.400 ensemble baseline)

Usage:
    python scripts/train_pinn_fu.py --epochs 100 --batch_size 32
"""

import sys
import os
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

import argparse
import numpy as np
import pandas as pd
import torch
import logging
from tqdm import tqdm

# Import PINN components
from darwin_pbpk.ml.pinn import PBPKPhysicsInformedNN, PINNConfig, PINNTrainer
from darwin_pbpk.ml.pinn.training_pipeline import create_data_loaders

# Import multimodal encoder
from darwin_pbpk.ml.multimodal import MultimodalMolecularEncoder

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_fu_dataset(data_path: str = 'data/fu_curated.csv') -> pd.DataFrame:
    """Load fu dataset"""
    df = pd.read_csv(data_path)
    logger.info(f"✅ Loaded {len(df)} compounds from {data_path}")
    logger.info(f"   fu range: [{df['fu'].min():.3f}, {df['fu'].max():.3f}]")
    logger.info(f"   fu mean: {df['fu'].mean():.3f} ± {df['fu'].std():.3f}")
    return df


def encode_molecules(
    smiles_list: list,
    encoder: MultimodalMolecularEncoder,
    batch_size: int = 10
) -> np.ndarray:
    """
    Encode molecules using multimodal encoder
    
    Args:
        smiles_list: List of SMILES strings
        encoder: Multimodal encoder
        batch_size: Encoding batch size
        
    Returns:
        Embeddings array (N, 981)
    """
    embeddings = []
    
    logger.info(f"🧬 Encoding {len(smiles_list)} molecules...")
    
    for i in tqdm(range(0, len(smiles_list), batch_size)):
        batch = smiles_list[i:i+batch_size]
        batch_embeddings = encoder.encode_batch(batch, show_progress=False)
        embeddings.append(batch_embeddings)
    
    embeddings = np.vstack(embeddings)
    
    logger.info(f"✅ Encoded embeddings shape: {embeddings.shape}")
    
    return embeddings


def main(args):
    logger.info("=" * 80)
    logger.info("PINN TRAINING: FRACTION UNBOUND (fu)")
    logger.info("=" * 80)
    logger.info(f"Configuration:")
    logger.info(f"  Epochs: {args.epochs}")
    logger.info(f"  Batch size: {args.batch_size}")
    logger.info(f"  Learning rate: {args.lr}")
    logger.info(f"  Physics weight (β): {args.physics_weight}")
    logger.info(f"  Device: {args.device}")
    logger.info("")
    
    # Check if embeddings cache exists
    embeddings_cache = Path(args.embeddings_cache)
    
    if embeddings_cache.exists() and not args.recompute_embeddings:
        logger.info(f"📦 Loading cached embeddings from {embeddings_cache}")
        data = np.load(embeddings_cache)
        embeddings = data['embeddings']
        targets = data['targets']
        logger.info(f"   Embeddings: {embeddings.shape}")
        logger.info(f"   Targets: {targets.shape}")
    else:
        # Load dataset
        df = load_fu_dataset(args.data_path)
        
        # Initialize multimodal encoder
        logger.info("🔧 Initializing multimodal encoder...")
        encoder = MultimodalMolecularEncoder(verbose=True, device=args.device)
        
        # Encode molecules
        embeddings = encode_molecules(
            df['smiles'].tolist(),
            encoder,
            batch_size=args.encoding_batch_size
        )
        
        # Targets
        targets = df['fu'].values.reshape(-1, 1).astype(np.float32)
        
        # Cache embeddings
        logger.info(f"💾 Caching embeddings to {embeddings_cache}")
        embeddings_cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez(
            embeddings_cache,
            embeddings=embeddings,
            targets=targets,
            smiles=df['smiles'].values
        )
    
    # Create data loaders
    train_loader, val_loader = create_data_loaders(
        embeddings,
        targets,
        batch_size=args.batch_size,
        val_split=args.val_split,
        random_state=args.seed
    )
    
    # Create PINN model
    logger.info("🏗️  Creating PINN model...")
    config = PINNConfig(
        input_dim=981,
        hidden_dims=args.hidden_dims,
        dropout=args.dropout,
        predict_fu=True,
        predict_vd=False,
        predict_cl=False,
        learning_rate=args.lr,
        weight_decay=args.weight_decay,
        physics_weight=args.physics_weight,
        boundary_weight=args.boundary_weight
    )
    
    model = PBPKPhysicsInformedNN(config)
    
    # Create trainer
    logger.info("🎓 Creating trainer...")
    trainer = PINNTrainer(
        model,
        config,
        save_dir=args.save_dir,
        device=args.device
    )
    
    # Train
    logger.info("🚀 Starting training...")
    logger.info("")
    
    history = trainer.train(
        train_loader,
        val_loader,
        epochs=args.epochs,
        early_stopping_patience=args.patience,
        save_best=True
    )
    
    # Print final results
    logger.info("=" * 80)
    logger.info("✅ TRAINING COMPLETE!")
    logger.info("=" * 80)
    
    if history['val_metrics']:
        final_metrics = history['val_metrics'][-1]
        best_epoch = np.argmin([m['total'] for m in history['val_loss']])
        best_metrics = history['val_metrics'][best_epoch]
        
        logger.info(f"\n📊 Final Results:")
        logger.info(f"   Final R²: {final_metrics.get('fu_r2', 0):.4f}")
        logger.info(f"   Final MAE: {final_metrics.get('fu_mae', 0):.4f}")
        logger.info(f"   Final RMSE: {final_metrics.get('fu_rmse', 0):.4f}")
        
        logger.info(f"\n🏆 Best Model (Epoch {best_epoch}):")
        logger.info(f"   Best R²: {best_metrics.get('fu_r2', 0):.4f}")
        logger.info(f"   Best MAE: {best_metrics.get('fu_mae', 0):.4f}")
        logger.info(f"   Best RMSE: {best_metrics.get('fu_rmse', 0):.4f}")
        
        # Comparison with baseline
        baseline_r2 = 0.400  # From ensemble model
        improvement = (best_metrics.get('fu_r2', 0) - baseline_r2) / baseline_r2 * 100
        
        logger.info(f"\n📈 Comparison with Baseline:")
        logger.info(f"   Ensemble baseline: R²={baseline_r2:.3f}")
        logger.info(f"   PINN: R²={best_metrics.get('fu_r2', 0):.3f}")
        logger.info(f"   Improvement: {improvement:+.1f}%")
        
        if improvement > 15:
            logger.info(f"   ✅ SUCCESS! >15% improvement (Decision Gate 1 passed)")
        elif improvement > 5:
            logger.info(f"   ⚠️  Moderate improvement (5-15%, still publishable)")
        else:
            logger.info(f"   ❌ No significant improvement (pivot strategy needed)")
    
    logger.info(f"\n💾 Models saved to: {args.save_dir}/")
    logger.info(f"   - best_model.pt")
    logger.info(f"   - final_model.pt")
    logger.info(f"   - training_history.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train PINN for fu prediction")
    
    # Data
    parser.add_argument('--data_path', type=str, default='data/fu_curated.csv',
                       help='Path to fu dataset')
    parser.add_argument('--embeddings_cache', type=str, 
                       default='cache/embeddings_fu.npz',
                       help='Path to embeddings cache')
    parser.add_argument('--recompute_embeddings', action='store_true',
                       help='Recompute embeddings even if cache exists')
    
    # Model
    parser.add_argument('--hidden_dims', type=int, nargs='+',
                       default=[512, 256, 128, 64],
                       help='Hidden layer dimensions')
    parser.add_argument('--dropout', type=float, default=0.3,
                       help='Dropout rate')
    
    # Training
    parser.add_argument('--epochs', type=int, default=100,
                       help='Number of epochs')
    parser.add_argument('--batch_size', type=int, default=32,
                       help='Batch size')
    parser.add_argument('--lr', type=float, default=1e-4,
                       help='Learning rate')
    parser.add_argument('--weight_decay', type=float, default=1e-5,
                       help='Weight decay')
    parser.add_argument('--patience', type=int, default=20,
                       help='Early stopping patience')
    parser.add_argument('--val_split', type=float, default=0.2,
                       help='Validation split')
    parser.add_argument('--seed', type=int, default=42,
                       help='Random seed')
    
    # Physics
    parser.add_argument('--physics_weight', type=float, default=0.1,
                       help='Physics loss weight (β)')
    parser.add_argument('--boundary_weight', type=float, default=0.05,
                       help='Boundary loss weight (γ)')
    
    # System
    parser.add_argument('--device', type=str, default='cuda',
                       help='Device (cuda/cpu)')
    parser.add_argument('--save_dir', type=str, default='checkpoints/pinn_fu',
                       help='Save directory')
    parser.add_argument('--encoding_batch_size', type=int, default=10,
                       help='Batch size for encoding')
    
    args = parser.parse_args()
    
    main(args)

