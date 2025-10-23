"""
KEC Validation API Router
Provides REST API endpoints for KEC (Curvatura, Entropia, Coerência) validation

Features:
- MicroCT validation endpoints
- KEC scaffolds validation endpoints
- CFD validation endpoints
- PBPK validation endpoints
- Statistical analysis endpoints
- Sensitivity analysis endpoints
"""

import logging
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Body, Query
from pydantic import BaseModel, Field

from ..validation.microct_validation import get_microct_validator, MicroCTData
from ..validation.kec_scaffolds_validation import get_kec_scaffold_validator, KECScaffoldData
from ..validation.cfd_scaffolds_validation import get_cfd_scaffold_validator, CFDSimulationData
from ..validation.pbpk_scaffolds_validation import get_pbpk_scaffold_validator, PBPKScaffoldData
from ..validation.statistical_metrics import calculate_comprehensive_metrics
from ..validation.sensitivity_analysis import get_sensitivity_analyzer
from ..validation.simulator_benchmarks import get_simulator_benchmarks

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/kec-validation", tags=["KEC Validation"])


# Pydantic models for request/response
class MicroCTValidationRequest(BaseModel):
    """Request model for MicroCT validation"""
    sample_id: str = Field(..., description="Sample identifier")
    material_type: str = Field(..., description="Material type (e.g., PCL, PLGA)")
    voxel_size_um: float = Field(..., description="Voxel size in micrometers")
    image_dimensions: List[int] = Field(..., description="Image dimensions [x, y, z]")
    bit_depth: int = Field(..., description="Bit depth of images")
    threshold_method: str = Field(..., description="Threshold method used")
    porosity_percent: float = Field(..., description="Porosity percentage")
    connectivity_percent: float = Field(..., description="Connectivity percentage")
    tortuosity_mean: float = Field(..., description="Mean tortuosity")
    aspect_ratio_mean: float = Field(..., description="Mean aspect ratio")
    sphericity_mean: float = Field(..., description="Mean sphericity")
    surface_area_mm2: float = Field(..., description="Surface area in mm²")
    
    # KEC Parameters
    mean_curvature_um: float = Field(..., description="Mean curvature (μm⁻¹)")
    gaussian_curvature_um2: float = Field(..., description="Gaussian curvature (μm⁻²)")
    curvature_anisotropy: float = Field(..., description="Curvature anisotropy")
    structural_entropy: float = Field(..., description="Structural entropy (bits)")
    pore_entropy: float = Field(..., description="Pore entropy (bits)")
    connectivity_entropy: float = Field(..., description="Connectivity entropy (bits)")
    entropy_uniformity: float = Field(..., description="Entropy uniformity (0-1)")
    structural_coherence: float = Field(..., description="Structural coherence (0-1)")
    pore_coherence: float = Field(..., description="Pore coherence (0-1)")
    spatial_coherence: float = Field(..., description="Spatial coherence (0-1)")
    coherence_consistency: float = Field(..., description="Coherence consistency (0-1)")


