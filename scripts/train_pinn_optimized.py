#!/usr/bin/env python3
"""
Optimized PINN Training Script - Week 3 Findings Applied

Implements parameter-specific configurations based on Week 3 analysis:
- fu: beta=0.1 (original, works well)
- Vd: beta=0.01 (10x smaller, log1p transform)
- CL: beta=0.01 (10x smaller, log1p transform)

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import argparse
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from pathlib import Path
import logging
import json
from datetime import datetime
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass, asdict
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from tqdm import tqdm

from darwin_pbpk.ml.pinn.pinn_core import PBPKPhysicsInformedNN, PINNConfig
from darwin_pbpk.ml.pinn.training_pipeline import PINNTrainer


@dataclass
class ParameterConfig:
    """Configuration for a single PK parameter."""
    param_name: str
    predict_fu: bool
    predict_vd: bool
    predict_cl: bool
    hidden_dims: List[int]
    dropout: float
    alpha: float  # Data loss weight
    beta: float   # Physics loss weight
    gamma: float  # Boundary loss weight
    transform: Optional[str]
    batch_size: int
    learning_rate: float
    epochs: int
    early_stopping_patience: int


def get_parameter_configs() -> Dict[str, ParameterConfig]:
    """Get optimized configurations for each parameter based on Week 3 findings."""
    configs = {
        'fu': ParameterConfig(
            param_name='fu',
            predict_fu=True,
            predict_vd=False,
            predict_cl=False,
            hidden_dims=[256, 128, 64],
            dropout=0.2,
            alpha=1.0,
            beta=0.1,    # Original (works well for [0,1] range)
            gamma=0.05,
            transform=None,  # Already in [0,1]
            batch_size=32,
            learning_rate=1e-3,
            epochs=100,
            early_stopping_patience=20
        ),
        'vd': ParameterConfig(
            param_name='vd',
            predict_fu=False,
            predict_vd=True,
            predict_cl=False,
            hidden_dims=[256, 128, 64],
            dropout=0.2,
            alpha=1.0,
            beta=0.01,   # 10x SMALLER (high variance parameter)
            gamma=0.01,  # 5x SMALLER
            transform='log1p',  # CRITICAL: reduces skewness 27→1.5
            batch_size=16,      # Smaller for better convergence
            learning_rate=1e-3,
            epochs=100,
            early_stopping_patience=20
        ),
        'cl': ParameterConfig(
            param_name='cl',
            predict_fu=False,
            predict_vd=False,
            predict_cl=True,
            hidden_dims=[256, 128, 64],
            dropout=0.2,
            alpha=1.0,
            beta=0.01,   # Same as Vd (similar variance)
            gamma=0.01,
            transform='log1p',  # CL also needs log transform
            batch_size=16,
            learning_rate=1e-3,
            epochs=100,
            early_stopping_patience=20
        )
    }
    return configs


def setup_logging(save_dir: Path, param: str) -> logging.Logger:
    """Configure logging with file and console handlers."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = save_dir / f"train_{param}_{timestamp}.log"
    
    # Remove any existing handlers
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)s | %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def apply_transform(y: np.ndarray, transform: Optional[str]) -> np.ndarray:
    """Apply transformation to targets before training."""
    if transform == 'log1p':
        return np.log1p(y)
    elif transform is None:
        return y
    else:
        raise ValueError(f"Unknown transform: {transform}")


def inverse_transform(y_pred: np.ndarray, transform: Optional[str]) -> np.ndarray:
    """Inverse transformation for predictions."""
    if transform == 'log1p':
        return np.expm1(y_pred)
    elif transform is None:
        return y_pred
    else:
        raise ValueError(f"Unknown transform: {transform}")


