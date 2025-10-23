"""
Thermodynamics Service for Physics Plugin

This service provides analysis and calculations for thermodynamics
including heat transfer, entropy, and thermodynamic cycles.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import math
from datetime import datetime

logger = logging.getLogger(__name__)

class ThermodynamicProcess(Enum):
    """Types of thermodynamic processes"""
    ISOTHERMAL = "isothermal"
    ADIABATIC = "adiabatic"
    ISOBARIC = "isobaric"
    ISOCHORIC = "isochoric"
    POLYTROPIC = "polytropic"
    REVERSIBLE = "reversible"
    IRREVERSIBLE = "irreversible"

class HeatTransferMode(Enum):
    """Modes of heat transfer"""
    CONDUCTION = "conduction"
    CONVECTION = "convection"
    RADIATION = "radiation"

class ThermodynamicSystem(Enum):
    """Types of thermodynamic systems"""
    OPEN = "open"
    CLOSED = "closed"
    ISOLATED = "isolated"

@dataclass
class ThermodynamicState:
    """Thermodynamic state variables"""
    temperature: float  # K
    pressure: float  # Pa
    volume: float  # m³
    internal_energy: float  # J
    enthalpy: float  # J
    entropy: float  # J/K
    mass: float  # kg
    specific_volume: float  # m³/kg
    density: float  # kg/m³

@dataclass
class ThermodynamicProcess:
    """Thermodynamic process definition"""
    process_type: ThermodynamicProcess
    initial_state: ThermodynamicState
    final_state: ThermodynamicState
    work_done: float  # J
    heat_transfer: float  # J
    efficiency: float
    irreversibility: float  # J

@dataclass
class HeatTransferAnalysis:
    """Heat transfer analysis results"""
    heat_transfer_rate: float  # W
    temperature_distribution: List[float]
    thermal_resistance: float  # K/W
    nusselt_number: float
    reynolds_number: float
    prandtl_number: float
    heat_transfer_coefficient: float  # W/m²K
    mode: HeatTransferMode

@dataclass
class ThermodynamicCycle:
    """Thermodynamic cycle analysis"""
    cycle_type: str
    processes: List[ThermodynamicProcess]
    net_work: float  # J
    net_heat_input: float  # J
    thermal_efficiency: float
    coefficient_of_performance: float
    entropy_generation: float  # J/K

class ThermodynamicsService:
    """Service for thermodynamics calculations and analysis"""
    
    def __init__(self):
        self.boltzmann_constant = 1.380649e-23  # J/K
        self.avogadro_number = 6.02214076e23  # mol⁻¹
        self.universal_gas_constant = 8.314462618  # J/(mol⋅K)
        self.standard_pressure = 101325  # Pa
        self.standard_temperature = 273.15  # K
        
        # Specific heat capacities (J/kg⋅K)
        self.specific_heats = {
            "air": 1005,
            "water": 4186,
            "steel": 460,
            "aluminum": 900,
            "copper": 385,
            "iron": 449
        }
        
        # Thermal conductivities (W/m⋅K)
        self.thermal_conductivities = {
            "air": 0.026,
            "water": 0.6,
            "steel": 50,
            "aluminum": 237,
            "copper": 401,
            "iron": 80
        }
    
    def analyze_thermodynamic_process(
        self,
        initial_state: ThermodynamicState,
        process_type: ThermodynamicProcess,
        process_parameter: float,
        mass: float = 1.0,
        substance: str = "air"
    ) -> ThermodynamicProcess:
        """
        Analyze a thermodynamic process
        
        Args:
            initial_state: Initial thermodynamic state
            process_type: Type of process
            process_parameter: Process parameter (final T, P, V, or Q)
            mass: Mass of substance
            substance: Substance type
            
        Returns:
            Thermodynamic process analysis
        """
        try:
            # Calculate final state based on process type
            final_state = self._calculate_final_state(
                initial_state, process_type, process_parameter, substance
            )
            
            # Calculate work and heat transfer
            work_done = self._calculate_work(initial_state, final_state, process_type)
            heat_transfer = self._calculate_heat_transfer(
                initial_state, final_state, process_type, substance
            )
            
            # Calculate efficiency
            efficiency = self._calculate_process_efficiency(work_done, heat_transfer)
            
            # Calculate irreversibility
            irreversibility = self._calculate_irreversibility(
                initial_state, final_state, process_type
            )
            
            return ThermodynamicProcess(
                process_type=process_type,
                initial_state=initial_state,
                final_state=final_state,
                work_done=work_done,
                heat_transfer=heat_transfer,
                efficiency=efficiency,
                irreversibility=irreversibility
            )
            
        except Exception as e:
            logger.error(f"Error analyzing thermodynamic process: {e}")
            raise
    
    def _calculate_final_state(
        self,
        initial_state: ThermodynamicState,
        process_type: ThermodynamicProcess,
        process_parameter: float,
        substance: str
    ) -> ThermodynamicState:
        """Calculate final state based on process type"""
        if process_type == ThermodynamicProcess.ISOTHERMAL:
            # Temperature constant
            final_temp = initial_state.temperature
            if process_parameter > 0:  # Final pressure
                final_pressure = process_parameter
                final_volume = (initial_state.pressure * initial_state.volume) / final_pressure
            else:  # Final volume
                final_volume = abs(process_parameter)
                final_pressure = (initial_state.pressure * initial_state.volume) / final_volume
        
        elif process_type == ThermodynamicProcess.ISOBARIC:
            # Pressure constant
            final_pressure = initial_state.pressure
            if process_parameter > 0:  # Final temperature
                final_temp = process_parameter
                final_volume = (initial_state.volume * final_temp) / initial_state.temperature
            else:  # Final volume
                final_volume = abs(process_parameter)
                final_temp = (initial_state.temperature * final_volume) / initial_state.volume
        
        elif process_type == ThermodynamicProcess.ISOCHORIC:
            # Volume constant
            final_volume = initial_state.volume
            if process_parameter > 0:  # Final temperature
                final_temp = process_parameter
                final_pressure = (initial_state.pressure * final_temp) / initial_state.temperature
            else:  # Final pressure
                final_pressure = abs(process_parameter)
                final_temp = (initial_state.temperature * final_pressure) / initial_state.pressure
        
        elif process_type == ThermodynamicProcess.ADIABATIC:
            # No heat transfer
            gamma = 1.4  # Adiabatic index for air
            if process_parameter > 0:  # Final temperature
                final_temp = process_parameter
                final_pressure = initial_state.pressure * (final_temp / initial_state.temperature)**(gamma / (gamma - 1))
                final_volume = initial_state.volume * (initial_state.temperature / final_temp)**(1 / (gamma - 1))
            else:  # Final pressure
                final_pressure = abs(process_parameter)
                final_temp = initial_state.temperature * (final_pressure / initial_state.pressure)**((gamma - 1) / gamma)
                final_volume = initial_state.volume * (initial_state.pressure / final_pressure)**(1 / gamma)
        
        else:
            # Default to isothermal
            final_temp = initial_state.temperature
            final_pressure = initial_state.pressure
            final_volume = initial_state.volume
        
        # Calculate other state variables
        final_density = initial_state.mass / final_volume
        final_specific_volume = final_volume / initial_state.mass
        
        # Calculate internal energy and enthalpy
        cp = self.specific_heats.get(substance, 1005)
        cv = cp - self.universal_gas_constant / 28.97  # Approximate for air
        
        final_internal_energy = initial_state.internal_energy + cv * initial_state.mass * (final_temp - initial_state.temperature)
        final_enthalpy = initial_state.enthalpy + cp * initial_state.mass * (final_temp - initial_state.temperature)
        
        # Calculate entropy change
        entropy_change = self._calculate_entropy_change(
            initial_state, final_temp, final_pressure, substance
        )
        final_entropy = initial_state.entropy + entropy_change
        
        return ThermodynamicState(
            temperature=final_temp,
            pressure=final_pressure,
            volume=final_volume,
            internal_energy=final_internal_energy,
            enthalpy=final_enthalpy,
            entropy=final_entropy,
            mass=initial_state.mass,
            specific_volume=final_specific_volume,
            density=final_density
        )
    
    def _calculate_entropy_change(
        self,
        initial_state: ThermodynamicState,
        final_temp: float,
        final_pressure: float,
        substance: str
    ) -> float:
        """Calculate entropy change for a process"""
        cp = self.specific_heats.get(substance, 1005)
        
        # Entropy change for ideal gas
        delta_s = cp * initial_state.mass * math.log(final_temp / initial_state.temperature) - \
                  (self.universal_gas_constant / 28.97) * initial_state.mass * math.log(final_pressure / initial_state.pressure)
        
        return delta_s
    
    def _calculate_work(
        self,
        initial_state: ThermodynamicState,
        final_state: ThermodynamicState,
        process_type: ThermodynamicProcess
    ) -> float:
        """Calculate work done in the process"""
        if process_type == ThermodynamicProcess.ISOTHERMAL:
            # W = nRT ln(V2/V1)
            n = initial_state.mass / 28.97  # Moles of air
            work = n * self.universal_gas_constant * initial_state.temperature * \
                   math.log(final_state.volume / initial_state.volume)
        
        elif process_type == ThermodynamicProcess.ISOBARIC:
            # W = P(V2 - V1)
            work = initial_state.pressure * (final_state.volume - initial_state.volume)
        
        elif process_type == ThermodynamicProcess.ISOCHORIC:
            # W = 0 (constant volume)
            work = 0.0
        
        elif process_type == ThermodynamicProcess.ADIABATIC:
            # W = -ΔU (first law)
            work = -(final_state.internal_energy - initial_state.internal_energy)
        
        else:
            # General case: W = ∫P dV (approximated)
            work = initial_state.pressure * (final_state.volume - initial_state.volume)
        
        return work
    
    def _calculate_heat_transfer(
        self,
        initial_state: ThermodynamicState,
        final_state: ThermodynamicState,
        process_type: ThermodynamicProcess,
        substance: str
    ) -> float:
        """Calculate heat transfer in the process"""
        if process_type == ThermodynamicProcess.ADIABATIC:
            # Q = 0 (no heat transfer)
            return 0.0
        
        elif process_type == ThermodynamicProcess.ISOTHERMAL:
            # Q = W (for isothermal process)
            return self._calculate_work(initial_state, final_state, process_type)
        
        elif process_type == ThermodynamicProcess.ISOCHORIC:
            # Q = ΔU (constant volume)
            return final_state.internal_energy - initial_state.internal_energy
        
        elif process_type == ThermodynamicProcess.ISOBARIC:
            # Q = ΔH (constant pressure)
            return final_state.enthalpy - initial_state.enthalpy
        
        else:
            # General case: Q = ΔU + W
            work = self._calculate_work(initial_state, final_state, process_type)
            delta_u = final_state.internal_energy - initial_state.internal_energy
            return delta_u + work
    
    def _calculate_process_efficiency(self, work_done: float, heat_transfer: float) -> float:
        """Calculate process efficiency"""
        if abs(heat_transfer) < 1e-10:
            return 0.0
        
        return work_done / heat_transfer if heat_transfer > 0 else 0.0
    
    def _calculate_irreversibility(
        self,
        initial_state: ThermodynamicState,
        final_state: ThermodynamicState,
        process_type: ThermodynamicProcess
    ) -> float:
        """Calculate irreversibility of the process"""
        # Irreversibility = T0 * ΔS_universe
        # Simplified: assume T0 = 298 K
        T0 = 298.0
        
        if process_type == ThermodynamicProcess.REVERSIBLE:
            return 0.0
        
        # Entropy generation
        entropy_generation = final_state.entropy - initial_state.entropy
        
        # For irreversible processes, add additional entropy generation
        if process_type == ThermodynamicProcess.IRREVERSIBLE:
            entropy_generation += 0.1  # Additional entropy generation
        
        return T0 * entropy_generation
    
    def analyze_heat_transfer(
        self,
        geometry: str,
        dimensions: Dict[str, float],
        temperatures: Dict[str, float],
        material: str,
        flow_velocity: float = 0.0,
        fluid_properties: Dict[str, float] = None
    ) -> HeatTransferAnalysis:
        """
        Analyze heat transfer
        
        Args:
            geometry: Geometry type (plate, cylinder, sphere, pipe)
            dimensions: Geometry dimensions
            temperatures: Temperature boundary conditions
            material: Material properties
            flow_velocity: Fluid flow velocity (for convection)
            fluid_properties: Fluid properties
            
        Returns:
            Heat transfer analysis
        """
        try:
            # Determine heat transfer mode
            mode = self._determine_heat_transfer_mode(flow_velocity, temperatures)
            
            # Calculate heat transfer rate
            heat_transfer_rate = self._calculate_heat_transfer_rate(
                geometry, dimensions, temperatures, material, mode, flow_velocity, fluid_properties
            )
            
            # Calculate temperature distribution
            temperature_distribution = self._calculate_temperature_distribution(
                geometry, dimensions, temperatures, material
            )
            
            # Calculate thermal resistance
            thermal_resistance = self._calculate_thermal_resistance(
                geometry, dimensions, material
            )
            
            # Calculate dimensionless numbers
            nusselt_number = self._calculate_nusselt_number(
                geometry, dimensions, flow_velocity, fluid_properties
            )
            
            reynolds_number = self._calculate_reynolds_number(
                dimensions, flow_velocity, fluid_properties
            )
            
            prandtl_number = self._calculate_prandtl_number(fluid_properties)
            
            # Calculate heat transfer coefficient
            heat_transfer_coefficient = self._calculate_heat_transfer_coefficient(
                nusselt_number, dimensions, fluid_properties
            )
            
            return HeatTransferAnalysis(
                heat_transfer_rate=heat_transfer_rate,
                temperature_distribution=temperature_distribution,
                thermal_resistance=thermal_resistance,
                nusselt_number=nusselt_number,
                reynolds_number=reynolds_number,
                prandtl_number=prandtl_number,
                heat_transfer_coefficient=heat_transfer_coefficient,
                mode=mode
            )
            
        except Exception as e:
            logger.error(f"Error analyzing heat transfer: {e}")
            raise
    
    def _determine_heat_transfer_mode(
        self,
        flow_velocity: float,
        temperatures: Dict[str, float]
    ) -> HeatTransferMode:
        """Determine primary heat transfer mode"""
        if flow_velocity > 0.1:  # Significant flow
            return HeatTransferMode.CONVECTION
        elif any(temp > 500 for temp in temperatures.values()):  # High temperature
            return HeatTransferMode.RADIATION
        else:
            return HeatTransferMode.CONDUCTION
    
    def _calculate_heat_transfer_rate(
        self,
        geometry: str,
        dimensions: Dict[str, float],
        temperatures: Dict[str, float],
        material: str,
        mode: HeatTransferMode,
        flow_velocity: float,
        fluid_properties: Dict[str, float]
    ) -> float:
        """Calculate heat transfer rate"""
        k = self.thermal_conductivities.get(material, 50)  # W/m⋅K
        
        if mode == HeatTransferMode.CONDUCTION:
            # Q = k * A * ΔT / L
            if geometry == "plate":
                area = dimensions.get("width", 1) * dimensions.get("height", 1)
                length = dimensions.get("thickness", 0.1)
                delta_t = temperatures.get("hot", 100) - temperatures.get("cold", 20)
                return k * area * delta_t / length
            
            elif geometry == "cylinder":
                length = dimensions.get("length", 1)
                r_inner = dimensions.get("inner_radius", 0.05)
                r_outer = dimensions.get("outer_radius", 0.1)
                delta_t = temperatures.get("hot", 100) - temperatures.get("cold", 20)
                return 2 * math.pi * k * length * delta_t / math.log(r_outer / r_inner)
        
        elif mode == HeatTransferMode.CONVECTION:
            # Q = h * A * ΔT
            h = self._calculate_heat_transfer_coefficient(
                self._calculate_nusselt_number(geometry, dimensions, flow_velocity, fluid_properties),
                dimensions, fluid_properties
            )
            area = self._calculate_surface_area(geometry, dimensions)
            delta_t = temperatures.get("hot", 100) - temperatures.get("cold", 20)
            return h * area * delta_t
        
        elif mode == HeatTransferMode.RADIATION:
            # Q = ε * σ * A * (T1⁴ - T2⁴)
            emissivity = 0.8  # Typical value
            stefan_boltzmann = 5.67e-8  # W/m²K⁴
            area = self._calculate_surface_area(geometry, dimensions)
            T1 = temperatures.get("hot", 373)  # K
            T2 = temperatures.get("cold", 293)  # K
            return emissivity * stefan_boltzmann * area * (T1**4 - T2**4)
        
        return 0.0
    
    def _calculate_surface_area(self, geometry: str, dimensions: Dict[str, float]) -> float:
        """Calculate surface area for given geometry"""
        if geometry == "plate":
            return dimensions.get("width", 1) * dimensions.get("height", 1)
        elif geometry == "cylinder":
            r = dimensions.get("radius", 0.1)
            length = dimensions.get("length", 1)
            return 2 * math.pi * r * length
        elif geometry == "sphere":
            r = dimensions.get("radius", 0.1)
            return 4 * math.pi * r**2
        else:
            return 1.0  # Default area
    
    def _calculate_temperature_distribution(
        self,
        geometry: str,
        dimensions: Dict[str, float],
        temperatures: Dict[str, float],
        material: str
    ) -> List[float]:
        """Calculate temperature distribution"""
        # Simplified linear temperature distribution
        T_hot = temperatures.get("hot", 100)
        T_cold = temperatures.get("cold", 20)
        
        # Generate temperature profile
        n_points = 10
        temperatures_list = []
        for i in range(n_points):
            fraction = i / (n_points - 1)
            temp = T_cold + fraction * (T_hot - T_cold)
            temperatures_list.append(temp)
        
        return temperatures_list
    
    def _calculate_thermal_resistance(
        self,
        geometry: str,
        dimensions: Dict[str, float],
        material: str
    ) -> float:
        """Calculate thermal resistance"""
        k = self.thermal_conductivities.get(material, 50)
        
        if geometry == "plate":
            length = dimensions.get("thickness", 0.1)
            area = dimensions.get("width", 1) * dimensions.get("height", 1)
            return length / (k * area)
        
        elif geometry == "cylinder":
            r_inner = dimensions.get("inner_radius", 0.05)
            r_outer = dimensions.get("outer_radius", 0.1)
            length = dimensions.get("length", 1)
            return math.log(r_outer / r_inner) / (2 * math.pi * k * length)
        
        return 1.0  # Default resistance
    
    def _calculate_nusselt_number(
        self,
        geometry: str,
        dimensions: Dict[str, float],
        flow_velocity: float,
        fluid_properties: Dict[str, float]
    ) -> float:
        """Calculate Nusselt number"""
        if not fluid_properties or flow_velocity < 0.01:
            return 1.0  # Pure conduction
        
        # Simplified correlation
        reynolds = self._calculate_reynolds_number(dimensions, flow_velocity, fluid_properties)
        prandtl = self._calculate_prandtl_number(fluid_properties)
        
        if reynolds < 2300:  # Laminar flow
            return 3.66  # For fully developed laminar flow in pipe
        else:  # Turbulent flow
            return 0.023 * (reynolds**0.8) * (prandtl**0.4)
    
    def _calculate_reynolds_number(
        self,
        dimensions: Dict[str, float],
        flow_velocity: float,
        fluid_properties: Dict[str, float]
    ) -> float:
        """Calculate Reynolds number"""
        if not fluid_properties:
            return 1000  # Default value
        
        density = fluid_properties.get("density", 1000)  # kg/m³
        viscosity = fluid_properties.get("viscosity", 1e-3)  # Pa⋅s
        characteristic_length = dimensions.get("diameter", 0.1)  # m
        
        return (density * flow_velocity * characteristic_length) / viscosity
    
    def _calculate_prandtl_number(self, fluid_properties: Dict[str, float]) -> float:
        """Calculate Prandtl number"""
        if not fluid_properties:
            return 0.7  # Default for air
        
        cp = fluid_properties.get("specific_heat", 1005)  # J/kg⋅K
        viscosity = fluid_properties.get("viscosity", 1e-3)  # Pa⋅s
        thermal_conductivity = fluid_properties.get("thermal_conductivity", 0.026)  # W/m⋅K
        
        return (cp * viscosity) / thermal_conductivity
    
    def _calculate_heat_transfer_coefficient(
        self,
        nusselt_number: float,
        dimensions: Dict[str, float],
        fluid_properties: Dict[str, float]
    ) -> float:
        """Calculate heat transfer coefficient"""
        if not fluid_properties:
            return 10.0  # Default value
        
        thermal_conductivity = fluid_properties.get("thermal_conductivity", 0.026)  # W/m⋅K
        characteristic_length = dimensions.get("diameter", 0.1)  # m
        
        return (nusselt_number * thermal_conductivity) / characteristic_length
    
    def analyze_thermodynamic_cycle(
        self,
        cycle_type: str,
        processes: List[ThermodynamicProcess]
    ) -> ThermodynamicCycle:
        """
        Analyze a thermodynamic cycle
        
        Args:
            cycle_type: Type of cycle (carnot, rankine, brayton, etc.)
            processes: List of processes in the cycle
            
        Returns:
            Thermodynamic cycle analysis
        """
        try:
            # Calculate net work
            net_work = sum(process.work_done for process in processes)
            
            # Calculate net heat input
            net_heat_input = sum(process.heat_transfer for process in processes if process.heat_transfer > 0)
            
            # Calculate thermal efficiency
            thermal_efficiency = net_work / net_heat_input if net_heat_input > 0 else 0.0
            
            # Calculate coefficient of performance (for refrigeration cycles)
            cop = 0.0
            if cycle_type.lower() in ["refrigeration", "heat_pump"]:
                heat_removed = sum(abs(process.heat_transfer) for process in processes if process.heat_transfer < 0)
                cop = heat_removed / abs(net_work) if net_work < 0 else 0.0
            
            # Calculate entropy generation
            entropy_generation = sum(process.irreversibility / 298.0 for process in processes)  # Assuming T0 = 298 K
            
            return ThermodynamicCycle(
                cycle_type=cycle_type,
                processes=processes,
                net_work=net_work,
                net_heat_input=net_heat_input,
                thermal_efficiency=thermal_efficiency,
                coefficient_of_performance=cop,
                entropy_generation=entropy_generation
            )
            
        except Exception as e:
            logger.error(f"Error analyzing thermodynamic cycle: {e}")
            raise
    
    def create_carnot_cycle(
        self,
        hot_temperature: float,
        cold_temperature: float,
        heat_input: float
    ) -> ThermodynamicCycle:
        """
        Create and analyze a Carnot cycle
        
        Args:
            hot_temperature: Hot reservoir temperature (K)
            cold_temperature: Cold reservoir temperature (K)
            heat_input: Heat input to the cycle (J)
            
        Returns:
            Carnot cycle analysis
        """
        # Carnot cycle efficiency
        carnot_efficiency = 1 - (cold_temperature / hot_temperature)
        
        # Work output
        work_output = carnot_efficiency * heat_input
        
        # Heat rejected
        heat_rejected = heat_input - work_output
        
        # Create processes (simplified)
        # Process 1: Isothermal expansion
        process1 = ThermodynamicProcess(
            process_type=ThermodynamicProcess.ISOTHERMAL,
            initial_state=ThermodynamicState(
                temperature=hot_temperature, pressure=100000, volume=0.01,
                internal_energy=1000, enthalpy=1400, entropy=5.0,
                mass=1.0, specific_volume=0.01, density=100
            ),
            final_state=ThermodynamicState(
                temperature=hot_temperature, pressure=50000, volume=0.02,
                internal_energy=1000, enthalpy=1400, entropy=5.35,
                mass=1.0, specific_volume=0.02, density=50
            ),
            work_done=work_output / 2,
            heat_transfer=heat_input,
            efficiency=1.0,
            irreversibility=0.0
        )
        
        # Process 2: Adiabatic expansion
        process2 = ThermodynamicProcess(
            process_type=ThermodynamicProcess.ADIABATIC,
            initial_state=process1.final_state,
            final_state=ThermodynamicState(
                temperature=cold_temperature, pressure=25000, volume=0.04,
                internal_energy=500, enthalpy=700, entropy=5.35,
                mass=1.0, specific_volume=0.04, density=25
            ),
            work_done=work_output / 2,
            heat_transfer=0.0,
            efficiency=1.0,
            irreversibility=0.0
        )
        
        # Process 3: Isothermal compression
        process3 = ThermodynamicProcess(
            process_type=ThermodynamicProcess.ISOTHERMAL,
            initial_state=process2.final_state,
            final_state=ThermodynamicState(
                temperature=cold_temperature, pressure=50000, volume=0.02,
                internal_energy=500, enthalpy=700, entropy=5.0,
                mass=1.0, specific_volume=0.02, density=50
            ),
            work_done=-work_output / 2,
            heat_transfer=-heat_rejected,
            efficiency=1.0,
            irreversibility=0.0
        )
        
        # Process 4: Adiabatic compression
        process4 = ThermodynamicProcess(
            process_type=ThermodynamicProcess.ADIABATIC,
            initial_state=process3.final_state,
            final_state=process1.initial_state,
            work_done=-work_output / 2,
            heat_transfer=0.0,
            efficiency=1.0,
            irreversibility=0.0
        )
        
        processes = [process1, process2, process3, process4]
        
        return self.analyze_thermodynamic_cycle("carnot", processes)
    
    def get_thermodynamic_properties(self) -> Dict[str, Any]:
        """Get thermodynamic properties and constants"""
        return {
            "specific_heats": self.specific_heats,
            "thermal_conductivities": self.thermal_conductivities,
            "constants": {
                "boltzmann_constant": self.boltzmann_constant,
                "avogadro_number": self.avogadro_number,
                "universal_gas_constant": self.universal_gas_constant,
                "standard_pressure": self.standard_pressure,
                "standard_temperature": self.standard_temperature,
                "stefan_boltzmann": 5.67e-8,  # W/m²K⁴
                "planck_constant": 6.62607015e-34,  # J⋅s
                "speed_of_light": 299792458  # m/s
            },
            "process_types": [process.value for process in ThermodynamicProcess],
            "heat_transfer_modes": [mode.value for mode in HeatTransferMode],
            "system_types": [system.value for system in ThermodynamicSystem]
        }