class KECScaffoldValidationRequest(BaseModel):
    """Request model for KEC scaffold validation"""
    sample_id: str = Field(..., description="Sample identifier")
    material_type: str = Field(..., description="Material type")
    
    # KEC Parameters
    mean_curvature_um: float = Field(..., description="Mean curvature (μm⁻¹)")
    gaussian_curvature_um2: float = Field(..., description="Gaussian curvature (μm⁻²)")
    curvature_anisotropy: float = Field(..., description="Curvature anisotropy")
    structural_entropy: float = Field(..., description="Structural entropy (bits)")
    pore_entropy: float = Field(..., description="Pore entropy (bits)")
    connectivity_entropy: float = Field(..., description="Connectivity entropy (bits)")
    entropy_uniformity: float = Field(..., description="Entropy uniformity (0-1)")
    structural_coherence: float = Field(..., description="Structural coherence (0-1)")
    pore_coherence: float = Field(..., description="Pore coherence (0-1)")
    spatial_coherence: float = Field(..., description="Spatial coherence (0-1)")
    coherence_consistency: float = Field(..., description="Coherence consistency (0-1)")
    
    # Mechanical Properties
    youngs_modulus_mpa: Optional[float] = Field(None, description="Young's modulus (MPa)")
    compressive_strength_mpa: Optional[float] = Field(None, description="Compressive strength (MPa)")
    tensile_strength_mpa: Optional[float] = Field(None, description="Tensile strength (MPa)")
    flexural_modulus_mpa: Optional[float] = Field(None, description="Flexural modulus (MPa)")
    
    # Degradation Properties
    degradation_rate_percent_day: Optional[float] = Field(None, description="Degradation rate (%/day)")
    mass_loss_50_percent_days: Optional[float] = Field(None, description="Time to 50% mass loss (days)")
    molecular_weight_retention_percent: Optional[float] = Field(None, description="Molecular weight retention (%)")
    
    # Biocompatibility
    cell_viability_percent: Optional[float] = Field(None, description="Cell viability (%)")
    cell_adhesion_percent: Optional[float] = Field(None, description="Cell adhesion (%)")
    cell_proliferation_rate: Optional[float] = Field(None, description="Cell proliferation rate")
    inflammatory_response_score: Optional[float] = Field(None, description="Inflammatory response score (0-10)")
    
    # Permeability
    water_permeability_m_s: Optional[float] = Field(None, description="Water permeability (m/s)")
    oxygen_permeability_m_s: Optional[float] = Field(None, description="Oxygen permeability (m/s)")
    nutrient_diffusion_coefficient_m2_s: Optional[float] = Field(None, description="Nutrient diffusion coefficient (m²/s)")
    
    # Angiogenesis
    angiogenesis_score: Optional[float] = Field(None, description="Angiogenesis score (0-10)")
    vessel_density_percent: Optional[float] = Field(None, description="Vessel density (%)")
    vessel_diameter_um: Optional[float] = Field(None, description="Average vessel diameter (μm)")


class CFDValidationRequest(BaseModel):
    """Request model for CFD validation"""
    simulation_id: str = Field(..., description="Simulation identifier")
    scaffold_id: str = Field(..., description="Scaffold identifier")
    material_type: str = Field(..., description="Material type")
    mesh_resolution: int = Field(..., description="Number of mesh cells")
    solver_type: str = Field(..., description="Solver type (OpenFOAM, ANSYS_Fluent, etc.)")
    fluid_density_kg_m3: float = Field(..., description="Fluid density (kg/m³)")
    fluid_viscosity_pa_s: float = Field(..., description="Fluid viscosity (Pa·s)")
    fluid_velocity_m_s: float = Field(..., description="Inlet velocity (m/s)")
    
    # Flow results
    average_velocity_m_s: Optional[float] = Field(None, description="Average velocity (m/s)")
    max_velocity_m_s: Optional[float] = Field(None, description="Maximum velocity (m/s)")
    pressure_gradient_pa_m: Optional[float] = Field(None, description="Pressure gradient (Pa/m)")
    
    # Mass transport results
    diffusion_coefficient_m2_s: Optional[float] = Field(None, description="Diffusion coefficient (m²/s)")
    mass_transfer_coefficient_m_s: Optional[float] = Field(None, description="Mass transfer coefficient (m/s)")
    
    # Permeability results
    permeability_m2: Optional[float] = Field(None, description="Permeability (m²)")
    darcy_permeability_m2: Optional[float] = Field(None, description="Darcy permeability (m²)")
    kozeny_carman_constant: Optional[float] = Field(None, description="Kozeny-Carman constant")
    
    # Tortuosity results
    tortuosity_factor: Optional[float] = Field(None, description="Tortuosity factor")
    effective_diffusivity_m2_s: Optional[float] = Field(None, description="Effective diffusivity (m²/s)")
    
    # KEC correlation results
    curvature_flow_correlation: Optional[float] = Field(None, description="Curvature-flow correlation")
    entropy_flow_correlation: Optional[float] = Field(None, description="Entropy-flow correlation")
    coherence_flow_correlation: Optional[float] = Field(None, description="Coherence-flow correlation")


