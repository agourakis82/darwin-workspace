"""
Geometry Optimizer Service
Multi-objective optimization for scaffold geometry design using KEC parameters
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from abc import ABC, abstractmethod

import numpy as np

try:
    from scipy.optimize import minimize, differential_evolution, dual_annealing
    from scipy.optimize import Bounds, LinearConstraint, NonlinearConstraint
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

try:
    import optuna
    OPTUNA_AVAILABLE = True
except ImportError:
    OPTUNA_AVAILABLE = False

try:
    from pymoo.algorithms.moo.nsga2 import NSGA2
    from pymoo.algorithms.moo.moead import MOEAD
    from pymoo.core.problem import Problem
    from pymoo.optimize import minimize as pymoo_minimize
    from pymoo.visualization.scatter import Scatter
    PYMOO_AVAILABLE = True
except ImportError:
    PYMOO_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class OptimizationConstraint:
    """Constraint for optimization"""
    name: str
    constraint_type: str  # "linear", "nonlinear", "bound"
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    function: Optional[callable] = None
    weight: float = 1.0


@dataclass
class OptimizationObjective:
    """Objective function for optimization"""
    name: str
    target_value: float
    weight: float = 1.0
    minimize: bool = True
    tolerance: float = 0.05  # 5% tolerance


@dataclass
class OptimizationResult:
    """Result of optimization"""
    success: bool
    optimal_parameters: Dict[str, float]
    objective_values: Dict[str, float]
    iterations: int
    execution_time: float
    convergence_history: List[Dict[str, float]]
    pareto_front: Optional[List[Dict[str, float]]] = None
    message: str = ""


@dataclass
class ParetoPoint:
    """Single point in Pareto front"""
    parameters: Dict[str, float]
    objectives: Dict[str, float]
    rank: int
    crowding_distance: float


@dataclass
class ParetoFront:
    """Pareto front for multi-objective optimization"""
    points: List[ParetoPoint]
    hypervolume: float
    spread: float
    convergence_metric: float


class GeometryOptimizer:
    """
    Multi-objective geometry optimizer for scaffold design
    
    Features:
    - Single and multi-objective optimization
    - Multiple algorithms: gradient-based, evolutionary, Bayesian
    - Pareto front generation
    - Constraint handling
    - KEC parameter optimization
    """
    
    def __init__(
        self,
        algorithm: str = "nsga2",
        max_iterations: int = 1000,
        population_size: int = 100,
        convergence_tolerance: float = 1e-6
    ):
        """
        Initialize geometry optimizer
        
        Args:
            algorithm: Optimization algorithm ("nsga2", "moead", "bayesian", "gradient")
            max_iterations: Maximum number of iterations
            population_size: Population size for evolutionary algorithms
            convergence_tolerance: Convergence tolerance
        """
        self.algorithm = algorithm
        self.max_iterations = max_iterations
        self.population_size = population_size
        self.convergence_tolerance = convergence_tolerance
        
        # Optimization state
        self.current_iteration = 0
        self.convergence_history = []
        self.best_solution = None
        
        # KEC parameter bounds (typical ranges)
        self.kec_bounds = {
            "mean_curvature_um": (0.001, 0.1),
            "gaussian_curvature_um2": (0.0001, 0.01),
            "curvature_anisotropy": (0.0, 1.0),
            "structural_entropy": (1.0, 8.0),
            "pore_entropy": (1.0, 8.0),
            "connectivity_entropy": (1.0, 6.0),
            "entropy_uniformity": (0.0, 1.0),
            "structural_coherence": (0.0, 1.0),
            "pore_coherence": (0.0, 1.0),
            "spatial_coherence": (0.0, 1.0),
            "coherence_consistency": (0.0, 1.0)
        }
        
        logger.info(f"Geometry Optimizer initialized with algorithm: {algorithm}")
    
    async def optimize_kec_parameters(
        self,
        initial_geometry: np.ndarray,
        target_kec: Dict[str, float],
        constraints: List[OptimizationConstraint],
        objectives: List[OptimizationObjective]
    ) -> OptimizationResult:
        """
        Optimize KEC parameters for given geometry
        
        Args:
            initial_geometry: Initial geometry as numpy array
            target_kec: Target KEC parameter values
            constraints: List of optimization constraints
            objectives: List of optimization objectives
            
        Returns:
            OptimizationResult with optimal parameters
        """
        start_time = time.time()
        self.current_iteration = 0
        self.convergence_history = []
        
        try:
            logger.info(f"Starting KEC parameter optimization with {len(objectives)} objectives")
            
            if self.algorithm == "nsga2" and PYMOO_AVAILABLE:
                result = await self._optimize_nsga2(target_kec, constraints, objectives)
            elif self.algorithm == "moead" and PYMOO_AVAILABLE:
                result = await self._optimize_moead(target_kec, constraints, objectives)
            elif self.algorithm == "bayesian" and OPTUNA_AVAILABLE:
                result = await self._optimize_bayesian(target_kec, constraints, objectives)
            elif self.algorithm == "gradient" and SCIPY_AVAILABLE:
                result = await self._optimize_gradient(target_kec, constraints, objectives)
            else:
                # Fallback to simple optimization
                result = await self._optimize_simple(target_kec, constraints, objectives)
            
            result.execution_time = time.time() - start_time
            result.convergence_history = self.convergence_history
            
            logger.info(f"Optimization completed in {result.execution_time:.2f}s with {result.iterations} iterations")
            return result
            
        except Exception as e:
            logger.error(f"Optimization failed: {e}")
            return OptimizationResult(
                success=False,
                optimal_parameters={},
                objective_values={},
                iterations=self.current_iteration,
                execution_time=time.time() - start_time,
                convergence_history=self.convergence_history,
                message=str(e)
            )
    
    async def multi_objective_optimize(
        self,
        objectives: List[OptimizationObjective],
        constraints: List[OptimizationConstraint],
        pareto_points: int = 100
    ) -> ParetoFront:
        """
        Multi-objective optimization to generate Pareto front
        
        Args:
            objectives: List of objectives to optimize
            constraints: List of constraints
            pareto_points: Number of Pareto points to generate
            
        Returns:
            ParetoFront with optimal solutions
        """
        try:
            logger.info(f"Starting multi-objective optimization for {len(objectives)} objectives")
            
            if not PYMOO_AVAILABLE:
                logger.warning("PyMOO not available, using simplified multi-objective optimization")
                return await self._simplified_multi_objective(objectives, constraints, pareto_points)
            
            # Create PyMOO problem
            problem = KECOptimizationProblem(objectives, constraints, self.kec_bounds)
            
            # Configure algorithm
            if self.algorithm == "nsga2":
                algorithm = NSGA2(pop_size=self.population_size)
            elif self.algorithm == "moead":
                algorithm = MOEAD(pop_size=self.population_size)
            else:
                algorithm = NSGA2(pop_size=self.population_size)
            
            # Run optimization
            res = pymoo_minimize(
                problem,
                algorithm,
                ("n_gen", self.max_iterations),
                verbose=False
            )
            
            # Convert results to Pareto front
            pareto_front = self._convert_to_pareto_front(res, objectives)
            
            logger.info(f"Multi-objective optimization completed with {len(pareto_front.points)} Pareto points")
            return pareto_front
            
        except Exception as e:
            logger.error(f"Multi-objective optimization failed: {e}")
            return ParetoFront(
                points=[],
                hypervolume=0.0,
                spread=0.0,
                convergence_metric=0.0
            )
    
    async def _optimize_nsga2(
        self,
        target_kec: Dict[str, float],
        constraints: List[OptimizationConstraint],
        objectives: List[OptimizationObjective]
    ) -> OptimizationResult:
        """Optimize using NSGA-II algorithm"""
        if not PYMOO_AVAILABLE:
            raise ImportError("PyMOO not available for NSGA-II optimization")
        
        # Create problem
        problem = KECOptimizationProblem(objectives, constraints, self.kec_bounds)
        
        # Configure NSGA-II
        algorithm = NSGA2(pop_size=self.population_size)
        
        # Run optimization
        res = pymoo_minimize(
            problem,
            algorithm,
            ("n_gen", self.max_iterations),
            verbose=False
        )
        
        # Get best solution
        best_idx = np.argmin(res.F[:, 0])  # Minimize first objective
        best_params = self._decode_parameters(res.X[best_idx])
        best_objectives = res.F[best_idx]
        
        return OptimizationResult(
            success=True,
            optimal_parameters=best_params,
            objective_values={obj.name: best_objectives[i] for i, obj in enumerate(objectives)},
            iterations=self.max_iterations,
            execution_time=0.0,  # Will be set by caller
            convergence_history=self.convergence_history,
            message="NSGA-II optimization completed"
        )
    
    async def _optimize_moead(
        self,
        target_kec: Dict[str, float],
        constraints: List[OptimizationConstraint],
        objectives: List[OptimizationObjective]
    ) -> OptimizationResult:
        """Optimize using MOEA/D algorithm"""
        if not PYMOO_AVAILABLE:
            raise ImportError("PyMOO not available for MOEA/D optimization")
        
        # Create problem
        problem = KECOptimizationProblem(objectives, constraints, self.kec_bounds)
        
        # Configure MOEA/D
        algorithm = MOEAD(pop_size=self.population_size)
        
        # Run optimization
        res = pymoo_minimize(
            problem,
            algorithm,
            ("n_gen", self.max_iterations),
            verbose=False
        )
        
        # Get best solution
        best_idx = np.argmin(res.F[:, 0])
        best_params = self._decode_parameters(res.X[best_idx])
        best_objectives = res.F[best_idx]
        
        return OptimizationResult(
            success=True,
            optimal_parameters=best_params,
            objective_values={obj.name: best_objectives[i] for i, obj in enumerate(objectives)},
            iterations=self.max_iterations,
            execution_time=0.0,
            convergence_history=self.convergence_history,
            message="MOEA/D optimization completed"
        )
    
    async def _optimize_bayesian(
        self,
        target_kec: Dict[str, float],
        constraints: List[OptimizationConstraint],
        objectives: List[OptimizationObjective]
    ) -> OptimizationResult:
        """Optimize using Bayesian optimization (Optuna)"""
        if not OPTUNA_AVAILABLE:
            raise ImportError("Optuna not available for Bayesian optimization")
        
        def objective(trial):
            # Sample parameters
            params = {}
            for param_name, (lower, upper) in self.kec_bounds.items():
                params[param_name] = trial.suggest_float(param_name, lower, upper)
            
            # Calculate objective value
            total_objective = 0.0
            for i, obj in enumerate(objectives):
                if param_name in target_kec:
                    error = abs(params[param_name] - target_kec[param_name]) / target_kec[param_name]
                    if obj.minimize:
                        total_objective += obj.weight * error
                    else:
                        total_objective += obj.weight * (1.0 - error)
            
            return total_objective
        
        # Create study
        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=self.max_iterations)
        
        # Get best parameters
        best_params = study.best_params
        best_value = study.best_value
        
        return OptimizationResult(
            success=True,
            optimal_parameters=best_params,
            objective_values={"total": best_value},
            iterations=self.max_iterations,
            execution_time=0.0,
            convergence_history=self.convergence_history,
            message="Bayesian optimization completed"
        )
    
    async def _optimize_gradient(
        self,
        target_kec: Dict[str, float],
        constraints: List[OptimizationConstraint],
        objectives: List[OptimizationObjective]
    ) -> OptimizationResult:
        """Optimize using gradient-based methods"""
        if not SCIPY_AVAILABLE:
            raise ImportError("SciPy not available for gradient optimization")
        
        def objective_function(x):
            # Decode parameters
            params = self._decode_parameters(x)
            
            # Calculate total objective
            total_objective = 0.0
            for i, obj in enumerate(objectives):
                if obj.name in target_kec:
                    error = abs(params[obj.name] - target_kec[obj.name]) / target_kec[obj.name]
                    if obj.minimize:
                        total_objective += obj.weight * error
                    else:
                        total_objective += obj.weight * (1.0 - error)
            
            return total_objective
        
        # Set up bounds
        bounds = []
        for param_name in self.kec_bounds:
            bounds.append(self.kec_bounds[param_name])
        
        # Initial guess
        x0 = np.array([(lower + upper) / 2 for lower, upper in bounds])
        
        # Run optimization
        result = minimize(
            objective_function,
            x0,
            method='L-BFGS-B',
            bounds=bounds,
            options={'maxiter': self.max_iterations}
        )
        
        # Decode result
        optimal_params = self._decode_parameters(result.x)
        
        return OptimizationResult(
            success=result.success,
            optimal_parameters=optimal_params,
            objective_values={"total": result.fun},
            iterations=result.nit,
            execution_time=0.0,
            convergence_history=self.convergence_history,
            message=result.message
        )
    
    async def _optimize_simple(
        self,
        target_kec: Dict[str, float],
        constraints: List[OptimizationConstraint],
        objectives: List[OptimizationObjective]
    ) -> OptimizationResult:
        """Simple optimization fallback"""
        logger.warning("Using simple optimization fallback")
        
        # Simple parameter adjustment
        optimal_params = {}
        for param_name, target_value in target_kec.items():
            if param_name in self.kec_bounds:
                lower, upper = self.kec_bounds[param_name]
                # Clamp to bounds
                optimal_params[param_name] = max(lower, min(upper, target_value))
            else:
                optimal_params[param_name] = target_value
        
        return OptimizationResult(
            success=True,
            optimal_parameters=optimal_params,
            objective_values={obj.name: 0.0 for obj in objectives} if objectives else {},
            iterations=1,
            execution_time=0.0,
            convergence_history=self.convergence_history,
            message="Simple optimization completed"
        )
    
    async def _simplified_multi_objective(
        self,
        objectives: List[OptimizationObjective],
        constraints: List[OptimizationConstraint],
        pareto_points: int
    ) -> ParetoFront:
        """Simplified multi-objective optimization"""
        points = []
        
        # Generate random Pareto points
        for i in range(pareto_points):
            params = {}
            for param_name, (lower, upper) in self.kec_bounds.items():
                params[param_name] = np.random.uniform(lower, upper)
            
            # Calculate objectives
            obj_values = {}
            for obj in objectives:
                if obj.name in params:
                    obj_values[obj.name] = params[obj.name]
                else:
                    obj_values[obj.name] = 0.0
            
            points.append(ParetoPoint(
                parameters=params,
                objectives=obj_values,
                rank=0,
                crowding_distance=1.0
            ))
        
        return ParetoFront(
            points=points,
            hypervolume=1.0,
            spread=1.0,
            convergence_metric=1.0
        )
    
    def _decode_parameters(self, encoded_params: np.ndarray) -> Dict[str, float]:
        """Decode encoded parameters to dictionary"""
        params = {}
        param_names = list(self.kec_bounds.keys())
        
        for i, param_name in enumerate(param_names):
            if i < len(encoded_params):
                params[param_name] = float(encoded_params[i])
            else:
                lower, upper = self.kec_bounds[param_name]
                params[param_name] = (lower + upper) / 2
        
        return params
    
    def _convert_to_pareto_front(
        self,
        optimization_result,
        objectives: List[OptimizationObjective]
    ) -> ParetoFront:
        """Convert PyMOO result to Pareto front"""
        points = []
        
        for i in range(len(optimization_result.X)):
            params = self._decode_parameters(optimization_result.X[i])
            obj_values = {obj.name: float(optimization_result.F[i, j]) for j, obj in enumerate(objectives)}
            
            points.append(ParetoPoint(
                parameters=params,
                objectives=obj_values,
                rank=0,  # Would need to calculate actual rank
                crowding_distance=1.0  # Would need to calculate actual crowding distance
            ))
        
        return ParetoFront(
            points=points,
            hypervolume=1.0,  # Would need to calculate actual hypervolume
            spread=1.0,  # Would need to calculate actual spread
            convergence_metric=1.0  # Would need to calculate actual convergence
        )


class KECOptimizationProblem(Problem):
    """PyMOO problem for KEC optimization"""
    
    def __init__(
        self,
        objectives: List[OptimizationObjective],
        constraints: List[OptimizationConstraint],
        bounds: Dict[str, Tuple[float, float]]
    ):
        self.objectives = objectives
        self.constraints = constraints
        self.bounds = bounds
        
        # Set up problem dimensions
        n_var = len(bounds)
        n_obj = len(objectives)
        n_constr = len([c for c in constraints if c.constraint_type == "nonlinear"])
        
        # Define bounds
        xl = np.array([bounds[param][0] for param in bounds.keys()])
        xu = np.array([bounds[param][1] for param in bounds.keys()])
        
        super().__init__(
            n_var=n_var,
            n_obj=n_obj,
            n_constr=n_constr,
            xl=xl,
            xu=xu
        )
    
    def _evaluate(self, x, out, *args, **kwargs):
        """Evaluate objectives and constraints"""
        n_individuals = x.shape[0]
        n_objectives = len(self.objectives)
        
        # Initialize output arrays
        f = np.zeros((n_individuals, n_objectives))
        g = np.zeros((n_individuals, len(self.constraints)))
        
        for i in range(n_individuals):
            # Decode parameters
            params = {}
            param_names = list(self.bounds.keys())
            for j, param_name in enumerate(param_names):
                params[param_name] = x[i, j]
            
            # Calculate objectives
            for j, obj in enumerate(self.objectives):
                if obj.name in params:
                    f[i, j] = params[obj.name]
                else:
                    f[i, j] = 0.0
            
            # Calculate constraints
            for j, constraint in enumerate(self.constraints):
                if constraint.constraint_type == "nonlinear" and constraint.function:
                    g[i, j] = constraint.function(params)
                else:
                    g[i, j] = 0.0
        
        out["F"] = f
        out["G"] = g


# Singleton instance
_geometry_optimizer: Optional[GeometryOptimizer] = None


def get_geometry_optimizer() -> GeometryOptimizer:
    """Get or create singleton geometry optimizer"""
    global _geometry_optimizer
    if _geometry_optimizer is None:
        _geometry_optimizer = GeometryOptimizer()
    return _geometry_optimizer
