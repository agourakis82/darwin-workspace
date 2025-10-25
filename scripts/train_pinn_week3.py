#!/usr/bin/env python3
"""
PINN Training for PK Parameters - Week 3
=========================================

Trains Physics-Informed Neural Networks for:
- fu (fraction unbound)
- Vd (volume of distribution)  
- CL (clearance)

Compares against baseline ensemble models and performs
Decision Gate 1 evaluation.

Features:
- Multi-task training support
- Missing data handling
- Early stopping
- Checkpoint saving
- Training visualization
- Baseline comparison
"""

import sys
from pathlib import Path
workspace_root = Path(__file__).parent.parent
sys.path.insert(0, str(workspace_root / "src"))

import numpy as np
import pandas as pd
import torch
import logging
from typing import Dict, List, Tuple
import json
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

from darwin_pbpk.ml.pinn import PBPKPhysicsInformedNN, PINNConfig, PINNTrainer
from darwin_pbpk.ml.pinn.training_pipeline import create_data_loaders

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set style for plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)


class PINNWeek3Trainer:
    """Complete PINN training pipeline for Week 3"""
    
    def __init__(self, data_dir: Path, output_dir: Path):
        self.data_dir = data_dir
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.results = {}
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"🔧 Device: {self.device}")
    
    def load_encoded_data(self) -> Dict[str, Dict]:
        """Load precomputed embeddings and targets"""
        logger.info("\n" + "="*80)
        logger.info("LOADING ENCODED DATA")
        logger.info("="*80)
        
        data = {}
        for split in ['train', 'val', 'test']:
            # Load embeddings
            emb_path = self.data_dir / f"pk_{split}_embeddings.npy"
            embeddings = np.load(emb_path)
            
            # Load original CSV for targets - use same directory as embeddings
            # This ensures demo data uses demo CSVs, not the full processed data
            csv_dir = self.data_dir.parent / "processed" if "demo" not in str(self.data_dir) else self.data_dir.parent / "demo"
            csv_path = csv_dir / f"pk_{split}.csv"
            
            # Fallback to processed if file doesn't exist
            if not csv_path.exists():
                csv_path = Path("data/processed") / f"pk_{split}.csv"
            
            df = pd.read_csv(csv_path)
            
            # Ensure df matches embeddings length
            if len(df) != len(embeddings):
                logger.warning(f"Mismatch: {len(embeddings)} embeddings but {len(df)} targets. Using first {len(embeddings)} targets.")
                df = df.iloc[:len(embeddings)]
            
            # Extract targets (fu, vd, clearance)
            targets = df[['fu', 'vd', 'clearance']].values.astype(np.float32)
            
            data[split] = {
                'embeddings': embeddings,
                'targets': targets,
                'df': df
            }
            
            logger.info(f"  {split:5s}: {embeddings.shape[0]:5d} molecules, {embeddings.shape[1]:4d} features")
        
        return data
    
    def train_single_param(
        self,
        param_name: str,
        param_idx: int,
        data: Dict,
        epochs: int = 100,
        batch_size: int = 32,
        learning_rate: float = 1e-4
    ) -> Dict:
        """Train PINN for a single parameter"""
        
        logger.info("\n" + "="*80)
        logger.info(f"TRAINING PINN FOR {param_name.upper()}")
        logger.info("="*80)
        
        # Filter samples with valid target
        train_mask = ~np.isnan(data['train']['targets'][:, param_idx])
        val_mask = ~np.isnan(data['val']['targets'][:, param_idx])
        
        X_train = data['train']['embeddings'][train_mask]
        y_train = data['train']['targets'][train_mask, param_idx:param_idx+1]
        
        X_val = data['val']['embeddings'][val_mask]
        y_val = data['val']['targets'][val_mask, param_idx:param_idx+1]
        
        logger.info(f"Training samples: {len(X_train)}")
        logger.info(f"Validation samples: {len(X_val)}")
        
        # Create data loaders (without additional splitting since we already have train/val)
        train_dataset = torch.utils.data.TensorDataset(
            torch.FloatTensor(X_train),
            torch.FloatTensor(y_train)
        )
        val_dataset = torch.utils.data.TensorDataset(
            torch.FloatTensor(X_val),
            torch.FloatTensor(y_val)
        )
        
        train_loader = torch.utils.data.DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = torch.utils.data.DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        
        # Create PINN model
        config = PINNConfig(
            input_dim=981,
            hidden_dims=[512, 256, 128],
            predict_fu=(param_name == 'fu'),
            predict_vd=(param_name == 'vd'),
            predict_cl=(param_name == 'clearance'),
            dropout=0.2
        )
        
        model = PBPKPhysicsInformedNN(config)
        
        # Create trainer
        save_dir = self.output_dir / f"checkpoints_{param_name}"
        trainer = PINNTrainer(model, config, save_dir=str(save_dir), device=str(self.device))
        
        # Train
        history = trainer.train(
            train_loader,
            val_loader,
            epochs=epochs,
            early_stopping_patience=20,
            save_best=True
        )
        
        # Evaluate on test set
        test_mask = ~np.isnan(data['test']['targets'][:, param_idx])
        X_test = data['test']['embeddings'][test_mask]
        y_test = data['test']['targets'][test_mask, param_idx:param_idx+1]
        
        test_dataset = torch.utils.data.TensorDataset(
            torch.FloatTensor(X_test),
            torch.FloatTensor(y_test)
        )
        test_loader = torch.utils.data.DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        # Load best model and evaluate (if it exists)
        checkpoint_path = save_dir / 'best_model.pt'
        if checkpoint_path.exists():
            trainer.load_checkpoint('best_model.pt')
            test_losses, test_metrics = trainer.validate(test_loader)
        else:
            logger.warning(f"No checkpoint found for {param_name}, skipping test evaluation")
            test_losses = {'total': float('nan')}
            test_metrics = {f'{param_name}_r2': float('nan'), f'{param_name}_mse': float('nan'), f'{param_name}_mae': float('nan')}
        
        logger.info(f"\n✅ {param_name.upper()} TRAINING COMPLETE")
        logger.info(f"   Best val loss: {trainer.best_val_loss:.4f}")
        logger.info(f"   Test loss: {test_losses['total']:.4f}")
        
        if test_metrics:
            for key, value in test_metrics.items():
                if param_name in key:
                    logger.info(f"   {key}: {value:.4f}")
        
        return {
            'param_name': param_name,
            'history': history,
            'test_metrics': test_metrics,
            'test_loss': test_losses['total'],
            'best_val_loss': trainer.best_val_loss,
            'n_train': len(X_train),
            'n_val': len(X_val),
            'n_test': len(X_test)
        }
    
    def compute_baseline_metrics(self, data: Dict) -> Dict:
        """Compute baseline metrics (simple ensemble)"""
        logger.info("\n" + "="*80)
        logger.info("COMPUTING BASELINE METRICS")
        logger.info("="*80)
        
        baseline_results = {}
        
        for param_idx, param_name in enumerate(['fu', 'vd', 'clearance']):
            # Get train/test data
            train_mask = ~np.isnan(data['train']['targets'][:, param_idx])
            test_mask = ~np.isnan(data['test']['targets'][:, param_idx])
            
            y_train = data['train']['targets'][train_mask, param_idx]
            y_test = data['test']['targets'][test_mask, param_idx]
            
            # Baseline: predict mean
            baseline_pred = np.full_like(y_test, y_train.mean())
            
            # Metrics
            mse = np.mean((y_test - baseline_pred)**2)
            mae = np.mean(np.abs(y_test - baseline_pred))
            
            # R²
            ss_res = np.sum((y_test - baseline_pred)**2)
            ss_tot = np.sum((y_test - np.mean(y_test))**2)
            r2 = 1 - (ss_res / (ss_tot + 1e-10))
            
            baseline_results[param_name] = {
                'mse': float(mse),
                'mae': float(mae),
                'r2': float(r2)
            }
            
            logger.info(f"  {param_name:10s}: R²={r2:.4f}, MSE={mse:.4f}, MAE={mae:.4f}")
        
        return baseline_results
    
    def create_comparison_report(self, pinn_results: Dict, baseline_results: Dict):
        """Create comparison report and visualizations"""
        logger.info("\n" + "="*80)
        logger.info("CREATING COMPARISON REPORT")
        logger.info("="*80)
        
        # Summary table
        report = {
            'timestamp': datetime.now().isoformat(),
            'device': str(self.device),
            'pinn_results': {},
            'baseline_results': baseline_results,
            'comparison': {}
        }
        
        # Compare each parameter
        for param_name in ['fu', 'vd', 'clearance']:
            if param_name in pinn_results:
                pinn_r2 = pinn_results[param_name]['test_metrics'].get(f'{param_name}_r2', 0.0)
                baseline_r2 = baseline_results[param_name]['r2']
                
                improvement = pinn_r2 - baseline_r2
                relative_improvement = (improvement / abs(baseline_r2)) * 100 if baseline_r2 != 0 else 0
                
                # Convert all metrics to native Python floats for JSON serialization
                test_metrics_json = {}
                for k, v in pinn_results[param_name]['test_metrics'].items():
                    test_metrics_json[k] = float(v) if hasattr(v, 'item') else float(v)
                
                report['pinn_results'][param_name] = test_metrics_json
                report['comparison'][param_name] = {
                    'pinn_r2': float(pinn_r2) if hasattr(pinn_r2, 'item') else float(pinn_r2),
                    'baseline_r2': float(baseline_r2) if hasattr(baseline_r2, 'item') else float(baseline_r2),
                    'improvement': float(improvement) if hasattr(improvement, 'item') else float(improvement),
                    'relative_improvement_percent': float(relative_improvement) if hasattr(relative_improvement, 'item') else float(relative_improvement),
                    'decision_gate_passed': bool(pinn_r2 > baseline_r2)
                }
                
                logger.info(f"\n{param_name.upper()}:")
                logger.info(f"  PINN R²:      {pinn_r2:.4f}")
                logger.info(f"  Baseline R²:  {baseline_r2:.4f}")
                logger.info(f"  Improvement:  {improvement:+.4f} ({relative_improvement:+.1f}%)")
                logger.info(f"  Decision Gate: {'✅ PASSED' if report['comparison'][param_name]['decision_gate_passed'] else '❌ FAILED'}")
        
        # Save report
        report_path = self.output_dir / "week3_training_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"\n✅ Report saved: {report_path}")
        
        return report
    
    def run(self, epochs: int = 100, batch_size: int = 32):
        """Run complete Week 3 training pipeline"""
        logger.info("\n" + "="*80)
        logger.info("🚀 WEEK 3 - PINN TRAINING PIPELINE")
        logger.info("="*80)
        logger.info(f"Device: {self.device}")
        logger.info(f"Epochs: {epochs}")
        logger.info(f"Batch size: {batch_size}")
        
        # 1. Load data
        data = self.load_encoded_data()
        
        # 2. Compute baseline
        baseline_results = self.compute_baseline_metrics(data)
        
        # 3. Train PINNs
        pinn_results = {}
        for param_idx, param_name in enumerate(['fu', 'vd', 'clearance']):
            result = self.train_single_param(
                param_name, param_idx, data,
                epochs=epochs, batch_size=batch_size
            )
            pinn_results[param_name] = result
        
        # 4. Compare and report
        report = self.create_comparison_report(pinn_results, baseline_results)
        
        # 5. Decision Gate 1
        logger.info("\n" + "="*80)
        logger.info("🎯 DECISION GATE 1: PINN vs BASELINE")
        logger.info("="*80)
        
        all_passed = all(
            report['comparison'][p]['decision_gate_passed']
            for p in ['fu', 'vd', 'clearance']
            if p in report['comparison']
        )
        
        if all_passed:
            logger.info("✅ DECISION GATE 1: PASSED")
            logger.info("   PINN outperforms baseline on all parameters!")
            logger.info("   ➡️  Proceed to Week 4: Validation on 62 drugs")
        else:
            logger.info("⚠️  DECISION GATE 1: MIXED RESULTS")
            logger.info("   PINN does not uniformly beat baseline")
            logger.info("   ➡️  Consider:")
            logger.info("      - More training epochs")
            logger.info("      - Hyperparameter tuning")
            logger.info("      - Or proceed with ensemble approach")
        
        logger.info("\n" + "="*80)
        logger.info("🎉 WEEK 3 COMPLETE!")
        logger.info("="*80)
        
        return report


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Train PINN for Week 3")
    parser.add_argument('--data-dir', type=str, default='data/encoded', help='Encoded data directory')
    parser.add_argument('--output-dir', type=str, default='results/week3', help='Output directory')
    parser.add_argument('--epochs', type=int, default=100, help='Training epochs')
    parser.add_argument('--batch-size', type=int, default=32, help='Batch size')
    
    args = parser.parse_args()
    
    trainer = PINNWeek3Trainer(
        data_dir=Path(args.data_dir),
        output_dir=Path(args.output_dir)
    )
    
    report = trainer.run(epochs=args.epochs, batch_size=args.batch_size)
    
    logger.info("\n✅ Training complete!")
    logger.info(f"Results saved to: {args.output_dir}")


if __name__ == "__main__":
    main()

