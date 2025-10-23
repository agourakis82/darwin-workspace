"""
Physics Plugin Router

API endpoints for physics analysis including classical mechanics,
thermodynamics, and quantum mechanics.
"""

import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime

from .core.physics_core import PhysicsCoreService, PhysicsAnalysis
from .services.classical_mechanics import Position, Velocity, Force, ForceType, Mass
from .services.thermodynamics import ThermodynamicState, ThermodynamicProcess
from .services.quantum_mechanics import QuantumSystem

logger = logging.getLogger(__name__)

# Initialize router
physics_router = APIRouter(prefix="/physics", tags=["Physics"])

# Initialize core service
physics_core = PhysicsCoreService()

# Pydantic models for request/response
class PhysicsAnalysisRequest(BaseModel):
    """Request model for physics analysis"""
    system_description: str = Field(..., description="Description of the physical system")
    analysis_types: List[str] = Field(
        default=["classical", "thermodynamics", "quantum"],
        description="Types of analysis to perform"
    )
    parameters: Optional[Dict[str, Any]] = Field(
        default=None,
        description="System parameters"
    )

class ClassicalMechanicsRequest(BaseModel):
    """Request model for classical mechanics analysis"""
    initial_position: Dict[str, float] = Field(..., description="Initial position (x, y, z)")
    initial_velocity: Dict[str, float] = Field(..., description="Initial velocity (vx, vy, vz)")
    forces: List[Dict[str, Any]] = Field(..., description="List of forces")
    mass: float = Field(..., description="Mass of the object")
    time_span: float = Field(default=10.0, description="Time to simulate")
    time_step: float = Field(default=0.01, description="Time step")

class ThermodynamicsRequest(BaseModel):
    """Request model for thermodynamics analysis"""
    initial_state: Dict[str, float] = Field(..., description="Initial thermodynamic state")
    process_type: str = Field(..., description="Type of thermodynamic process")
    process_parameter: float = Field(..., description="Process parameter")
    mass: float = Field(default=1.0, description="Mass of substance")
    substance: str = Field(default="air", description="Substance type")

class QuantumMechanicsRequest(BaseModel):
    """Request model for quantum mechanics analysis"""
    system_type: str = Field(..., description="Type of quantum system")
    parameters: Dict[str, Any] = Field(..., description="System parameters")

class HeatTransferRequest(BaseModel):
    """Request model for heat transfer analysis"""
    geometry: str = Field(..., description="Geometry type")
    dimensions: Dict[str, float] = Field(..., description="Geometry dimensions")
    temperatures: Dict[str, float] = Field(..., description="Temperature boundary conditions")
    material: str = Field(..., description="Material properties")
    flow_velocity: float = Field(default=0.0, description="Fluid flow velocity")
    fluid_properties: Optional[Dict[str, float]] = Field(default=None, description="Fluid properties")

class CarnotCycleRequest(BaseModel):
    """Request model for Carnot cycle analysis"""
    hot_temperature: float = Field(..., description="Hot reservoir temperature (K)")
    cold_temperature: float = Field(..., description="Cold reservoir temperature (K)")
    heat_input: float = Field(..., description="Heat input to the cycle (J)")

# API Endpoints

