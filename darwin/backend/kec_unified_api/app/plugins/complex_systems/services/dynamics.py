"""
Complex Systems Plugin - Dynamical Systems Service
Implements dynamical systems simulation and analysis
"""

import logging
import numpy as np
from scipy.integrate import odeint
from scipy.optimize import fsolve
from typing import List, Dict, Any, Optional, Tuple, Callable
from ..models.network_models import (
    DynamicalSystem, SystemDynamics, FractalAnalysis, ChaosAnalysis
)

logger = logging.getLogger(__name__)


class DynamicsService:
    """Service for dynamical systems simulation and analysis"""
    
    def __init__(self):
        self.supported_systems = {
            "lorenz": self._lorenz_system,
            "rossler": self._rossler_system,
            "van_der_pol": self._van_der_pol_system,
            "logistic_map": self._logistic_map,
            "henon_map": self._henon_map,
            "lotka_volterra": self._lotka_volterra_system,
            "pendulum": self._pendulum_system,
            "brusselator": self._brusselator_system
        }

    def simulate_dynamical_system(self, system: DynamicalSystem) -> SystemDynamics:
        """Simulate a dynamical system"""
        try:
            # Get system function
            if system.system_type in self.supported_systems:
                system_func = self.supported_systems[system.system_type]
            else:
                raise ValueError(f"Unsupported system type: {system.system_type}")
            
            # Set up time array
            t_start, t_end = system.time_span
            t = np.arange(t_start, t_end, system.time_step)
            
            # Convert initial conditions to array
            initial_conditions = list(system.initial_conditions.values())
            
            # Simulate system
            if system.system_type in ["logistic_map", "henon_map"]:
                # Discrete maps
                time_series = self._simulate_discrete_map(system_func, initial_conditions, 
                                                        len(t), system.parameters)
            else:
                # Continuous systems
                time_series = self._simulate_continuous_system(system_func, initial_conditions, 
                                                             t, system.parameters)
            
            # Analyze system dynamics
            equilibrium_points = self._find_equilibrium_points(system_func, system.parameters)
            stability_analysis = self._analyze_stability(system_func, equilibrium_points, 
                                                       system.parameters)
            bifurcation_points = self._find_bifurcation_points(system_func, system.parameters)
            
            # Detect chaos
            chaos_analysis = self._detect_chaos(time_series)
            
            return SystemDynamics(
                time_series=time_series,
                equilibrium_points=equilibrium_points,
                stability_analysis=stability_analysis,
                bifurcation_points=bifurcation_points,
                lyapunov_exponents=chaos_analysis.get("lyapunov_exponents"),
                attractor_type=chaos_analysis.get("attractor_type")
            )
            
        except Exception as e:
            logger.error(f"Error simulating dynamical system: {e}")
            raise

    def analyze_fractal_dimension(self, data: List[float], method: str = "box_counting") -> FractalAnalysis:
        """Analyze fractal dimension of time series data"""
        try:
            data_array = np.array(data)
            
            if method == "box_counting":
                fractal_dim = self._box_counting_dimension(data_array)
                correlation_dim = None
                hurst_exp = None
            elif method == "correlation":
                correlation_dim = self._correlation_dimension(data_array)
                fractal_dim = correlation_dim
                hurst_exp = None
            elif method == "hurst":
                hurst_exp = self._hurst_exponent(data_array)
                fractal_dim = 2 - hurst_exp
                correlation_dim = None
            else:
                raise ValueError(f"Unsupported fractal analysis method: {method}")
            
            return FractalAnalysis(
                fractal_dimension=fractal_dim,
                correlation_dimension=correlation_dim,
                box_counting_dimension=fractal_dim if method == "box_counting" else None,
                hurst_exponent=hurst_exp,
                analysis_method=method,
                confidence_interval=None  # Would need statistical analysis for this
            )
            
        except Exception as e:
            logger.error(f"Error analyzing fractal dimension: {e}")
            raise

    def detect_chaos(self, data: List[float], method: str = "lyapunov") -> ChaosAnalysis:
        """Detect chaos in time series data"""
        try:
            data_array = np.array(data)
            
            if method == "lyapunov":
                lyapunov_exp = self._largest_lyapunov_exponent(data_array)
                is_chaotic = lyapunov_exp > 0
            elif method == "correlation_dimension":
                corr_dim = self._correlation_dimension(data_array)
                is_chaotic = corr_dim > 2  # Simplified criterion
                lyapunov_exp = 0.0  # Would need separate calculation
            else:
                raise ValueError(f"Unsupported chaos detection method: {method}")
            
            # Calculate additional chaos measures
            entropy = self._approximate_entropy(data_array)
            recurrence_rate = self._recurrence_rate(data_array)
            determinism = self._determinism_measure(data_array)
            
            return ChaosAnalysis(
                is_chaotic=is_chaotic,
                lyapunov_exponent=lyapunov_exp,
                correlation_dimension=self._correlation_dimension(data_array),
                entropy=entropy,
                recurrence_rate=recurrence_rate,
                determinism=determinism,
                analysis_method=method
            )
            
        except Exception as e:
            logger.error(f"Error detecting chaos: {e}")
            raise

    def _simulate_continuous_system(self, system_func: Callable, initial_conditions: List[float], 
                                  t: np.ndarray, parameters: Dict[str, float]) -> np.ndarray:
        """Simulate continuous dynamical system"""
        try:
            def system_ode(y, t, *params):
                return system_func(y, t, parameters)
            
            solution = odeint(system_ode, initial_conditions, t)
            
            # Return numpy array directly (scientific computing standard)
            return solution
            
        except Exception as e:
            logger.error(f"Error simulating continuous system: {e}")
            raise

    def _simulate_discrete_map(self, map_func: Callable, initial_conditions: List[float], 
                             num_steps: int, parameters: Dict[str, float]) -> np.ndarray:
        """Simulate discrete map"""
        try:
            # Initialize
            current_state = np.array(initial_conditions)
            num_vars = len(initial_conditions)
            
            # Preallocate array for efficiency
            time_series = np.zeros((num_steps, num_vars))
            
            # Iterate
            for step in range(num_steps):
                time_series[step, :] = current_state
                current_state = map_func(current_state, parameters)
            
            return time_series
            
        except Exception as e:
            logger.error(f"Error simulating discrete map: {e}")
            raise

    def _find_equilibrium_points(self, system_func: Callable, parameters: Dict[str, float]) -> List[Dict[str, float]]:
        """Find equilibrium points of the system"""
        try:
            # This is a simplified approach - in practice would need more sophisticated methods
            equilibrium_points = []
            
            # Try to find fixed points by solving f(x) = 0
            def system_equations(x):
                return system_func(x, 0, parameters)
            
            # Try different initial guesses
            initial_guesses = [
                [0, 0, 0],
                [1, 1, 1],
                [-1, -1, -1],
                [0.5, 0.5, 0.5]
            ]
            
            for guess in initial_guesses:
                try:
                    if len(guess) == len(system_func(guess, 0, parameters)):
                        solution = fsolve(system_equations, guess)
                        if np.allclose(system_equations(solution), 0, atol=1e-6):
                            equilibrium_points.append({
                                f"x{i+1}": float(solution[i]) for i in range(len(solution))
                            })
                except:
                    continue
            
            return equilibrium_points
            
        except Exception as e:
            logger.error(f"Error finding equilibrium points: {e}")
            return []

    def _analyze_stability(self, system_func: Callable, equilibrium_points: List[Dict[str, float]], 
                         parameters: Dict[str, float]) -> Dict[str, Any]:
        """Analyze stability of equilibrium points"""
        try:
            stability_results = []
            
            for eq_point in equilibrium_points:
                # Convert to array
                eq_array = np.array(list(eq_point.values()))
                
                # Calculate Jacobian matrix (numerical approximation)
                jacobian = self._numerical_jacobian(system_func, eq_array, parameters)
                
                # Calculate eigenvalues
                eigenvalues = np.linalg.eigvals(jacobian)
                
                # Determine stability
                if np.all(np.real(eigenvalues) < 0):
                    stability = "stable"
                elif np.any(np.real(eigenvalues) > 0):
                    stability = "unstable"
                else:
                    stability = "marginally_stable"
                
                stability_results.append({
                    "equilibrium_point": eq_point,
                    "eigenvalues": eigenvalues.tolist(),
                    "stability": stability
                })
            
            return {
                "equilibrium_analysis": stability_results,
                "num_stable_points": len([r for r in stability_results if r["stability"] == "stable"]),
                "num_unstable_points": len([r for r in stability_results if r["stability"] == "unstable"])
            }
            
        except Exception as e:
            logger.error(f"Error analyzing stability: {e}")
            return {"error": str(e)}

    def _find_bifurcation_points(self, system_func: Callable, parameters: Dict[str, float]) -> List[Dict[str, Any]]:
        """Find bifurcation points (simplified implementation)"""
        try:
            # This is a very simplified implementation
            # In practice, would need more sophisticated bifurcation analysis
            bifurcation_points = []
            
            # Look for parameter values where system behavior changes
            # This is a placeholder implementation
            for param_name, param_value in parameters.items():
                if param_name in ["r", "mu", "alpha"]:  # Common bifurcation parameters
                    # Check if parameter is near known bifurcation values
                    if abs(param_value - 1.0) < 0.1:  # Logistic map bifurcation
                        bifurcation_points.append({
                            "parameter": param_name,
                            "value": param_value,
                            "type": "period_doubling",
                            "description": f"Period doubling bifurcation near {param_name} = 1"
                        })
            
            return bifurcation_points
            
        except Exception as e:
            logger.error(f"Error finding bifurcation points: {e}")
            return []

    def _detect_chaos(self, time_series: np.ndarray) -> Dict[str, Any]:
        """Detect chaos in time series (numpy array)"""
        try:
            # Use the first variable for chaos detection
            if time_series.ndim == 1:
                data = time_series
            else:
                data = time_series[:, 0]  # Use first column
            
            # Calculate largest Lyapunov exponent
            lyapunov_exp = self._largest_lyapunov_exponent(data)
            
            # Determine attractor type
            if lyapunov_exp > 0:
                attractor_type = "chaotic"
            elif lyapunov_exp < -0.1:
                attractor_type = "fixed_point"
            else:
                attractor_type = "periodic"
            
            return {
                "lyapunov_exponents": [lyapunov_exp],
                "attractor_type": attractor_type
            }
            
        except Exception as e:
            logger.error(f"Error detecting chaos: {e}")
            return {"lyapunov_exponents": [0.0], "attractor_type": "unknown"}

    def _numerical_jacobian(self, func: Callable, x: np.ndarray, parameters: Dict[str, float]) -> np.ndarray:
        """Calculate numerical Jacobian matrix"""
        try:
            h = 1e-6
            n = len(x)
            jacobian = np.zeros((n, n))
            
            for i in range(n):
                x_plus = x.copy()
                x_minus = x.copy()
                x_plus[i] += h
                x_minus[i] -= h
                
                f_plus = np.array(func(x_plus, 0, parameters))
                f_minus = np.array(func(x_minus, 0, parameters))
                
                jacobian[:, i] = (f_plus - f_minus) / (2 * h)
            
            return jacobian
            
        except Exception as e:
            logger.error(f"Error calculating numerical Jacobian: {e}")
            return np.eye(len(x))

    def _largest_lyapunov_exponent(self, data: np.ndarray) -> float:
        """Calculate largest Lyapunov exponent"""
        try:
            # Simplified implementation using linear regression
            # In practice, would use more sophisticated methods like Wolf's algorithm
            
            # Embed the time series
            embedding_dim = 3
            delay = 1
            
            if len(data) < embedding_dim * delay + 10:
                return 0.0
            
            # Create embedded vectors
            embedded = []
            for i in range(len(data) - (embedding_dim - 1) * delay):
                embedded.append(data[i:i + embedding_dim * delay:delay])
            
            embedded = np.array(embedded)
            
            # Find nearest neighbors and track divergence
            divergences = []
            
            for i in range(len(embedded) - 1):
                # Find nearest neighbor
                distances = np.linalg.norm(embedded[i+1:] - embedded[i], axis=1)
                if len(distances) > 0:
                    min_idx = np.argmin(distances)
                    if min_idx < len(distances) - 1:
                        divergence = np.log(distances[min_idx + 1] / distances[min_idx])
                        divergences.append(divergence)
            
            if len(divergences) > 0:
                return np.mean(divergences)
            else:
                return 0.0
                
        except Exception as e:
            logger.error(f"Error calculating Lyapunov exponent: {e}")
            return 0.0

    def _correlation_dimension(self, data: np.ndarray) -> float:
        """Calculate correlation dimension"""
        try:
            # Simplified implementation
            # In practice, would use more sophisticated methods
            
            # Embed the time series
            embedding_dim = 3
            delay = 1
            
            if len(data) < embedding_dim * delay + 10:
                return 0.0
            
            # Create embedded vectors
            embedded = []
            for i in range(len(data) - (embedding_dim - 1) * delay):
                embedded.append(data[i:i + embedding_dim * delay:delay])
            
            embedded = np.array(embedded)
            
            # Calculate correlation sum for different radii
            radii = np.logspace(-2, 0, 10)
            correlation_sums = []
            
            for r in radii:
                count = 0
                for i in range(len(embedded)):
                    for j in range(i + 1, len(embedded)):
                        if np.linalg.norm(embedded[i] - embedded[j]) < r:
                            count += 1
                
                correlation_sums.append(count)
            
            # Fit power law to get dimension
            if len(correlation_sums) > 1:
                log_radii = np.log(radii)
                log_sums = np.log(np.array(correlation_sums) + 1)
                
                # Linear regression
                slope = np.polyfit(log_radii, log_sums, 1)[0]
                return slope
            else:
                return 0.0
                
        except Exception as e:
            logger.error(f"Error calculating correlation dimension: {e}")
            return 0.0

    def _box_counting_dimension(self, data: np.ndarray) -> float:
        """Calculate box counting dimension"""
        try:
            # Simplified 1D box counting
            data_min, data_max = np.min(data), np.max(data)
            data_range = data_max - data_min
            
            if data_range == 0:
                return 0.0
            
            # Different box sizes
            box_sizes = np.logspace(-3, 0, 10) * data_range
            box_counts = []
            
            for box_size in box_sizes:
                if box_size > 0:
                    num_boxes = int(np.ceil(data_range / box_size))
                    boxes = np.zeros(num_boxes)
                    
                    for value in data:
                        box_idx = int((value - data_min) / box_size)
                        if 0 <= box_idx < num_boxes:
                            boxes[box_idx] = 1
                    
                    box_counts.append(np.sum(boxes))
            
            # Fit power law
            if len(box_counts) > 1:
                log_sizes = np.log(box_sizes)
                log_counts = np.log(np.array(box_counts) + 1)
                
                slope = np.polyfit(log_sizes, log_counts, 1)[0]
                return -slope
            else:
                return 0.0
                
        except Exception as e:
            logger.error(f"Error calculating box counting dimension: {e}")
            return 0.0

    def _hurst_exponent(self, data: np.ndarray) -> float:
        """Calculate Hurst exponent"""
        try:
            # Rescaled range analysis
            n = len(data)
            if n < 10:
                return 0.5
            
            # Calculate R/S for different window sizes
            window_sizes = np.logspace(1, np.log10(n/4), 10).astype(int)
            rs_values = []
            
            for window_size in window_sizes:
                if window_size < n:
                    rs = self._calculate_rs(data[:window_size])
                    rs_values.append(rs)
            
            if len(rs_values) > 1:
                log_sizes = np.log(window_sizes[:len(rs_values)])
                log_rs = np.log(rs_values)
                
                hurst = np.polyfit(log_sizes, log_rs, 1)[0]
                return hurst
            else:
                return 0.5
                
        except Exception as e:
            logger.error(f"Error calculating Hurst exponent: {e}")
            return 0.5

    def _calculate_rs(self, data: np.ndarray) -> float:
        """Calculate R/S statistic"""
        try:
            mean_val = np.mean(data)
            deviations = data - mean_val
            cumulative_deviations = np.cumsum(deviations)
            
            R = np.max(cumulative_deviations) - np.min(cumulative_deviations)
            S = np.std(data)
            
            return R / S if S > 0 else 0
            
        except Exception as e:
            logger.error(f"Error calculating R/S: {e}")
            return 0

    def _approximate_entropy(self, data: np.ndarray) -> float:
        """Calculate approximate entropy"""
        try:
            # Simplified implementation
            m = 2  # Embedding dimension
            r = 0.2 * np.std(data)  # Tolerance
            
            def _maxdist(xi, xj, N):
                return max([abs(ua - va) for ua, va in zip(xi, xj)])
            
            def _approximate_entropy_impl(data, m, r):
                N = len(data)
                patterns = np.array([data[i:i + m] for i in range(N - m + 1)])
                C = np.zeros(N - m + 1)
                
                for i in range(N - m + 1):
                    template_i = patterns[i]
                    for j in range(N - m + 1):
                        if _maxdist(template_i, patterns[j], m) <= r:
                            C[i] += 1.0
                
                phi = np.mean(np.log(C / (N - m + 1.0)))
                return phi
            
            return _approximate_entropy_impl(data, m, r) - _approximate_entropy_impl(data, m + 1, r)
            
        except Exception as e:
            logger.error(f"Error calculating approximate entropy: {e}")
            return 0.0

    def _recurrence_rate(self, data: np.ndarray) -> float:
        """Calculate recurrence rate"""
        try:
            # Simplified implementation
            threshold = 0.1 * np.std(data)
            count = 0
            total = 0
            
            for i in range(len(data)):
                for j in range(i + 1, len(data)):
                    if abs(data[i] - data[j]) < threshold:
                        count += 1
                    total += 1
            
            return count / total if total > 0 else 0
            
        except Exception as e:
            logger.error(f"Error calculating recurrence rate: {e}")
            return 0.0

    def _determinism_measure(self, data: np.ndarray) -> float:
        """Calculate determinism measure"""
        try:
            # Simplified implementation based on recurrence analysis
            threshold = 0.1 * np.std(data)
            recurrence_matrix = np.zeros((len(data), len(data)))
            
            for i in range(len(data)):
                for j in range(len(data)):
                    if abs(data[i] - data[j]) < threshold:
                        recurrence_matrix[i, j] = 1
            
            # Calculate determinism as ratio of diagonal lines
            diagonal_lines = 0
            total_recurrences = np.sum(recurrence_matrix)
            
            # Count diagonal lines of length >= 2
            for i in range(len(data) - 1):
                for j in range(len(data) - 1):
                    if (recurrence_matrix[i, j] == 1 and 
                        recurrence_matrix[i + 1, j + 1] == 1):
                        diagonal_lines += 1
            
            return diagonal_lines / total_recurrences if total_recurrences > 0 else 0
            
        except Exception as e:
            logger.error(f"Error calculating determinism measure: {e}")
            return 0.0

    # System definitions
    def _lorenz_system(self, y, t, params):
        """Lorenz system"""
        sigma = params.get("sigma", 10.0)
        rho = params.get("rho", 28.0)
        beta = params.get("beta", 8.0/3.0)
        
        x, y_val, z = y
        dxdt = sigma * (y_val - x)
        dydt = x * (rho - z) - y_val
        dzdt = x * y_val - beta * z
        
        return [dxdt, dydt, dzdt]

    def _rossler_system(self, y, t, params):
        """Rössler system"""
        a = params.get("a", 0.2)
        b = params.get("b", 0.2)
        c = params.get("c", 5.7)
        
        x, y_val, z = y
        dxdt = -y_val - z
        dydt = x + a * y_val
        dzdt = b + z * (x - c)
        
        return [dxdt, dydt, dzdt]

    def _van_der_pol_system(self, y, t, params):
        """Van der Pol oscillator"""
        mu = params.get("mu", 1.0)
        
        x, y_val = y
        dxdt = y_val
        dydt = mu * (1 - x**2) * y_val - x
        
        return [dxdt, dydt]

    def _logistic_map(self, x, params):
        """Logistic map"""
        r = params.get("r", 3.5)
        return r * x * (1 - x)

    def _henon_map(self, x, params):
        """Hénon map"""
        a = params.get("a", 1.4)
        b = params.get("b", 0.3)
        
        x_new = 1 - a * x[0]**2 + x[1]
        y_new = b * x[0]
        
        return np.array([x_new, y_new])

    def _lotka_volterra_system(self, y, t, params):
        """Lotka-Volterra system"""
        alpha = params.get("alpha", 1.0)
        beta = params.get("beta", 0.1)
        gamma = params.get("gamma", 1.5)
        delta = params.get("delta", 0.1)
        
        x, y_val = y
        dxdt = alpha * x - beta * x * y_val
        dydt = delta * x * y_val - gamma * y_val
        
        return [dxdt, dydt]

    def _pendulum_system(self, y, t, params):
        """Damped pendulum"""
        g = params.get("g", 9.81)
        l = params.get("l", 1.0)
        b = params.get("b", 0.1)
        
        theta, omega = y
        dthetadt = omega
        domegadt = -(g/l) * np.sin(theta) - b * omega
        
        return [dthetadt, domegadt]

    def _brusselator_system(self, y, t, params):
        """Brusselator system"""
        a = params.get("a", 1.0)
        b = params.get("b", 3.0)
        
        x, y_val = y
        dxdt = a + x**2 * y_val - (b + 1) * x
        dydt = b * x - x**2 * y_val
        
        return [dxdt, dydt]