class PBPKValidationRequest(BaseModel):
    """Request model for PBPK validation"""
    simulation_id: str = Field(..., description="Simulation identifier")
    scaffold_id: str = Field(..., description="Scaffold identifier")
    drug_id: str = Field(..., description="Drug identifier")
    material_type: str = Field(..., description="Material type")
    drug_name: str = Field(..., description="Drug name")
    molecular_weight_da: float = Field(..., description="Molecular weight (Da)")
    log_p: float = Field(..., description="Log partition coefficient")
    solubility_mg_ml: float = Field(..., description="Solubility (mg/mL)")
    porosity_percent: float = Field(..., description="Scaffold porosity (%)")
    pore_size_um: float = Field(..., description="Average pore size (μm)")
    surface_area_m2_g: float = Field(..., description="Surface area (m²/g)")
    
    # KEC parameters
    mean_curvature_um: float = Field(..., description="Mean curvature (μm⁻¹)")
    structural_entropy: float = Field(..., description="Structural entropy (bits)")
    structural_coherence: float = Field(..., description="Structural coherence (0-1)")
    
    # Dosing parameters
    dose_mg: float = Field(..., description="Drug dose (mg)")
    administration_route: str = Field(..., description="Administration route")
    release_mechanism: str = Field(..., description="Release mechanism")
    
    # Drug release results
    cumulative_release_percent: Optional[List[float]] = Field(None, description="Cumulative release (%)")
    release_time_h: Optional[List[float]] = Field(None, description="Release time (h)")
    release_rate_mg_h: Optional[List[float]] = Field(None, description="Release rate (mg/h)")
    
    # Drug distribution results
    drug_concentration_mg_g: Optional[List[float]] = Field(None, description="Drug concentration (mg/g)")
    distribution_depth_mm: Optional[List[float]] = Field(None, description="Distribution depth (mm)")
    distribution_time_h: Optional[List[float]] = Field(None, description="Distribution time (h)")
    
    # Clearance results
    clearance_rate_ml_h: Optional[float] = Field(None, description="Clearance rate (mL/h)")
    half_life_h: Optional[float] = Field(None, description="Half-life (h)")
    bioavailability_percent: Optional[float] = Field(None, description="Bioavailability (%)")
    
    # Drug-scaffold interaction results
    binding_affinity_m: Optional[float] = Field(None, description="Binding affinity (M)")
    binding_capacity_mg_g: Optional[float] = Field(None, description="Binding capacity (mg/g)")
    interaction_energy_kj_mol: Optional[float] = Field(None, description="Interaction energy (kJ/mol)")
    
    # KEC correlation results
    curvature_release_correlation: Optional[float] = Field(None, description="Curvature-release correlation")
    entropy_release_correlation: Optional[float] = Field(None, description="Entropy-release correlation")
    coherence_release_correlation: Optional[float] = Field(None, description="Coherence-release correlation")


class ValidationResponse(BaseModel):
    """Response model for validation results"""
    success: bool = Field(..., description="Success status")
    message: str = Field(..., description="Response message")
    data: Optional[Dict[str, Any]] = Field(None, description="Validation results")
    error: Optional[Dict[str, Any]] = Field(None, description="Error details")


# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check for KEC validation service"""
    return {
        "status": "healthy",
        "service": "KEC Validation API",
        "version": "1.0.0",
        "modules": {
            "microct_validation": "available",
            "kec_scaffolds_validation": "available",
            "cfd_validation": "available",
            "pbpk_validation": "available",
            "statistical_metrics": "available",
            "sensitivity_analysis": "available",
            "simulator_benchmarks": "available"
        }
    }


