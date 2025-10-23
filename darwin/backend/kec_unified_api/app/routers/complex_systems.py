#!/usr/bin/env python3
"""
FastAPI endpoints for Complex Systems Analysis modules
Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from heliobiology.complex_systems.network_analysis import NetworkAnalyzer, NetworkNode
from heliobiology.complex_systems.information_metrics import InformationMetricsAnalyzer
from heliobiology.complex_systems.phase_space_analysis import PhaseSpaceAnalyzer
from heliobiology.complex_systems.catastrophe_detection import CatastropheDetector
from heliobiology.complex_systems.stochastic_models import StochasticPBPK
from heliobiology.complex_systems.fractal_analysis import FractalAnalyzer
from heliobiology.complex_systems.renormalization_analysis import RenormalizationAnalyzer
from heliobiology.complex_systems.maxent_estimation import MaxEntEstimator
from heliobiology.complex_systems.abm_simple import SimplePBPKABM

router = APIRouter(prefix="/complex-systems", tags=["Complex Systems"])

# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class NetworkAnalysisRequest(BaseModel):
    drug_name: str
    genes: List[str]
    environments: List[str]

class PhaseSpaceRequest(BaseModel):
    clearance: float
    temperature: float
    altitude: float
    time_points: int = 100

class CatastropheRequest(BaseModel):
    drug_name: str
    baseline_cl: float
    scenarios: List[Dict[str, float]]

class StochasticRequest(BaseModel):
    clearance: float
    vd: float
    dose: float
    noise_level: float = 0.1
    num_paths: int = 100

class FractalRequest(BaseModel):
    time_series: List[float]

class RenormalizationRequest(BaseModel):
    weight_kg: float
    age_years: float
    clearance_adult: float

class MaxEntRequest(BaseModel):
    mean: float
    std: float
    parameter_name: str = "clearance"

# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/network/analyze")
async def analyze_network(request: NetworkAnalysisRequest):
    """
    Analyze drug-gene-environment network
    
    Returns centrality measures, communities, and key players
    """
    try:
        analyzer = NetworkAnalyzer()
        
        # Build network
        drug_node = NetworkNode(id=f"drug_{request.drug_name}", type="drug", properties={"name": request.drug_name})
        analyzer.add_node(drug_node)
        
        for gene in request.genes:
            gene_node = NetworkNode(id=f"gene_{gene}", type="gene", properties={"name": gene})
            analyzer.add_node(gene_node)
            analyzer.add_edge(drug_node.id, gene_node.id, weight=1.0, interaction_type="inhibits")
        
        for env in request.environments:
            env_node = NetworkNode(id=f"env_{env}", type="environment", properties={"name": env})
            analyzer.add_node(env_node)
            analyzer.add_edge(env_node.id, drug_node.id, weight=0.5, interaction_type="modulates")
        
        # Analyze
        centrality = analyzer.compute_centrality()
        communities = analyzer.detect_communities()
        
        return {
            "centrality": centrality,
            "communities": communities,
            "num_nodes": len(analyzer.graph.nodes),
            "num_edges": len(analyzer.graph.edges)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/information/entropy")
async def calculate_entropy(data: Dict[str, List[float]]):
    """
    Calculate Shannon entropy and mutual information
    """
    try:
        analyzer = InformationMetricsAnalyzer(data)
        
        results = {}
        for param, values in data.items():
            entropy = analyzer.shannon_entropy(param)
            results[param] = {"entropy": entropy}
        
        # Mutual information for pairs
        params = list(data.keys())
        if len(params) >= 2:
            mi = analyzer.mutual_information(params[0], params[1])
            results["mutual_information"] = {f"{params[0]}_{params[1]}": mi}
        
        return results
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/phase-space/trajectory")
async def compute_trajectory(request: PhaseSpaceRequest):
    """
    Compute phase space trajectory and Lyapunov exponents
    """
    try:
        analyzer = PhaseSpaceAnalyzer()
        
        # Simulate trajectory
        trajectory = analyzer.simulate_trajectory(
            clearance=request.clearance,
            temperature=request.temperature,
            altitude=request.altitude,
            t_end=24.0,
            num_points=request.time_points
        )
        
        # Compute Lyapunov exponents
        state_vars = trajectory[[col for col in trajectory.columns if col != "time"]].values
        lyapunov = analyzer.lyapunov_exponents(state_vars)
        
        return {
            "trajectory": trajectory.to_dict("records"),
            "lyapunov_exponents": lyapunov.tolist(),
            "stability": "stable" if max(lyapunov) < 0 else "unstable"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/catastrophe/detect")
async def detect_catastrophe(request: CatastropheRequest):
    """
    Detect catastrophic shifts and clinical danger zones
    """
    try:
        detector = CatastropheDetector()
        
        # Scan scenarios
        results = []
        for scenario in request.scenarios:
            danger_score, is_danger, warnings = detector.detect_catastrophic_shift(
                drug_name=request.drug_name,
                baseline_cl=request.baseline_cl,
                **scenario
            )
            
            results.append({
                "scenario": scenario,
                "danger_score": danger_score,
                "is_danger": is_danger,
                "warnings": warnings
            })
        
        return {"scenarios": results}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stochastic/simulate")
async def simulate_stochastic(request: StochasticRequest):
    """
    Run stochastic PBPK simulation (SDEs, Monte Carlo)
    """
    try:
        model = StochasticPBPK(
            clearance=request.clearance,
            vd=request.vd,
            noise_level=request.noise_level
        )
        
        # Simulate multiple paths
        paths = model.monte_carlo_ensemble(
            dose=request.dose,
            num_simulations=request.num_paths,
            t_end=24.0
        )
        
        return {
            "mean_path": paths["mean"].tolist(),
            "std_path": paths["std"].tolist(),
            "p5": paths["p5"].tolist(),
            "p95": paths["p95"].tolist(),
            "time": paths["time"].tolist()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/fractal/analyze")
async def analyze_fractal(request: FractalRequest):
    """
    Calculate Hurst exponent, DFA, and power-law scaling
    """
    try:
        analyzer = FractalAnalyzer()
        
        hurst = analyzer.hurst_exponent(request.time_series)
        dfa_alpha, fluctuations = analyzer.detrended_fluctuation_analysis(request.time_series)
        power_law = analyzer.power_law_fit(request.time_series)
        
        return {
            "hurst_exponent": hurst,
            "interpretation": analyzer.interpret_hurst(hurst),
            "dfa_alpha": dfa_alpha,
            "power_law_exponent": power_law["exponent"],
            "power_law_r2": power_law["r_squared"]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/renormalization/scale")
async def renormalization_scaling(request: RenormalizationRequest):
    """
    Apply renormalization group scaling (allometric, pediatric)
    """
    try:
        analyzer = RenormalizationAnalyzer()
        
        # Allometric scaling
        cl_scaled = analyzer.allometric_scaling(
            param_adult=request.clearance_adult,
            weight_adult=70.0,
            weight_target=request.weight_kg,
            exponent=0.75  # Standard allometric exponent for CL
        )
        
        # Pediatric maturation
        maturation_factor = analyzer.pediatric_maturation(request.age_years)
        cl_pediatric = cl_scaled * maturation_factor
        
        return {
            "clearance_allometric": cl_scaled,
            "maturation_factor": maturation_factor,
            "clearance_pediatric": cl_pediatric,
            "weight_kg": request.weight_kg,
            "age_years": request.age_years
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/maxent/estimate")
async def maxent_estimation(request: MaxEntRequest):
    """
    Maximum entropy parameter estimation from moments
    """
    try:
        estimator = MaxEntEstimator()
        
        # Estimate distribution
        support, distribution = estimator.from_moments(
            mean=request.mean,
            std=request.std,
            param_name=request.parameter_name
        )
        
        # Uncertainty quantification
        ci = estimator.uncertainty_quantification(support, distribution, alpha=0.05)
        
        return {
            "mean": request.mean,
            "std": request.std,
            "support": support.tolist(),
            "distribution": distribution.tolist(),
            "confidence_interval_95": ci,
            "entropy": estimator.shannon_entropy(distribution)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/abm/simulate")
async def simulate_abm(num_drug_molecules: int = 500, num_enzyme_agents: int = 50, time_hours: float = 10.0):
    """
    Run agent-based model for emergent behaviors
    """
    try:
        model = SimplePBPKABM(
            num_drug_molecules=num_drug_molecules,
            num_enzyme_agents=num_enzyme_agents,
            space_size=100.0
        )
        
        # Run simulation
        history = model.run(time_hours=time_hours, dt=0.1)
        
        # Analyze spatial patterns
        hotspots, coldspots = model.analyze_spatial_patterns()
        
        return {
            "total_time_hours": time_hours,
            "final_drug_count": len(model.drug_molecules),
            "clearance_percent": 100 * (1 - len(model.drug_molecules) / num_drug_molecules),
            "num_hotspots": len(hotspots),
            "num_coldspots": len(coldspots),
            "history": history
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "modules": [
            "network_analysis",
            "information_metrics",
            "phase_space",
            "catastrophe_detection",
            "stochastic_models",
            "fractal_analysis",
            "renormalization",
            "maxent_estimation",
            "agent_based_model"
        ]
    }