@physics_router.post("/analyze", response_model=Dict[str, Any])
async def analyze_physical_system(request: PhysicsAnalysisRequest):
    """
    Perform comprehensive physics analysis of a system
    
    This endpoint analyzes physical systems using multiple approaches:
    - Classical mechanics (motion, forces, energy)
    - Thermodynamics (heat transfer, entropy, cycles)
    - Quantum mechanics (wave functions, energy levels, entanglement)
    """
    try:
        analysis = physics_core.analyze_physical_system(
            system_description=request.system_description,
            analysis_types=request.analysis_types,
            parameters=request.parameters
        )
        
        # Generate summary
        summary = physics_core.generate_physics_summary(analysis)
        
        return {
            "success": True,
            "analysis": summary,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in physics analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/classical/analyze", response_model=Dict[str, Any])
async def analyze_classical_motion(request: ClassicalMechanicsRequest):
    """
    Analyze classical mechanics motion
    
    Analyzes motion under given forces including trajectory,
    energy analysis, and force analysis.
    """
    try:
        # Convert request to objects
        initial_position = Position(
            request.initial_position["x"],
            request.initial_position["y"],
            request.initial_position["z"]
        )
        
        initial_velocity = Velocity(
            request.initial_velocity["vx"],
            request.initial_velocity["vy"],
            request.initial_velocity["vz"]
        )
        
        forces = []
        for force_data in request.forces:
            force = Force(
                force_data["fx"],
                force_data["fy"],
                force_data["fz"],
                ForceType(force_data["force_type"])
            )
            forces.append(force)
        
        mass = Mass(request.mass)
        
        analysis = physics_core.analyze_classical_motion(
            initial_position=initial_position,
            initial_velocity=initial_velocity,
            forces=forces,
            mass=mass,
            time_span=request.time_span,
            time_step=request.time_step
        )
        
        return {
            "success": True,
            "motion_analysis": {
                "motion_type": analysis.motion_type.value,
                "trajectory": [
                    {
                        "x": pos.x,
                        "y": pos.y,
                        "z": pos.z,
                        "timestamp": pos.timestamp
                    }
                    for pos in analysis.trajectory
                ],
                "velocity_profile": [
                    {
                        "vx": vel.vx,
                        "vy": vel.vy,
                        "vz": vel.vz,
                        "timestamp": vel.timestamp
                    }
                    for vel in analysis.velocity_profile
                ],
                "acceleration_profile": [
                    {
                        "ax": accel.ax,
                        "ay": accel.ay,
                        "az": accel.az,
                        "timestamp": accel.timestamp
                    }
                    for accel in analysis.acceleration_profile
                ],
                "energy_analysis": analysis.energy_analysis,
                "force_analysis": analysis.force_analysis,
                "kinematic_equations": analysis.kinematic_equations,
                "conservation_laws": analysis.conservation_laws
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in classical mechanics analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/classical/projectile", response_model=Dict[str, Any])
async def calculate_projectile_motion(
    initial_velocity: float,
    launch_angle: float,
    initial_height: float = 0.0,
    time_span: float = 10.0
):
    """
    Calculate projectile motion
    
    Calculates the trajectory of a projectile under gravity.
    """
    try:
        analysis = physics_core.classical_mechanics.calculate_projectile_motion(
            initial_velocity=initial_velocity,
            launch_angle=launch_angle,
            initial_height=initial_height,
            time_span=time_span
        )
        
        return {
            "success": True,
            "projectile_analysis": {
                "motion_type": analysis.motion_type.value,
                "trajectory": [
                    {
                        "x": pos.x,
                        "y": pos.y,
                        "z": pos.z,
                        "timestamp": pos.timestamp
                    }
                    for pos in analysis.trajectory
                ],
                "energy_analysis": analysis.energy_analysis,
                "kinematic_equations": analysis.kinematic_equations
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in projectile motion calculation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/classical/circular", response_model=Dict[str, Any])
async def calculate_circular_motion(
    radius: float,
    angular_velocity: float,
    center_x: float = 0.0,
    center_y: float = 0.0,
    center_z: float = 0.0,
    time_span: float = 10.0
):
    """
    Calculate circular motion
    
    Calculates the motion of an object in circular path.
    """
    try:
        analysis = physics_core.classical_mechanics.calculate_circular_motion(
            radius=radius,
            angular_velocity=angular_velocity,
            center=(center_x, center_y, center_z),
            time_span=time_span
        )
        
        return {
            "success": True,
            "circular_motion_analysis": {
                "motion_type": analysis.motion_type.value,
                "trajectory": [
                    {
                        "x": pos.x,
                        "y": pos.y,
                        "z": pos.z,
                        "timestamp": pos.timestamp
                    }
                    for pos in analysis.trajectory
                ],
                "energy_analysis": analysis.energy_analysis,
                "force_analysis": analysis.force_analysis
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in circular motion calculation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/classical/harmonic", response_model=Dict[str, Any])
async def calculate_harmonic_motion(
    amplitude: float,
    frequency: float,
    phase: float = 0.0,
    time_span: float = 10.0
):
    """
    Calculate simple harmonic motion
    
    Calculates the motion of a simple harmonic oscillator.
    """
    try:
        analysis = physics_core.classical_mechanics.calculate_harmonic_motion(
            amplitude=amplitude,
            frequency=frequency,
            phase=phase,
            time_span=time_span
        )
        
        return {
            "success": True,
            "harmonic_motion_analysis": {
                "motion_type": analysis.motion_type.value,
                "trajectory": [
                    {
                        "x": pos.x,
                        "y": pos.y,
                        "z": pos.z,
                        "timestamp": pos.timestamp
                    }
                    for pos in analysis.trajectory
                ],
                "energy_analysis": analysis.energy_analysis,
                "kinematic_equations": analysis.kinematic_equations
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in harmonic motion calculation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/thermodynamics/process", response_model=Dict[str, Any])
async def analyze_thermodynamic_process(request: ThermodynamicsRequest):
    """
    Analyze thermodynamic process
    
    Analyzes thermodynamic processes including work, heat transfer,
    and efficiency calculations.
    """
    try:
        # Convert request to objects
        initial_state = ThermodynamicState(
            temperature=request.initial_state["temperature"],
            pressure=request.initial_state["pressure"],
            volume=request.initial_state["volume"],
            internal_energy=request.initial_state.get("internal_energy", 1000.0),
            enthalpy=request.initial_state.get("enthalpy", 1400.0),
            entropy=request.initial_state.get("entropy", 5.0),
            mass=request.mass,
            specific_volume=request.initial_state.get("specific_volume", 0.001),
            density=request.initial_state.get("density", 1000.0)
        )
        
        process_type = ThermodynamicProcess(request.process_type)
        
        analysis = physics_core.analyze_thermodynamic_process(
            initial_state=initial_state,
            process_type=process_type,
            process_parameter=request.process_parameter,
            mass=request.mass,
            substance=request.substance
        )
        
        return {
            "success": True,
            "thermodynamic_process": {
                "process_type": analysis.process_type.value,
                "initial_state": {
                    "temperature": analysis.initial_state.temperature,
                    "pressure": analysis.initial_state.pressure,
                    "volume": analysis.initial_state.volume,
                    "internal_energy": analysis.initial_state.internal_energy,
                    "enthalpy": analysis.initial_state.enthalpy,
                    "entropy": analysis.initial_state.entropy
                },
                "final_state": {
                    "temperature": analysis.final_state.temperature,
                    "pressure": analysis.final_state.pressure,
                    "volume": analysis.final_state.volume,
                    "internal_energy": analysis.final_state.internal_energy,
                    "enthalpy": analysis.final_state.enthalpy,
                    "entropy": analysis.final_state.entropy
                },
                "work_done": analysis.work_done,
                "heat_transfer": analysis.heat_transfer,
                "efficiency": analysis.efficiency,
                "irreversibility": analysis.irreversibility
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in thermodynamic process analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/thermodynamics/heat-transfer", response_model=Dict[str, Any])
async def analyze_heat_transfer(request: HeatTransferRequest):
    """
    Analyze heat transfer
    
    Analyzes heat transfer by conduction, convection, and radiation.
    """
    try:
        analysis = physics_core.thermodynamics.analyze_heat_transfer(
            geometry=request.geometry,
            dimensions=request.dimensions,
            temperatures=request.temperatures,
            material=request.material,
            flow_velocity=request.flow_velocity,
            fluid_properties=request.fluid_properties
        )
        
        return {
            "success": True,
            "heat_transfer_analysis": {
                "heat_transfer_rate": analysis.heat_transfer_rate,
                "temperature_distribution": analysis.temperature_distribution,
                "thermal_resistance": analysis.thermal_resistance,
                "nusselt_number": analysis.nusselt_number,
                "reynolds_number": analysis.reynolds_number,
                "prandtl_number": analysis.prandtl_number,
                "heat_transfer_coefficient": analysis.heat_transfer_coefficient,
                "mode": analysis.mode.value
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in heat transfer analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/thermodynamics/carnot-cycle", response_model=Dict[str, Any])
async def create_carnot_cycle(request: CarnotCycleRequest):
    """
    Create and analyze Carnot cycle
    
    Creates a Carnot heat engine cycle and analyzes its efficiency.
    """
    try:
        analysis = physics_core.thermodynamics.create_carnot_cycle(
            hot_temperature=request.hot_temperature,
            cold_temperature=request.cold_temperature,
            heat_input=request.heat_input
        )
        
        return {
            "success": True,
            "carnot_cycle": {
                "cycle_type": analysis.cycle_type,
                "net_work": analysis.net_work,
                "net_heat_input": analysis.net_heat_input,
                "thermal_efficiency": analysis.thermal_efficiency,
                "coefficient_of_performance": analysis.coefficient_of_performance,
                "entropy_generation": analysis.entropy_generation,
                "processes": [
                    {
                        "process_type": process.process_type.value,
                        "work_done": process.work_done,
                        "heat_transfer": process.heat_transfer,
                        "efficiency": process.efficiency,
                        "irreversibility": process.irreversibility
                    }
                    for process in analysis.processes
                ]
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in Carnot cycle analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/quantum/analyze", response_model=Dict[str, Any])
async def analyze_quantum_system(request: QuantumMechanicsRequest):
    """
    Analyze quantum mechanical system
    
    Analyzes quantum systems including energy levels, wave functions,
    and quantum measurements.
    """
    try:
        analysis = physics_core.analyze_quantum_system(
            system_type=request.system_type,
            parameters=request.parameters
        )
        
        return {
            "success": True,
            "quantum_analysis": {
                "system_type": analysis.system_type.value,
                "energy_levels": analysis.energy_levels,
                "wave_functions": [
                    {
                        "coefficients": [complex(c).real for c in wf.coefficients],
                        "basis_states": wf.basis_states,
                        "normalization": wf.normalization,
                        "energy": wf.energy,
                        "quantum_numbers": wf.quantum_numbers
                    }
                    for wf in analysis.wave_functions
                ],
                "operators": {
                    name: {
                        "name": op.name,
                        "eigenvalues": op.eigenvalues,
                        "hermitian": op.hermitian
                    }
                    for name, op in analysis.operators.items()
                },
                "measurements": [
                    {
                        "outcome": measurement.outcome,
                        "probability": measurement.probability,
                        "expectation_value": measurement.expectation_value,
                        "uncertainty": measurement.uncertainty
                    }
                    for measurement in analysis.measurements
                ],
                "entanglement_entropy": analysis.entanglement_entropy,
                "coherence_time": analysis.coherence_time,
                "decoherence_rate": analysis.decoherence_rate
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in quantum mechanics analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/quantum/particle-in-box", response_model=Dict[str, Any])
async def analyze_particle_in_box(
    box_length: float,
    mass: float = None,
    n_levels: int = 5
):
    """
    Analyze particle in a box quantum system
    
    Analyzes the quantum mechanical particle in a box system.
    """
    try:
        analysis = physics_core.quantum_mechanics.analyze_particle_in_box(
            box_length=box_length,
            mass=mass,
            n_levels=n_levels
        )
        
        return {
            "success": True,
            "particle_in_box_analysis": {
                "system_type": analysis.system_type.value,
                "energy_levels": analysis.energy_levels,
                "wave_functions": [
                    {
                        "quantum_number": wf.quantum_numbers["n"],
                        "energy": wf.energy,
                        "normalization": wf.normalization
                    }
                    for wf in analysis.wave_functions
                ],
                "operators": list(analysis.operators.keys()),
                "entanglement_entropy": analysis.entanglement_entropy
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in particle in box analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/quantum/harmonic-oscillator", response_model=Dict[str, Any])
async def analyze_harmonic_oscillator(
    frequency: float,
    mass: float = None,
    n_levels: int = 5
):
    """
    Analyze quantum harmonic oscillator
    
    Analyzes the quantum mechanical harmonic oscillator system.
    """
    try:
        analysis = physics_core.quantum_mechanics.analyze_harmonic_oscillator(
            frequency=frequency,
            mass=mass,
            n_levels=n_levels
        )
        
        return {
            "success": True,
            "harmonic_oscillator_analysis": {
                "system_type": analysis.system_type.value,
                "energy_levels": analysis.energy_levels,
                "wave_functions": [
                    {
                        "quantum_number": wf.quantum_numbers["n"],
                        "energy": wf.energy,
                        "normalization": wf.normalization
                    }
                    for wf in analysis.wave_functions
                ],
                "operators": list(analysis.operators.keys()),
                "coherence_time": analysis.coherence_time
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in harmonic oscillator analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/quantum/hydrogen-atom", response_model=Dict[str, Any])
async def analyze_hydrogen_atom(
    n_levels: int = 3,
    l_levels: int = 3
):
    """
    Analyze hydrogen atom quantum system
    
    Analyzes the quantum mechanical hydrogen atom system.
    """
    try:
        analysis = physics_core.quantum_mechanics.analyze_hydrogen_atom(
            n_levels=n_levels,
            l_levels=l_levels
        )
        
        return {
            "success": True,
            "hydrogen_atom_analysis": {
                "system_type": analysis.system_type.value,
                "energy_levels": analysis.energy_levels,
                "wave_functions": [
                    {
                        "quantum_numbers": wf.quantum_numbers,
                        "energy": wf.energy,
                        "normalization": wf.normalization
                    }
                    for wf in analysis.wave_functions
                ],
                "operators": list(analysis.operators.keys()),
                "coherence_time": analysis.coherence_time
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in hydrogen atom analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/quantum/spin-system", response_model=Dict[str, Any])
async def analyze_spin_system(
    spin: float = 0.5,
    magnetic_field: float = 1.0
):
    """
    Analyze quantum spin system
    
    Analyzes the quantum mechanical spin system.
    """
    try:
        analysis = physics_core.quantum_mechanics.analyze_spin_system(
            spin=spin,
            magnetic_field=magnetic_field
        )
        
        return {
            "success": True,
            "spin_system_analysis": {
                "system_type": analysis.system_type.value,
                "energy_levels": analysis.energy_levels,
                "wave_functions": [
                    {
                        "quantum_numbers": wf.quantum_numbers,
                        "energy": wf.energy,
                        "normalization": wf.normalization
                    }
                    for wf in analysis.wave_functions
                ],
                "operators": list(analysis.operators.keys()),
                "coherence_time": analysis.coherence_time
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in spin system analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.post("/quantum/entangled-system", response_model=Dict[str, Any])
async def analyze_entangled_system(
    system_type: str = "bell_state",
    parameters: Dict[str, Any] = None
):
    """
    Analyze entangled quantum system
    
    Analyzes entangled quantum systems including Bell states.
    """
    try:
        analysis = physics_core.quantum_mechanics.analyze_entangled_system(
            system_type=system_type,
            parameters=parameters or {}
        )
        
        return {
            "success": True,
            "entangled_system_analysis": {
                "system_type": analysis.system_type.value,
                "energy_levels": analysis.energy_levels,
                "wave_functions": [
                    {
                        "coefficients": [complex(c).real for c in wf.coefficients],
                        "basis_states": wf.basis_states,
                        "normalization": wf.normalization,
                        "energy": wf.energy,
                        "quantum_numbers": wf.quantum_numbers
                    }
                    for wf in analysis.wave_functions
                ],
                "operators": list(analysis.operators.keys()),
                "entanglement_entropy": analysis.entanglement_entropy,
                "coherence_time": analysis.coherence_time
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in entangled system analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.get("/constants", response_model=Dict[str, Any])
async def get_physics_constants():
    """
    Get physics constants
    
    Returns physical constants from classical mechanics, thermodynamics,
    and quantum mechanics.
    """
    try:
        constants = physics_core.get_physics_constants()
        
        return {
            "success": True,
            "constants": constants,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting physics constants: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.get("/systems", response_model=Dict[str, Any])
async def get_available_systems():
    """
    Get available physical systems
    
    Returns information about available systems for analysis in each
    physics domain.
    """
    try:
        systems = physics_core.get_available_systems()
        
        return {
            "success": True,
            "systems": systems,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting available systems: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@physics_router.get("/status", response_model=Dict[str, Any])
async def get_physics_plugin_status():
    """
    Get physics plugin status and capabilities
    
    Returns information about the plugin's status, available services,
    and current capabilities.
    """
    try:
        status = {
            "plugin_name": "Physics",
            "version": "1.0.0",
            "status": "active",
            "services": {
                "classical_mechanics": {
                    "available": True,
                    "description": "Analyze classical motion, forces, and energy"
                },
                "thermodynamics": {
                    "available": True,
                    "description": "Analyze heat transfer, entropy, and thermodynamic cycles"
                },
                "quantum_mechanics": {
                    "available": True,
                    "description": "Analyze quantum systems, wave functions, and measurements"
                }
            },
            "capabilities": [
                "Classical motion analysis",
                "Projectile motion calculations",
                "Circular and harmonic motion",
                "Thermodynamic process analysis",
                "Heat transfer calculations",
                "Carnot cycle analysis",
                "Quantum system analysis",
                "Particle in a box",
                "Harmonic oscillator",
                "Hydrogen atom",
                "Spin systems",
                "Entangled systems",
                "Cross-physics insights"
            ],
            "supported_analysis_types": [
                "classical",
                "thermodynamics",
                "quantum"
            ],
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "status": status
        }
        
    except Exception as e:
        logger.error(f"Error getting plugin status: {e}")
        raise HTTPException(status_code=500, detail=str(e))



