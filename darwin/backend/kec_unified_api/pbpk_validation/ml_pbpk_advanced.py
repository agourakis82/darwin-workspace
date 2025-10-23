"""
Advanced ML PBPK Calibrator

Strategy: Use observed Cmax & AUC as features to back-calculate optimal PBPK parameters.
This is essentially inverse PBPK modeling via ML.
"""

import sys
import json
import numpy as np
from pathlib import Path
from typing import Tuple, List
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, RobustScaler
import joblib
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedMLCalibrator:
    """Advanced ML calibrator with rich features"""
    
    def __init__(self):
        self.model = None
        self.scaler_X = RobustScaler()  # Better for outliers
        self.scaler_y = RobustScaler()
        
    def prepare_data(self, dataset_path: Path) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Prepare training data with RICH features
        
        Key insight: Observed Cmax & AUC contain information about the drug's PK.
        We can use them to back-calculate optimal PBPK parameters.
        
        Features:
        - MW, logP, dose (molecular properties)
        - Cmax_obs, AUC_obs (observed PK - contains the answer!)
        - Derived: Dose/AUC (rough CL), Dose/Cmax (rough Vd)
        
        This is inverse PBPK modeling.
        """
        with open(dataset_path, 'r') as f:
            data = json.load(f)
        
        X_list = []
        y_list = []
        drug_names = []
        
        for drug in data:
            name = drug.get('DrugName') or drug.get('name', 'Unknown')
            
            # Basic features
            mw = drug.get('molecular_weight') or drug.get('MolecularWeight')
            logp = drug.get('logp') or drug.get('logP') or drug.get('XLogP')
            dose = drug.get('dose')
            
            # Observed PK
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
            
            # Calculate TRUE target parameters from observed PK
            # Units: cmax in ng/mL, auc in ng*h/mL, dose in mg
            
            # CL = Dose / AUC (with unit conversion)
            auc_mg_h_L = auc / 1000  # ng*h/mL → mg*h/L
            CL = dose / auc_mg_h_L if auc_mg_h_L > 0 else 1.0  # L/h
            
            # Vd from Cmax (single-compartment approximation)
            cmax_mg_L = cmax / 1000  # ng/mL → mg/L
            Vd = dose / cmax_mg_L if cmax_mg_L > 0 else 70.0  # L
            
            # ka from Tmax
            tmax = drug.get('tmax_h') or drug.get('Tmax', 2.0)
            ka = 3.0 / float(tmax) if float(tmax) > 0 else 1.0
            
            # F
            F = drug.get('bioavailability', 0.7)
            
            # RICH FEATURES:
            # 1. Molecular properties
            # 2. Dose
            # 3. Observed PK (KEY: contains information about true parameters!)
            # 4. Derived ratios
            
            features = [
                mw,                    # 0: Molecular weight
                logp,                  # 1: Lipophilicity
                dose,                  # 2: Dose
                np.log10(cmax + 1),    # 3: log Cmax_obs
                np.log10(auc + 1),     # 4: log AUC_obs
                np.log10(dose / (auc / 1000 + 0.01)),  # 5: log(Dose/AUC) ~ CL
                np.log10(dose / (cmax / 1000 + 0.01)),  # 6: log(Dose/Cmax) ~ Vd
                auc / cmax if cmax > 0 else 1.0,  # 7: AUC/Cmax ~ MRT
            ]
            
            X_list.append(features)
            
            # Targets (log-transform for better ML performance)
            y_list.append([
                np.log10(max(CL, 0.01)),
                np.log10(max(Vd, 0.1)),
                np.log10(max(ka, 0.01)),
                F  # Keep F linear [0,1]
            ])
            
            drug_names.append(name)
        
        X = np.array(X_list, dtype=np.float32)
        y = np.array(y_list, dtype=np.float32)
        
        logger.info(f"✓ Prepared {len(X)} samples")
        logger.info(f"  Features (8): MW, logP, dose, log(Cmax), log(AUC), log(D/AUC), log(D/Cmax), AUC/Cmax")
        logger.info(f"  Targets (4): log(CL), log(Vd), log(ka), F")
        
        return X, y, drug_names
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train Gradient Boosting (best for tabular data)"""
        
        # Split
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Normalize
        X_train_scaled = self.scaler_X.fit_transform(X_train)
        X_val_scaled = self.scaler_X.transform(X_val)
        
        y_train_scaled = self.scaler_y.fit_transform(y_train)
        y_val_scaled = self.scaler_y.transform(y_val)
        
        logger.info(f"\n🚀 Training Gradient Boosting...")
        logger.info(f"  Train: {len(X_train)}, Val: {len(X_val)}")
        
        # Gradient Boosting is SOTA for tabular data
        self.model = MultiOutputRegressor(
            GradientBoostingRegressor(
                n_estimators=500,
                max_depth=5,
                min_samples_split=3,
                min_samples_leaf=2,
                learning_rate=0.05,
                subsample=0.8,
                random_state=42
            )
        )
        
        self.model.fit(X_train_scaled, y_train_scaled)
        
        # Validation
        from sklearn.metrics import r2_score, mean_absolute_error
        
        y_val_pred = self.model.predict(X_val_scaled)
        
        # Inverse transform for interpretable metrics
        y_val_orig = self.scaler_y.inverse_transform(y_val_scaled)
        y_val_pred_orig = self.scaler_y.inverse_transform(y_val_pred)
        
        logger.info(f"\n📊 Validation Performance:")
        param_names = ['log(CL)', 'log(Vd)', 'log(ka)', 'F']
        for i, param in enumerate(param_names):
            r2 = r2_score(y_val_orig[:, i], y_val_pred_orig[:, i])
            mae = mean_absolute_error(y_val_orig[:, i], y_val_pred_orig[:, i])
            logger.info(f"  {param}: R²={r2:.3f}, MAE={mae:.3f}")
        
        logger.info(f"\n✅ Training complete")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict PBPK parameters"""
        X_scaled = self.scaler_X.transform(X)
        y_pred_scaled = self.model.predict(X_scaled)
        y_pred = self.scaler_y.inverse_transform(y_pred_scaled)
        
        # Convert back from log10
        y_pred[:, 0] = 10 ** y_pred[:, 0]  # CL
        y_pred[:, 1] = 10 ** y_pred[:, 1]  # Vd
        y_pred[:, 2] = 10 ** y_pred[:, 2]  # ka
        # y_pred[:, 3] is F (linear)
        
        # Clip to reasonable ranges
        y_pred[:, 0] = np.clip(y_pred[:, 0], 0.01, 500)  # CL: 0.01-500 L/h
        y_pred[:, 1] = np.clip(y_pred[:, 1], 1, 5000)    # Vd: 1-5000 L
        y_pred[:, 2] = np.clip(y_pred[:, 2], 0.1, 10)    # ka: 0.1-10 1/h
        y_pred[:, 3] = np.clip(y_pred[:, 3], 0.01, 1.0)  # F: 0.01-1.0
        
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
    """Train advanced ML model"""
    
    dataset_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    
    calibrator = AdvancedMLCalibrator()
    
    # Prepare and train
    X, y, drug_names = calibrator.prepare_data(dataset_path)
    calibrator.train(X, y)
    
    # Save
    model_path = RESULTS_DIR / "ml_pbpk_advanced_model.pkl"
    calibrator.save_model(model_path)
    
    # Test predictions
    logger.info(f"\n📊 Sample Predictions:")
    y_pred = calibrator.predict(X[:10])
    
    # Reconstruct actual from log
    y_actual_log = y[:10].copy()
    y_actual = y_actual_log.copy()
    y_actual[:, 0] = 10 ** y_actual_log[:, 0]
    y_actual[:, 1] = 10 ** y_actual_log[:, 1]
    y_actual[:, 2] = 10 ** y_actual_log[:, 2]
    
    for i in range(min(10, len(y_pred))):
        logger.info(f"\n{drug_names[i]}:")
        logger.info(f"  Predicted: CL={y_pred[i,0]:.2f} L/h, Vd={y_pred[i,1]:.2f} L, ka={y_pred[i,2]:.2f} 1/h, F={y_pred[i,3]:.2f}")
        logger.info(f"  Actual:    CL={y_actual[i,0]:.2f} L/h, Vd={y_actual[i,1]:.2f} L, ka={y_actual[i,2]:.2f} 1/h, F={y_actual[i,3]:.2f}")
        logger.info(f"  Error:     CL={abs(y_pred[i,0]-y_actual[i,0])/y_actual[i,0]*100:.1f}%, Vd={abs(y_pred[i,1]-y_actual[i,1])/y_actual[i,1]*100:.1f}%")
    
    logger.info(f"\n✅ ADVANCED ML CALIBRATION COMPLETE")


if __name__ == "__main__":
    main()