# MicroCT validation endpoints
@router.post("/microct/validate", response_model=ValidationResponse)
async def validate_microct(request: MicroCTValidationRequest):
    """
    Validate MicroCT analysis with KEC parameters
    
    Args:
        request: MicroCT validation request data
    
    Returns:
        Validation results with KEC analysis
    """
    try:
        validator = get_microct_validator()
        
        # Convert request to MicroCTData
        microct_data = MicroCTData(
            sample_id=request.sample_id,
            material_type=request.material_type,
            voxel_size_um=request.voxel_size_um,
            image_dimensions=tuple(request.image_dimensions),
            bit_depth=request.bit_depth,
            threshold_method=request.threshold_method,
            porosity_percent=request.porosity_percent,
            connectivity_percent=request.connectivity_percent,
            tortuosity_mean=request.tortuosity_mean,
            aspect_ratio_mean=request.aspect_ratio_mean,
            sphericity_mean=request.sphericity_mean,
            surface_area_mm2=request.surface_area_mm2,
            # KEC Parameters
            mean_curvature_um=request.mean_curvature_um,
            gaussian_curvature_um2=request.gaussian_curvature_um2,
            curvature_anisotropy=request.curvature_anisotropy,
            structural_entropy=request.structural_entropy,
            pore_entropy=request.pore_entropy,
            connectivity_entropy=request.connectivity_entropy,
            entropy_uniformity=request.entropy_uniformity,
            structural_coherence=request.structural_coherence,
            pore_coherence=request.pore_coherence,
            spatial_coherence=request.spatial_coherence,
            coherence_consistency=request.coherence_consistency
        )
        
        # Perform validation
        result = validator.validate_complete_analysis(request.sample_id, microct_data)
        
        return ValidationResponse(
            success=True,
            message="MicroCT validation completed successfully",
            data=result
        )
        
    except Exception as e:
        logger.error(f"MicroCT validation error: {e}")
        return ValidationResponse(
            success=False,
            message="MicroCT validation failed",
            error={"error": str(e)}
        )


# KEC scaffolds validation endpoints
@router.post("/scaffolds/validate", response_model=ValidationResponse)
async def validate_kec_scaffolds(request: KECScaffoldValidationRequest):
    """
    Validate KEC scaffold properties
    
    Args:
        request: KEC scaffold validation request data
    
    Returns:
        Validation results for scaffold properties
    """
    try:
        validator = get_kec_scaffold_validator()
        
        # Convert request to KECScaffoldData
        kec_data = KECScaffoldData(
            sample_id=request.sample_id,
            material_type=request.material_type,
            # KEC Parameters
            mean_curvature_um=request.mean_curvature_um,
            gaussian_curvature_um2=request.gaussian_curvature_um2,
            curvature_anisotropy=request.curvature_anisotropy,
            structural_entropy=request.structural_entropy,
            pore_entropy=request.pore_entropy,
            connectivity_entropy=request.connectivity_entropy,
            entropy_uniformity=request.entropy_uniformity,
            structural_coherence=request.structural_coherence,
            pore_coherence=request.pore_coherence,
            spatial_coherence=request.spatial_coherence,
            coherence_consistency=request.coherence_consistency,
            # Mechanical Properties
            youngs_modulus_mpa=request.youngs_modulus_mpa,
            compressive_strength_mpa=request.compressive_strength_mpa,
            tensile_strength_mpa=request.tensile_strength_mpa,
            flexural_modulus_mpa=request.flexural_modulus_mpa,
            # Degradation Properties
            degradation_rate_percent_day=request.degradation_rate_percent_day,
            mass_loss_50_percent_days=request.mass_loss_50_percent_days,
            molecular_weight_retention_percent=request.molecular_weight_retention_percent,
            # Biocompatibility
            cell_viability_percent=request.cell_viability_percent,
            cell_adhesion_percent=request.cell_adhesion_percent,
            cell_proliferation_rate=request.cell_proliferation_rate,
            inflammatory_response_score=request.inflammatory_response_score,
            # Permeability
            water_permeability_m_s=request.water_permeability_m_s,
            oxygen_permeability_m_s=request.oxygen_permeability_m_s,
            nutrient_diffusion_coefficient_m2_s=request.nutrient_diffusion_coefficient_m2_s,
            # Angiogenesis
            angiogenesis_score=request.angiogenesis_score,
            vessel_density_percent=request.vessel_density_percent,
            vessel_diameter_um=request.vessel_diameter_um
        )
        
        # Perform validation
        result = validator.validate_complete_kec_scaffold(request.sample_id, kec_data)
        
        return ValidationResponse(
            success=True,
            message="KEC scaffold validation completed successfully",
            data=result
        )
        
    except Exception as e:
        logger.error(f"KEC scaffold validation error: {e}")
        return ValidationResponse(
            success=False,
            message="KEC scaffold validation failed",
            error={"error": str(e)}
        )


