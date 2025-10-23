"""
Unit tests for Physics Plugin
Tests classical mechanics, quantum mechanics, thermodynamics, and CFD
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch

# Import plugin
from app.plugins.physics.plugin import PhysicsPlugin
from app.plugins.physics.services.classical_mechanics import ClassicalMechanicsService
from app.plugins.physics.services.quantum_mechanics import QuantumMechanicsService
from app.plugins.physics.services.thermodynamics import ThermodynamicsService


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def physics_plugin():
    """Create Physics Plugin instance"""
    return PhysicsPlugin()


@pytest.fixture
def mechanics_service():
    """Create Classical Mechanics Service instance"""
    return ClassicalMechanicsService()


@pytest.fixture
def quantum_service():
    """Create Quantum Mechanics Service instance"""
    return QuantumMechanicsService()


@pytest.fixture
def thermo_service():
    """Create Thermodynamics Service instance"""
    return ThermodynamicsService()


# =============================================================================
# PLUGIN METADATA TESTS
# =============================================================================

def test_plugin_metadata(physics_plugin):
    """Test plugin basic metadata"""
    metadata = physics_plugin.get_metadata()

    assert metadata.id == "physics"
    assert metadata.name == "Physics & Simulations"
    assert metadata.version == "1.0.0"
    assert metadata.author == "DARWIN Meta-Research Team"
    assert metadata.requires_gpu is True


def test_plugin_endpoints_count(physics_plugin):
    """Test that plugin exposes correct number of endpoints"""
    endpoints = physics_plugin.get_endpoints()

    # Should have 7 endpoints
    assert len(endpoints) >= 7

    # Check key endpoints exist
    endpoint_names = [ep["name"] for ep in endpoints]
    assert "simulate_mechanics" in endpoint_names
    assert "solve_quantum_wavefunction" in endpoint_names
    assert "calculate_thermodynamics" in endpoint_names


# =============================================================================
# CLASSICAL MECHANICS TESTS
# =============================================================================

class TestClassicalMechanics:
    """Test suite for classical mechanics simulations"""

    def test_projectile_motion(self, mechanics_service):
        """Test projectile motion simulation"""
        result = mechanics_service.simulate_projectile(
            v0=50.0,  # m/s
            angle=45.0,  # degrees
            h0=0.0,  # initial height
            g=9.81  # m/s^2
        )

        assert "max_height" in result
        assert "range" in result
        assert "time_of_flight" in result
        assert "trajectory" in result

        # Physics validation
        assert result["max_height"] > 0
        assert result["range"] > 0
        assert result["time_of_flight"] > 0

        # At 45 degrees, range should be maximum
        # Range = v0^2 * sin(2*theta) / g
        expected_range = (50.0 ** 2) * np.sin(np.deg2rad(90)) / 9.81
        assert abs(result["range"] - expected_range) < 1.0  # 1m tolerance

    def test_harmonic_oscillator(self, mechanics_service):
        """Test harmonic oscillator simulation"""
        result = mechanics_service.simulate_harmonic_oscillator(
            mass=1.0,  # kg
            spring_constant=10.0,  # N/m
            amplitude=0.1,  # m
            duration=10.0,  # seconds
            dt=0.01  # time step
        )

        assert "displacement" in result
        assert "velocity" in result
        assert "energy" in result
        assert "time" in result

        # Energy should be conserved
        energy = result["energy"]
        energy_variation = np.std(energy) / np.mean(energy)
        assert energy_variation < 0.01  # Less than 1% variation

        # Period should match theory: T = 2π√(m/k)
        omega = np.sqrt(10.0 / 1.0)
        expected_period = 2 * np.pi / omega
        # Check zero crossings
        displacement = result["displacement"]
        zero_crossings = np.where(np.diff(np.sign(displacement)))[0]
        if len(zero_crossings) > 1:
            measured_period = 2 * (zero_crossings[1] - zero_crossings[0]) * 0.01
            assert abs(measured_period - expected_period) < 0.1

    def test_pendulum_motion(self, mechanics_service):
        """Test pendulum simulation"""
        result = mechanics_service.simulate_pendulum(
            length=1.0,  # m
            theta0=np.pi / 6,  # 30 degrees initial angle
            duration=10.0,  # seconds
            g=9.81
        )

        assert "angle" in result
        assert "angular_velocity" in result
        assert "time" in result

        # Period should match small angle approximation: T = 2π√(L/g)
        expected_period = 2 * np.pi * np.sqrt(1.0 / 9.81)
        # Calculate measured period from simulation
        angles = result["angle"]
        peaks = []
        for i in range(1, len(angles) - 1):
            if angles[i] > angles[i-1] and angles[i] > angles[i+1]:
                peaks.append(i)
        if len(peaks) > 1:
            dt = result["time"][1] - result["time"][0]
            measured_period = (peaks[1] - peaks[0]) * dt
            assert abs(measured_period - expected_period) < 0.2

    def test_collision_2d(self, mechanics_service):
        """Test 2D elastic collision"""
        result = mechanics_service.simulate_collision_2d(
            m1=1.0, v1x=1.0, v1y=0.0,
            m2=1.0, v2x=-1.0, v2y=0.0,
            restitution=1.0  # Perfectly elastic
        )

        assert "v1x_final" in result
        assert "v1y_final" in result
        assert "v2x_final" in result
        assert "v2y_final" in result

        # Momentum conservation
        p_initial_x = 1.0 * 1.0 + 1.0 * (-1.0)
        p_final_x = 1.0 * result["v1x_final"] + 1.0 * result["v2x_final"]
        assert abs(p_initial_x - p_final_x) < 1e-10

        # Energy conservation (elastic)
        ke_initial = 0.5 * 1.0 * (1.0**2 + 0.0**2) + 0.5 * 1.0 * ((-1.0)**2 + 0.0**2)
        ke_final = 0.5 * 1.0 * (result["v1x_final"]**2 + result["v1y_final"]**2) + \
                   0.5 * 1.0 * (result["v2x_final"]**2 + result["v2y_final"]**2)
        assert abs(ke_initial - ke_final) < 1e-10


# =============================================================================
# QUANTUM MECHANICS TESTS
# =============================================================================

class TestQuantumMechanics:
    """Test suite for quantum mechanics simulations"""

    def test_particle_in_box(self, quantum_service):
        """Test particle in a box wavefunction"""
        result = quantum_service.solve_particle_in_box(
            n=1,  # Ground state
            length=1.0,  # Box length in nm
            mass=9.109e-31,  # Electron mass
            x_points=100
        )

        assert "wavefunction" in result
        assert "probability" in result
        assert "energy" in result
        assert "x" in result

        # Wavefunction should be normalized
        psi = result["wavefunction"]
        prob = result["probability"]
        x = result["x"]
        dx = x[1] - x[0]
        normalization = np.sum(prob) * dx
        assert abs(normalization - 1.0) < 0.01

        # Ground state energy: E = h^2 / (8 * m * L^2)
        h = 6.626e-34  # Planck constant
        expected_energy = (h**2) / (8 * 9.109e-31 * (1e-9)**2)
        assert abs(result["energy"] - expected_energy) / expected_energy < 0.1

    def test_harmonic_oscillator_quantum(self, quantum_service):
        """Test quantum harmonic oscillator"""
        result = quantum_service.solve_harmonic_oscillator(
            n=0,  # Ground state
            omega=1.0,  # Angular frequency
            mass=1.0,
            x_range=(-5, 5),
            x_points=200
        )

        assert "wavefunction" in result
        assert "probability" in result
        assert "energy" in result

        # Ground state energy: E_0 = ℏω/2
        hbar = 1.054e-34
        expected_energy = hbar * 1.0 / 2
        # Allowing larger tolerance due to numerical discretization
        assert abs(result["energy"] - expected_energy) / expected_energy < 0.2

    def test_hydrogen_atom_wavefunction(self, quantum_service):
        """Test hydrogen atom wavefunction"""
        result = quantum_service.solve_hydrogen_atom(
            n=1,  # Principal quantum number
            l=0,  # Orbital angular momentum
            m=0,  # Magnetic quantum number
            r_points=100
        )

        assert "wavefunction" in result
        assert "probability_density" in result
        assert "energy" in result

        # Ground state energy: E_1 = -13.6 eV
        expected_energy = -13.6  # eV
        assert abs(result["energy"] - expected_energy) < 1.0  # 1 eV tolerance

    def test_tunneling_probability(self, quantum_service):
        """Test quantum tunneling calculation"""
        result = quantum_service.calculate_tunneling_probability(
            energy=1.0,  # eV
            barrier_height=2.0,  # eV
            barrier_width=0.5,  # nm
            mass=9.109e-31  # electron mass
        )

        assert "transmission_coefficient" in result
        assert "reflection_coefficient" in result

        # T + R should equal 1
        T = result["transmission_coefficient"]
        R = result["reflection_coefficient"]
        assert abs(T + R - 1.0) < 1e-10

        # Tunneling should be possible but small
        assert 0 < T < 1


# =============================================================================
# THERMODYNAMICS TESTS
# =============================================================================

class TestThermodynamics:
    """Test suite for thermodynamics calculations"""

    def test_ideal_gas_law(self, thermo_service):
        """Test ideal gas law calculations"""
        # PV = nRT
        result = thermo_service.calculate_ideal_gas(
            P=101325,  # Pa (1 atm)
            V=0.0224,  # m^3 (22.4 L)
            T=273.15,  # K (0°C)
            n=None  # Calculate moles
        )

        assert "n" in result
        # At STP, 1 mole occupies 22.4 L
        assert abs(result["n"] - 1.0) < 0.01

    def test_carnot_efficiency(self, thermo_service):
        """Test Carnot cycle efficiency"""
        result = thermo_service.calculate_carnot_efficiency(
            T_hot=500,  # K
            T_cold=300  # K
        )

        assert "efficiency" in result
        # η = 1 - T_c/T_h
        expected_efficiency = 1 - (300/500)
        assert abs(result["efficiency"] - expected_efficiency) < 0.01

    def test_entropy_change(self, thermo_service):
        """Test entropy change calculation"""
        result = thermo_service.calculate_entropy_change(
            Q=1000,  # J (heat transferred)
            T=300  # K (temperature)
        )

        assert "delta_S" in result
        # ΔS = Q/T
        expected_delta_s = 1000 / 300
        assert abs(result["delta_S"] - expected_delta_s) < 0.01

    def test_heat_capacity(self, thermo_service):
        """Test heat capacity calculations"""
        result = thermo_service.calculate_heat_transfer(
            mass=1.0,  # kg
            specific_heat=4186,  # J/(kg·K) for water
            delta_T=10.0  # K temperature change
        )

        assert "Q" in result
        # Q = m * c * ΔT
        expected_Q = 1.0 * 4186 * 10.0
        assert abs(result["Q"] - expected_Q) < 1.0


# =============================================================================
# ELECTROMAGNETISM TESTS
# =============================================================================

class TestElectromagnetism:
    """Test suite for electromagnetic calculations"""

    def test_electric_field(self, mechanics_service):
        """Test electric field calculation"""
        result = mechanics_service.calculate_electric_field(
            charge=1e-9,  # C (1 nC)
            distance=0.1  # m (10 cm)
        )

        assert "E" in result
        # E = kQ/r^2 where k = 8.99e9
        k = 8.99e9
        expected_E = k * 1e-9 / (0.1**2)
        assert abs(result["E"] - expected_E) / expected_E < 0.01

    def test_magnetic_force(self, mechanics_service):
        """Test magnetic force on moving charge"""
        result = mechanics_service.calculate_magnetic_force(
            charge=1.6e-19,  # C (electron charge)
            velocity=1e6,  # m/s
            B_field=1.0,  # T (Tesla)
            angle=90  # degrees
        )

        assert "F" in result
        # F = qvB sin(θ)
        expected_F = 1.6e-19 * 1e6 * 1.0 * np.sin(np.deg2rad(90))
        assert abs(result["F"] - expected_F) / expected_F < 0.01


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

class TestPhysicsIntegration:
    """Integration tests for Physics plugin endpoints"""

    @pytest.mark.asyncio
    async def test_full_mechanics_analysis(self, physics_plugin):
        """Test complete mechanics analysis pipeline"""
        # 1. Simulate projectile
        projectile = await physics_plugin.simulate_mechanics({
            "type": "projectile",
            "v0": 50,
            "angle": 45
        })
        assert projectile["range"] > 0

        # 2. Simulate oscillator
        oscillator = await physics_plugin.simulate_mechanics({
            "type": "harmonic_oscillator",
            "mass": 1.0,
            "k": 10.0
        })
        assert "energy" in oscillator

    @pytest.mark.asyncio
    async def test_quantum_wavefunction_pipeline(self, physics_plugin):
        """Test quantum wavefunction calculation pipeline"""
        result = await physics_plugin.solve_quantum_wavefunction({
            "system": "particle_in_box",
            "n": 1,
            "length": 1.0
        })

        assert "wavefunction" in result
        assert "energy" in result


# =============================================================================
# PERFORMANCE TESTS
# =============================================================================

class TestPerformance:
    """Performance benchmarks for Physics plugin"""

    @pytest.mark.benchmark
    def test_projectile_performance(self, benchmark, mechanics_service):
        """Benchmark projectile motion simulation"""
        result = benchmark(
            mechanics_service.simulate_projectile,
            v0=50.0, angle=45.0, h0=0.0, g=9.81
        )
        assert result["range"] > 0

    @pytest.mark.benchmark
    def test_wavefunction_performance(self, benchmark, quantum_service):
        """Benchmark wavefunction calculation"""
        result = benchmark(
            quantum_service.solve_particle_in_box,
            n=1, length=1.0, mass=9.109e-31, x_points=100
        )
        assert "energy" in result
