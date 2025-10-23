"""
ML/DL PBPK Parameter Calibrator

Train neural network to predict PBPK parameters (CL, Vd, ka, F) from molecular properties.
"""

import sys
import json
import numpy as np
import torch
import torch.nn as nn
from pathlib import Path
from typing import Dict, List, Tuple
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PBPKParameterNet(nn.Module):
    """Neural network to predict PBPK parameters"""
    
    def __init__(self, input_dim=5, hidden_dims=[128, 64, 32]):
        super().__init__()
        
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.BatchNorm1d(hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_dim = hidden_dim
        
        # Output: CL, Vd, ka, F (log-scale for CL, Vd, ka)
        layers.append(nn.Linear(prev_dim, 4))
        
        self.network = nn.Sequential(*layers)
    
    def forward(self, x):
        return self.network(x)


class MLPBPKCalibrator:
    """ML-based PBPK parameter calibrator"""
    
    def __init__(self, device='cpu'):
        self.device = device
        self.model = None
        self.scaler_X = StandardScaler()
        self.scaler_y = StandardScaler()
        
    def prepare_data(self, dataset_path: Path) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Prepare training data from dataset
        
        Features: MW, logP, dose, observed Cmax, observed AUC
        Targets: CL, Vd, ka, F (calculated from observed data)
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
            
            # Skip if missing data
            if not all([mw, logp, dose, cmax, auc]):
                continue
            
            mw = float(mw)
            logp = float(logp)
            dose = float(dose)
            cmax = float(cmax)
            auc = float(auc)
            
            if cmax <= 0 or auc <= 0:
                continue
            
            # Calculate target parameters from observed PK
            # CL = Dose / AUC (assuming F=1, will adjust)
            CL = dose / auc  # L/h (if auc in ng*h/mL, need conversion)
            
            # Estimate Vd from steady-state assumption
            # Vd = CL * MRT, approximate MRT from AUC/Cmax
            MRT = auc / cmax if cmax > 0 else 10.0  # hours
            Vd = CL * MRT  # L
            
            # Estimate ka from Tmax (if available) or use default
            tmax = drug.get('tmax_h') or drug.get('Tmax', 2.0)
            ka = 3.0 / float(tmax) if tmax > 0 else 1.0  # 1/h
            
            # Bioavailability (default or from data)
            F = drug.get('bioavailability', 0.7)
            
            # Features: [MW, logP, dose, Cmax_obs, AUC_obs]
            X_list.append([mw, logp, dose, cmax, auc])
            
            # Targets: [log(CL), log(Vd), log(ka), F]
            y_list.append([
                np.log(max(CL, 0.1)),
                np.log(max(Vd, 1.0)),
                np.log(max(ka, 0.1)),
                min(max(F, 0.1), 1.0)
            ])
            
            drug_names.append(name)
        
        X = np.array(X_list, dtype=np.float32)
        y = np.array(y_list, dtype=np.float32)
        
        logger.info(f"✓ Prepared {len(X)} training samples")
        logger.info(f"  Features: MW, logP, dose, Cmax_obs, AUC_obs")
        logger.info(f"  Targets: log(CL), log(Vd), log(ka), F")
        
        return X, y, drug_names
    
    def train(self, X: np.ndarray, y: np.ndarray, epochs=200, batch_size=32, lr=0.001):
        """Train neural network"""
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Normalize
        X_train_scaled = self.scaler_X.fit_transform(X_train)
        X_val_scaled = self.scaler_X.transform(X_val)
        
        y_train_scaled = self.scaler_y.fit_transform(y_train)
        y_val_scaled = self.scaler_y.transform(y_val)
        
        # Convert to tensors
        X_train_t = torch.FloatTensor(X_train_scaled).to(self.device)
        y_train_t = torch.FloatTensor(y_train_scaled).to(self.device)
        X_val_t = torch.FloatTensor(X_val_scaled).to(self.device)
        y_val_t = torch.FloatTensor(y_val_scaled).to(self.device)
        
        # Create model
        self.model = PBPKParameterNet(input_dim=X.shape[1]).to(self.device)
        
        # Optimizer and loss
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.MSELoss()
        
        logger.info(f"\n🧠 Training neural network...")
        logger.info(f"  Train samples: {len(X_train)}")
        logger.info(f"  Val samples: {len(X_val)}")
        logger.info(f"  Epochs: {epochs}")
        
        best_val_loss = float('inf')
        
        for epoch in range(epochs):
            # Training
            self.model.train()
            
            # Mini-batches
            n_batches = len(X_train) // batch_size
            train_loss = 0
            
            for i in range(n_batches):
                start = i * batch_size
                end = start + batch_size
                
                X_batch = X_train_t[start:end]
                y_batch = y_train_t[start:end]
                
                optimizer.zero_grad()
                y_pred = self.model(X_batch)
                loss = criterion(y_pred, y_batch)
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
            
            train_loss /= n_batches
            
            # Validation
            self.model.eval()
            with torch.no_grad():
                y_val_pred = self.model(X_val_t)
                val_loss = criterion(y_val_pred, y_val_t).item()
            
            if (epoch + 1) % 20 == 0:
                logger.info(f"  Epoch {epoch+1:3d}: Train Loss={train_loss:.4f}, Val Loss={val_loss:.4f}")
            
            # Save best model
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                self.best_state = self.model.state_dict().copy()
        
        # Load best model
        self.model.load_state_dict(self.best_state)
        logger.info(f"\n✅ Training complete. Best val loss: {best_val_loss:.4f}")
        
        return train_loss, val_loss
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict PBPK parameters"""
        self.model.eval()
        
        X_scaled = self.scaler_X.transform(X)
        X_t = torch.FloatTensor(X_scaled).to(self.device)
        
        with torch.no_grad():
            y_pred_scaled = self.model(X_t).cpu().numpy()
        
        y_pred = self.scaler_y.inverse_transform(y_pred_scaled)
        
        # Convert back from log-scale
        y_pred[:, 0] = np.exp(y_pred[:, 0])  # CL
        y_pred[:, 1] = np.exp(y_pred[:, 1])  # Vd
        y_pred[:, 2] = np.exp(y_pred[:, 2])  # ka
        # y_pred[:, 3] is F (already linear)
        
        return y_pred
    
    def save_model(self, path: Path):
        """Save trained model"""
        torch.save({
            'model_state': self.model.state_dict(),
            'scaler_X': self.scaler_X,
            'scaler_y': self.scaler_y
        }, path)
        logger.info(f"💾 Model saved: {path}")
    
    def load_model(self, path: Path):
        """Load trained model"""
        checkpoint = torch.load(path, map_location=self.device)
        
        self.model = PBPKParameterNet().to(self.device)
        self.model.load_state_dict(checkpoint['model_state'])
        self.scaler_X = checkpoint['scaler_X']
        self.scaler_y = checkpoint['scaler_y']
        
        logger.info(f"✓ Model loaded: {path}")


def main():
    """Train ML model for PBPK parameter prediction"""
    
    # Dataset
    dataset_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    
    # Create calibrator
    calibrator = MLPBPKCalibrator(device='cuda' if torch.cuda.is_available() else 'cpu')
    logger.info(f"Device: {calibrator.device}")
    
    # Prepare data
    X, y, drug_names = calibrator.prepare_data(dataset_path)
    
    # Train
    train_loss, val_loss = calibrator.train(X, y, epochs=300, batch_size=16, lr=0.001)
    
    # Save model
    model_path = RESULTS_DIR / "ml_pbpk_model.pth"
    calibrator.save_model(model_path)
    
    # Test predictions on training data
    logger.info(f"\n📊 Sample Predictions:")
    y_pred = calibrator.predict(X[:10])
    
    for i in range(min(10, len(y_pred))):
        logger.info(f"\n{drug_names[i]}:")
        logger.info(f"  Predicted: CL={y_pred[i,0]:.2f} L/h, Vd={y_pred[i,1]:.2f} L, ka={y_pred[i,2]:.2f} 1/h, F={y_pred[i,3]:.2f}")
        # Reverse transform actual
        y_actual = y[i].copy()
        y_actual[0] = np.exp(y_actual[0])
        y_actual[1] = np.exp(y_actual[1])
        y_actual[2] = np.exp(y_actual[2])
        logger.info(f"  Actual:    CL={y_actual[0]:.2f} L/h, Vd={y_actual[1]:.2f} L, ka={y_actual[2]:.2f} 1/h, F={y_actual[3]:.2f}")
    
    logger.info(f"\n✅ ML CALIBRATION COMPLETE")


if __name__ == "__main__":
    main()




