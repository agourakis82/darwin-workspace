"""
Simple ML PBPK Calibrator using scikit-learn

Train Random Forest/Gradient Boosting to predict PBPK parameters.
"""

import sys
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error
import joblib
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleMLCalibrator:
    """Simple ML-based PBPK calibrator"""
    
    def __init__(self):
        self.model = None
        self.scaler_X = StandardScaler()
        
    def prepare_data(self, dataset_path: Path) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """Prepare training data"""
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
            
            # Calculate target parameters
            # Units: auc in ng*h/mL, dose in mg → CL in L/h
            # Convert: ng*h/mL = µg*h/L, so auc (ng*h/mL) / 1000 = mg*h/L
            auc_mg_h_L = auc / 1000  # ng*h/mL → mg*h/L
            CL = dose / auc_mg_h_L if auc_mg_h_L > 0 else 1.0  # L/h
            
            # Estimate Vd
            cmax_mg_L = cmax / 1000  # ng/mL → mg/L
            # Simple estimate: Vd = Dose/Cmax for single-compartment
            Vd = dose / cmax_mg_L if cmax_mg_L > 0 else 70.0  # L
            
            # ka from Tmax
            tmax = drug.get('tmax_h') or drug.get('Tmax', 2.0)
            ka = 3.0 / float(tmax) if tmax > 0 else 1.0
            
            # Bioavailability
            F = drug.get('bioavailability', 0.7)
            
            # Features: [MW, logP, dose]
            X_list.append([mw, logp, dose])
            
            # Targets: [CL, Vd, ka, F]
            y_list.append([CL, Vd, ka, F])
            
            drug_names.append(name)
        
        X = np.array(X_list, dtype=np.float32)
        y = np.array(y_list, dtype=np.float32)
        
        logger.info(f"✓ Prepared {len(X)} training samples")
        logger.info(f"  Features: MW, logP, dose")
        logger.info(f"  Targets: CL, Vd, ka, F")
        logger.info(f"  CL range: {y[:,0].min():.2f} - {y[:,0].max():.2f} L/h")
        logger.info(f"  Vd range: {y[:,1].min():.2f} - {y[:,1].max():.2f} L")
        
        return X, y, drug_names
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train Random Forest"""
        
        # Split
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Normalize features
        X_train_scaled = self.scaler_X.fit_transform(X_train)
        X_val_scaled = self.scaler_X.transform(X_val)
        
        logger.info(f"\n🌲 Training Random Forest...")
        logger.info(f"  Train: {len(X_train)}, Val: {len(X_val)}")
        
        # Train Random Forest for each target
        self.model = MultiOutputRegressor(
            RandomForestRegressor(
                n_estimators=200,
                max_depth=15,
                min_samples_split=3,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Validation
        y_val_pred = self.model.predict(X_val_scaled)
        
        logger.info(f"\n📊 Validation Performance:")
        param_names = ['CL', 'Vd', 'ka', 'F']
        for i, param in enumerate(param_names):
            r2 = r2_score(y_val[:, i], y_val_pred[:, i])
            mae = mean_absolute_error(y_val[:, i], y_val_pred[:, i])
            logger.info(f"  {param}: R²={r2:.3f}, MAE={mae:.3f}")
        
        logger.info(f"\n✅ Training complete")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict PBPK parameters"""
        X_scaled = self.scaler_X.transform(X)
        return self.model.predict(X_scaled)
    
    def save_model(self, path: Path):
        """Save model"""
        joblib.dump({
            'model': self.model,
            'scaler_X': self.scaler_X
        }, path)
        logger.info(f"💾 Model saved: {path}")
    
    def load_model(self, path: Path):
        """Load model"""
        data = joblib.load(path)
        self.model = data['model']
        self.scaler_X = data['scaler_X']
        logger.info(f"✓ Model loaded: {path}")


def main():
    """Train ML model"""
    
    dataset_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    
    calibrator = SimpleMLCalibrator()
    
    # Prepare and train
    X, y, drug_names = calibrator.prepare_data(dataset_path)
    calibrator.train(X, y)
    
    # Save
    model_path = RESULTS_DIR / "ml_pbpk_rf_model.pkl"
    calibrator.save_model(model_path)
    
    # Test predictions
    logger.info(f"\n📊 Sample Predictions:")
    y_pred = calibrator.predict(X[:10])
    
    for i in range(min(10, len(y_pred))):
        logger.info(f"\n{drug_names[i]}:")
        logger.info(f"  Predicted: CL={y_pred[i,0]:.2f} L/h, Vd={y_pred[i,1]:.2f} L, ka={y_pred[i,2]:.2f} 1/h, F={y_pred[i,3]:.2f}")
        logger.info(f"  Actual:    CL={y[i,0]:.2f} L/h, Vd={y[i,1]:.2f} L, ka={y[i,2]:.2f} 1/h, F={y[i,3]:.2f}")
    
    logger.info(f"\n✅ ML CALIBRATION COMPLETE")


if __name__ == "__main__":
    main()