def load_data(
    param: str,
    encoded_dir: Path,
    processed_dir: Path,
    config: ParameterConfig
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Load and prepare data for a specific parameter.
    
    Returns:
        X_train, y_train, X_val, y_val, emb_mean, emb_std
    """
    logger = logging.getLogger(__name__)
    
    # Load embeddings
    train_emb = np.load(encoded_dir / "train_embeddings_REAL.npy")
    val_emb = np.load(encoded_dir / "val_embeddings_REAL.npy")
    
    # Load targets
    train_df = pd.read_csv(processed_dir / "pk_train.csv")
    val_df = pd.read_csv(processed_dir / "pk_val.csv")
    
    # Extract parameter column
    param_col = {'fu': 'fu', 'vd': 'vd', 'cl': 'clearance'}[param]
    train_targets = train_df[param_col].values
    val_targets = val_df[param_col].values
    
    # Filter valid samples
    train_mask = ~np.isnan(train_targets)
    val_mask = ~np.isnan(val_targets)
    
    X_train = train_emb[train_mask]
    y_train = train_targets[train_mask].reshape(-1, 1).astype(np.float32)
    X_val = val_emb[val_mask]
    y_val = val_targets[val_mask].reshape(-1, 1).astype(np.float32)
    
    logger.info(f"Loaded {param.upper()} data:")
    logger.info(f"  Train: {len(X_train)} samples")
    logger.info(f"  Val: {len(X_val)} samples")
    logger.info(f"  Target range: [{y_train.min():.4f}, {y_train.max():.4f}]")
    
    # Normalize embeddings (Z-score)
    emb_mean = X_train.mean(axis=0)
    emb_std = X_train.std(axis=0)
    emb_std[emb_std == 0] = 1.0
    
    X_train = (X_train - emb_mean) / emb_std
    X_val = (X_val - emb_mean) / emb_std
    
    # Apply transformation to targets
    if config.transform:
        logger.info(f"  Applying {config.transform} transformation...")
        y_train = apply_transform(y_train, config.transform)
        y_val = apply_transform(y_val, config.transform)
        logger.info(f"  After transform range: [{y_train.min():.4f}, {y_train.max():.4f}]")
    
    return X_train, y_train, X_val, y_val, emb_mean, emb_std


def create_model_and_trainer(
    config: ParameterConfig,
    save_dir: Path,
    device: str
) -> Tuple[PBPKPhysicsInformedNN, PINNTrainer]:
    """Create PINN model and trainer with specified configuration."""
    logger = logging.getLogger(__name__)
    
    # Create PINN config
    pinn_config = PINNConfig(
        input_dim=976,
        hidden_dims=config.hidden_dims,
        predict_fu=config.predict_fu,
        predict_vd=config.predict_vd,
        predict_cl=config.predict_cl,
        dropout=config.dropout
    )
    
    # Create model
    model = PBPKPhysicsInformedNN(pinn_config)
    
    # Create trainer
    trainer = PINNTrainer(
        model=model,
        config=pinn_config,
        save_dir=str(save_dir),
        device=device
    )
    
    # Set loss weights
    trainer.loss_fn.alpha = config.alpha
    trainer.loss_fn.beta = config.beta
    trainer.loss_fn.gamma = config.gamma
    
    # Update learning rate if different
    if config.learning_rate != 1e-4:
        trainer.optimizer = torch.optim.Adam(
            model.parameters(),
            lr=config.learning_rate
        )
        trainer.scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            trainer.optimizer,
            mode='min',
            factor=0.5,
            patience=10,
            verbose=True
        )
    
    logger.info(f"Model created:")
    logger.info(f"  Architecture: {config.hidden_dims}")
    logger.info(f"  Loss weights: α={config.alpha}, β={config.beta}, γ={config.gamma}")
    logger.info(f"  Learning rate: {config.learning_rate}")
    logger.info(f"  Device: {device}")
    
    return model, trainer


def train_single_parameter(
    param: str,
    config: ParameterConfig,
    encoded_dir: Path,
    processed_dir: Path,
    save_dir: Path,
    device: str = 'cuda:0',
    verbose: bool = True
) -> Dict:
    """
    Train PINN model for a single PK parameter.
    
    Args:
        param: 'fu', 'vd', or 'cl'
        config: Parameter-specific configuration
        encoded_dir: Directory with encoded embeddings
        processed_dir: Directory with processed CSV files
        save_dir: Directory to save model and logs
        device: Device to use for training
        verbose: Print training progress
        
    Returns:
        dict with keys: 'param', 'best_metrics', 'history', 'config'
    """
    # Create save directory
    save_dir.mkdir(parents=True, exist_ok=True)
    
    # Setup logging
    logger = setup_logging(save_dir, param)
    
    logger.info("="*80)
    logger.info(f"TRAINING {param.upper()} MODEL - OPTIMIZED CONFIGURATION")
    logger.info("="*80)
    
    # Load data
    logger.info("\n📂 Loading data...")
    X_train, y_train, X_val, y_val, emb_mean, emb_std = load_data(
        param, encoded_dir, processed_dir, config
    )
    
    # Save normalization stats
    np.save(save_dir / "embedding_mean.npy", emb_mean)
    np.save(save_dir / "embedding_std.npy", emb_std)
    
    # Create datasets
    train_dataset = TensorDataset(
        torch.tensor(X_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32)
    )
    val_dataset = TensorDataset(
        torch.tensor(X_val, dtype=torch.float32),
        torch.tensor(y_val, dtype=torch.float32)
    )
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=config.batch_size,
        shuffle=True
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=config.batch_size * 2,
        shuffle=False
    )
    
    # Create model and trainer
    logger.info("\n🔧 Creating model...")
    model, trainer = create_model_and_trainer(config, save_dir, device)
    
    # Train
    logger.info(f"\n🚀 Starting training ({config.epochs} epochs)...")
    try:
        history = trainer.train(
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=config.epochs,
            early_stopping_patience=config.early_stopping_patience
        )
        
        logger.info("\n✅ Training complete!")
        
        # Load best model
        best_model_path = save_dir / "best_model.pt"
        if best_model_path.exists():
            trainer.load_checkpoint("best_model.pt")
            
            # Evaluate on validation set
            model.eval()
            with torch.no_grad():
                val_inputs = torch.tensor(X_val, dtype=torch.float32).to(trainer.device)
                val_outputs = model(val_inputs)
                
                # Extract predictions
                param_key = {'fu': 'fu', 'vd': 'vd', 'cl': 'cl'}[param]
                y_pred = val_outputs[param_key].cpu().numpy()
            
            # Inverse transform if needed
            if config.transform:
                y_pred = inverse_transform(y_pred, config.transform)
                y_val_orig = inverse_transform(y_val, config.transform)
            else:
                y_val_orig = y_val
            
            # Compute metrics
            r2 = r2_score(y_val_orig, y_pred)
            mae = mean_absolute_error(y_val_orig, y_pred)
            rmse = np.sqrt(mean_squared_error(y_val_orig, y_pred))
            
            logger.info(f"\n📊 Validation Metrics:")
            logger.info(f"   R²:   {r2:.4f}")
            logger.info(f"   MAE:  {mae:.4f}")
            logger.info(f"   RMSE: {rmse:.4f}")
            
            # Extract best epoch and loss
            val_losses_total = [
                vl['total'] if isinstance(vl, dict) else vl
                for vl in history['val_loss']
            ]
            best_epoch = val_losses_total.index(min(val_losses_total)) + 1
            best_val_loss = min(val_losses_total)
            
            # Prepare results
            results = {
                'param': param,
                'train_samples': int(len(X_train)),
                'val_samples': int(len(X_val)),
                'best_epoch': int(best_epoch),
                'best_val_loss': float(best_val_loss),
                'r2': float(r2),
                'mae': float(mae),
                'rmse': float(rmse),
                'config': asdict(config)
            }
            
            # Save results
            results_path = save_dir / "results.json"
            with open(results_path, 'w') as f:
                json.dump(results, f, indent=2)
            
            # Save training history
            history_path = save_dir / "training_history.json"
            history_serializable = {
                'train_loss': [
                    {k: float(v) for k, v in l.items()} if isinstance(l, dict) else float(l)
                    for l in history['train_loss']
                ],
                'val_loss': [
                    {k: float(v) for k, v in l.items()} if isinstance(l, dict) else float(l)
                    for l in history['val_loss']
                ],
                'val_metrics': [
                    {k: float(v) for k, v in m.items()} if m else {}
                    for m in history.get('val_metrics', [])
                ]
            }
            with open(history_path, 'w') as f:
                json.dump(history_serializable, f, indent=2)
            
            logger.info(f"\n💾 Results saved to {save_dir}")
            
            return results
        else:
            logger.error(f"❌ Best model not found at {best_model_path}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def save_training_summary(results: Dict, output_path: Path):
    """Save summary of all trained models."""
    summary = {
        'timestamp': datetime.now().isoformat(),
        'results': results
    }
    
    with open(output_path, 'w') as f:
        json.dump(summary, f, indent=2)
    
    logging.info(f"\n📊 Training summary saved to {output_path}")


def check_decision_gate_1(results: Dict) -> bool:
    """
    Check if Decision Gate 1 criteria are met.
    
    Criteria:
    - fu: R² > 0.40
    - vd: R² > 0.30
    - cl: R² > 0.30
    """
    logger = logging.getLogger(__name__)
    
    logger.info("\n" + "="*80)
    logger.info("🎯 DECISION GATE 1: EVALUATION")
    logger.info("="*80)
    
    criteria = {
        'fu': 0.40,
        'vd': 0.30,
        'cl': 0.30
    }
    
    passed = {}
    for param, threshold in criteria.items():
        if param in results and results[param]:
            r2 = results[param]['r2']
            passed[param] = r2 >= threshold
            status = "✅ PASS" if passed[param] else "❌ FAIL"
            logger.info(f"\n{param.upper()}:")
            logger.info(f"  R² = {r2:.4f} (threshold: {threshold:.2f}) {status}")
        else:
            passed[param] = False
            logger.info(f"\n{param.upper()}: ❌ NO RESULTS")
    
    all_passed = all(passed.values())
    
    logger.info("\n" + "="*80)
    if all_passed:
        logger.info("🎉 DECISION GATE 1: ✅ PASSED")
        logger.info("   All models meet performance criteria!")
        logger.info("   → Ready for Week 4: Validation on 62 drugs")
    else:
        failed = [p for p, v in passed.items() if not v]
        logger.info("⚠️  DECISION GATE 1: ❌ NOT PASSED")
        logger.info(f"   Failed parameters: {', '.join(failed)}")
        logger.info("   → Review training logs and consider adjustments")
    logger.info("="*80)
    
    return all_passed


def main():
    """Main orchestrator for optimized PINN training."""
    parser = argparse.ArgumentParser(
        description='Train optimized PINN models (Week 3 findings applied)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Train all parameters (default)
  python train_pinn_optimized.py
  
  # Train only Vd
  python train_pinn_optimized.py --params vd
  
  # Train fu and cl on CPU
  python train_pinn_optimized.py --params fu cl --device cpu
        """
    )
    
    parser.add_argument(
        '--encoded_dir',
        type=Path,
        default=Path('data/encoded_REAL'),
        help='Directory with encoded embeddings'
    )
    parser.add_argument(
        '--processed_dir',
        type=Path,
        default=Path('data/processed'),
        help='Directory with processed CSV files'
    )
    parser.add_argument(
        '--save_dir',
        type=Path,
        default=Path('results/week3_optimized'),
        help='Directory to save results'
    )
    parser.add_argument(
        '--params',
        nargs='+',
        default=['fu', 'vd', 'cl'],
        choices=['fu', 'vd', 'cl'],
        help='Parameters to train (default: all)'
    )
    parser.add_argument(
        '--device',
        default='cuda:0' if torch.cuda.is_available() else 'cpu',
        help='Device to use for training'
    )
    
    args = parser.parse_args()
    
    # Check paths exist
    if not args.encoded_dir.exists():
        print(f"❌ Error: Encoded directory not found: {args.encoded_dir}")
        return 1
    
    if not args.processed_dir.exists():
        print(f"❌ Error: Processed directory not found: {args.processed_dir}")
        return 1
    
    # Create save directory
    args.save_dir.mkdir(parents=True, exist_ok=True)
    
    # Get configurations
    all_configs = get_parameter_configs()
    
    # Print header
    print("\n" + "="*80)
    print("🚀 OPTIMIZED PINN TRAINING - WEEK 3")
    print("="*80)
    print(f"\nParameters to train: {', '.join([p.upper() for p in args.params])}")
    print(f"Device: {args.device}")
    print(f"Results will be saved to: {args.save_dir}")
    print("\n" + "="*80 + "\n")
    
    # Train each parameter
    results = {}
    for param in args.params:
        config = all_configs[param]
        
        print(f"\n{'='*80}")
        print(f"📊 Training {param.upper()} model...")
        print(f"{'='*80}\n")
        
        result = train_single_parameter(
            param=param,
            config=config,
            encoded_dir=args.encoded_dir,
            processed_dir=args.processed_dir,
            save_dir=args.save_dir / param,
            device=args.device,
            verbose=True
        )
        
        if result:
            results[param] = result
            print(f"\n✅ {param.upper()} training complete!")
            print(f"   Best R²: {result['r2']:.4f}")
            print(f"   Best epoch: {result['best_epoch']}")
            print(f"   MAE: {result['mae']:.4f}")
        else:
            print(f"\n❌ {param.upper()} training failed!")
    
    # Save summary
    if results:
        summary_path = args.save_dir / 'training_summary.json'
        save_training_summary(results, summary_path)
        
        # Print summary table
        print("\n" + "="*80)
        print("📊 TRAINING RESULTS SUMMARY")
        print("="*80)
        print(f"\n{'Parameter':<12} {'Train':<8} {'Val':<8} {'R²':<8} {'MAE':<10} {'RMSE':<10}")
        print("-" * 80)
        for param, res in results.items():
            print(
                f"{param.upper():<12} {res['train_samples']:<8} {res['val_samples']:<8} "
                f"{res['r2']:<8.4f} {res['mae']:<10.4f} {res['rmse']:<10.4f}"
            )
        print("-" * 80)
        
        # Check Decision Gate 1
        passed = check_decision_gate_1(results)
        
        print(f"\n🎯 All models trained successfully!")
        print(f"📁 Results saved to: {args.save_dir}")
        
        return 0 if passed else 1
    else:
        print("\n❌ No models trained successfully!")
        return 1


if __name__ == '__main__':
    exit(main())

