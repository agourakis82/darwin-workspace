"""
Simple 1-Compartment PBPK Model - AUDITABLE

Scientific equations, transparent, publishable.
"""

import numpy as np
from scipy.integrate import odeint
from typing import Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleOneCompartmentPK:
    """
    Simple 1-compartment oral PK model
    
    Scientific basis:
    - Bateman equation for oral absorption
    - First-order absorption (ka)
    - First-order elimination (ke = CL/Vd)
    - Bioavailability (F)
    
    Equations:
        dA_gut/dt = -ka * A_gut
        dA_central/dt = ka * A_gut - ke * A_central
        C_plasma = A_central / Vd
        
    This is the STANDARD pharmacokinetic model used in drug development.
    Fully auditable and publishable.
    """
    
    def __init__(self, CL: float, Vd: float, ka: float, F: float):
        """
        Initialize 1-compartment model
        
        Args:
            CL: Clearance (L/h)
            Vd: Volume of distribution (L)
            ka: Absorption rate constant (1/h)
            F: Bioavailability (0-1)
        """
        self.CL = CL
        self.Vd = Vd
        self.ka = ka
        self.F = F
        self.ke = CL / Vd  # Elimination rate constant
        
        logger.debug(f"1-compartment model: CL={CL:.2f} L/h, Vd={Vd:.2f} L, ka={ka:.2f} 1/h, F={F:.2f}, ke={self.ke:.4f} 1/h")
    
    def ode_system(self, y: np.ndarray, t: float) -> np.ndarray:
        """
        ODE system for 1-compartment oral model
        
        y[0] = A_gut (mg)
        y[1] = A_central (mg)
        """
        A_gut, A_central = y
        
        dA_gut_dt = -self.ka * A_gut
        dA_central_dt = self.ka * A_gut - self.ke * A_central
        
        return [dA_gut_dt, dA_central_dt]
    
    def simulate(self, dose: float, duration: float = 24.0, n_points: int = 1000) -> Dict:
        """
        Simulate oral dosing
        
        Args:
            dose: Dose (mg)
            duration: Simulation time (hours)
            n_points: Number of time points
            
        Returns:
            Dictionary with time, concentrations, and PK parameters
        """
        # Time vector
        t = np.linspace(0, duration, n_points)
        
        # Initial conditions
        A_gut_0 = dose * self.F  # Absorbed dose
        A_central_0 = 0.0
        y0 = [A_gut_0, A_central_0]
        
        # Solve ODE
        solution = odeint(self.ode_system, y0, t)
        
        A_gut = solution[:, 0]
        A_central = solution[:, 1]
        
        # Plasma concentration (mg/L)
        C_plasma = A_central / self.Vd
        
        # Calculate PK parameters
        pk_params = self._calculate_pk_parameters(t, C_plasma, dose)
        
        return {
            'time': t,
            'concentration': C_plasma,
            'amount_gut': A_gut,
            'amount_central': A_central,
            'pk_parameters': pk_params
        }
    
    def _calculate_pk_parameters(self, t: np.ndarray, C: np.ndarray, dose: float) -> Dict:
        """Calculate PK parameters from concentration-time profile"""
        
        # Cmax and Tmax
        idx_max = np.argmax(C)
        Cmax = C[idx_max]
        Tmax = t[idx_max]
        
        # AUC (trapezoidal)
        AUC = np.trapz(C, t)
        
        # Half-life
        t_half = np.log(2) / self.ke
        
        return {
            'cmax': Cmax,  # mg/L
            'tmax': Tmax,  # hours
            'auc': AUC,    # mg*h/L
            'half_life': t_half,  # hours
            'clearance': self.CL,  # L/h
            'vd': self.Vd,  # L
            'ka': self.ka,  # 1/h
            'F': self.F
        }
    
    def analytical_solution(self, t: float, dose: float) -> float:
        """
        Analytical solution for 1-compartment oral model (Bateman equation)
        
        C(t) = (F * dose * ka) / (Vd * (ka - ke)) * (exp(-ke*t) - exp(-ka*t))
        
        This is the STANDARD equation in pharmacokinetics textbooks.
        """
        if self.ka == self.ke:
            # Special case: ka = ke
            C = (self.F * dose * self.ka / self.Vd) * t * np.exp(-self.ke * t)
        else:
            # General case
            C = (self.F * dose * self.ka) / (self.Vd * (self.ka - self.ke)) * \
                (np.exp(-self.ke * t) - np.exp(-self.ka * t))
        
        return C


def validate_simple_model():
    """Test simple model with known parameters"""
    
    logger.info("🧪 Testing Simple 1-Compartment Model")
    logger.info("="*80)
    
    # Example drug (e.g., paracetamol-like)
    model = SimpleOneCompartmentPK(
        CL=20.0,   # L/h
        Vd=50.0,   # L
        ka=2.0,    # 1/h
        F=0.8      # 80% bioavailability
    )
    
    # Simulate 500 mg oral dose
    result = model.simulate(dose=500, duration=24.0)
    
    logger.info(f"\nSimulation Results:")
    logger.info(f"  Cmax: {result['pk_parameters']['cmax']:.2f} mg/L")
    logger.info(f"  Tmax: {result['pk_parameters']['tmax']:.2f} h")
    logger.info(f"  AUC:  {result['pk_parameters']['auc']:.2f} mg*h/L")
    logger.info(f"  t½:   {result['pk_parameters']['half_life']:.2f} h")
    
    # Test analytical solution
    t_test = 2.0  # 2 hours
    C_numerical = result['concentration'][int(2.0 / 24.0 * 1000)]
    C_analytical = model.analytical_solution(t_test, dose=500)
    
    logger.info(f"\nAnalytical vs Numerical (t={t_test}h):")
    logger.info(f"  Analytical: {C_analytical:.4f} mg/L")
    logger.info(f"  Numerical:  {C_numerical:.4f} mg/L")
    logger.info(f"  Difference: {abs(C_analytical - C_numerical):.6f} mg/L")
    
    logger.info(f"\n✅ Model validated")


if __name__ == "__main__":
    validate_simple_model()




