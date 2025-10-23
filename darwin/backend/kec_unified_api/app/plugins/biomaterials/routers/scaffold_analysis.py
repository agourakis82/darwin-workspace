"""
Scaffold Analysis Router - Quick analysis endpoint for microCT integration
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import logging

from ..plugin import get_current_plugin

logger = logging.getLogger(__name__)

router = APIRouter()


class ScaffoldMetrics(BaseModel):
    """MicroCT scaffold metrics input"""
    sample_id: str = Field(..., description="Sample identifier")
    porosity: float = Field(..., ge=0, le=1, description="Porosity (0-1)")
    pore_size_um: float = Field(..., gt=0, description="Mean pore size in micrometers")
    pore_size_std_um: Optional[float] = Field(None, description="Std dev of pore size")
    connectivity: float = Field(..., ge=0, le=1, description="Connectivity (0-1)")
    surface_area_mm2: float = Field(..., gt=0, description="Surface area in mm²")
    pore_count: Optional[int] = Field(None, description="Number of pores")
    strut_thickness_um: Optional[float] = Field(None, description="Strut thickness in μm")
    material: str = Field(..., description="Material (PCL, PLA, PLGA, etc)")
    application: str = Field(..., description="Application (bone, cartilage, etc)")
    compressive_modulus_mpa: Optional[float] = Field(None, description="Compressive modulus")


class ScaffoldAnalysisResult(BaseModel):
    """Analysis results"""
    sample_id: str
    quality_score: float = Field(..., description="Overall quality score (0-1)")
    porosity_score: float
    pore_size_score: float
    connectivity_score: float
    surface_area_score: float
    mechanical_score: Optional[float] = None
    recommendations: List[str]
    strengths: List[str]
    weaknesses: List[str]
    percolation: Dict[str, Dict[str, int | bool]] = Field(default_factory=dict)
    gnn_metadata: Dict[str, float] = Field(default_factory=dict)


@router.post("/analyze/scaffold", response_model=ScaffoldAnalysisResult)
async def analyze_scaffold(metrics: ScaffoldMetrics) -> ScaffoldAnalysisResult:
    """
    Analyze scaffold quality based on microCT metrics

    This is a simplified analysis endpoint for quick integration.
    For full pipeline analysis, use the complete microCT workflow.
    """
    logger.info(f"Analyzing scaffold: {metrics.sample_id}")

    scoring_engine = get_current_plugin().scaffold_scoring if get_current_plugin() else None

    # Score individual metrics (0-1 scale)
    scores = {}
    recommendations = []
    strengths = []
    weaknesses = []

    # 1. Porosity scoring (optimal range varies by application)
    if metrics.application == "bone_regeneration":
        optimal_porosity = 0.70  # 70% is generally good for bone
        porosity_diff = abs(metrics.porosity - optimal_porosity)
        scores["porosity"] = max(0, 1 - (porosity_diff / 0.3))

        if metrics.porosity < 0.60:
            weaknesses.append("Porosity too low - may limit cell infiltration")
            recommendations.append("Increase porosity to 65-75% for better vascularization")
        elif metrics.porosity > 0.80:
            weaknesses.append("Porosity too high - may compromise mechanical strength")
            recommendations.append("Reduce porosity to 65-75% for better mechanical properties")
        else:
            strengths.append(f"Good porosity ({metrics.porosity*100:.1f}%) for bone regeneration")

    elif metrics.application == "cartilage":
        optimal_porosity = 0.65
        porosity_diff = abs(metrics.porosity - optimal_porosity)
        scores["porosity"] = max(0, 1 - (porosity_diff / 0.3))

        if metrics.porosity < 0.55:
            weaknesses.append("Porosity too low for cartilage application")
        elif metrics.porosity > 0.75:
            weaknesses.append("Porosity too high for cartilage application")
        else:
            strengths.append(f"Good porosity ({metrics.porosity*100:.1f}%) for cartilage")

    else:  # General case
        scores["porosity"] = min(1.0, metrics.porosity / 0.75)

    # 2. Pore size scoring (optimal: 300-500μm for bone)
    if metrics.application == "bone_regeneration":
        if 300 <= metrics.pore_size_um <= 500:
            scores["pore_size"] = 1.0
            strengths.append(f"Optimal pore size ({metrics.pore_size_um:.0f}μm) for bone regeneration")
        elif 200 <= metrics.pore_size_um < 300:
            scores["pore_size"] = 0.7
            recommendations.append("Consider increasing pore size to 300-500μm for better vascularization")
        elif 500 < metrics.pore_size_um <= 700:
            scores["pore_size"] = 0.7
            recommendations.append("Pore size is adequate but could be reduced to 300-500μm for better mechanical support")
        else:
            scores["pore_size"] = 0.4
            weaknesses.append(f"Pore size ({metrics.pore_size_um:.0f}μm) outside optimal range")
            recommendations.append("Adjust pore size to 300-500μm for bone regeneration")

    elif metrics.application == "cartilage":
        if 100 <= metrics.pore_size_um <= 300:
            scores["pore_size"] = 1.0
            strengths.append(f"Good pore size ({metrics.pore_size_um:.0f}μm) for cartilage")
        else:
            scores["pore_size"] = 0.6
            recommendations.append("Optimize pore size to 100-300μm for cartilage application")

    else:
        scores["pore_size"] = min(1.0, metrics.pore_size_um / 400)

    # 3. Connectivity scoring (higher is better)
    scores["connectivity"] = metrics.connectivity

    if metrics.connectivity >= 0.85:
        strengths.append(f"Excellent connectivity ({metrics.connectivity*100:.1f}%)")
    elif metrics.connectivity >= 0.70:
        strengths.append(f"Good connectivity ({metrics.connectivity*100:.1f}%)")
    else:
        weaknesses.append(f"Low connectivity ({metrics.connectivity*100:.1f}%)")
        recommendations.append("Increase pore interconnectivity for better cell migration and nutrient transport")

    # 4. Surface area scoring (normalized)
    # Higher surface area is generally better for cell attachment
    if metrics.surface_area_mm2 >= 150:
        scores["surface_area"] = 1.0
        strengths.append(f"High surface area ({metrics.surface_area_mm2:.1f}mm²) for cell attachment")
    elif metrics.surface_area_mm2 >= 100:
        scores["surface_area"] = 0.8
    else:
        scores["surface_area"] = 0.6
        recommendations.append("Consider designs with higher surface area for better cell attachment")

    # 5. Mechanical properties (if available)
    mechanical_score = None
    if metrics.compressive_modulus_mpa is not None:
        if metrics.application == "bone_regeneration":
            # Cancellous bone: ~10-300 MPa
            if 10 <= metrics.compressive_modulus_mpa <= 50:
                mechanical_score = 1.0
                strengths.append(f"Modulus ({metrics.compressive_modulus_mpa:.1f}MPa) matches cancellous bone")
            elif 50 < metrics.compressive_modulus_mpa <= 100:
                mechanical_score = 0.9
                strengths.append(f"Good modulus ({metrics.compressive_modulus_mpa:.1f}MPa) for bone")
            elif metrics.compressive_modulus_mpa < 10:
                mechanical_score = 0.5
                weaknesses.append("Modulus too low - may not provide adequate mechanical support")
            else:
                mechanical_score = 0.7
        elif metrics.application == "cartilage":
            # Cartilage: ~0.5-10 MPa
            if 0.5 <= metrics.compressive_modulus_mpa <= 10:
                mechanical_score = 1.0
                strengths.append(f"Modulus ({metrics.compressive_modulus_mpa:.1f}MPa) matches cartilage")
            else:
                mechanical_score = 0.6

    # Calculate overall quality score
    score_list = [scores["porosity"], scores["pore_size"], scores["connectivity"], scores["surface_area"]]
    if mechanical_score is not None:
        score_list.append(mechanical_score)

    quality_score = sum(score_list) / len(score_list)

    # Add overall recommendations
    if quality_score >= 0.85:
        recommendations.insert(0, "Excellent scaffold design - proceed with biological validation")
    elif quality_score >= 0.70:
        recommendations.insert(0, "Good scaffold design - minor optimizations recommended")
    elif quality_score >= 0.50:
        recommendations.insert(0, "Moderate scaffold design - significant improvements possible")
    else:
        recommendations.insert(0, "Scaffold design needs major improvements")

    # Pore size distribution check
    if metrics.pore_size_std_um is not None:
        cv = (metrics.pore_size_std_um / metrics.pore_size_um) * 100  # Coefficient of variation
        if cv > 30:
            weaknesses.append(f"High pore size variability (CV={cv:.1f}%)")
            recommendations.append("Improve printing parameters to reduce pore size variation")
        elif cv < 15:
            strengths.append(f"Low pore size variability (CV={cv:.1f}%) - uniform structure")

    result = ScaffoldAnalysisResult(
        sample_id=metrics.sample_id,
        quality_score=quality_score,
        porosity_score=scores["porosity"],
        pore_size_score=scores["pore_size"],
        connectivity_score=scores["connectivity"],
        surface_area_score=scores["surface_area"],
        mechanical_score=mechanical_score,
        recommendations=recommendations[:5],  # Top 5
        strengths=strengths,
        weaknesses=weaknesses,
    )

    if scoring_engine:
        try:
            report = await scoring_engine.evaluate(metrics.sample_id)
            result.percolation = report.percolation
            result.gnn_metadata = {k: float(v) for k, v in report.gnn.get("metadata", {}).items() if isinstance(v, (int, float))}
            result.quality_score = float((result.quality_score + report.quality_score) / 2.0)
        except FileNotFoundError:
            logger.warning("No processed volume for scaffold %s; returning heuristic-only analysis", metrics.sample_id)

    logger.info(f"Analysis complete for {metrics.sample_id}: quality={quality_score:.2f}")

    return result


@router.get("/analyze/health")
async def scaffold_analysis_health():
    """Health check for scaffold analysis endpoint"""
    return {
        "status": "healthy",
        "endpoint": "scaffold_analysis",
        "features": [
            "microct_metrics_analysis",
            "quality_scoring",
            "application_specific_recommendations",
            "mechanical_property_evaluation"
        ]
    }
