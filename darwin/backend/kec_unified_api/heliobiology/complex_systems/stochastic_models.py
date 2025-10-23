"""
Stochastic Processes for PBPK

Models random variability in drug distribution and metabolism:
- Stochastic Differential Equations (SDEs)
- Jump Diffusion Processes
- Lévy Flights (anomalous diffusion)
- Gillespie Algorithm (molecular-level)
- Poisson Processes (enzyme encounters)

Critical for low-dose scenarios where stochastic effects dominate.

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import numpy as np
from typing import Dict, List, Tuple, Callable, Optional
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')


@dataclass
class StochasticTrajectory:
    """Single stochastic trajectory"""
    time: np.ndarray
    concentrations: np.ndarray
    random_seed: int


class StochasticPBPK:
    """
    Stochastic PBPK models accounting for random variability.
    
    Features:
    - SDEs (continuous stochastic processes)
    - Jump diffusion (sudden concentration spikes)
    - Lévy flights (fat-tailed distributions)
    - Gillespie algorithm (molecular-level)
    - Monte Carlo simulations (ensemble statistics)
    """
    
    def __init__(self):
        self.trajectories: List[StochasticTrajectory] = []
    
    def sde_pbpk(self, C0: float, t_span: Tuple[float, float], params: Dict,
                n_steps: int = 1000, noise_intensity: float = 0.1) -> Tuple[np.ndarray, np.ndarray]:
        """
        Stochastic Differential Equation for PBPK.
        
        dC = (absorption - elimination) * dt + σ * √C * dW
        
        where dW is Wiener process (Brownian motion).
        
        Args:
            C0: Initial concentration
            t_span: (t_start, t_end)
            params: Dictionary with 'ka', 'ke', 'dose_rate'
            n_steps: Number of time steps
            noise_intensity: Noise strength σ
            
        Returns:
            (time_array, concentration_array)
        """
        t = np.linspace(t_span[0], t_span[1], n_steps)
        dt = t[1] - t[0]
        
        ka = params.get('ka', 1.0)
        ke = params.get('ke', 0.1)
        dose_rate = params.get('dose_rate', 10.0)
        
        C = np.zeros(n_steps)
        C[0] = C0
        
        for i in range(1, n_steps):
            # Deterministic drift
            drift = (dose_rate * ka - ke * C[i-1]) * dt
            
            # Stochastic diffusion (proportional to √C)
            if C[i-1] > 0:
                diffusion = noise_intensity * np.sqrt(C[i-1]) * np.random.randn() * np.sqrt(dt)
            else:
                diffusion = 0
            
            C[i] = max(0, C[i-1] + drift + diffusion)
        
        return t, C
    
    def jump_diffusion_pbpk(self, C0: float, t_span: Tuple[float, float], 
                           params: Dict, n_steps: int = 1000,
                           jump_rate: float = 0.5, jump_size_mean: float = 5.0) -> Tuple[np.ndarray, np.ndarray]:
        """
        Jump Diffusion Process for PBPK.
        
        Models sudden concentration spikes (e.g., drug release from depot, 
        meal-induced absorption burst).
        
        dC = drift * dt + diffusion * dW + Jump * dN
        
        where dN is Poisson process (sudden jumps).
        
        Args:
            C0: Initial concentration
            t_span: (t_start, t_end)
            params: Dictionary with 'ka', 'ke'
            n_steps: Number of time steps
            jump_rate: Average jumps per unit time (λ)
            jump_size_mean: Average jump magnitude
            
        Returns:
            (time_array, concentration_array)
        """
        t = np.linspace(t_span[0], t_span[1], n_steps)
        dt = t[1] - t[0]
        
        ka = params.get('ka', 1.0)
        ke = params.get('ke', 0.1)
        
        C = np.zeros(n_steps)
        C[0] = C0
        
        for i in range(1, n_steps):
            # Deterministic drift
            drift = -ke * C[i-1] * dt
            
            # Continuous diffusion
            diffusion = 0.05 * np.sqrt(max(0, C[i-1])) * np.random.randn() * np.sqrt(dt)
            
            # Jump process (Poisson)
            n_jumps = np.random.poisson(jump_rate * dt)
            if n_jumps > 0:
                # Exponentially distributed jump sizes
                jump_total = np.sum(np.random.exponential(jump_size_mean, n_jumps))
            else:
                jump_total = 0
            
            C[i] = max(0, C[i-1] + drift + diffusion + jump_total)
        
        return t, C
    
    def levy_flight_pbpk(self, C0: float, t_span: Tuple[float, float],
                        params: Dict, n_steps: int = 1000, 
                        alpha: float = 1.5) -> Tuple[np.ndarray, np.ndarray]:
        """
        Lévy Flight for anomalous diffusion in PBPK.
        
        Lévy flights have fat-tailed distributions → occasional very large steps.
        Relevant for drugs with heterogeneous tissue distribution.
        
        Args:
            C0: Initial concentration
            t_span: (t_start, t_end)
            params: Dictionary with 'ke'
            n_steps: Number of time steps
            alpha: Lévy index (1 < α ≤ 2). α=2 is Gaussian, α<2 is heavy-tailed
            
        Returns:
            (time_array, concentration_array)
        """
        t = np.linspace(t_span[0], t_span[1], n_steps)
        dt = t[1] - t[0]
        
        ke = params.get('ke', 0.1)
        
        C = np.zeros(n_steps)
        C[0] = C0
        
        # Generate Lévy-distributed steps
        # Approximation: use Pareto distribution
        for i in range(1, n_steps):
            # Elimination (deterministic)
            drift = -ke * C[i-1] * dt
            
            # Lévy flight step (approximated)
            # Use Pareto distribution (power-law tail)
            levy_step = np.random.pareto(alpha) * 0.1 * (np.random.rand() - 0.5)
            
            C[i] = max(0, C[i-1] + drift + levy_step)
        
        return t, C
    
    def gillespie_pbpk(self, n_molecules: int, t_max: float, params: Dict,
                      max_events: int = 10000) -> Tuple[List[float], List[int]]:
        """
        Gillespie Algorithm for molecular-level PBPK simulation.
        
        Exact stochastic simulation of chemical master equation.
        Tracks individual molecules (drug, enzyme, metabolite).
        
        Reactions:
        1. Drug + Enzyme → Enzyme + Metabolite (metabolic clearance)
        2. Drug → ∅ (renal clearance)
        3. ∅ → Drug (absorption)
        
        Args:
            n_molecules: Initial number of drug molecules
            t_max: Maximum simulation time
            params: Dictionary with 'k_metabolic', 'k_renal', 'k_absorption'
            max_events: Maximum number of events
            
        Returns:
            (time_list, drug_count_list)
        """
        k_metabolic = params.get('k_metabolic', 0.01)  # Per molecule per time
        k_renal = params.get('k_renal', 0.005)
        k_absorption = params.get('k_absorption', 10.0)  # Molecules per time
        
        time_list = [0.0]
        drug_count = [n_molecules]
        
        t = 0.0
        n_drug = n_molecules
        
        for _ in range(max_events):
            if t >= t_max:
                break
            
            # Calculate propensities (reaction rates)
            a_metabolic = k_metabolic * n_drug
            a_renal = k_renal * n_drug
            a_absorption = k_absorption
            
            a_total = a_metabolic + a_renal + a_absorption
            
            if a_total == 0:
                break
            
            # Time to next event (exponentially distributed)
            tau = np.random.exponential(1.0 / a_total)
            t += tau
            
            # Which reaction occurs?
            r = np.random.rand() * a_total
            
            if r < a_metabolic:
                # Metabolic clearance
                n_drug = max(0, n_drug - 1)
            elif r < a_metabolic + a_renal:
                # Renal clearance
                n_drug = max(0, n_drug - 1)
            else:
                # Absorption
                n_drug += 1
            
            time_list.append(t)
            drug_count.append(n_drug)
        
        return time_list, drug_count
    
    def monte_carlo_ensemble(self, model_func: Callable, C0: float, 
                           t_span: Tuple[float, float], params: Dict,
                           n_simulations: int = 100, **kwargs) -> Dict[str, np.ndarray]:
        """
        Run Monte Carlo ensemble of stochastic simulations.
        
        Args:
            model_func: Stochastic model function (e.g., self.sde_pbpk)
            C0: Initial concentration
            t_span: Time span
            params: Model parameters
            n_simulations: Number of simulations
            **kwargs: Additional arguments for model_func
            
        Returns:
            Dictionary with 'time', 'mean', 'std', 'percentiles'
        """
        all_trajectories = []
        
        for i in range(n_simulations):
            # Set different random seed for each simulation
            np.random.seed(42 + i)
            
            t, C = model_func(C0, t_span, params, **kwargs)
            all_trajectories.append(C)
        
        # Convert to array (n_simulations × n_timepoints)
        trajectories_array = np.array(all_trajectories)
        
        # Calculate statistics
        mean_trajectory = np.mean(trajectories_array, axis=0)
        std_trajectory = np.std(trajectories_array, axis=0)
        p5 = np.percentile(trajectories_array, 5, axis=0)
        p25 = np.percentile(trajectories_array, 25, axis=0)
        p75 = np.percentile(trajectories_array, 75, axis=0)
        p95 = np.percentile(trajectories_array, 95, axis=0)
        
        return {
            'time': t,
            'mean': mean_trajectory,
            'std': std_trajectory,
            'p5': p5,
            'p25': p25,
            'p75': p75,
            'p95': p95,
            'all_trajectories': trajectories_array
        }


def demo_stochastic_models():
    """Demonstration of stochastic PBPK models"""
    print("="*80)
    print("STOCHASTIC PROCESSES FOR PBPK")
    print("="*80)
    
    model = StochasticPBPK()
    
    # Parameters
    params = {
        'ka': 1.0,
        'ke': 0.1,
        'dose_rate': 10.0,
        'k_metabolic': 0.01,
        'k_renal': 0.005,
        'k_absorption': 10.0
    }
    
    # 1. Stochastic Differential Equation
    print("\n🎲 STOCHASTIC DIFFERENTIAL EQUATION (SDE):")
    np.random.seed(42)
    t_sde, C_sde = model.sde_pbpk(0, (0, 50), params, noise_intensity=0.2)
    
    print(f"   Peak concentration: {np.max(C_sde):.2f} mg/L")
    print(f"   Final concentration: {C_sde[-1]:.2f} mg/L")
    print(f"   Noise causes {np.std(np.diff(C_sde)):.4f} mg/L fluctuations")
    
    # 2. Jump Diffusion
    print("\n💥 JUMP DIFFUSION PROCESS:")
    np.random.seed(42)
    t_jump, C_jump = model.jump_diffusion_pbpk(0, (0, 50), params, jump_rate=0.2, jump_size_mean=3.0)
    
    # Count jumps
    jumps = np.where(np.diff(C_jump) > 2.0)[0]
    print(f"   Number of large jumps (>2 mg/L): {len(jumps)}")
    print(f"   Peak concentration: {np.max(C_jump):.2f} mg/L")
    print(f"   Mean concentration: {np.mean(C_jump):.2f} mg/L")
    
    # 3. Lévy Flights
    print("\n🦘 LÉVY FLIGHTS (Anomalous Diffusion):")
    np.random.seed(42)
    t_levy, C_levy = model.levy_flight_pbpk(50, (0, 50), {'ke': 0.1}, alpha=1.5)
    
    # Detect large steps
    steps = np.abs(np.diff(C_levy))
    large_steps = np.where(steps > 1.0)[0]
    print(f"   Number of large steps (>1 mg/L): {len(large_steps)}")
    print(f"   Maximum step: {np.max(steps):.2f} mg/L")
    print(f"   Lévy index α = 1.5 (fat-tailed distribution)")
    
    # 4. Gillespie Algorithm
    print("\n🧬 GILLESPIE ALGORITHM (Molecular-Level):")
    np.random.seed(42)
    t_gillespie, n_gillespie = model.gillespie_pbpk(100, 50, params, max_events=5000)
    
    print(f"   Initial molecules: {n_gillespie[0]}")
    print(f"   Final molecules: {n_gillespie[-1]}")
    print(f"   Total events: {len(t_gillespie)}")
    print(f"   Peak molecules: {np.max(n_gillespie)}")
    
    # 5. Monte Carlo Ensemble
    print("\n📊 MONTE CARLO ENSEMBLE (100 simulations):")
    ensemble = model.monte_carlo_ensemble(
        model.sde_pbpk, 0, (0, 50), params, 
        n_simulations=100, noise_intensity=0.2
    )
    
    peak_mean = np.max(ensemble['mean'])
    peak_std = ensemble['std'][np.argmax(ensemble['mean'])]
    final_mean = ensemble['mean'][-1]
    final_std = ensemble['std'][-1]
    
    print(f"   Peak concentration: {peak_mean:.2f} ± {peak_std:.2f} mg/L")
    print(f"   Final concentration: {final_mean:.2f} ± {final_std:.2f} mg/L")
    print(f"   90% confidence interval: [{ensemble['p5'][-1]:.2f}, {ensemble['p95'][-1]:.2f}] mg/L")
    
    # Calculate coefficient of variation
    cv_peak = peak_std / peak_mean * 100
    cv_final = final_std / final_mean * 100 if final_mean > 0 else 0
    
    print(f"   Coefficient of variation at peak: {cv_peak:.1f}%")
    print(f"   Coefficient of variation at steady-state: {cv_final:.1f}%")
    
    print("\n" + "="*80)
    print("✅ STOCHASTIC ANALYSIS COMPLETE")
    print("="*80)
    print("\n💡 KEY INSIGHTS:")
    print("   - SDEs show continuous random fluctuations (biological noise)")
    print("   - Jump diffusion captures sudden absorption bursts")
    print("   - Lévy flights model fat-tailed distributions (outliers)")
    print("   - Gillespie algorithm exact at molecular level (low doses)")
    print("   - Monte Carlo quantifies prediction uncertainty")
    print("   - Stochastic effects critical for precision medicine")
    print("="*80)


if __name__ == "__main__":
    demo_stochastic_models()

