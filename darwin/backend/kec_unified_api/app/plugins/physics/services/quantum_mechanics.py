"""
Quantum Mechanics Service for Physics Plugin

This service provides analysis and calculations for quantum mechanics
including wave functions, energy levels, and quantum systems.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import math
import cmath
from datetime import datetime

logger = logging.getLogger(__name__)

class QuantumSystem(Enum):
    """Types of quantum systems"""
    PARTICLE_IN_BOX = "particle_in_box"
    HARMONIC_OSCILLATOR = "harmonic_oscillator"
    HYDROGEN_ATOM = "hydrogen_atom"
    SPIN_SYSTEM = "spin_system"
    QUANTUM_DOT = "quantum_dot"
    SUPERPOSITION = "superposition"
    ENTANGLED_SYSTEM = "entangled_system"

class QuantumState(Enum):
    """Types of quantum states"""
    PURE = "pure"
    MIXED = "mixed"
    ENTANGLED = "entangled"
    SEPARABLE = "separable"
    COHERENT = "coherent"
    SQUEEZED = "squeezed"

class MeasurementBasis(Enum):
    """Measurement bases"""
    COMPUTATIONAL = "computational"
    HADAMARD = "hadamard"
    CIRCULAR = "circular"
    LINEAR = "linear"
    CUSTOM = "custom"

@dataclass
class WaveFunction:
    """Quantum wave function representation"""
    coefficients: List[complex]
    basis_states: List[str]
    normalization: float
    energy: float
    quantum_numbers: Dict[str, int]

@dataclass
class QuantumOperator:
    """Quantum operator representation"""
    matrix: np.ndarray
    name: str
    eigenvalues: List[float]
    eigenvectors: List[np.ndarray]
    hermitian: bool

@dataclass
class QuantumMeasurement:
    """Quantum measurement result"""
    outcome: str
    probability: float
    post_measurement_state: WaveFunction
    expectation_value: float
    uncertainty: float

@dataclass
class QuantumSystemAnalysis:
    """Analysis of quantum system"""
    system_type: QuantumSystem
    energy_levels: List[float]
    wave_functions: List[WaveFunction]
    operators: Dict[str, QuantumOperator]
    measurements: List[QuantumMeasurement]
    entanglement_entropy: float
    coherence_time: float
    decoherence_rate: float

class QuantumMechanicsService:
    """Service for quantum mechanics calculations and analysis"""
    
    def __init__(self):
        self.planck_constant = 6.62607015e-34  # J⋅s
        self.reduced_planck_constant = 1.054571817e-34  # J⋅s
        self.electron_mass = 9.10938356e-31  # kg
        self.electron_charge = 1.602176634e-19  # C
        self.bohr_radius = 5.29177210903e-11  # m
        self.rydberg_energy = 13.605693122994  # eV
        
        # Pauli matrices
        self.pauli_x = np.array([[0, 1], [1, 0]], dtype=complex)
        self.pauli_y = np.array([[0, -1j], [1j, 0]], dtype=complex)
        self.pauli_z = np.array([[1, 0], [0, -1]], dtype=complex)
        self.identity = np.array([[1, 0], [0, 1]], dtype=complex)
        
    def analyze_particle_in_box(
        self,
        box_length: float,
        mass: float = None,
        n_levels: int = 5
    ) -> QuantumSystemAnalysis:
        """
        Analyze particle in a box system
        
        Args:
            box_length: Length of the box (m)
            mass: Mass of the particle (kg)
            n_levels: Number of energy levels to calculate
            
        Returns:
            Quantum system analysis
        """
        try:
            if mass is None:
                mass = self.electron_mass
            
            # Energy levels: E_n = (n²π²ℏ²)/(2mL²)
            energy_levels = []
            wave_functions = []
            
            for n in range(1, n_levels + 1):
                # Energy level
                energy = (n**2 * math.pi**2 * self.reduced_planck_constant**2) / (2 * mass * box_length**2)
                energy_levels.append(energy)
                
                # Wave function coefficients (simplified)
                coefficients = [0.0] * n_levels
                coefficients[n-1] = 1.0  # Normalized
                
                wave_function = WaveFunction(
                    coefficients=coefficients,
                    basis_states=[f"|{i+1}⟩" for i in range(n_levels)],
                    normalization=1.0,
                    energy=energy,
                    quantum_numbers={"n": n}
                )
                wave_functions.append(wave_function)
            
            # Create operators
            operators = self._create_particle_in_box_operators(n_levels, box_length, mass)
            
            # Create measurements
            measurements = self._create_energy_measurements(wave_functions)
            
            return QuantumSystemAnalysis(
                system_type=QuantumSystem.PARTICLE_IN_BOX,
                energy_levels=energy_levels,
                wave_functions=wave_functions,
                operators=operators,
                measurements=measurements,
                entanglement_entropy=0.0,  # No entanglement in single particle
                coherence_time=1e-6,  # Typical coherence time
                decoherence_rate=1e6  # Hz
            )
            
        except Exception as e:
            logger.error(f"Error analyzing particle in box: {e}")
            raise
    
    def _create_particle_in_box_operators(
        self,
        n_levels: int,
        box_length: float,
        mass: float
    ) -> Dict[str, QuantumOperator]:
        """Create operators for particle in box system"""
        operators = {}
        
        # Hamiltonian operator (energy operator)
        hamiltonian_matrix = np.zeros((n_levels, n_levels), dtype=complex)
        for n in range(n_levels):
            energy = ((n+1)**2 * math.pi**2 * self.reduced_planck_constant**2) / (2 * mass * box_length**2)
            hamiltonian_matrix[n, n] = energy
        
        operators["hamiltonian"] = QuantumOperator(
            matrix=hamiltonian_matrix,
            name="Hamiltonian",
            eigenvalues=[((n+1)**2 * math.pi**2 * self.reduced_planck_constant**2) / (2 * mass * box_length**2) for n in range(n_levels)],
            eigenvectors=[np.eye(n_levels)[n] for n in range(n_levels)],
            hermitian=True
        )
        
        # Position operator (simplified)
        position_matrix = np.zeros((n_levels, n_levels), dtype=complex)
        for n in range(n_levels):
            for m in range(n_levels):
                if n != m:
                    # Off-diagonal elements for position operator
                    position_matrix[n, m] = box_length / 2 * (1 - (-1)**(n-m)) / ((n-m)**2 * math.pi**2)
                else:
                    position_matrix[n, m] = box_length / 2  # Diagonal elements
        
        operators["position"] = QuantumOperator(
            matrix=position_matrix,
            name="Position",
            eigenvalues=np.linalg.eigvals(position_matrix).real.tolist(),
            eigenvectors=[],
            hermitian=True
        )
        
        # Momentum operator (simplified)
        momentum_matrix = np.zeros((n_levels, n_levels), dtype=complex)
        for n in range(n_levels):
            for m in range(n_levels):
                if n != m:
                    momentum_matrix[n, m] = 1j * self.reduced_planck_constant * (n+1) * (m+1) / box_length
        
        operators["momentum"] = QuantumOperator(
            matrix=momentum_matrix,
            name="Momentum",
            eigenvalues=np.linalg.eigvals(momentum_matrix).real.tolist(),
            eigenvectors=[],
            hermitian=False
        )
        
        return operators
    
    def _create_energy_measurements(self, wave_functions: List[WaveFunction]) -> List[QuantumMeasurement]:
        """Create energy measurements for wave functions"""
        measurements = []
        
        for i, wf in enumerate(wave_functions):
            measurement = QuantumMeasurement(
                outcome=f"E_{i+1}",
                probability=1.0,  # Pure state
                post_measurement_state=wf,
                expectation_value=wf.energy,
                uncertainty=0.0  # Eigenstate
            )
            measurements.append(measurement)
        
        return measurements
    
    def analyze_harmonic_oscillator(
        self,
        frequency: float,
        mass: float = None,
        n_levels: int = 5
    ) -> QuantumSystemAnalysis:
        """
        Analyze quantum harmonic oscillator
        
        Args:
            frequency: Oscillator frequency (Hz)
            mass: Mass of the particle (kg)
            n_levels: Number of energy levels to calculate
            
        Returns:
            Quantum system analysis
        """
        try:
            if mass is None:
                mass = self.electron_mass
            
            # Energy levels: E_n = ℏω(n + 1/2)
            omega = 2 * math.pi * frequency
            energy_levels = []
            wave_functions = []
            
            for n in range(n_levels):
                # Energy level
                energy = self.reduced_planck_constant * omega * (n + 0.5)
                energy_levels.append(energy)
                
                # Wave function coefficients (simplified)
                coefficients = [0.0] * n_levels
                coefficients[n] = 1.0  # Normalized
                
                wave_function = WaveFunction(
                    coefficients=coefficients,
                    basis_states=[f"|{i}⟩" for i in range(n_levels)],
                    normalization=1.0,
                    energy=energy,
                    quantum_numbers={"n": n}
                )
                wave_functions.append(wave_function)
            
            # Create operators
            operators = self._create_harmonic_oscillator_operators(n_levels, omega, mass)
            
            # Create measurements
            measurements = self._create_energy_measurements(wave_functions)
            
            return QuantumSystemAnalysis(
                system_type=QuantumSystem.HARMONIC_OSCILLATOR,
                energy_levels=energy_levels,
                wave_functions=wave_functions,
                operators=operators,
                measurements=measurements,
                entanglement_entropy=0.0,
                coherence_time=1e-3,  # Longer coherence for harmonic oscillator
                decoherence_rate=1e3
            )
            
        except Exception as e:
            logger.error(f"Error analyzing harmonic oscillator: {e}")
            raise
    
    def _create_harmonic_oscillator_operators(
        self,
        n_levels: int,
        omega: float,
        mass: float
    ) -> Dict[str, QuantumOperator]:
        """Create operators for harmonic oscillator"""
        operators = {}
        
        # Hamiltonian operator
        hamiltonian_matrix = np.zeros((n_levels, n_levels), dtype=complex)
        for n in range(n_levels):
            energy = self.reduced_planck_constant * omega * (n + 0.5)
            hamiltonian_matrix[n, n] = energy
        
        operators["hamiltonian"] = QuantumOperator(
            matrix=hamiltonian_matrix,
            name="Hamiltonian",
            eigenvalues=[self.reduced_planck_constant * omega * (n + 0.5) for n in range(n_levels)],
            eigenvectors=[np.eye(n_levels)[n] for n in range(n_levels)],
            hermitian=True
        )
        
        # Creation operator (a†)
        creation_matrix = np.zeros((n_levels, n_levels), dtype=complex)
        for n in range(n_levels - 1):
            creation_matrix[n, n+1] = math.sqrt(n + 1)
        
        operators["creation"] = QuantumOperator(
            matrix=creation_matrix,
            name="Creation",
            eigenvalues=[],
            eigenvectors=[],
            hermitian=False
        )
        
        # Annihilation operator (a)
        annihilation_matrix = np.zeros((n_levels, n_levels), dtype=complex)
        for n in range(1, n_levels):
            annihilation_matrix[n, n-1] = math.sqrt(n)
        
        operators["annihilation"] = QuantumOperator(
            matrix=annihilation_matrix,
            name="Annihilation",
            eigenvalues=[],
            eigenvectors=[],
            hermitian=False
        )
        
        # Number operator (a†a)
        number_matrix = np.zeros((n_levels, n_levels), dtype=complex)
        for n in range(n_levels):
            number_matrix[n, n] = n
        
        operators["number"] = QuantumOperator(
            matrix=number_matrix,
            name="Number",
            eigenvalues=list(range(n_levels)),
            eigenvectors=[np.eye(n_levels)[n] for n in range(n_levels)],
            hermitian=True
        )
        
        return operators
    
    def analyze_hydrogen_atom(
        self,
        n_levels: int = 3,
        l_levels: int = 3
    ) -> QuantumSystemAnalysis:
        """
        Analyze hydrogen atom energy levels
        
        Args:
            n_levels: Number of principal quantum numbers
            l_levels: Number of angular momentum levels
            
        Returns:
            Quantum system analysis
        """
        try:
            energy_levels = []
            wave_functions = []
            
            # Energy levels: E_n = -Rydberg/n²
            for n in range(1, n_levels + 1):
                for l in range(min(n, l_levels)):
                    for m in range(-l, l + 1):
                        # Energy (degenerate for same n)
                        energy = -self.rydberg_energy / (n**2)
                        energy_levels.append(energy)
                        
                        # Wave function
                        coefficients = [0.0] * (n_levels * l_levels * (2 * l_levels + 1))
                        state_index = (n-1) * l_levels * (2 * l_levels + 1) + l * (2 * l_levels + 1) + (m + l_levels)
                        if state_index < len(coefficients):
                            coefficients[state_index] = 1.0
                        
                        wave_function = WaveFunction(
                            coefficients=coefficients,
                            basis_states=[f"|{i+1}⟩" for i in range(len(coefficients))],
                            normalization=1.0,
                            energy=energy,
                            quantum_numbers={"n": n, "l": l, "m": m}
                        )
                        wave_functions.append(wave_function)
            
            # Create operators
            operators = self._create_hydrogen_atom_operators(n_levels, l_levels)
            
            # Create measurements
            measurements = self._create_energy_measurements(wave_functions)
            
            return QuantumSystemAnalysis(
                system_type=QuantumSystem.HYDROGEN_ATOM,
                energy_levels=energy_levels,
                wave_functions=wave_functions,
                operators=operators,
                measurements=measurements,
                entanglement_entropy=0.0,
                coherence_time=1e-9,  # Shorter coherence for atomic system
                decoherence_rate=1e9
            )
            
        except Exception as e:
            logger.error(f"Error analyzing hydrogen atom: {e}")
            raise
    
    def _create_hydrogen_atom_operators(
        self,
        n_levels: int,
        l_levels: int
    ) -> Dict[str, QuantumOperator]:
        """Create operators for hydrogen atom"""
        operators = {}
        
        # Hamiltonian operator
        dim = n_levels * l_levels * (2 * l_levels + 1)
        hamiltonian_matrix = np.zeros((dim, dim), dtype=complex)
        
        for n in range(1, n_levels + 1):
            for l in range(min(n, l_levels)):
                for m in range(-l, l + 1):
                    energy = -self.rydberg_energy / (n**2)
                    state_index = (n-1) * l_levels * (2 * l_levels + 1) + l * (2 * l_levels + 1) + (m + l_levels)
                    if state_index < dim:
                        hamiltonian_matrix[state_index, state_index] = energy
        
        operators["hamiltonian"] = QuantumOperator(
            matrix=hamiltonian_matrix,
            name="Hamiltonian",
            eigenvalues=[-self.rydberg_energy / (n**2) for n in range(1, n_levels + 1)],
            eigenvectors=[],
            hermitian=True
        )
        
        return operators
    
    def analyze_spin_system(
        self,
        spin: float = 0.5,
        magnetic_field: float = 1.0
    ) -> QuantumSystemAnalysis:
        """
        Analyze spin system
        
        Args:
            spin: Spin quantum number
            magnetic_field: Magnetic field strength (T)
            
        Returns:
            Quantum system analysis
        """
        try:
            # For spin-1/2 system
            if spin == 0.5:
                # Energy levels: E = ±μB (Zeeman splitting)
                gyromagnetic_ratio = 1.76e11  # rad/(s⋅T) for electron
                energy_up = -spin * self.reduced_planck_constant * gyromagnetic_ratio * magnetic_field
                energy_down = spin * self.reduced_planck_constant * gyromagnetic_ratio * magnetic_field
                
                energy_levels = [energy_up, energy_down]
                
                # Wave functions
                wave_functions = [
                    WaveFunction(
                        coefficients=[1.0, 0.0],
                        basis_states=["|↑⟩", "|↓⟩"],
                        normalization=1.0,
                        energy=energy_up,
                        quantum_numbers={"s": 0.5, "sz": 0.5}
                    ),
                    WaveFunction(
                        coefficients=[0.0, 1.0],
                        basis_states=["|↑⟩", "|↓⟩"],
                        normalization=1.0,
                        energy=energy_down,
                        quantum_numbers={"s": 0.5, "sz": -0.5}
                    )
                ]
                
                # Create operators
                operators = self._create_spin_operators()
                
                # Create measurements
                measurements = self._create_spin_measurements(wave_functions)
                
                return QuantumSystemAnalysis(
                    system_type=QuantumSystem.SPIN_SYSTEM,
                    energy_levels=energy_levels,
                    wave_functions=wave_functions,
                    operators=operators,
                    measurements=measurements,
                    entanglement_entropy=0.0,
                    coherence_time=1e-6,
                    decoherence_rate=1e6
                )
            
            else:
                raise ValueError("Only spin-1/2 systems are currently supported")
                
        except Exception as e:
            logger.error(f"Error analyzing spin system: {e}")
            raise
    
    def _create_spin_operators(self) -> Dict[str, QuantumOperator]:
        """Create spin operators"""
        operators = {}
        
        # Pauli matrices as spin operators
        operators["sx"] = QuantumOperator(
            matrix=self.pauli_x * self.reduced_planck_constant / 2,
            name="Sx",
            eigenvalues=[-self.reduced_planck_constant / 2, self.reduced_planck_constant / 2],
            eigenvectors=[np.array([1, -1]) / math.sqrt(2), np.array([1, 1]) / math.sqrt(2)],
            hermitian=True
        )
        
        operators["sy"] = QuantumOperator(
            matrix=self.pauli_y * self.reduced_planck_constant / 2,
            name="Sy",
            eigenvalues=[-self.reduced_planck_constant / 2, self.reduced_planck_constant / 2],
            eigenvectors=[np.array([1, -1j]) / math.sqrt(2), np.array([1, 1j]) / math.sqrt(2)],
            hermitian=True
        )
        
        operators["sz"] = QuantumOperator(
            matrix=self.pauli_z * self.reduced_planck_constant / 2,
            name="Sz",
            eigenvalues=[-self.reduced_planck_constant / 2, self.reduced_planck_constant / 2],
            eigenvectors=[np.array([0, 1]), np.array([1, 0])],
            hermitian=True
        )
        
        return operators
    
    def _create_spin_measurements(self, wave_functions: List[WaveFunction]) -> List[QuantumMeasurement]:
        """Create spin measurements"""
        measurements = []
        
        for wf in wave_functions:
            measurement = QuantumMeasurement(
                outcome=f"sz = {wf.quantum_numbers['sz']}",
                probability=1.0,
                post_measurement_state=wf,
                expectation_value=wf.quantum_numbers['sz'] * self.reduced_planck_constant,
                uncertainty=0.0
            )
            measurements.append(measurement)
        
        return measurements
    
    def analyze_entangled_system(
        self,
        system_type: str = "bell_state",
        parameters: Dict[str, float] = None
    ) -> QuantumSystemAnalysis:
        """
        Analyze entangled quantum system
        
        Args:
            system_type: Type of entangled system
            parameters: System parameters
            
        Returns:
            Quantum system analysis
        """
        try:
            if system_type == "bell_state":
                # Bell state: |Φ⁺⟩ = (|00⟩ + |11⟩)/√2
                coefficients = [1/math.sqrt(2), 0, 0, 1/math.sqrt(2)]
                basis_states = ["|00⟩", "|01⟩", "|10⟩", "|11⟩"]
                
                wave_function = WaveFunction(
                    coefficients=coefficients,
                    basis_states=basis_states,
                    normalization=1.0,
                    energy=0.0,
                    quantum_numbers={"entangled": True}
                )
                
                # Calculate entanglement entropy
                # For Bell state: S = -Tr(ρ_A log ρ_A) = log(2)
                entanglement_entropy = math.log(2)
                
                # Create operators
                operators = self._create_bell_state_operators()
                
                # Create measurements
                measurements = self._create_bell_state_measurements(wave_function)
                
                return QuantumSystemAnalysis(
                    system_type=QuantumSystem.ENTANGLED_SYSTEM,
                    energy_levels=[0.0],
                    wave_functions=[wave_function],
                    operators=operators,
                    measurements=measurements,
                    entanglement_entropy=entanglement_entropy,
                    coherence_time=1e-6,
                    decoherence_rate=1e6
                )
            
            else:
                raise ValueError(f"Unsupported entangled system type: {system_type}")
                
        except Exception as e:
            logger.error(f"Error analyzing entangled system: {e}")
            raise
    
    def _create_bell_state_operators(self) -> Dict[str, QuantumOperator]:
        """Create operators for Bell state"""
        operators = {}
        
        # Two-qubit operators
        # σx ⊗ σx
        sx_sx = np.kron(self.pauli_x, self.pauli_x)
        operators["sx_sx"] = QuantumOperator(
            matrix=sx_sx,
            name="σx ⊗ σx",
            eigenvalues=np.linalg.eigvals(sx_sx).real.tolist(),
            eigenvectors=[],
            hermitian=True
        )
        
        # σy ⊗ σy
        sy_sy = np.kron(self.pauli_y, self.pauli_y)
        operators["sy_sy"] = QuantumOperator(
            matrix=sy_sy,
            name="σy ⊗ σy",
            eigenvalues=np.linalg.eigvals(sy_sy).real.tolist(),
            eigenvectors=[],
            hermitian=True
        )
        
        # σz ⊗ σz
        sz_sz = np.kron(self.pauli_z, self.pauli_z)
        operators["sz_sz"] = QuantumOperator(
            matrix=sz_sz,
            name="σz ⊗ σz",
            eigenvalues=np.linalg.eigvals(sz_sz).real.tolist(),
            eigenvectors=[],
            hermitian=True
        )
        
        return operators
    
    def _create_bell_state_measurements(self, wave_function: WaveFunction) -> List[QuantumMeasurement]:
        """Create measurements for Bell state"""
        measurements = []
        
        # Measurement in computational basis
        measurements.append(QuantumMeasurement(
            outcome="|00⟩",
            probability=0.5,
            post_measurement_state=WaveFunction(
                coefficients=[1.0, 0, 0, 0],
                basis_states=wave_function.basis_states,
                normalization=1.0,
                energy=0.0,
                quantum_numbers={"entangled": False}
            ),
            expectation_value=0.5,
            uncertainty=0.5
        ))
        
        measurements.append(QuantumMeasurement(
            outcome="|11⟩",
            probability=0.5,
            post_measurement_state=WaveFunction(
                coefficients=[0, 0, 0, 1.0],
                basis_states=wave_function.basis_states,
                normalization=1.0,
                energy=0.0,
                quantum_numbers={"entangled": False}
            ),
            expectation_value=0.5,
            uncertainty=0.5
        ))
        
        return measurements
    
    def calculate_expectation_value(
        self,
        operator: QuantumOperator,
        state: WaveFunction
    ) -> float:
        """Calculate expectation value of operator in given state"""
        try:
            # Convert state to vector
            state_vector = np.array(state.coefficients, dtype=complex)
            
            # Calculate expectation value: ⟨ψ|O|ψ⟩
            expectation = np.conj(state_vector) @ operator.matrix @ state_vector
            
            return expectation.real
            
        except Exception as e:
            logger.error(f"Error calculating expectation value: {e}")
            raise
    
    def calculate_uncertainty(
        self,
        operator: QuantumOperator,
        state: WaveFunction
    ) -> float:
        """Calculate uncertainty (standard deviation) of operator in given state"""
        try:
            # Calculate expectation value
            expectation = self.calculate_expectation_value(operator, state)
            
            # Calculate expectation value of operator squared
            operator_squared = QuantumOperator(
                matrix=operator.matrix @ operator.matrix,
                name=f"{operator.name}²",
                eigenvalues=[],
                eigenvectors=[],
                hermitian=operator.hermitian
            )
            
            expectation_squared = self.calculate_expectation_value(operator_squared, state)
            
            # Uncertainty: ΔO = √(⟨O²⟩ - ⟨O⟩²)
            uncertainty = math.sqrt(expectation_squared - expectation**2)
            
            return uncertainty
            
        except Exception as e:
            logger.error(f"Error calculating uncertainty: {e}")
            raise
    
    def get_quantum_constants(self) -> Dict[str, Any]:
        """Get quantum mechanics constants and properties"""
        return {
            "constants": {
                "planck_constant": self.planck_constant,
                "reduced_planck_constant": self.reduced_planck_constant,
                "electron_mass": self.electron_mass,
                "electron_charge": self.electron_charge,
                "bohr_radius": self.bohr_radius,
                "rydberg_energy": self.rydberg_energy,
                "fine_structure_constant": 7.2973525693e-3,
                "speed_of_light": 299792458
            },
            "pauli_matrices": {
                "sigma_x": self.pauli_x.tolist(),
                "sigma_y": self.pauli_y.tolist(),
                "sigma_z": self.pauli_z.tolist(),
                "identity": self.identity.tolist()
            },
            "quantum_systems": [system.value for system in QuantumSystem],
            "quantum_states": [state.value for state in QuantumState],
            "measurement_bases": [basis.value for basis in MeasurementBasis]
        }