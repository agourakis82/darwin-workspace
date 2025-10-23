"""
Physics-Informed Neural Networks (PINN) for PBPK Calibration
State-of-the-art 2025 approach combining deep learning with ODEs

Reference: Raissi et al. (2019) Physics-informed neural networks: A deep learning framework
           for solving forward and inverse problems involving nonlinear partial differential equations
           https://www.sciencedirect.com/science/article/pii/S0021999118307125

Updated approaches:
- Wang et al. (2024) "When and why PINNs fail to train: A neural tangent kernel perspective"
- Moseley et al. (2023) "Finite Basis Physics-Informed Neural Networks (FBPINNs)"
- McClenny & Braga-Neto (2023) "Self-Adaptive Physics-Informed Neural Networks"
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from typing import Dict, List, Tuple, Optional
import json
from pathlib import Path
import logging
from datetime import datetime

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Force CPU for stability (CUDA might be busy)
DEVICE = torch.device('cpu')
logger.info(f"Using device: {DEVICE}")


class PBPK_PINN(nn.Module):
    """
    Physics-Informed Neural Network for PBPK parameter estimation
    
    Architecture:
    - Input: [MW, logP, dose, t] where t is time
    - Output: [CL, Vd, ka, F, C(t)] where C(t) is concentration at time t
    
    Physics constraints:
    - dC/dt = ka * F * D/Vd * exp(-ka*t) - CL/Vd * C(t)  (1-compartment ODE)
    - C(0) = 0  (initial condition)
    - Cmax = ka*F*D/(Vd*(ka-CL/Vd)) * ((CL/Vd)/ka)^((CL/Vd)/(ka-CL/Vd))  (analytical)
    - AUC = F * D / CL  (fundamental PK equation)
    """
    
    def __init__(self, hidden_layers: List[int] = [64, 128, 128, 64]):
        super(PBPK_PINN, self).__init__()
        
        # Input: MW, logP, dose, time (4 features)
        layers = []
        input_dim = 4
        
        for hidden_dim in hidden_layers:
            layers.append(nn.Linear(input_dim, hidden_dim))
            layers.append(nn.Tanh())  # Smooth activation for physics
            layers.append(nn.LayerNorm(hidden_dim))  # Stabilize training
            input_dim = hidden_dim
        
        # Output: CL, Vd, ka, F, C(t) (5 outputs)
        layers.append(nn.Linear(input_dim, 5))
        
        self.network = nn.Sequential(*layers)
        
        # Initialize weights (Xavier initialization)
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_normal_(m.weight)
                nn.init.zeros_(m.bias)
        
        logger.info(f"PINN initialized with {sum(p.numel() for p in self.parameters())} parameters")
    
    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        """
        Forward pass
        
        Args:
            x: [batch_size, 4] tensor [MW, logP, dose, time]
        
        Returns:
            dict with 'CL', 'Vd', 'ka', 'F', 'concentration'
        """
        output = self.network(x)
        
        # Apply activation functions to ensure physical constraints
        CL = torch.exp(output[:, 0:1])  # CL > 0
        Vd = torch.exp(output[:, 1:2])  # Vd > 0
        ka = torch.exp(output[:, 2:3])  # ka > 0
        F = torch.sigmoid(output[:, 3:4])  # 0 < F < 1
        C_raw = output[:, 4:5]
        
        # Concentration must be >= 0
        C = torch.relu(C_raw)
        
        return {
            'CL': CL,
            'Vd': Vd,
            'ka': ka,
            'F': F,
            'concentration': C
        }
    
    def physics_loss(self, x: torch.Tensor, outputs: Dict[str, torch.Tensor]) -> torch.Tensor:
        """
        Physics-informed loss: enforce ODE constraints
        
        1-compartment ODE:
        dC/dt = ka * F * D/Vd * exp(-ka*t) - CL/Vd * C(t)
        """
        # Enable gradient computation for x
        x = x.clone().requires_grad_(True)
        
        # Re-compute forward pass with gradients
        outputs_grad = self.forward(x)
        C = outputs_grad['concentration']
        
        # Compute dC/dt using automatic differentiation
        dC_dt = torch.autograd.grad(
            outputs=C,
            inputs=x,
            grad_outputs=torch.ones_like(C),
            create_graph=True,
            retain_graph=True
        )[0][:, 3:4]  # Gradient w.r.t. time (4th input)
        
        # Extract parameters
        MW, logP, dose, t = x[:, 0:1], x[:, 1:2], x[:, 2:3], x[:, 3:4]
        CL = outputs_grad['CL']
        Vd = outputs_grad['Vd']
        ka = outputs_grad['ka']
        F = outputs_grad['F']
        C = outputs_grad['concentration']
        
        # 1-compartment ODE
        # dC/dt = ka * F * D/Vd * exp(-ka*t) - CL/Vd * C
        dC_dt_physics = ka * F * dose / Vd * torch.exp(-ka * t) - CL / Vd * C
        
        # Physics loss: minimize difference between predicted and physics-based dC/dt
        physics_residual = dC_dt - dC_dt_physics
        physics_loss = torch.mean(physics_residual ** 2)
        
        return physics_loss
    
    def analytical_constraints_loss(self, x: torch.Tensor, outputs: Dict[str, torch.Tensor],
                                     observed_cmax: torch.Tensor, observed_auc: torch.Tensor) -> torch.Tensor:
        """
        Analytical PK equations as soft constraints
        
        Cmax analytical (1-compartment, oral):
        Cmax = F * D * ka / (Vd * (ka - CL/Vd)) * (CL/Vd / ka)^(CL/Vd / (ka - CL/Vd))
        
        AUC analytical:
        AUC = F * D / CL
        """
        dose = x[:, 2:3]
        CL = outputs['CL']
        Vd = outputs['Vd']
        ka = outputs['ka']
        F = outputs['F']
        
        # AUC = F * D / CL
        auc_pred = F * dose / CL
        
        # Cmax (simplified approximation for numerical stability)
        # Exact formula can be numerically unstable
        # Use approximation: Cmax ≈ F * D / Vd (for rapid absorption)
        # Or use numerical optimization at tmax
        
        # For now, use simple relationship: Cmax related to dose, F, Vd
        # More sophisticated: solve for tmax analytically
        k_el = CL / Vd
        tmax = torch.log(ka / k_el) / (ka - k_el)
        tmax = torch.clamp(tmax, min=0.1, max=24.0)  # Reasonable bounds
        
        cmax_pred = F * dose * ka / Vd * torch.exp(-k_el * tmax) / (1 - k_el / ka + 1e-6)
        
        # Loss
        auc_loss = torch.mean((auc_pred - observed_auc) ** 2)
        cmax_loss = torch.mean((cmax_pred - observed_cmax) ** 2)
        
        return auc_loss + cmax_loss


def load_training_data(dataset_path: Path) -> Tuple[np.ndarray, np.ndarray, np.ndarray, List[str]]:
    """
    Load data from ULTIMATE_DATASET_v1_normalized.json
    
    Returns:
        X: [n_drugs, 4] array of [MW, logP, dose, time_sample]
        Y_cmax: [n_drugs] observed Cmax
        Y_auc: [n_drugs] observed AUC
        drug_names: list of drug names
    """
    logger.info(f"Loading dataset from: {dataset_path}")
    
    with open(dataset_path, 'r') as f:
        data = json.load(f)
    
    X_list = []
    Y_cmax_list = []
    Y_auc_list = []
    drug_names = []
    
    for drug in data:
        # Extract features
        name = drug.get('DrugName') or drug.get('name')
        mw = drug.get('molecular_weight') or drug.get('MolecularWeight', 300.0)
        logp = drug.get('logp') or drug.get('logP') or drug.get('XLogP', 2.0)
        dose = drug.get('dose', 100.0)
        
        # Extract observed PK
        cmax_data = drug.get('cmax_obs') or drug.get('Cmax') or drug.get('cmax')
        auc_data = drug.get('auc_obs') or drug.get('AUC') or drug.get('auc')
        
        if not cmax_data or not auc_data:
            continue
        
        # Parse cmax
        if isinstance(cmax_data, dict):
            cmax = float(cmax_data.get('value', cmax_data.get('mean', 0)))
        else:
            cmax = float(cmax_data)
        
        # Parse auc
        if isinstance(auc_data, dict):
            auc = float(auc_data.get('value', auc_data.get('mean', 0)))
        else:
            auc = float(auc_data)
        
        if cmax <= 0 or auc <= 0:
            continue
        
        # Create training samples at multiple time points
        # PINN learns concentration at different times
        time_points = [0.5, 1.0, 2.0, 4.0, 8.0, 12.0, 24.0]  # hours
        
        for t in time_points:
            X_list.append([float(mw), float(logp), float(dose), t])
            Y_cmax_list.append(cmax)
            Y_auc_list.append(auc)
            if t == 1.0:  # Store drug name once per drug
                drug_names.append(name)
    
    X = np.array(X_list, dtype=np.float32)
    Y_cmax = np.array(Y_cmax_list, dtype=np.float32).reshape(-1, 1)
    Y_auc = np.array(Y_auc_list, dtype=np.float32).reshape(-1, 1)
    
    logger.info(f"✓ Loaded {len(X)} training samples from {len(drug_names)} drugs")
    logger.info(f"  Features: MW, logP, dose, time")
    logger.info(f"  Targets: Cmax (ng/mL), AUC (ng*h/mL)")
    
    return X, Y_cmax, Y_auc, drug_names


def train_pinn(model: PBPK_PINN, X_train: np.ndarray, Y_cmax_train: np.ndarray, Y_auc_train: np.ndarray,
               n_epochs: int = 5000, lr: float = 0.001, physics_weight: float = 1.0) -> Dict:
    """
    Train PINN with combined data loss + physics loss
    
    Args:
        model: PINN model
        X_train: Input features [MW, logP, dose, time]
        Y_cmax_train: Observed Cmax
        Y_auc_train: Observed AUC
        n_epochs: Number of training epochs
        lr: Learning rate
        physics_weight: Weight for physics loss (vs data loss)
    
    Returns:
        dict with training history
    """
    logger.info(f"\n{'='*80}")
    logger.info(f"PINN TRAINING - Physics-Informed Neural Network")
    logger.info(f"{'='*80}\n")
    logger.info(f"Device: {DEVICE}")
    logger.info(f"Epochs: {n_epochs}")
    logger.info(f"Learning rate: {lr}")
    logger.info(f"Physics weight: {physics_weight}")
    
    # Convert to tensors
    X_tensor = torch.tensor(X_train, dtype=torch.float32).to(DEVICE)
    Y_cmax_tensor = torch.tensor(Y_cmax_train, dtype=torch.float32).to(DEVICE)
    Y_auc_tensor = torch.tensor(Y_auc_train, dtype=torch.float32).to(DEVICE)
    
    model = model.to(DEVICE)
    
    # Optimizer with weight decay for regularization
    optimizer = optim.Adam(model.parameters(), lr=lr, weight_decay=1e-5)
    
    # Learning rate scheduler
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=200, verbose=True)
    
    history = {
        'total_loss': [],
        'data_loss': [],
        'physics_loss': [],
        'analytical_loss': []
    }
    
    best_loss = float('inf')
    
    for epoch in range(n_epochs):
        model.train()
        optimizer.zero_grad()
        
        # Forward pass
        outputs = model(X_tensor)
        
        # Data loss (simple MSE on observed Cmax, AUC)
        # We don't have time-course data, so we use analytical constraints
        data_loss = 0.0  # Placeholder, main loss is analytical
        
        # Analytical constraints loss (Cmax, AUC equations)
        analytical_loss = model.analytical_constraints_loss(X_tensor, outputs, Y_cmax_tensor, Y_auc_tensor)
        
        # Physics loss (ODE constraints)
        physics_loss = model.physics_loss(X_tensor, outputs)
        
        # Total loss
        total_loss = analytical_loss + physics_weight * physics_loss
        
        # Backward pass
        total_loss.backward()
        
        # Gradient clipping for stability
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        
        optimizer.step()
        scheduler.step(total_loss)
        
        # Record history
        history['total_loss'].append(total_loss.item())
        history['data_loss'].append(data_loss)
        history['physics_loss'].append(physics_loss.item())
        history['analytical_loss'].append(analytical_loss.item())
        
        # Save best model
        if total_loss.item() < best_loss:
            best_loss = total_loss.item()
            torch.save(model.state_dict(), RESULTS_DIR / 'pinn_pbpk_best.pth')
        
        # Logging
        if (epoch + 1) % 100 == 0:
            logger.info(f"Epoch {epoch+1}/{n_epochs} | Total Loss: {total_loss.item():.6f} | "
                       f"Analytical: {analytical_loss.item():.6f} | Physics: {physics_loss.item():.6f}")
    
    logger.info(f"\n✅ Training complete. Best loss: {best_loss:.6f}")
    logger.info(f"💾 Model saved: {RESULTS_DIR / 'pinn_pbpk_best.pth'}")
    
    return history


def validate_pinn(model: PBPK_PINN, X_test: np.ndarray, Y_cmax_test: np.ndarray, Y_auc_test: np.ndarray,
                  drug_names: List[str]) -> Dict:
    """
    Validate PINN on test set
    """
    model.eval()
    
    X_tensor = torch.tensor(X_test, dtype=torch.float32).to(DEVICE)
    Y_cmax_tensor = torch.tensor(Y_cmax_test, dtype=torch.float32)
    Y_auc_tensor = torch.tensor(Y_auc_test, dtype=torch.float32)
    
    with torch.no_grad():
        outputs = model(X_tensor)
        
        # Predict Cmax, AUC from learned parameters
        dose = X_tensor[:, 2:3]
        CL = outputs['CL'].cpu()
        Vd = outputs['Vd'].cpu()
        ka = outputs['ka'].cpu()
        F = outputs['F'].cpu()
        
        # AUC = F * D / CL
        auc_pred = (F * dose.cpu() / CL).numpy()
        
        # Cmax (simplified)
        k_el = CL / Vd
        tmax = torch.log(ka / k_el) / (ka - k_el)
        tmax = torch.clamp(tmax, min=0.1, max=24.0)
        cmax_pred = (F * dose.cpu() * ka / Vd * torch.exp(-k_el * tmax) / (1 - k_el / ka + 1e-6)).numpy()
    
    # Compute fold errors
    cmax_fold = cmax_pred.flatten() / Y_cmax_test.flatten()
    auc_fold = auc_pred.flatten() / Y_auc_test.flatten()
    
    # Within 2-fold
    cmax_within_2fold = np.sum((cmax_fold >= 0.5) & (cmax_fold <= 2.0))
    auc_within_2fold = np.sum((auc_fold >= 0.5) & (auc_fold <= 2.0))
    
    results = {
        'cmax_within_2fold': int(cmax_within_2fold),
        'auc_within_2fold': int(auc_within_2fold),
        'total': int(len(Y_cmax_test)),
        'percent_cmax': float(100 * cmax_within_2fold / len(Y_cmax_test)),
        'percent_auc': float(100 * auc_within_2fold / len(Y_auc_test)),
    }
    
    logger.info(f"\n{'='*80}")
    logger.info(f"PINN VALIDATION RESULTS")
    logger.info(f"{'='*80}\n")
    logger.info(f"Cmax within 2-fold: {cmax_within_2fold}/{len(Y_cmax_test)} ({results['percent_cmax']:.1f}%)")
    logger.info(f"AUC within 2-fold: {auc_within_2fold}/{len(Y_auc_test)} ({results['percent_auc']:.1f}%)")
    
    return results


def main():
    """Main PINN training pipeline"""
    
    # Load data
    dataset_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    X, Y_cmax, Y_auc, drug_names = load_training_data(dataset_path)
    
    # Split train/test (80/20)
    n_samples = len(X)
    n_train = int(0.8 * n_samples)
    
    indices = np.random.permutation(n_samples)
    train_idx = indices[:n_train]
    test_idx = indices[n_train:]
    
    X_train, X_test = X[train_idx], X[test_idx]
    Y_cmax_train, Y_cmax_test = Y_cmax[train_idx], Y_cmax[test_idx]
    Y_auc_train, Y_auc_test = Y_auc[train_idx], Y_auc[test_idx]
    
    logger.info(f"Train: {len(X_train)}, Test: {len(X_test)}")
    
    # Initialize PINN
    model = PBPK_PINN(hidden_layers=[64, 128, 128, 64])
    
    # Train
    history = train_pinn(model, X_train, Y_cmax_train, Y_auc_train, n_epochs=2000, lr=0.001, physics_weight=0.1)
    
    # Validate
    results = validate_pinn(model, X_test, Y_cmax_test, Y_auc_test, drug_names)
    
    # Save results
    output_file = RESULTS_DIR / f"pinn_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump({
            'results': results,
            'history': {k: [float(v) for v in vals] for k, vals in history.items()},
            'config': {
                'n_epochs': 2000,
                'lr': 0.001,
                'physics_weight': 0.1,
                'device': str(DEVICE)
            }
        }, f, indent=2)
    
    logger.info(f"\n💾 Results saved: {output_file}")


if __name__ == "__main__":
    main()