# CFD validation endpoints
@router.post("/cfd/validate", response_model=ValidationResponse)
async def validate_cfd(request: CFDValidationRequest):
    """
    Validate CFD simulation results
    
    Args:
        request: CFD validation request data
    
    Returns:
        Validation results for CFD simulation
    """
    try:
        validator = get_cfd_scaffold_validator()
        
        # Convert request to CFDSimulationData
        cfd_data = CFDSimulationData(
            simulation_id=request.simulation_id,
            scaffold_id=request.scaffold_id,
            material_type=request.material_type,
            mesh_resolution=request.mesh_resolution,
            solver_type=request.solver_type,
            fluid_density_kg_m3=request.fluid_density_kg_m3,
            fluid_viscosity_pa_s=request.fluid_viscosity_pa_s,
            fluid_velocity_m_s=request.fluid_velocity_m_s,
            # Flow results
            average_velocity_m_s=request.average_velocity_m_s,
            max_velocity_m_s=request.max_velocity_m_s,
            pressure_gradient_pa_m=request.pressure_gradient_pa_m,
            # Mass transport results
            diffusion_coefficient_m2_s=request.diffusion_coefficient_m2_s,
            mass_transfer_coefficient_m_s=request.mass_transfer_coefficient_m_s,
            # Permeability results
            permeability_m2=request.permeability_m2,
            darcy_permeability_m2=request.darcy_permeability_m2,
            kozeny_carman_constant=request.kozeny_carman_constant,
            # Tortuosity results
            tortuosity_factor=request.tortuosity_factor,
            effective_diffusivity_m2_s=request.effective_diffusivity_m2_s,
            # KEC correlation results
            curvature_flow_correlation=request.curvature_flow_correlation,
            entropy_flow_correlation=request.entropy_flow_correlation,
            coherence_flow_correlation=request.coherence_flow_correlation
        )
        
        # Perform validation
        result = validator.validate_complete_cfd_simulation(request.simulation_id, cfd_data)
        
        return ValidationResponse(
            success=True,
            message="CFD validation completed successfully",
            data=result
        )
        
    except Exception as e:
        logger.error(f"CFD validation error: {e}")
        return ValidationResponse(
            success=False,
            message="CFD validation failed",
            error={"error": str(e)}
        )


