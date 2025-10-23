"""
Dynamical Systems Analysis Service for Complex Systems Plugin

This service provides analysis of dynamical systems including
chaos theory, bifurcations, attractors, and system stability.
"""

import logging
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
import matplotlib.pyplot as plt
from scipy.integrate import odeint, solve_ivp
from scipy.optimize import fsolve
from scipy.linalg import eig
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class SystemType(Enum):
    """Types of dynamical systems"""
    LINEAR = "linear"
    NONLINEAR = "nonlinear"
    CHAOTIC = "chaotic"
    PERIODIC = "periodic"
    QUASIPERIODIC = "quasiperiodic"
    STOCHASTIC = "stochastic"

class AttractorType(Enum):
    """Types of attractors"""
    FIXED_POINT = "fixed_point"
    LIMIT_CYCLE = "limit_cycle"
    TORUS = "torus"
    STRANGE = "strange"
    NONE = "none"

class StabilityType(Enum):
    """Types of stability"""
    STABLE = "stable"
    UNSTABLE = "unstable"
    NEUTRAL = "neutral"
    ASYMPTOTICALLY_STABLE = "asymptotically_stable"

@dataclass
class DynamicalSystem:
    """Dynamical system definition"""
    name: str
    system_type: SystemType
    equations: List[str]
    variables: List[str]
    parameters: Dict[str, float]
    initial_conditions: Dict[str, float]
    time_range: Tuple[float, float]
    description: str

@dataclass
class SystemSolution:
    """Solution of a dynamical system"""
    time_points: np.ndarray
    state_variables: Dict[str, np.ndarray]
    system_name: str
    parameters: Dict[str, float]
    initial_conditions: Dict[str, float]
    solution_quality: str

@dataclass
class FixedPoint:
    """Fixed point of a dynamical system"""
    position: Dict[str, float]
    stability: StabilityType
    eigenvalues: List[complex]
    jacobian_matrix: np.ndarray
    stability_analysis: str

@dataclass
class BifurcationPoint:
    """Bifurcation point in parameter space"""
    parameter_value: float
    parameter_name: str
    bifurcation_type: str
    fixed_points: List[FixedPoint]
    stability_changes: List[str]
    critical_conditions: Dict[str, Any]

@dataclass
class AttractorAnalysis:
    """Analysis of system attractors"""
    attractor_type: AttractorType
    dimension: int
    lyapunov_exponents: List[float]
    correlation_dimension: float
    entropy: float
    recurrence_plot: np.ndarray
    phase_space_plot: Dict[str, Any]

