"""
Direct ML PK Predictor (End-to-End)

Skip PBPK entirely. Train ML to predict Cmax & AUC directly from drug properties.

Architecture: Drug properties (MW, logP, dose) → ML → PK (Cmax, AUC)

This is a "data-driven PBPK" - we learn the relationship directly from data.
"""

import sys
import json
import numpy as np
from pathlib import Path
from typing import Tuple, List
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import r2_score, mean_absolute_error
import joblib
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DirectPKPredictor:
    """Direct PK prediction without PBPK simulation"""
    
    def __init__(self):
        self.model = None
        self.scaler_X = RobustScaler()
        self.scaler_y = RobustScaler()
        
    def prepare_data(self, dataset_path: Path) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Prepare training data
        
        Features: MW, logP, dose
        Targets: Cmax, AUC (observed)
        """
        with open(dataset_path, 'r') as f:
            data = json.load(f)
        
        X_list = []
        y_list = []
        drug_names = []
        
        for drug in data:
            name = drug.get('DrugName') or drug.get('name', 'Unknown')
            
            # Features
            mw = drug.get('molecular_weight') or drug.get('MolecularWeight')
            logp = drug.get('logp') or drug.get('logP') or drug.get('XLogP')
            dose = drug.get('dose')
            
            # Targets (observed PK)
            cmax_data = drug.get('cmax_obs') or drug.get('Cmax')
            auc_data = drug.get('auc_obs') or drug.get('AUC')
            
            if isinstance(cmax_data, dict):
                cmax = cmax_data.get('value', cmax_data.get('mean'))
            else:
                cmax = cmax_data
            
            if isinstance(auc_data, dict):
                auc = auc_data.get('value', auc_data.get('mean'))
            else:
                auc = auc_data
            
            if not all([mw, logp, dose, cmax, auc]):
                continue
            
            mw = float(mw)
            logp = float(logp)
            dose = float(dose)
            cmax = float(cmax)
            auc = float(auc)
            
            if cmax <= 0 or auc <= 0:
                continue
            
            # Features: [MW, logP, log(dose)]
            X_list.append([
                mw,
                logp,
                np.log10(dose)
            ])
            
            # Targets: [log(Cmax), log(AUC)] - log transform for better ML
            y_list.append([
                np.log10(cmax),
                np.log10(auc)
            ])
            
            drug_names.append(name)
        
        X = np.array(X_list, dtype=np.float32)
        y = np.array(y_list, dtype=np.float32)
        
        logger.info(f"✓ Prepared {len(X)} samples")
        logger.info(f"  Features: MW, logP, log(dose)")
        logger.info(f"  Targets: log(Cmax), log(AUC)")
        logger.info(f"  Cmax range: {10**y[:,0].min():.1f} - {10**y[:,0].max():.1f} ng/mL")
        logger.info(f"  AUC range: {10**y[:,1].min():.1f} - {10**y[:,1].max():.1f} ng*h/mL")
        
        return X, y, drug_names
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train Gradient Boosting"""
        
        # Split
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Normalize
        X_train_scaled = self.scaler_X.fit_transform(X_train)
        X_val_scaled = self.scaler_X.transform(X_val)
        
        y_train_scaled = self.scaler_y.fit_transform(y_train)
        y_val_scaled = self.scaler_y.transform(y_val)
        
        logger.info(f"\n🚀 Training Direct PK Predictor...")
        logger.info(f"  Train: {len(X_train)}, Val: {len(X_val)}")
        
        # Gradient Boosting
        self.model = MultiOutputRegressor(
            GradientBoostingRegressor(
                n_estimators=500,
                max_depth=6,
                min_samples_split=3,
                min_samples_leaf=2,
                learning_rate=0.05,
                subsample=0.8,
                random_state=42
            )
        )
        
        self.model.fit(X_train_scaled, y_train_scaled)
        
        # Validation
        y_val_pred = self.model.predict(X_val_scaled)
        
        # Inverse transform
        y_val_orig = self.scaler_y.inverse_transform(y_val_scaled)
        y_val_pred_orig = self.scaler_y.inverse_transform(y_val_pred)
        
        logger.info(f"\n📊 Validation Performance:")
        
        # log(Cmax)
        r2_cmax = r2_score(y_val_orig[:, 0], y_val_pred_orig[:, 0])
        mae_cmax = mean_absolute_error(y_val_orig[:, 0], y_val_pred_orig[:, 0])
        logger.info(f"  log(Cmax): R²={r2_cmax:.3f}, MAE={mae_cmax:.3f}")
        
        # log(AUC)
        r2_auc = r2_score(y_val_orig[:, 1], y_val_pred_orig[:, 1])
        mae_auc = mean_absolute_error(y_val_orig[:, 1], y_val_pred_orig[:, 1])
        logger.info(f"  log(AUC):  R²={r2_auc:.3f}, MAE={mae_auc:.3f}")
        
        # Within 2-fold on validation set
        cmax_actual = 10 ** y_val_orig[:, 0]
        cmax_pred = 10 ** y_val_pred_orig[:, 0]
        auc_actual = 10 ** y_val_orig[:, 1]
        auc_pred = 10 ** y_val_pred_orig[:, 1]
        
        cmax_fold = cmax_pred / cmax_actual
        auc_fold = auc_pred / auc_actual
        
        cmax_within2 = np.sum((cmax_fold >= 0.5) & (cmax_fold <= 2.0))
        auc_within2 = np.sum((auc_fold >= 0.5) & (auc_fold <= 2.0))
        both_within2 = np.sum((cmax_fold >= 0.5) & (cmax_fold <= 2.0) & (auc_fold >= 0.5) & (auc_fold <= 2.0))
        
        logger.info(f"\n📊 Within 2-fold (Validation):")
        logger.info(f"  Cmax: {cmax_within2}/{len(y_val)} ({100*cmax_within2/len(y_val):.1f}%)")
        logger.info(f"  AUC:  {auc_within2}/{len(y_val)} ({100*auc_within2/len(y_val):.1f}%)")
        logger.info(f"  BOTH: {both_within2}/{len(y_val)} ({100*both_within2/len(y_val):.1f}%)")
        
        logger.info(f"\n✅ Training complete")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict Cmax & AUC"""
        X_scaled = self.scaler_X.transform(X)
        y_pred_scaled = self.model.predict(X_scaled)
        y_pred = self.scaler_y.inverse_transform(y_pred_scaled)
        
        # Convert from log
        y_pred[:, 0] = 10 ** y_pred[:, 0]  # Cmax
        y_pred[:, 1] = 10 ** y_pred[:, 1]  # AUC
        
        # Clip to reasonable ranges
        y_pred[:, 0] = np.clip(y_pred[:, 0], 0.01, 1e7)  # Cmax: 0.01 ng/mL - 10 mg/mL
        y_pred[:, 1] = np.clip(y_pred[:, 1], 0.1, 1e8)   # AUC: 0.1 - 100M ng*h/mL
        
        return y_pred
    
    def save_model(self, path: Path):
        """Save model"""
        joblib.dump({
            'model': self.model,
            'scaler_X': self.scaler_X,
            'scaler_y': self.scaler_y
        }, path)
        logger.info(f"💾 Model saved: {path}")
    
    def load_model(self, path: Path):
        """Load model"""
        data = joblib.load(path)
        self.model = data['model']
        self.scaler_X = data['scaler_X']
        self.scaler_y = data['scaler_y']
        logger.info(f"✓ Model loaded: {path}")


def main():
    """Train direct PK predictor"""
    
    dataset_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    
    predictor = DirectPKPredictor()
    
    # Prepare and train
    X, y, drug_names = predictor.prepare_data(dataset_path)
    predictor.train(X, y)
    
    # Save
    model_path = RESULTS_DIR / "ml_direct_pk_predictor.pkl"
    predictor.save_model(model_path)
    
    # Test predictions
    logger.info(f"\n📊 Sample Predictions:")
    y_pred = predictor.predict(X[:10])
    
    # Reconstruct actual from log
    y_actual_log = y[:10].copy()
    y_actual = np.zeros_like(y_actual_log)
    y_actual[:, 0] = 10 ** y_actual_log[:, 0]
    y_actual[:, 1] = 10 ** y_actual_log[:, 1]
    
    for i in range(min(10, len(y_pred))):
        cmax_fold = y_pred[i, 0] / y_actual[i, 0] if y_actual[i, 0] > 0 else 0
        auc_fold = y_pred[i, 1] / y_actual[i, 1] if y_actual[i, 1] > 0 else 0
        
        logger.info(f"\n{drug_names[i]}:")
        logger.info(f"  Predicted: Cmax={y_pred[i,0]:.1f} ng/mL, AUC={y_pred[i,1]:.1f} ng*h/mL")
        logger.info(f"  Actual:    Cmax={y_actual[i,0]:.1f} ng/mL, AUC={y_actual[i,1]:.1f} ng*h/mL")
        logger.info(f"  Fold:      Cmax={cmax_fold:.2f}x, AUC={auc_fold:.2f}x")
    
    logger.info(f"\n✅ DIRECT PK PREDICTOR COMPLETE")


if __name__ == "__main__":
    main()