# PBPK validation endpoints
@router.post("/pbpk/validate", response_model=ValidationResponse)
async def validate_pbpk(request: PBPKValidationRequest):
    """
    Validate PBPK modeling results
    
    Args:
        request: PBPK validation request data
    
    Returns:
        Validation results for PBPK modeling
    """
    try:
        validator = get_pbpk_scaffold_validator()
        
        # Convert request to PBPKScaffoldData
        pbpk_data = PBPKScaffoldData(
            simulation_id=request.simulation_id,
            scaffold_id=request.scaffold_id,
            drug_id=request.drug_id,
            material_type=request.material_type,
            drug_name=request.drug_name,
            molecular_weight_da=request.molecular_weight_da,
            log_p=request.log_p,
            solubility_mg_ml=request.solubility_mg_ml,
            porosity_percent=request.porosity_percent,
            pore_size_um=request.pore_size_um,
            surface_area_m2_g=request.surface_area_m2_g,
            # KEC parameters
            mean_curvature_um=request.mean_curvature_um,
            structural_entropy=request.structural_entropy,
            structural_coherence=request.structural_coherence,
            # Dosing parameters
            dose_mg=request.dose_mg,
            administration_route=request.administration_route,
            release_mechanism=request.release_mechanism,
            # Drug release results
            cumulative_release_percent=request.cumulative_release_percent,
            release_time_h=request.release_time_h,
            release_rate_mg_h=request.release_rate_mg_h,
            # Drug distribution results
            drug_concentration_mg_g=request.drug_concentration_mg_g,
            distribution_depth_mm=request.distribution_depth_mm,
            distribution_time_h=request.distribution_time_h,
            # Clearance results
            clearance_rate_ml_h=request.clearance_rate_ml_h,
            half_life_h=request.half_life_h,
            bioavailability_percent=request.bioavailability_percent,
            # Drug-scaffold interaction results
            binding_affinity_m=request.binding_affinity_m,
            binding_capacity_mg_g=request.binding_capacity_mg_g,
            interaction_energy_kj_mol=request.interaction_energy_kj_mol,
            # KEC correlation results
            curvature_release_correlation=request.curvature_release_correlation,
            entropy_release_correlation=request.entropy_release_correlation,
            coherence_release_correlation=request.coherence_release_correlation
        )
        
        # Perform validation
        result = validator.validate_complete_pbpk_scaffold(request.simulation_id, pbpk_data)
        
        return ValidationResponse(
            success=True,
            message="PBPK validation completed successfully",
            data=result
        )
        
    except Exception as e:
        logger.error(f"PBPK validation error: {e}")
        return ValidationResponse(
            success=False,
            message="PBPK validation failed",
            error={"error": str(e)}
        )


# Statistical analysis endpoints
@router.post("/statistical/analyze")
async def analyze_statistics(
    predicted: List[float] = Body(..., description="Predicted values"),
    observed: List[float] = Body(..., description="Observed values"),
    alpha: float = Body(0.05, description="Significance level")
):
    """
    Perform comprehensive statistical analysis
    
    Args:
        predicted: List of predicted values
        observed: List of observed values
        alpha: Significance level for statistical tests
    
    Returns:
        Comprehensive statistical metrics
    """
    try:
        metrics = calculate_comprehensive_metrics(predicted, observed, alpha)
        
        return ValidationResponse(
            success=True,
            message="Statistical analysis completed successfully",
            data={
                "metrics": {
                    "mean": metrics.mean,
                    "std": metrics.std,
                    "median": metrics.median,
                    "rmse": metrics.rmse,
                    "mae": metrics.mae,
                    "bias": metrics.bias,
                    "relative_error": metrics.relative_error,
                    "pearson_correlation": metrics.pearson_correlation,
                    "spearman_correlation": metrics.spearman_correlation,
                    "r_squared": metrics.r_squared,
                    "p_value": metrics.p_value,
                    "confidence_interval": metrics.confidence_interval,
                    "effect_size": metrics.effect_size,
                    "power": metrics.power
                }
            }
        )
        
    except Exception as e:
        logger.error(f"Statistical analysis error: {e}")
        return ValidationResponse(
            success=False,
            message="Statistical analysis failed",
            error={"error": str(e)}
        )


