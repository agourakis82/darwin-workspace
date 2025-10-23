"""
Complex Systems Plugin - Dynamics Router
FastAPI endpoints for dynamical systems analysis
"""

import logging
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, Any, List, Optional
from ..services.dynamics import DynamicsService
from ..models.network_models import (
    DynamicalSystem, SystemDynamics, FractalAnalysis, ChaosAnalysis
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dynamics", tags=["Dynamical Systems"])

# Dependency injection
def get_dynamics_service() -> DynamicsService:
    return DynamicsService()


@router.post("/simulate", response_model=SystemDynamics)
async def simulate_dynamical_system(system: DynamicalSystem):
    """
    Simulate a dynamical system
    """
    try:
        service = get_dynamics_service()
        dynamics = service.simulate_dynamical_system(system)
        return dynamics
        
    except Exception as e:
        logger.error(f"Error simulating dynamical system: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Temporarily commented until Request models are defined
# @router.post("/fractal-analysis", response_model=FractalAnalysis)
# async def analyze_fractal_dimension(request: FractalAnalysisRequest):
#     """
#     Analyze fractal dimension of time series data
#     """
#     try:
#         if len(request.data) < 10:
#             raise HTTPException(
#                 status_code=400,
#                 detail="At least 10 data points are required for fractal analysis"
#             )
#         
#         service = get_dynamics_service()
#         fractal_analysis = service.analyze_fractal_dimension(request.data, request.analysis_method)
#         return fractal_analysis
#         
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error analyzing fractal dimension: {e}")
#         raise HTTPException(status_code=500, detail="Internal server error")


# Temporarily commented until Request models are defined
# @router.post("/chaos-detection", response_model=ChaosAnalysis)
# async def detect_chaos(request: ChaosDetectionRequest):
#     """
#     Detect chaos in time series data
#     """
#     try:
#         if len(request.data) < 50:
#             raise HTTPException(
#                 status_code=400,
#                 detail="At least 50 data points are required for chaos detection"
#             )
#         
#         service = get_dynamics_service()
#         chaos_analysis = service.detect_chaos(request.data, request.analysis_method)
#         return chaos_analysis
#         
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error detecting chaos: {e}")
#         raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/supported-systems")
async def get_supported_systems():
    """
    Get list of supported dynamical systems
    """
    return {
        "supported_systems": [
            {
                "name": "lorenz",
                "description": "Lorenz attractor - chaotic weather model",
                "parameters": ["sigma", "rho", "beta"],
                "dimensions": 3,
                "type": "continuous"
            },
            {
                "name": "rossler",
                "description": "Rössler attractor - simplified Lorenz system",
                "parameters": ["a", "b", "c"],
                "dimensions": 3,
                "type": "continuous"
            },
            {
                "name": "van_der_pol",
                "description": "Van der Pol oscillator - nonlinear oscillator",
                "parameters": ["mu"],
                "dimensions": 2,
                "type": "continuous"
            },
            {
                "name": "logistic_map",
                "description": "Logistic map - population dynamics",
                "parameters": ["r"],
                "dimensions": 1,
                "type": "discrete"
            },
            {
                "name": "henon_map",
                "description": "Hénon map - 2D discrete map",
                "parameters": ["a", "b"],
                "dimensions": 2,
                "type": "discrete"
            },
            {
                "name": "lotka_volterra",
                "description": "Lotka-Volterra - predator-prey dynamics",
                "parameters": ["alpha", "beta", "gamma", "delta"],
                "dimensions": 2,
                "type": "continuous"
            },
            {
                "name": "pendulum",
                "description": "Damped pendulum - mechanical oscillator",
                "parameters": ["g", "l", "b"],
                "dimensions": 2,
                "type": "continuous"
            },
            {
                "name": "brusselator",
                "description": "Brusselator - chemical reaction model",
                "parameters": ["a", "b"],
                "dimensions": 2,
                "type": "continuous"
            }
        ],
        "analysis_methods": {
            "fractal": ["box_counting", "correlation", "hurst"],
            "chaos": ["lyapunov", "correlation_dimension"]
        }
    }


@router.post("/bifurcation-analysis")
async def analyze_bifurcations(
    system_type: str,
    parameter_name: str,
    parameter_range: List[float],
    initial_conditions: Dict[str, float],
    other_parameters: Dict[str, float] = None
):
    """
    Analyze bifurcations in a dynamical system
    """
    try:
        if len(parameter_range) < 3:
            raise HTTPException(
                status_code=400,
                detail="At least 3 parameter values are required for bifurcation analysis"
            )
        
        if other_parameters is None:
            other_parameters = {}
        
        service = get_dynamics_service()
        
        # Create system for each parameter value
        bifurcation_data = []
        
        for param_value in parameter_range:
            # Create system with current parameter value
            parameters = other_parameters.copy()
            parameters[parameter_name] = param_value
            
            system = DynamicalSystem(
                name=f"{system_type} bifurcation",
                system_type=system_type,
                equations=[],  # Would be filled by system function
                parameters=parameters,
                initial_conditions=initial_conditions,
                time_span=(0, 100),
                time_step=0.01
            )
            
            # Simulate system
            dynamics = service.simulate_dynamical_system(system)
            
            # Extract key metrics
            if dynamics.time_series:
                first_var = list(dynamics.time_series.keys())[1]  # Skip 'time'
                data = dynamics.time_series[first_var]
                
                # Calculate statistics
                mean_val = sum(data) / len(data)
                std_val = (sum((x - mean_val)**2 for x in data) / len(data))**0.5
                max_val = max(data)
                min_val = min(data)
                
                bifurcation_data.append({
                    "parameter_value": param_value,
                    "mean": mean_val,
                    "std": std_val,
                    "max": max_val,
                    "min": min_val,
                    "is_chaotic": dynamics.attractor_type == "chaotic",
                    "equilibrium_points": len(dynamics.equilibrium_points)
                })
        
        return {
            "system_type": system_type,
            "parameter_name": parameter_name,
            "parameter_range": parameter_range,
            "bifurcation_data": bifurcation_data,
            "analysis_summary": {
                "total_points": len(bifurcation_data),
                "chaotic_regions": len([d for d in bifurcation_data if d["is_chaotic"]]),
                "parameter_range_analyzed": [min(parameter_range), max(parameter_range)]
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing bifurcations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/stability-analysis")
async def analyze_stability(
    system_type: str,
    parameters: Dict[str, float],
    initial_conditions: Dict[str, float]
):
    """
    Analyze stability of a dynamical system
    """
    try:
        service = get_dynamics_service()
        
        # Create system
        system = DynamicalSystem(
            name=f"{system_type} stability",
            system_type=system_type,
            equations=[],
            parameters=parameters,
            initial_conditions=initial_conditions,
            time_span=(0, 50),
            time_step=0.01
        )
        
        # Simulate system
        dynamics = service.simulate_dynamical_system(system)
        
        return {
            "system_type": system_type,
            "parameters": parameters,
            "initial_conditions": initial_conditions,
            "stability_analysis": dynamics.stability_analysis,
            "equilibrium_points": dynamics.equilibrium_points,
            "attractor_type": dynamics.attractor_type,
            "is_stable": dynamics.attractor_type in ["fixed_point", "periodic"]
        }
        
    except Exception as e:
        logger.error(f"Error analyzing stability: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/time-series-analysis")
async def analyze_time_series(
    data: List[float],
    analysis_types: List[str] = Query(default=["fractal", "chaos", "statistics"])
):
    """
    Comprehensive time series analysis
    """
    try:
        if len(data) < 10:
            raise HTTPException(
                status_code=400,
                detail="At least 10 data points are required"
            )
        
        service = get_dynamics_service()
        analysis_results = {}
        
        # Statistical analysis
        if "statistics" in analysis_types:
            analysis_results["statistics"] = {
                "mean": sum(data) / len(data),
                "std": (sum((x - sum(data)/len(data))**2 for x in data) / len(data))**0.5,
                "min": min(data),
                "max": max(data),
                "range": max(data) - min(data),
                "length": len(data)
            }
        
        # Fractal analysis
        if "fractal" in analysis_types:
            try:
                fractal_analysis = service.analyze_fractal_dimension(data, "box_counting")
                analysis_results["fractal"] = fractal_analysis.dict()
            except Exception as e:
                analysis_results["fractal"] = {"error": str(e)}
        
        # Chaos detection
        if "chaos" in analysis_types and len(data) >= 50:
            try:
                chaos_analysis = service.detect_chaos(data, "lyapunov")
                analysis_results["chaos"] = chaos_analysis.dict()
            except Exception as e:
                analysis_results["chaos"] = {"error": str(e)}
        
        return {
            "data_length": len(data),
            "analysis_types": analysis_types,
            "results": analysis_results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing time series: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/system-examples")
async def get_system_examples():
    """
    Get example dynamical systems with default parameters
    """
    return {
        "example_systems": [
            {
                "name": "Lorenz Attractor",
                "system_type": "lorenz",
                "description": "Classic chaotic attractor",
                "parameters": {"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
                "initial_conditions": {"x": 1.0, "y": 1.0, "z": 1.0},
                "time_span": [0, 50],
                "time_step": 0.01
            },
            {
                "name": "Rössler Attractor",
                "system_type": "rossler",
                "description": "Simplified chaotic system",
                "parameters": {"a": 0.2, "b": 0.2, "c": 5.7},
                "initial_conditions": {"x": 1.0, "y": 1.0, "z": 1.0},
                "time_span": [0, 100],
                "time_step": 0.01
            },
            {
                "name": "Logistic Map (Chaotic)",
                "system_type": "logistic_map",
                "description": "Discrete chaotic map",
                "parameters": {"r": 3.8},
                "initial_conditions": {"x": 0.5},
                "time_span": [0, 100],
                "time_step": 1.0
            },
            {
                "name": "Van der Pol Oscillator",
                "system_type": "van_der_pol",
                "description": "Nonlinear oscillator",
                "parameters": {"mu": 1.0},
                "initial_conditions": {"x": 1.0, "y": 0.0},
                "time_span": [0, 50],
                "time_step": 0.01
            },
            {
                "name": "Lotka-Volterra",
                "system_type": "lotka_volterra",
                "description": "Predator-prey dynamics",
                "parameters": {"alpha": 1.0, "beta": 0.1, "gamma": 1.5, "delta": 0.1},
                "initial_conditions": {"x": 10.0, "y": 5.0},
                "time_span": [0, 20],
                "time_step": 0.01
            }
        ]
    }
