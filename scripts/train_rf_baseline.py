#!/usr/bin/env python3
"""
Train Random Forest Baseline - KEC 2.0

Trains RF models on KEC metrics to predict biological outcomes.
Week 4 implementation for qualification report.

Author: Demetrios Chiuratto Agourakis
Date: October 2025
"""

import sys
import json
import logging
import argparse
from pathlib import Path
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ML imports
try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.model_selection import cross_val_score, KFold
    from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
    from sklearn.preprocessing import StandardScaler
    import matplotlib.pyplot as plt
    import seaborn as sns
except ImportError as e:
    logger.error(f"Missing dependency: {e}. Install with: pip install scikit-learn matplotlib seaborn pandas")
    sys.exit(1)


class RFBaselineTrainer:
    """Train Random Forest baseline on KEC metrics"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        self.scaler = StandardScaler()
        
    def load_dataset(self, data_file: Path) -> pd.DataFrame:
        """Load and prepare dataset"""
        logger.info(f"Loading dataset: {data_file}")
        
        with open(data_file) as f:
            data = json.load(f)
        
        samples = data['samples']
        logger.info(f"Loaded {len(samples)} samples")
        
        # Convert to DataFrame
        rows = []
        for s in samples:
            if s['status'] != 'success':
                continue
                
            kec = s['kec']
            morph = s['morphometry']
            bio = s.get('biology', {})
            
            row = {
                # KEC metrics
                'H_spectral': kec.get('H_spectral'),
                'd_perc_um': kec.get('d_perc_um'),
                'forman_mean': kec.get('forman', {}).get('mean'),
                'forman_neg_frac': kec.get('forman', {}).get('negative_fraction'),
                'sigma': kec.get('small_world', {}).get('sigma'),
                'phi': kec.get('small_world', {}).get('phi'),
                # Morphometry
                'porosity': morph.get('porosity'),
                'connectivity': morph.get('connectivity'),
                'pore_diameter_mean': morph.get('pore_diameter_mean_um'),
                # Biology (targets)
                'infiltration_mm': bio.get('infiltration_mm'),
                'BV_TV_pct': bio.get('BV_TV_pct'),
                'vessel_density': bio.get('vessel_density_per_mm2'),
            }
            rows.append(row)
        
        df = pd.DataFrame(rows)
        logger.info(f"Prepared {len(df)} samples for training")
        logger.info(f"Features: {df.columns.tolist()}")
        
        # Remove rows with missing values
        df_clean = df.dropna()
        logger.info(f"After removing NaN: {len(df_clean)} samples")
        
        return df_clean
    
    def train_model(
        self,
        X: np.ndarray,
        y: np.ndarray,
        target_name: str,
        n_folds: int = 5
    ) -> Dict[str, Any]:
        """Train RF with cross-validation"""
        logger.info(f"\nTraining model for: {target_name}")
        logger.info(f"X shape: {X.shape}, y shape: {y.shape}")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        rf = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        # Cross-validation
        kf = KFold(n_splits=n_folds, shuffle=True, random_state=42)
        cv_scores = cross_val_score(rf, X_scaled, y, cv=kf, scoring='r2', n_jobs=-1)
        
        logger.info(f"CV R² scores: {cv_scores}")
        logger.info(f"Mean CV R²: {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")
        
        # Fit final model
        rf.fit(X_scaled, y)
        
        # Predictions
        y_pred = rf.predict(X_scaled)
        
        # Metrics
        r2 = r2_score(y, y_pred)
        mae = mean_absolute_error(y, y_pred)
        rmse = np.sqrt(mean_squared_error(y, y_pred))
        
        logger.info(f"Training R²: {r2:.3f}")
        logger.info(f"Training MAE: {mae:.3f}")
        logger.info(f"Training RMSE: {rmse:.3f}")
        
        return {
            'model': rf,
            'scaler': self.scaler,
            'cv_scores': cv_scores.tolist(),
            'cv_mean': float(cv_scores.mean()),
            'cv_std': float(cv_scores.std()),
            'r2': float(r2),
            'mae': float(mae),
            'rmse': float(rmse),
            'feature_importance': rf.feature_importances_.tolist(),
            'y_true': y.tolist(),
            'y_pred': y_pred.tolist()
        }
    
    def train_all_targets(
        self,
        df: pd.DataFrame,
        feature_cols: List[str],
        target_cols: List[str]
    ) -> Dict[str, Any]:
        """Train models for all targets"""
        logger.info("=" * 80)
        logger.info("TRAINING RF BASELINE MODELS")
        logger.info("=" * 80)
        
        X = df[feature_cols].values
        
        results = {}
        for target in target_cols:
            if target not in df.columns:
                logger.warning(f"Target {target} not in dataset, skipping")
                continue
                
            y = df[target].values
            result = self.train_model(X, y, target)
            results[target] = result
        
        # Save results
        output = {
            'timestamp': datetime.now().isoformat(),
            'n_samples': len(df),
            'features': feature_cols,
            'targets': target_cols,
            'results': {k: {k2: v2 for k2, v2 in v.items() if k2 not in ['model', 'scaler']} 
                       for k, v in results.items()}
        }
        
        output_file = self.output_dir / 'rf_baseline_results.json'
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2)
        logger.info(f"\nResults saved: {output_file}")
        
        # Plot feature importance
        self._plot_feature_importance(results, feature_cols)
        
        # Plot predictions vs actual
        self._plot_predictions(results, target_cols)
        
        return results
    
    def _plot_feature_importance(self, results: Dict, feature_names: List[str]):
        """Plot feature importance for all targets"""
        n_targets = len(results)
        fig, axes = plt.subplots(1, n_targets, figsize=(6*n_targets, 5))
        if n_targets == 1:
            axes = [axes]
        
        for ax, (target, result) in zip(axes, results.items()):
            importance = result['feature_importance']
            indices = np.argsort(importance)[::-1]
            
            ax.barh(range(len(importance)), [importance[i] for i in indices])
            ax.set_yticks(range(len(importance)))
            ax.set_yticklabels([feature_names[i] for i in indices])
            ax.set_xlabel('Importance')
            ax.set_title(f'Feature Importance: {target}')
            ax.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'feature_importance.png', dpi=150, bbox_inches='tight')
        logger.info(f"Saved: {self.output_dir / 'feature_importance.png'}")
        plt.close()
    
    def _plot_predictions(self, results: Dict, target_names: List[str]):
        """Plot predictions vs actual"""
        n_targets = len(results)
        fig, axes = plt.subplots(1, n_targets, figsize=(6*n_targets, 5))
        if n_targets == 1:
            axes = [axes]
        
        for ax, (target, result) in zip(axes, results.items()):
            y_true = result['y_true']
            y_pred = result['y_pred']
            r2 = result['r2']
            
            ax.scatter(y_true, y_pred, alpha=0.5)
            ax.plot([min(y_true), max(y_true)], [min(y_true), max(y_true)], 
                   'r--', lw=2, label='Perfect prediction')
            ax.set_xlabel('Actual')
            ax.set_ylabel('Predicted')
            ax.set_title(f'{target}\nR² = {r2:.3f}')
            ax.legend()
            ax.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'predictions.png', dpi=150, bbox_inches='tight')
        logger.info(f"Saved: {self.output_dir / 'predictions.png'}")
        plt.close()
    
    def print_summary(self, results: Dict):
        """Print summary statistics"""
        logger.info("\n" + "=" * 80)
        logger.info("RF BASELINE SUMMARY")
        logger.info("=" * 80)
        
        for target, result in results.items():
            logger.info(f"\n{target}:")
            logger.info(f"  CV R² = {result['cv_mean']:.3f} ± {result['cv_std']:.3f}")
            logger.info(f"  Test R² = {result['r2']:.3f}")
            logger.info(f"  MAE = {result['mae']:.3f}")
            logger.info(f"  RMSE = {result['rmse']:.3f}")
        
        logger.info("=" * 80)


def main():
    parser = argparse.ArgumentParser(description="Train RF baseline on KEC metrics")
    parser.add_argument('--data', type=Path, required=True, help='Dataset JSON file')
    parser.add_argument('--output', type=Path, default=Path('./rf_models'), help='Output directory')
    parser.add_argument('--cv-folds', type=int, default=5, help='Number of CV folds')
    
    args = parser.parse_args()
    
    # Train
    trainer = RFBaselineTrainer(args.output)
    df = trainer.load_dataset(args.data)
    
    # Define features and targets
    feature_cols = [
        'H_spectral', 'd_perc_um', 'forman_mean', 'forman_neg_frac',
        'sigma', 'phi', 'porosity', 'connectivity'
    ]
    
    target_cols = ['infiltration_mm', 'BV_TV_pct', 'vessel_density']
    
    # Train all
    results = trainer.train_all_targets(df, feature_cols, target_cols)
    trainer.print_summary(results)
    
    logger.info(f"\n✅ Training complete! Results in: {args.output}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

