"""
Physics Core Service

Main orchestration service for the Physics plugin, integrating
classical mechanics, thermodynamics, and quantum mechanics.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import json
from datetime import datetime

from ..services.classical_mechanics import (
    ClassicalMechanicsService, MotionAnalysis, Position, Velocity, Force, 
    ForceType, Mass, ThermodynamicProcess
)
from ..services.thermodynamics import (
    ThermodynamicsService, ThermodynamicState, ThermodynamicProcess as ThermoProcess,
    HeatTransferAnalysis, ThermodynamicCycle
)
from ..services.quantum_mechanics import (
    QuantumMechanicsService, QuantumSystemAnalysis, WaveFunction, QuantumOperator
)

logger = logging.getLogger(__name__)

@dataclass
class PhysicsAnalysis:
    """Comprehensive physics analysis"""
    analysis_id: str
    timestamp: datetime
    analysis_type: str
    classical_mechanics: Optional[MotionAnalysis] = None
    thermodynamics: Optional[ThermodynamicCycle] = None
    quantum_mechanics: Optional[QuantumSystemAnalysis] = None
    cross_physics_insights: List[str] = None
    physical_significance: float = 0.0
    recommendations: List[str] = None

class PhysicsCoreService:
    """Core service for physics analysis and calculations"""
    
    def __init__(self):
        self.classical_mechanics = ClassicalMechanicsService()
        self.thermodynamics = ThermodynamicsService()
        self.quantum_mechanics = QuantumMechanicsService()
        
    def analyze_physical_system(
        self,
        system_description: str,
        analysis_types: List[str] = None,
        parameters: Dict[str, Any] = None
    ) -> PhysicsAnalysis:
        """
        Perform comprehensive physics analysis of a system
        
        Args:
            system_description: Description of the physical system
            analysis_types: Types of analysis to perform (classical, thermodynamics, quantum)
            parameters: System parameters
            
        Returns:
            Comprehensive physics analysis
        """
        try:
            analysis_id = f"physics_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            analysis_types = analysis_types or ["classical", "thermodynamics", "quantum"]
            parameters = parameters or {}
            
            # Initialize analysis
            analysis = PhysicsAnalysis(
                analysis_id=analysis_id,
                timestamp=datetime.now(),
                analysis_type="comprehensive",
                cross_physics_insights=[],
                recommendations=[]
            )
            
            # Perform classical mechanics analysis
            if "classical" in analysis_types:
                try:
                    classical_analysis = self._analyze_classical_mechanics(system_description, parameters)
                    analysis.classical_mechanics = classical_analysis
                    logger.info("Classical mechanics analysis completed")
                except Exception as e:
                    logger.error(f"Error in classical mechanics analysis: {e}")
            
            # Perform thermodynamics analysis
            if "thermodynamics" in analysis_types:
                try:
                    thermo_analysis = self._analyze_thermodynamics(system_description, parameters)
                    analysis.thermodynamics = thermo_analysis
                    logger.info("Thermodynamics analysis completed")
                except Exception as e:
                    logger.error(f"Error in thermodynamics analysis: {e}")
            
            # Perform quantum mechanics analysis
            if "quantum" in analysis_types:
                try:
                    quantum_analysis = self._analyze_quantum_mechanics(system_description, parameters)
                    analysis.quantum_mechanics = quantum_analysis
                    logger.info("Quantum mechanics analysis completed")
                except Exception as e:
                    logger.error(f"Error in quantum mechanics analysis: {e}")
            
            # Generate cross-physics insights
            analysis.cross_physics_insights = self._generate_cross_physics_insights(analysis)
            
            # Calculate physical significance
            analysis.physical_significance = self._calculate_physical_significance(analysis)
            
            # Generate recommendations
            analysis.recommendations = self._generate_recommendations(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in physics analysis: {e}")
            raise
    
    def _analyze_classical_mechanics(
        self,
        system_description: str,
        parameters: Dict[str, Any]
    ) -> MotionAnalysis:
        """Analyze classical mechanics aspects"""
        # Extract parameters or use defaults
        initial_position = Position(
            parameters.get("initial_x", 0.0),
            parameters.get("initial_y", 0.0),
            parameters.get("initial_z", 0.0)
        )
        
        initial_velocity = Velocity(
            parameters.get("initial_vx", 0.0),
            parameters.get("initial_vy", 0.0),
            parameters.get("initial_vz", 0.0)
        )
        
        # Create forces based on system description
        forces = self._create_forces_from_description(system_description, parameters)
        
        mass = Mass(parameters.get("mass", 1.0))
        time_span = parameters.get("time_span", 10.0)
        time_step = parameters.get("time_step", 0.01)
        
        return self.classical_mechanics.analyze_motion(
            initial_position, initial_velocity, forces, mass, time_span, time_step
        )
    
    def _create_forces_from_description(
        self,
        system_description: str,
        parameters: Dict[str, Any]
    ) -> List[Force]:
        """Create forces based on system description"""
        forces = []
        description_lower = system_description.lower()
        
        # Gravity
        if any(word in description_lower for word in ["gravity", "gravitational", "falling", "projectile"]):
            forces.append(Force(0.0, 0.0, -9.81, ForceType.GRAVITATIONAL))
        
        # Spring force
        if any(word in description_lower for word in ["spring", "oscillat", "harmonic"]):
            spring_constant = parameters.get("spring_constant", 10.0)
            forces.append(Force(-spring_constant, 0.0, 0.0, ForceType.SPRING))
        
        # Friction
        if any(word in description_lower for word in ["friction", "damping", "resistance"]):
            friction_coefficient = parameters.get("friction_coefficient", 0.1)
            forces.append(Force(-friction_coefficient, 0.0, 0.0, ForceType.FRICTION))
        
        # Applied force
        if any(word in description_lower for word in ["applied", "external", "push", "pull"]):
            applied_force = parameters.get("applied_force", 10.0)
            forces.append(Force(applied_force, 0.0, 0.0, ForceType.APPLIED))
        
        # Centripetal force
        if any(word in description_lower for word in ["circular", "centripetal", "orbit"]):
            centripetal_force = parameters.get("centripetal_force", 5.0)
            forces.append(Force(-centripetal_force, 0.0, 0.0, ForceType.CENTRIPETAL))
        
        return forces
    
    def _analyze_thermodynamics(
        self,
        system_description: str,
        parameters: Dict[str, Any]
    ) -> ThermodynamicCycle:
        """Analyze thermodynamics aspects"""
        description_lower = system_description.lower()
        
        # Determine cycle type
        if any(word in description_lower for word in ["carnot", "heat engine", "thermal"]):
            # Create Carnot cycle
            hot_temp = parameters.get("hot_temperature", 500.0)  # K
            cold_temp = parameters.get("cold_temperature", 300.0)  # K
            heat_input = parameters.get("heat_input", 1000.0)  # J
            
            return self.thermodynamics.create_carnot_cycle(hot_temp, cold_temp, heat_input)
        
        elif any(word in description_lower for word in ["heat transfer", "conduction", "convection"]):
            # Analyze heat transfer
            geometry = parameters.get("geometry", "plate")
            dimensions = parameters.get("dimensions", {"width": 1.0, "height": 1.0, "thickness": 0.1})
            temperatures = parameters.get("temperatures", {"hot": 100.0, "cold": 20.0})
            material = parameters.get("material", "steel")
            
            heat_analysis = self.thermodynamics.analyze_heat_transfer(
                geometry, dimensions, temperatures, material
            )
            
            # Convert to cycle format (simplified)
            return ThermodynamicCycle(
                cycle_type="heat_transfer",
                processes=[],
                net_work=0.0,
                net_heat_input=heat_analysis.heat_transfer_rate,
                thermal_efficiency=0.0,
                coefficient_of_performance=0.0,
                entropy_generation=0.0
            )
        
        else:
            # Default thermodynamic process
            initial_state = ThermodynamicState(
                temperature=parameters.get("initial_temperature", 300.0),
                pressure=parameters.get("initial_pressure", 101325.0),
                volume=parameters.get("initial_volume", 0.001),
                internal_energy=parameters.get("initial_internal_energy", 1000.0),
                enthalpy=parameters.get("initial_enthalpy", 1400.0),
                entropy=parameters.get("initial_entropy", 5.0),
                mass=parameters.get("mass", 1.0),
                specific_volume=parameters.get("specific_volume", 0.001),
                density=parameters.get("density", 1000.0)
            )
            
            process_type = ThermodynamicProcess.ISOTHERMAL
            process_parameter = parameters.get("final_temperature", 400.0)
            
            process = self.thermodynamics.analyze_thermodynamic_process(
                initial_state, process_type, process_parameter
            )
            
            return ThermodynamicCycle(
                cycle_type="single_process",
                processes=[process],
                net_work=process.work_done,
                net_heat_input=process.heat_transfer,
                thermal_efficiency=process.efficiency,
                coefficient_of_performance=0.0,
                entropy_generation=process.irreversibility / 298.0
            )
    
    def _analyze_quantum_mechanics(
        self,
        system_description: str,
        parameters: Dict[str, Any]
    ) -> QuantumSystemAnalysis:
        """Analyze quantum mechanics aspects"""
        description_lower = system_description.lower()
        
        if any(word in description_lower for word in ["particle", "box", "quantum box"]):
            # Particle in a box
            box_length = parameters.get("box_length", 1e-10)  # 1 Å
            mass = parameters.get("mass", 9.10938356e-31)  # electron mass
            n_levels = parameters.get("n_levels", 5)
            
            return self.quantum_mechanics.analyze_particle_in_box(box_length, mass, n_levels)
        
        elif any(word in description_lower for word in ["harmonic", "oscillator", "quantum oscillator"]):
            # Quantum harmonic oscillator
            frequency = parameters.get("frequency", 1e12)  # 1 THz
            mass = parameters.get("mass", 9.10938356e-31)
            n_levels = parameters.get("n_levels", 5)
            
            return self.quantum_mechanics.analyze_harmonic_oscillator(frequency, mass, n_levels)
        
        elif any(word in description_lower for word in ["hydrogen", "atom", "atomic"]):
            # Hydrogen atom
            n_levels = parameters.get("n_levels", 3)
            l_levels = parameters.get("l_levels", 3)
            
            return self.quantum_mechanics.analyze_hydrogen_atom(n_levels, l_levels)
        
        elif any(word in description_lower for word in ["spin", "magnetic", "quantum spin"]):
            # Spin system
            spin = parameters.get("spin", 0.5)
            magnetic_field = parameters.get("magnetic_field", 1.0)
            
            return self.quantum_mechanics.analyze_spin_system(spin, magnetic_field)
        
        elif any(word in description_lower for word in ["entangled", "bell", "quantum entanglement"]):
            # Entangled system
            system_type = parameters.get("entangled_system_type", "bell_state")
            entangled_params = parameters.get("entangled_parameters", {})
            
            return self.quantum_mechanics.analyze_entangled_system(system_type, entangled_params)
        
        else:
            # Default to particle in a box
            return self.quantum_mechanics.analyze_particle_in_box()
    
    def _generate_cross_physics_insights(self, analysis: PhysicsAnalysis) -> List[str]:
        """Generate insights from cross-physics analysis"""
        insights = []
        
        # Classical-Quantum insights
        if analysis.classical_mechanics and analysis.quantum_mechanics:
            if analysis.classical_mechanics.motion_type.value == "harmonic":
                insights.append("Classical harmonic motion corresponds to quantum harmonic oscillator")
            
            if analysis.classical_mechanics.energy_analysis.get("energy_conservation", False):
                insights.append("Classical energy conservation principle applies to quantum systems")
        
        # Classical-Thermodynamics insights
        if analysis.classical_mechanics and analysis.thermodynamics:
            if analysis.classical_mechanics.energy_analysis.get("energy_loss", 0) > 0:
                insights.append("Classical energy loss corresponds to thermodynamic irreversibility")
            
            if analysis.thermodynamics.thermal_efficiency > 0.5:
                insights.append("High thermodynamic efficiency requires careful classical motion design")
        
        # Quantum-Thermodynamics insights
        if analysis.quantum_mechanics and analysis.thermodynamics:
            if analysis.quantum_mechanics.entanglement_entropy > 0:
                insights.append("Quantum entanglement affects thermodynamic entropy calculations")
            
            if analysis.quantum_mechanics.coherence_time < 1e-6:
                insights.append("Short quantum coherence time limits thermodynamic process efficiency")
        
        # General insights
        if analysis.classical_mechanics and analysis.thermodynamics and analysis.quantum_mechanics:
            insights.append("Complete physical description requires classical, thermodynamic, and quantum analysis")
        
        return insights
    
    def _calculate_physical_significance(self, analysis: PhysicsAnalysis) -> float:
        """Calculate overall physical significance"""
        significance = 0.0
        components = 0
        
        if analysis.classical_mechanics:
            # Use energy conservation and motion complexity
            energy_conservation = analysis.classical_mechanics.energy_analysis.get("energy_conservation", False)
            motion_complexity = len(analysis.classical_mechanics.trajectory) / 100.0
            
            classical_significance = (1.0 if energy_conservation else 0.5) * min(motion_complexity, 1.0)
            significance += classical_significance * 0.3
            components += 1
        
        if analysis.thermodynamics:
            # Use thermal efficiency and entropy generation
            efficiency = analysis.thermodynamics.thermal_efficiency
            entropy_gen = analysis.thermodynamics.entropy_generation
            
            thermo_significance = efficiency * (1.0 - min(entropy_gen, 1.0))
            significance += thermo_significance * 0.3
            components += 1
        
        if analysis.quantum_mechanics:
            # Use entanglement entropy and coherence time
            entanglement = analysis.quantum_mechanics.entanglement_entropy
            coherence = min(analysis.quantum_mechanics.coherence_time * 1e6, 1.0)  # Convert to microseconds
            
            quantum_significance = entanglement * coherence
            significance += quantum_significance * 0.4
            components += 1
        
        if components > 0:
            significance = significance / components
        
        return significance
    
    def _generate_recommendations(self, analysis: PhysicsAnalysis) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Classical mechanics recommendations
        if analysis.classical_mechanics:
            if not analysis.classical_mechanics.energy_analysis.get("energy_conservation", False):
                recommendations.append("Consider energy conservation in classical motion design")
            
            if analysis.classical_mechanics.motion_type.value == "linear":
                recommendations.append("Linear motion may be simplified - consider more complex dynamics")
        
        # Thermodynamics recommendations
        if analysis.thermodynamics:
            if analysis.thermodynamics.thermal_efficiency < 0.3:
                recommendations.append("Low thermal efficiency - consider process optimization")
            
            if analysis.thermodynamics.entropy_generation > 0.1:
                recommendations.append("High entropy generation - minimize irreversibilities")
        
        # Quantum mechanics recommendations
        if analysis.quantum_mechanics:
            if analysis.quantum_mechanics.coherence_time < 1e-6:
                recommendations.append("Short coherence time - consider decoherence mitigation")
            
            if analysis.quantum_mechanics.entanglement_entropy > 0:
                recommendations.append("Quantum entanglement present - exploit for quantum applications")
        
        # General recommendations
        if analysis.physical_significance > 0.7:
            recommendations.append("High physical significance - system shows interesting physics")
        
        return recommendations
    
    def analyze_classical_motion(
        self,
        initial_position: Position,
        initial_velocity: Velocity,
        forces: List[Force],
        mass: Mass,
        time_span: float = 10.0,
        time_step: float = 0.01
    ) -> MotionAnalysis:
        """
        Analyze classical motion
        
        Args:
            initial_position: Initial position
            initial_velocity: Initial velocity
            forces: List of forces
            mass: Mass of object
            time_span: Time to simulate
            time_step: Time step
            
        Returns:
            Motion analysis
        """
        return self.classical_mechanics.analyze_motion(
            initial_position, initial_velocity, forces, mass, time_span, time_step
        )
    
    def analyze_thermodynamic_process(
        self,
        initial_state: ThermodynamicState,
        process_type: ThermodynamicProcess,
        process_parameter: float,
        mass: float = 1.0,
        substance: str = "air"
    ) -> ThermoProcess:
        """
        Analyze thermodynamic process
        
        Args:
            initial_state: Initial thermodynamic state
            process_type: Type of process
            process_parameter: Process parameter
            mass: Mass of substance
            substance: Substance type
            
        Returns:
            Thermodynamic process analysis
        """
        return self.thermodynamics.analyze_thermodynamic_process(
            initial_state, process_type, process_parameter, mass, substance
        )
    
    def analyze_quantum_system(
        self,
        system_type: str,
        parameters: Dict[str, Any]
    ) -> QuantumSystemAnalysis:
        """
        Analyze quantum system
        
        Args:
            system_type: Type of quantum system
            parameters: System parameters
            
        Returns:
            Quantum system analysis
        """
        if system_type == "particle_in_box":
            return self.quantum_mechanics.analyze_particle_in_box(**parameters)
        elif system_type == "harmonic_oscillator":
            return self.quantum_mechanics.analyze_harmonic_oscillator(**parameters)
        elif system_type == "hydrogen_atom":
            return self.quantum_mechanics.analyze_hydrogen_atom(**parameters)
        elif system_type == "spin_system":
            return self.quantum_mechanics.analyze_spin_system(**parameters)
        elif system_type == "entangled_system":
            return self.quantum_mechanics.analyze_entangled_system(**parameters)
        else:
            raise ValueError(f"Unsupported quantum system type: {system_type}")
    
    def get_physics_constants(self) -> Dict[str, Any]:
        """Get physics constants from all services"""
        return {
            "classical_mechanics": self.classical_mechanics.get_physics_constants(),
            "thermodynamics": self.thermodynamics.get_thermodynamic_properties(),
            "quantum_mechanics": self.quantum_mechanics.get_quantum_constants()
        }
    
    def get_available_systems(self) -> Dict[str, Any]:
        """Get available physical systems for analysis"""
        return {
            "classical_mechanics": {
                "motion_types": ["linear", "circular", "parabolic", "harmonic", "oscillatory"],
                "force_types": ["gravitational", "electromagnetic", "normal", "friction", "spring", "centripetal"],
                "energy_types": ["kinetic", "potential", "mechanical", "thermal"]
            },
            "thermodynamics": {
                "process_types": ["isothermal", "adiabatic", "isobaric", "isochoric", "polytropic"],
                "heat_transfer_modes": ["conduction", "convection", "radiation"],
                "cycle_types": ["carnot", "rankine", "brayton", "refrigeration"]
            },
            "quantum_mechanics": {
                "system_types": ["particle_in_box", "harmonic_oscillator", "hydrogen_atom", "spin_system", "entangled_system"],
                "quantum_states": ["pure", "mixed", "entangled", "separable", "coherent"],
                "measurement_bases": ["computational", "hadamard", "circular", "linear"]
            }
        }
    
    def generate_physics_summary(self, analysis: PhysicsAnalysis) -> Dict[str, Any]:
        """Generate a summary of physics analysis"""
        summary = {
            "analysis_id": analysis.analysis_id,
            "timestamp": analysis.timestamp.isoformat(),
            "analysis_components": [],
            "key_findings": [],
            "physical_significance": analysis.physical_significance,
            "recommendations": analysis.recommendations
        }
        
        # Add component summaries
        if analysis.classical_mechanics:
            summary["analysis_components"].append("classical_mechanics")
            summary["key_findings"].append({
                "type": "classical",
                "motion_type": analysis.classical_mechanics.motion_type.value,
                "energy_conservation": analysis.classical_mechanics.energy_analysis.get("energy_conservation", False),
                "trajectory_points": len(analysis.classical_mechanics.trajectory)
            })
        
        if analysis.thermodynamics:
            summary["analysis_components"].append("thermodynamics")
            summary["key_findings"].append({
                "type": "thermodynamics",
                "cycle_type": analysis.thermodynamics.cycle_type,
                "thermal_efficiency": analysis.thermodynamics.thermal_efficiency,
                "entropy_generation": analysis.thermodynamics.entropy_generation
            })
        
        if analysis.quantum_mechanics:
            summary["analysis_components"].append("quantum_mechanics")
            summary["key_findings"].append({
                "type": "quantum",
                "system_type": analysis.quantum_mechanics.system_type.value,
                "energy_levels": len(analysis.quantum_mechanics.energy_levels),
                "entanglement_entropy": analysis.quantum_mechanics.entanglement_entropy
            })
        
        # Add cross-physics insights
        summary["cross_physics_insights"] = analysis.cross_physics_insights
        
        return summary