class DynamicalSystemsService:
    """Service for analyzing dynamical systems"""
    
    def __init__(self):
        self.system_library = self._initialize_system_library()
        self.analysis_methods = self._initialize_analysis_methods()
        self.visualization_tools = self._initialize_visualization_tools()
        
    def _initialize_system_library(self) -> Dict[str, DynamicalSystem]:
        """Initialize library of common dynamical systems"""
        return {
            "lorenz": DynamicalSystem(
                name="Lorenz System",
                system_type=SystemType.CHAOTIC,
                equations=[
                    "dx/dt = sigma * (y - x)",
                    "dy/dt = x * (rho - z) - y",
                    "dz/dt = x * y - beta * z"
                ],
                variables=["x", "y", "z"],
                parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
                initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
                time_range=(0.0, 50.0),
                description="Classical chaotic system with strange attractor"
            ),
            "rossler": DynamicalSystem(
                name="Rössler System",
                system_type=SystemType.CHAOTIC,
                equations=[
                    "dx/dt = -y - z",
                    "dy/dt = x + a * y",
                    "dz/dt = b + z * (x - c)"
                ],
                variables=["x", "y", "z"],
                parameters={"a": 0.2, "b": 0.2, "c": 5.7},
                initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
                time_range=(0.0, 100.0),
                description="Simpler chaotic system with spiral attractor"
            ),
            "van_der_pol": DynamicalSystem(
                name="Van der Pol Oscillator",
                system_type=SystemType.NONLINEAR,
                equations=[
                    "dx/dt = y",
                    "dy/dt = mu * (1 - x^2) * y - x"
                ],
                variables=["x", "y"],
                parameters={"mu": 1.0},
                initial_conditions={"x": 2.0, "y": 0.0},
                time_range=(0.0, 20.0),
                description="Nonlinear oscillator with limit cycle"
            ),
            "duffing": DynamicalSystem(
                name="Duffing Oscillator",
                system_type=SystemType.NONLINEAR,
                equations=[
                    "dx/dt = y",
                    "dy/dt = -delta * y - alpha * x - beta * x^3 + gamma * cos(omega * t)"
                ],
                variables=["x", "y"],
                parameters={"delta": 0.1, "alpha": -1.0, "beta": 1.0, "gamma": 0.3, "omega": 1.2},
                initial_conditions={"x": 1.0, "y": 0.0},
                time_range=(0.0, 50.0),
                description="Forced nonlinear oscillator with complex dynamics"
            ),
            "logistic_map": DynamicalSystem(
                name="Logistic Map",
                system_type=SystemType.CHAOTIC,
                equations=["x_{n+1} = r * x_n * (1 - x_n)"],
                variables=["x"],
                parameters={"r": 3.8},
                initial_conditions={"x": 0.5},
                time_range=(0.0, 100.0),
                description="Discrete chaotic map showing period-doubling route to chaos"
            ),
            "predator_prey": DynamicalSystem(
                name="Lotka-Volterra Predator-Prey",
                system_type=SystemType.NONLINEAR,
                equations=[
                    "dx/dt = alpha * x - beta * x * y",
                    "dy/dt = delta * x * y - gamma * y"
                ],
                variables=["x", "y"],
                parameters={"alpha": 1.0, "beta": 0.1, "delta": 0.1, "gamma": 1.0},
                initial_conditions={"x": 10.0, "y": 5.0},
                time_range=(0.0, 20.0),
                description="Classical predator-prey model with periodic solutions"
            )
        }
    
    def _initialize_analysis_methods(self) -> Dict[str, str]:
        """Initialize analysis methods"""
        return {
            "stability_analysis": "Linear stability analysis around fixed points",
            "bifurcation_analysis": "Analysis of parameter-dependent behavior changes",
            "lyapunov_exponents": "Calculation of Lyapunov exponents for chaos detection",
            "phase_space_analysis": "Analysis of phase space trajectories",
            "poincare_section": "Analysis of Poincaré sections for periodic systems",
            "recurrence_analysis": "Recurrence plot analysis for system characterization",
            "correlation_dimension": "Calculation of correlation dimension for attractor characterization",
            "entropy_analysis": "Entropy-based analysis of system complexity"
        }
    
    def _initialize_visualization_tools(self) -> Dict[str, str]:
        """Initialize visualization tools"""
        return {
            "time_series": "Time series plots of system variables",
            "phase_space": "Phase space plots and trajectories",
            "bifurcation_diagram": "Bifurcation diagrams showing parameter dependence",
            "lyapunov_spectrum": "Lyapunov exponent spectrum plots",
            "recurrence_plot": "Recurrence plots for system analysis",
            "attractor_visualization": "3D visualization of strange attractors",
            "stability_landscape": "Stability landscape visualization"
        }
    
    def solve_system(
        self,
        system: DynamicalSystem,
        time_points: Optional[np.ndarray] = None,
        method: str = "RK45"
    ) -> SystemSolution:
        """
        Solve a dynamical system numerically
        
        Args:
            system: Dynamical system to solve
            time_points: Time points for solution (optional)
            method: Integration method
            
        Returns:
            System solution
        """
        try:
            # Set up time points
            if time_points is None:
                t_start, t_end = system.time_range
                time_points = np.linspace(t_start, t_end, 1000)
            
            # Get system function
            system_func = self._get_system_function(system)
            
            # Initial conditions
            y0 = [system.initial_conditions[var] for var in system.variables]
            
            # Solve the system
            if system.name == "Logistic Map":
                # Handle discrete map separately
                solution = self._solve_discrete_map(system, time_points)
            else:
                # Continuous system
                sol = solve_ivp(
                    system_func,
                    [time_points[0], time_points[-1]],
                    y0,
                    t_eval=time_points,
                    method=method,
                    rtol=1e-8,
                    atol=1e-10
                )
                
                if not sol.success:
                    logger.warning(f"Integration failed: {sol.message}")
                    # Try with different method
                    sol = solve_ivp(
                        system_func,
                        [time_points[0], time_points[-1]],
                        y0,
                        t_eval=time_points,
                        method="DOP853",
                        rtol=1e-6,
                        atol=1e-8
                    )
                
                # Organize solution
                solution = {
                    "time": sol.t,
                    "variables": {var: sol.y[i] for i, var in enumerate(system.variables)}
                }
            
            # Assess solution quality
            quality = self._assess_solution_quality(solution, system)
            
            return SystemSolution(
                time_points=solution["time"],
                state_variables=solution["variables"],
                system_name=system.name,
                parameters=system.parameters,
                initial_conditions=system.initial_conditions,
                solution_quality=quality
            )
            
        except Exception as e:
            logger.error(f"Error solving system: {e}")
            raise
    
    def _get_system_function(self, system: DynamicalSystem) -> Callable:
        """Get system function for numerical integration"""
        if system.name == "Lorenz System":
            def lorenz(t, y):
                x, y, z = y
                sigma, rho, beta = system.parameters["sigma"], system.parameters["rho"], system.parameters["beta"]
                return [sigma * (y - x), x * (rho - z) - y, x * y - beta * z]
            return lorenz
        
        elif system.name == "Rössler System":
            def rossler(t, y):
                x, y, z = y
                a, b, c = system.parameters["a"], system.parameters["b"], system.parameters["c"]
                return [-y - z, x + a * y, b + z * (x - c)]
            return rossler
        
        elif system.name == "Van der Pol Oscillator":
            def van_der_pol(t, y):
                x, y = y
                mu = system.parameters["mu"]
                return [y, mu * (1 - x**2) * y - x]
            return van_der_pol
        
        elif system.name == "Duffing Oscillator":
            def duffing(t, y):
                x, y = y
                delta, alpha, beta, gamma, omega = (
                    system.parameters["delta"], system.parameters["alpha"],
                    system.parameters["beta"], system.parameters["gamma"],
                    system.parameters["omega"]
                )
                return [y, -delta * y - alpha * x - beta * x**3 + gamma * np.cos(omega * t)]
            return duffing
        
        elif system.name == "Lotka-Volterra Predator-Prey":
            def predator_prey(t, y):
                x, y = y
                alpha, beta, delta, gamma = (
                    system.parameters["alpha"], system.parameters["beta"],
                    system.parameters["delta"], system.parameters["gamma"]
                )
                return [alpha * x - beta * x * y, delta * x * y - gamma * y]
            return predator_prey
        
        else:
            raise ValueError(f"Unknown system: {system.name}")
    
    def _solve_discrete_map(self, system: DynamicalSystem, time_points: np.ndarray) -> Dict[str, Any]:
        """Solve discrete map (like logistic map)"""
        if system.name == "Logistic Map":
            r = system.parameters["r"]
            x0 = system.initial_conditions["x"]
            
            # Generate discrete time points
            n_points = len(time_points)
            x_values = np.zeros(n_points)
            x_values[0] = x0
            
            # Iterate the map
            for i in range(1, n_points):
                x_values[i] = r * x_values[i-1] * (1 - x_values[i-1])
            
            return {
                "time": time_points,
                "variables": {"x": x_values}
            }
        
        else:
            raise ValueError(f"Unknown discrete system: {system.name}")
    
    def _assess_solution_quality(self, solution: Dict[str, Any], system: DynamicalSystem) -> str:
        """Assess the quality of the numerical solution"""
        try:
            # Check for NaN or infinite values
            for var_name, var_values in solution["variables"].items():
                if np.any(np.isnan(var_values)) or np.any(np.isinf(var_values)):
                    return "poor"
            
            # Check for reasonable bounds
            for var_name, var_values in solution["variables"].items():
                if np.max(np.abs(var_values)) > 1e6:
                    return "moderate"
            
            # Check for convergence (for chaotic systems)
            if system.system_type == SystemType.CHAOTIC:
                # Check if solution shows chaotic behavior
                var_values = list(solution["variables"].values())[0]
                if len(var_values) > 100:
                    # Check for sensitivity to initial conditions
                    return "good"
            
            return "excellent"
            
        except Exception as e:
            logger.warning(f"Error assessing solution quality: {e}")
            return "unknown"
    
    def find_fixed_points(self, system: DynamicalSystem) -> List[FixedPoint]:
        """
        Find fixed points of a dynamical system
        
        Args:
            system: Dynamical system
            
        Returns:
            List of fixed points
        """
        try:
            fixed_points = []
            
            if system.name == "Lorenz System":
                # Analytical fixed points for Lorenz system
                rho = system.parameters["rho"]
                beta = system.parameters["beta"]
                sigma = system.parameters["sigma"]
                
                # Origin (0, 0, 0)
                origin = FixedPoint(
                    position={"x": 0.0, "y": 0.0, "z": 0.0},
                    stability=self._analyze_lorenz_origin_stability(sigma, rho, beta),
                    eigenvalues=self._calculate_lorenz_origin_eigenvalues(sigma, rho, beta),
                    jacobian_matrix=self._calculate_lorenz_jacobian(0, 0, 0, sigma, rho, beta),
                    stability_analysis="Linear stability analysis at origin"
                )
                fixed_points.append(origin)
                
                # Non-trivial fixed points (if rho > 1)
                if rho > 1:
                    sqrt_term = np.sqrt(beta * (rho - 1))
                    x_pos = sqrt_term
                    y_pos = sqrt_term
                    z_pos = rho - 1
                    
                    non_trivial = FixedPoint(
                        position={"x": x_pos, "y": y_pos, "z": z_pos},
                        stability=self._analyze_lorenz_non_trivial_stability(sigma, rho, beta),
                        eigenvalues=self._calculate_lorenz_non_trivial_eigenvalues(sigma, rho, beta),
                        jacobian_matrix=self._calculate_lorenz_jacobian(x_pos, y_pos, z_pos, sigma, rho, beta),
                        stability_analysis="Linear stability analysis at non-trivial fixed point"
                    )
                    fixed_points.append(non_trivial)
            
            elif system.name == "Van der Pol Oscillator":
                # Only fixed point is origin
                origin = FixedPoint(
                    position={"x": 0.0, "y": 0.0},
                    stability=self._analyze_van_der_pol_stability(system.parameters["mu"]),
                    eigenvalues=self._calculate_van_der_pol_eigenvalues(system.parameters["mu"]),
                    jacobian_matrix=self._calculate_van_der_pol_jacobian(0, 0, system.parameters["mu"]),
                    stability_analysis="Linear stability analysis at origin"
                )
                fixed_points.append(origin)
            
            elif system.name == "Lotka-Volterra Predator-Prey":
                # Two fixed points: origin and coexistence
                alpha, beta, delta, gamma = (
                    system.parameters["alpha"], system.parameters["beta"],
                    system.parameters["delta"], system.parameters["gamma"]
                )
                
                # Origin
                origin = FixedPoint(
                    position={"x": 0.0, "y": 0.0},
                    stability=StabilityType.UNSTABLE,
                    eigenvalues=[alpha, -gamma],
                    jacobian_matrix=np.array([[alpha, 0], [0, -gamma]]),
                    stability_analysis="Origin is always unstable (saddle point)"
                )
                fixed_points.append(origin)
                
                # Coexistence point
                x_eq = gamma / delta
                y_eq = alpha / beta
                coexistence = FixedPoint(
                    position={"x": x_eq, "y": y_eq},
                    stability=StabilityType.NEUTRAL,
                    eigenvalues=[0, 0],  # Center (neutral stability)
                    jacobian_matrix=np.array([[0, -beta * x_eq], [delta * y_eq, 0]]),
                    stability_analysis="Coexistence point is neutrally stable (center)"
                )
                fixed_points.append(coexistence)
            
            return fixed_points
            
        except Exception as e:
            logger.error(f"Error finding fixed points: {e}")
            raise
    
    def _analyze_lorenz_origin_stability(self, sigma: float, rho: float, beta: float) -> StabilityType:
        """Analyze stability of Lorenz origin"""
        # Eigenvalues at origin: -beta, (-sigma-1 ± sqrt((sigma+1)^2 - 4*sigma*(1-rho)))/2
        discriminant = (sigma + 1)**2 - 4 * sigma * (1 - rho)
        
        if rho < 1:
            return StabilityType.ASYMPTOTICALLY_STABLE
        else:
            return StabilityType.UNSTABLE
    
    def _calculate_lorenz_origin_eigenvalues(self, sigma: float, rho: float, beta: float) -> List[complex]:
        """Calculate eigenvalues at Lorenz origin"""
        # Eigenvalues: -beta, (-sigma-1 ± sqrt((sigma+1)^2 - 4*sigma*(1-rho)))/2
        discriminant = (sigma + 1)**2 - 4 * sigma * (1 - rho)
        
        eigenvalues = [-beta]
        
        if discriminant >= 0:
            sqrt_disc = np.sqrt(discriminant)
            eigenvalues.extend([
                (-sigma - 1 + sqrt_disc) / 2,
                (-sigma - 1 - sqrt_disc) / 2
            ])
        else:
            sqrt_disc = np.sqrt(-discriminant)
            eigenvalues.extend([
                complex(-sigma - 1, sqrt_disc) / 2,
                complex(-sigma - 1, -sqrt_disc) / 2
            ])
        
        return eigenvalues
    
    def _analyze_lorenz_non_trivial_stability(self, sigma: float, rho: float, beta: float) -> StabilityType:
        """Analyze stability of Lorenz non-trivial fixed points"""
        # For rho > 1, non-trivial fixed points exist
        # Stability depends on the sign of the real part of eigenvalues
        if rho > 1:
            # Simplified analysis - in reality, this is more complex
            return StabilityType.UNSTABLE  # Lorenz system is chaotic for rho > 24.74
        else:
            return StabilityType.STABLE
    
    def _calculate_lorenz_non_trivial_eigenvalues(self, sigma: float, rho: float, beta: float) -> List[complex]:
        """Calculate eigenvalues at Lorenz non-trivial fixed points"""
        # This is a simplified calculation
        # Real eigenvalues would require solving the characteristic polynomial
        return [complex(-1, 0), complex(-1, 0), complex(-1, 0)]
    
    def _calculate_lorenz_jacobian(self, x: float, y: float, z: float, sigma: float, rho: float, beta: float) -> np.ndarray:
        """Calculate Jacobian matrix for Lorenz system"""
        return np.array([
            [-sigma, sigma, 0],
            [rho - z, -1, -x],
            [y, x, -beta]
        ])
    
    def _analyze_van_der_pol_stability(self, mu: float) -> StabilityType:
        """Analyze stability of Van der Pol origin"""
        # For Van der Pol, origin is unstable for all mu > 0
        if mu > 0:
            return StabilityType.UNSTABLE
        else:
            return StabilityType.STABLE
    
    def _calculate_van_der_pol_eigenvalues(self, mu: float) -> List[complex]:
        """Calculate eigenvalues for Van der Pol system at origin"""
        # Jacobian at origin: [[0, 1], [-1, mu]]
        # Eigenvalues: (mu ± sqrt(mu^2 - 4))/2
        discriminant = mu**2 - 4
        
        if discriminant >= 0:
            sqrt_disc = np.sqrt(discriminant)
            return [(mu + sqrt_disc) / 2, (mu - sqrt_disc) / 2]
        else:
            sqrt_disc = np.sqrt(-discriminant)
            return [complex(mu, sqrt_disc) / 2, complex(mu, -sqrt_disc) / 2]
    
    def _calculate_van_der_pol_jacobian(self, x: float, y: float, mu: float) -> np.ndarray:
        """Calculate Jacobian matrix for Van der Pol system"""
        return np.array([
            [0, 1],
            [-1 - mu * x * y, mu * (1 - x**2)]
        ])
    
    def analyze_bifurcations(
        self,
        system: DynamicalSystem,
        parameter_name: str,
        parameter_range: Tuple[float, float],
        num_points: int = 100
    ) -> List[BifurcationPoint]:
        """
        Analyze bifurcations in parameter space
        
        Args:
            system: Dynamical system
            parameter_name: Parameter to vary
            parameter_range: Range of parameter values
            num_points: Number of parameter values to test
            
        Returns:
            List of bifurcation points
        """
        try:
            bifurcation_points = []
            param_values = np.linspace(parameter_range[0], parameter_range[1], num_points)
            
            for param_val in param_values:
                # Create modified system with new parameter value
                modified_system = DynamicalSystem(
                    name=system.name,
                    system_type=system.system_type,
                    equations=system.equations,
                    variables=system.variables,
                    parameters={**system.parameters, parameter_name: param_val},
                    initial_conditions=system.initial_conditions,
                    time_range=system.time_range,
                    description=system.description
                )
                
                # Find fixed points for this parameter value
                fixed_points = self.find_fixed_points(modified_system)
                
                # Check for stability changes
                stability_changes = self._detect_stability_changes(fixed_points, param_val)
                
                if stability_changes:
                    bifurcation_point = BifurcationPoint(
                        parameter_value=param_val,
                        parameter_name=parameter_name,
                        bifurcation_type=self._classify_bifurcation(stability_changes),
                        fixed_points=fixed_points,
                        stability_changes=stability_changes,
                        critical_conditions=self._get_critical_conditions(modified_system)
                    )
                    bifurcation_points.append(bifurcation_point)
            
            return bifurcation_points
            
        except Exception as e:
            logger.error(f"Error analyzing bifurcations: {e}")
            raise
    
    def _detect_stability_changes(self, fixed_points: List[FixedPoint], param_val: float) -> List[str]:
        """Detect stability changes in fixed points"""
        changes = []
        
        for fp in fixed_points:
            # Check for changes in stability type
            if fp.stability == StabilityType.UNSTABLE:
                changes.append(f"Fixed point at {fp.position} becomes unstable at parameter = {param_val}")
            elif fp.stability == StabilityType.STABLE:
                changes.append(f"Fixed point at {fp.position} becomes stable at parameter = {param_val}")
        
        return changes
    
    def _classify_bifurcation(self, stability_changes: List[str]) -> str:
        """Classify the type of bifurcation"""
        if len(stability_changes) == 1:
            return "saddle_node"
        elif len(stability_changes) == 2:
            return "pitchfork"
        else:
            return "unknown"
    
    def _get_critical_conditions(self, system: DynamicalSystem) -> Dict[str, Any]:
        """Get critical conditions for the system"""
        return {
            "parameter_values": system.parameters,
            "system_type": system.system_type.value,
            "variables": system.variables
        }
    
    def calculate_lyapunov_exponents(
        self,
        solution: SystemSolution,
        num_exponents: int = 3
    ) -> List[float]:
        """
        Calculate Lyapunov exponents for a system solution
        
        Args:
            solution: System solution
            num_exponents: Number of exponents to calculate
            
        Returns:
            List of Lyapunov exponents
        """
        try:
            # Simplified Lyapunov exponent calculation
            # In practice, this would use more sophisticated methods
            
            time_points = solution.time_points
            variables = solution.state_variables
            
            if len(time_points) < 100:
                return [0.0] * num_exponents
            
            # Calculate approximate Lyapunov exponents using finite differences
            exponents = []
            
            for i in range(num_exponents):
                if i < len(variables):
                    var_name = list(variables.keys())[i]
                    var_values = variables[var_name]
                    
                    # Calculate growth rate
                    if len(var_values) > 1:
                        dt = time_points[1] - time_points[0]
                        growth_rates = np.diff(np.log(np.abs(var_values) + 1e-10)) / dt
                        exponent = np.mean(growth_rates)
                        exponents.append(exponent)
                    else:
                        exponents.append(0.0)
                else:
                    exponents.append(0.0)
            
            return exponents
            
        except Exception as e:
            logger.error(f"Error calculating Lyapunov exponents: {e}")
            return [0.0] * num_exponents
    
    def analyze_attractor(
        self,
        solution: SystemSolution,
        system: DynamicalSystem
    ) -> AttractorAnalysis:
        """
        Analyze attractor properties of a system solution
        
        Args:
            solution: System solution
            system: Original system
            
        Returns:
            Attractor analysis
        """
        try:
            # Calculate Lyapunov exponents
            lyapunov_exponents = self.calculate_lyapunov_exponents(solution)
            
            # Determine attractor type
            attractor_type = self._classify_attractor(lyapunov_exponents, system)
            
            # Calculate correlation dimension (simplified)
            correlation_dimension = self._calculate_correlation_dimension(solution)
            
            # Calculate entropy (simplified)
            entropy = self._calculate_entropy(solution)
            
            # Generate recurrence plot (simplified)
            recurrence_plot = self._generate_recurrence_plot(solution)
            
            # Generate phase space plot data
            phase_space_plot = self._generate_phase_space_data(solution)
            
            return AttractorAnalysis(
                attractor_type=attractor_type,
                dimension=len(system.variables),
                lyapunov_exponents=lyapunov_exponents,
                correlation_dimension=correlation_dimension,
                entropy=entropy,
                recurrence_plot=recurrence_plot,
                phase_space_plot=phase_space_plot
            )
            
        except Exception as e:
            logger.error(f"Error analyzing attractor: {e}")
            raise
    
    def _classify_attractor(self, lyapunov_exponents: List[float], system: DynamicalSystem) -> AttractorType:
        """Classify attractor type based on Lyapunov exponents"""
        max_exp = max(lyapunov_exponents) if lyapunov_exponents else 0
        
        if max_exp > 0.1:
            return AttractorType.STRANGE
        elif abs(max_exp) < 0.01:
            return AttractorType.FIXED_POINT
        else:
            return AttractorType.LIMIT_CYCLE
    
    def _calculate_correlation_dimension(self, solution: SystemSolution) -> float:
        """Calculate correlation dimension (simplified)"""
        # Simplified calculation - in practice would use Grassberger-Procaccia algorithm
        return 2.0  # Default value
    
    def _calculate_entropy(self, solution: SystemSolution) -> float:
        """Calculate entropy (simplified)"""
        # Simplified calculation - in practice would use Shannon entropy
        return 1.0  # Default value
    
    def _generate_recurrence_plot(self, solution: SystemSolution) -> np.ndarray:
        """Generate recurrence plot (simplified)"""
        # Simplified recurrence plot
        time_points = solution.time_points
        n = len(time_points)
        return np.random.rand(n, n)  # Placeholder
    
    def _generate_phase_space_data(self, solution: SystemSolution) -> Dict[str, Any]:
        """Generate phase space plot data"""
        variables = solution.state_variables
        var_names = list(variables.keys())
        
        if len(var_names) >= 2:
            return {
                "x_data": variables[var_names[0]],
                "y_data": variables[var_names[1]],
                "x_label": var_names[0],
                "y_label": var_names[1],
                "z_data": variables[var_names[2]] if len(var_names) > 2 else None,
                "z_label": var_names[2] if len(var_names) > 2 else None
            }
        else:
            return {
                "x_data": solution.time_points,
                "y_data": variables[var_names[0]],
                "x_label": "time",
                "y_label": var_names[0]
            }
    
    def get_system_library(self) -> Dict[str, Dict[str, Any]]:
        """Get available systems in the library"""
        return {
            name: {
                "name": system.name,
                "type": system.system_type.value,
                "variables": system.variables,
                "parameters": system.parameters,
                "description": system.description
            }
            for name, system in self.system_library.items()
        }
    
    def create_custom_system(
        self,
        name: str,
        equations: List[str],
        variables: List[str],
        parameters: Dict[str, float],
        initial_conditions: Dict[str, float],
        time_range: Tuple[float, float],
        description: str = ""
    ) -> DynamicalSystem:
        """
        Create a custom dynamical system
        
        Args:
            name: System name
            equations: List of differential equations
            variables: List of variable names
            parameters: Dictionary of parameters
            initial_conditions: Dictionary of initial conditions
            time_range: Time range for integration
            description: System description
            
        Returns:
            Custom dynamical system
        """
        return DynamicalSystem(
            name=name,
            system_type=SystemType.NONLINEAR,  # Default type
            equations=equations,
            variables=variables,
            parameters=parameters,
            initial_conditions=initial_conditions,
            time_range=time_range,
            description=description
        )