# Sensitivity analysis endpoints
@router.post("/sensitivity/analyze")
async def analyze_sensitivity(
    parameters: Dict[str, List[float]] = Body(..., description="Parameter values"),
    outputs: Dict[str, List[float]] = Body(..., description="Output values"),
    threshold: float = Body(0.5, description="Sensitivity threshold")
):
    """
    Perform sensitivity analysis
    
    Args:
        parameters: Dictionary with parameter names and values
        outputs: Dictionary with output names and values
        threshold: Sensitivity threshold for critical parameters
    
    Returns:
        Sensitivity analysis results
    """
    try:
        analyzer = get_sensitivity_analyzer()
        report = analyzer.generate_comprehensive_report(parameters, outputs, threshold)
        
        return ValidationResponse(
            success=True,
            message="Sensitivity analysis completed successfully",
            data=report
        )
        
    except Exception as e:
        logger.error(f"Sensitivity analysis error: {e}")
        return ValidationResponse(
            success=False,
            message="Sensitivity analysis failed",
            error={"error": str(e)}
        )


# Benchmark validation endpoints
@router.post("/benchmarks/validate")
async def validate_against_benchmarks(
    validation_type: str = Body(..., description="Type of validation (microct, scaffold, cfd, pbpk)"),
    metrics: Dict[str, Any] = Body(..., description="Validation metrics")
):
    """
    Validate against benchmark criteria
    
    Args:
        validation_type: Type of validation
        metrics: Validation metrics to check
    
    Returns:
        Benchmark validation results
    """
    try:
        benchmarks = get_simulator_benchmarks()
        results = benchmarks.validate_against_benchmarks(validation_type, metrics)
        
        return ValidationResponse(
            success=True,
            message="Benchmark validation completed successfully",
            data=results
        )
        
    except Exception as e:
        logger.error(f"Benchmark validation error: {e}")
        return ValidationResponse(
            success=False,
            message="Benchmark validation failed",
            error={"error": str(e)}
        )


# Get available reference datasets
@router.get("/datasets/reference")
async def get_reference_datasets():
    """
    Get available reference datasets for validation
    
    Returns:
        List of available reference datasets
    """
    try:
        microct_validator = get_microct_validator()
        kec_validator = get_kec_scaffold_validator()
        cfd_validator = get_cfd_scaffold_validator()
        pbpk_validator = get_pbpk_scaffold_validator()
        
        datasets = {
            "microct_datasets": list(microct_validator.reference_data.keys()),
            "kec_scaffold_datasets": list(kec_validator.reference_data.keys()),
            "cfd_datasets": list(cfd_validator.reference_data.keys()),
            "pbpk_datasets": list(pbpk_validator.reference_data.keys())
        }
        
        return ValidationResponse(
            success=True,
            message="Reference datasets retrieved successfully",
            data=datasets
        )
        
    except Exception as e:
        logger.error(f"Error retrieving reference datasets: {e}")
        return ValidationResponse(
            success=False,
            message="Failed to retrieve reference datasets",
            error={"error": str(e)}
        )


# Get validation summary
@router.get("/summary")
async def get_validation_summary():
    """
    Get summary of KEC validation system
    
    Returns:
        System summary and capabilities
    """
    try:
        benchmarks = get_simulator_benchmarks()
        summary = benchmarks.get_benchmark_summary()
        
        return ValidationResponse(
            success=True,
            message="Validation summary retrieved successfully",
            data={
                "system_info": {
                    "name": "KEC Validation System",
                    "version": "1.0.0",
                    "description": "Curvatura, Entropia e Coerência validation for biomedical scaffolds"
                },
                "capabilities": {
                    "microct_validation": "MicroCT analysis validation with KEC parameters",
                    "scaffold_validation": "Scaffold properties validation (mechanical, degradation, biocompatibility)",
                    "cfd_validation": "CFD simulation validation with KEC correlations",
                    "pbpk_validation": "PBPK modeling validation for drug release",
                    "statistical_analysis": "Comprehensive statistical metrics and significance testing",
                    "sensitivity_analysis": "Parameter sensitivity and uncertainty quantification",
                    "benchmark_validation": "Validation against established benchmarks"
                },
                "benchmark_summary": summary
            }
        )
        
    except Exception as e:
        logger.error(f"Error retrieving validation summary: {e}")
        return ValidationResponse(
            success=False,
            message="Failed to retrieve validation summary",
            error={"error": str(e)}
        )
