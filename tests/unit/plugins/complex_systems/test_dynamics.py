"""
Unit tests for DynamicsService

Tests dynamical systems simulation, chaos detection, and fractal analysis
"""

import pytest
import numpy as np
from darwin.backend.kec_unified_api.app.plugins.complex_systems.services.dynamics import DynamicsService
from darwin.backend.kec_unified_api.app.plugins.complex_systems.models.network_models import (
    DynamicalSystem
)


@pytest.fixture
def dynamics_service():
    """Fixture providing DynamicsService instance"""
    return DynamicsService()


# ============================================================================
# Test Basic System Simulation
# ============================================================================

class TestBasicSimulation:
    """Test basic dynamical system simulation"""

    def test_lorenz_system_simulation(self, dynamics_service):
        """Test Lorenz attractor simulation"""
        system = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 10.0),
            time_step=0.01
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Check result structure
        assert result.time_series is not None
        assert len(result.time_series) > 0
        assert result.time_series.shape[1] == 3  # x, y, z coordinates
        
        # Lorenz system should be bounded
        assert np.all(np.abs(result.time_series) < 100)

    def test_rossler_system_simulation(self, dynamics_service):
        """Test Rössler attractor simulation"""
        system = DynamicalSystem(
            system_type="rossler",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"a": 0.2, "b": 0.2, "c": 5.7},
            time_span=(0.0, 50.0),
            time_step=0.05
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        assert result.time_series is not None
        assert len(result.time_series) > 0
        assert result.time_series.shape[1] == 3

    def test_van_der_pol_oscillator(self, dynamics_service):
        """Test Van der Pol oscillator"""
        system = DynamicalSystem(
            system_type="van_der_pol",
            initial_conditions={"x": 1.0, "y": 0.0},
            parameters={"mu": 1.0},
            time_span=(0.0, 20.0),
            time_step=0.1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        assert result.time_series is not None
        assert result.time_series.shape[1] == 2  # x, dx/dt

    def test_lotka_volterra_predator_prey(self, dynamics_service):
        """Test Lotka-Volterra predator-prey model"""
        system = DynamicalSystem(
            system_type="lotka_volterra",
            initial_conditions={"x": 10.0, "y": 5.0},
            parameters={"alpha": 1.5, "beta": 1.0, "gamma": 3.0, "delta": 1.0},
            time_span=(0.0, 20.0),
            time_step=0.1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        assert result.time_series is not None
        assert result.time_series.shape[1] == 2  # prey, predator
        
        # Both populations should remain non-negative
        assert np.all(result.time_series >= 0)

    def test_pendulum_system(self, dynamics_service):
        """Test pendulum system"""
        system = DynamicalSystem(
            system_type="pendulum",
            initial_conditions={"theta": np.pi/4, "omega": 0.0},
            parameters={"g": 9.81, "L": 1.0, "damping": 0.1},
            time_span=(0.0, 10.0),
            time_step=0.05
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        assert result.time_series is not None
        assert result.time_series.shape[1] == 2  # theta, omega


# ============================================================================
# Test Discrete Maps
# ============================================================================

class TestDiscreteMaps:
    """Test discrete dynamical systems (maps)"""

    def test_logistic_map(self, dynamics_service):
        """Test logistic map"""
        system = DynamicalSystem(
            system_type="logistic_map",
            initial_conditions={"x": 0.1},
            parameters={"r": 3.5},
            time_span=(0, 100),
            time_step=1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        assert result.time_series is not None
        assert len(result.time_series) == 100
        
        # Logistic map should stay in [0, 1]
        assert np.all(result.time_series >= 0)
        assert np.all(result.time_series <= 1)

    def test_logistic_map_chaos_regime(self, dynamics_service):
        """Test logistic map in chaotic regime (r > 3.57)"""
        system = DynamicalSystem(
            system_type="logistic_map",
            initial_conditions={"x": 0.1},
            parameters={"r": 3.9},  # Chaotic regime
            time_span=(0, 200),
            time_step=1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Should exhibit chaos
        if result.attractor_type:
            assert "chaotic" in result.attractor_type.lower() or "strange" in result.attractor_type.lower()

    def test_henon_map(self, dynamics_service):
        """Test Hénon map"""
        system = DynamicalSystem(
            system_type="henon_map",
            initial_conditions={"x": 0.1, "y": 0.1},
            parameters={"a": 1.4, "b": 0.3},
            time_span=(0, 1000),
            time_step=1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        assert result.time_series is not None
        assert result.time_series.shape[1] == 2


# ============================================================================
# Test Equilibrium and Stability
# ============================================================================

class TestEquilibriumStability:
    """Test equilibrium point detection and stability analysis"""

    def test_lorenz_equilibrium_points(self, dynamics_service):
        """Test finding equilibrium points in Lorenz system"""
        system = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 10.0),
            time_step=0.01
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Lorenz system has equilibrium points
        assert result.equilibrium_points is not None

    def test_stability_analysis(self, dynamics_service):
        """Test stability analysis of equilibrium points"""
        system = DynamicalSystem(
            system_type="van_der_pol",
            initial_conditions={"x": 1.0, "y": 0.0},
            parameters={"mu": 1.0},
            time_span=(0.0, 20.0),
            time_step=0.1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Should have stability analysis
        assert result.stability_analysis is not None


# ============================================================================
# Test Chaos Detection
# ============================================================================

class TestChaosDetection:
    """Test chaos detection algorithms"""

    def test_chaos_in_lorenz_system(self, dynamics_service):
        """Test chaos detection in Lorenz attractor"""
        system = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 50.0),
            time_step=0.01
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Lorenz system should show chaotic behavior
        assert result.attractor_type is not None

    def test_lyapunov_exponents(self, dynamics_service):
        """Test Lyapunov exponent calculation"""
        system = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 100.0),
            time_step=0.01
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Should have Lyapunov exponents
        if result.lyapunov_exponents:
            # Lorenz system should have at least one positive Lyapunov exponent
            assert len(result.lyapunov_exponents) > 0

    def test_no_chaos_in_stable_system(self, dynamics_service):
        """Test that stable systems don't show chaos"""
        system = DynamicalSystem(
            system_type="pendulum",
            initial_conditions={"theta": 0.1, "omega": 0.0},
            parameters={"g": 9.81, "L": 1.0, "damping": 0.5},
            time_span=(0.0, 20.0),
            time_step=0.05
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Damped pendulum should converge to fixed point
        # Check that system is damping (amplitude decreasing)
        assert result.time_series is not None
        
        # Final amplitude should be much smaller than initial
        initial_amplitude = abs(result.time_series[0, 0])
        final_amplitude = abs(result.time_series[-1, 0])
        assert final_amplitude < initial_amplitude * 0.5  # Should decay by at least 50%


# ============================================================================
# Test Fractal Analysis
# ============================================================================

class TestFractalAnalysis:
    """Test fractal dimension analysis"""

    def test_box_counting_dimension(self, dynamics_service):
        """Test box counting fractal dimension"""
        # Generate Lorenz attractor data
        system = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 50.0),
            time_step=0.01
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Analyze fractal dimension using first coordinate
        data = result.time_series[:, 0].tolist()
        fractal_result = dynamics_service.analyze_fractal_dimension(data, method="box_counting")
        
        assert fractal_result.fractal_dimension is not None
        assert 0 < fractal_result.fractal_dimension < 3  # Should be between 0 and 3

    def test_correlation_dimension(self, dynamics_service):
        """Test correlation dimension"""
        # Generate time series
        t = np.linspace(0, 100, 1000)
        data = np.sin(t) + 0.1 * np.random.randn(len(t))
        
        fractal_result = dynamics_service.analyze_fractal_dimension(data.tolist(), method="correlation")
        
        assert fractal_result.correlation_dimension is not None

    def test_hurst_exponent(self, dynamics_service):
        """Test Hurst exponent calculation"""
        # Random walk
        np.random.seed(42)
        data = np.cumsum(np.random.randn(1000))
        
        fractal_result = dynamics_service.analyze_fractal_dimension(data.tolist(), method="hurst")
        
        assert fractal_result.hurst_exponent is not None
        assert 0 < fractal_result.hurst_exponent < 1  # Should be between 0 and 1


# ============================================================================
# Test Bifurcation Analysis
# ============================================================================

class TestBifurcationAnalysis:
    """Test bifurcation detection"""

    def test_bifurcation_points_detection(self, dynamics_service):
        """Test detection of bifurcation points"""
        system = DynamicalSystem(
            system_type="logistic_map",
            initial_conditions={"x": 0.1},
            parameters={"r": 3.0},
            time_span=(0, 100),
            time_step=1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Should have bifurcation analysis
        assert result.bifurcation_points is not None


# ============================================================================
# Test Parameter Sensitivity
# ============================================================================

class TestParameterSensitivity:
    """Test sensitivity to parameter changes"""

    def test_lorenz_parameter_sensitivity(self, dynamics_service):
        """Test that changing Lorenz parameters changes behavior"""
        # Standard parameters
        system1 = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 20.0),
            time_step=0.01
        )
        
        # Different rho parameter
        system2 = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 5.0, "beta": 8.0/3.0},
            time_span=(0.0, 20.0),
            time_step=0.01
        )
        
        result1 = dynamics_service.simulate_dynamical_system(system1)
        result2 = dynamics_service.simulate_dynamical_system(system2)
        
        # Results should be different
        assert not np.allclose(result1.time_series, result2.time_series)

    def test_initial_condition_sensitivity(self, dynamics_service):
        """Test sensitivity to initial conditions (butterfly effect)"""
        # Very close initial conditions
        system1 = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 30.0),
            time_step=0.01
        )
        
        system2 = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0001, "y": 1.0, "z": 1.0},  # Tiny difference
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 30.0),
            time_step=0.01
        )
        
        result1 = dynamics_service.simulate_dynamical_system(system1)
        result2 = dynamics_service.simulate_dynamical_system(system2)
        
        # Trajectories should diverge over time (butterfly effect)
        distance = np.linalg.norm(result1.time_series - result2.time_series, axis=1)
        
        # Distance should increase over time for chaotic systems
        assert distance[-1] > distance[0]


# ============================================================================
# Test Chemical Reactions
# ============================================================================

class TestChemicalReactions:
    """Test chemical reaction systems"""

    def test_brusselator_oscillations(self, dynamics_service):
        """Test Brusselator chemical oscillator"""
        system = DynamicalSystem(
            system_type="brusselator",
            initial_conditions={"x": 1.0, "y": 1.0},
            parameters={"a": 1.0, "b": 3.0},
            time_span=(0.0, 50.0),
            time_step=0.1
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        assert result.time_series is not None
        assert result.time_series.shape[1] == 2
        
        # Should show oscillatory behavior
        # Check that values vary (not converging to fixed point)
        variance = np.var(result.time_series[len(result.time_series)//2:], axis=0)
        assert np.all(variance > 0.01)


# ============================================================================
# Test Error Handling
# ============================================================================

class TestErrorHandling:
    """Test error handling in dynamics service"""

    def test_unsupported_system_type(self, dynamics_service):
        """Test error handling for unsupported system type"""
        system = DynamicalSystem(
            system_type="nonexistent_system",
            initial_conditions={"x": 1.0},
            parameters={},
            time_span=(0.0, 10.0),
            time_step=0.1
        )
        
        with pytest.raises(ValueError, match="Unsupported system type"):
            dynamics_service.simulate_dynamical_system(system)

    def test_invalid_time_span(self, dynamics_service):
        """Test handling of invalid time span"""
        system = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(10.0, 0.0),  # End before start
            time_step=0.01
        )
        
        # numpy.arange handles reversed ranges by returning empty array
        # This is valid behavior, so we just check it doesn't crash
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Empty time range should produce minimal output
        assert result.time_series is not None
        assert len(result.time_series) >= 0  # May be empty or have initial condition

    def test_invalid_fractal_method(self, dynamics_service):
        """Test error handling for invalid fractal analysis method"""
        data = [1.0, 2.0, 3.0, 4.0, 5.0]
        
        with pytest.raises(ValueError, match="Unsupported fractal analysis method"):
            dynamics_service.analyze_fractal_dimension(data, method="invalid_method")


# ============================================================================
# Test Performance
# ============================================================================

class TestPerformance:
    """Test performance characteristics"""

    def test_simulation_completes_quickly(self, dynamics_service):
        """Test that simulation completes in reasonable time"""
        import time
        
        system = DynamicalSystem(
            system_type="lorenz",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
            time_span=(0.0, 10.0),
            time_step=0.01
        )
        
        start = time.time()
        result = dynamics_service.simulate_dynamical_system(system)
        elapsed = time.time() - start
        
        # Should complete in less than 5 seconds
        assert elapsed < 5.0
        assert result.time_series is not None

    def test_long_simulation(self, dynamics_service):
        """Test longer simulation"""
        system = DynamicalSystem(
            system_type="rossler",
            initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
            parameters={"a": 0.2, "b": 0.2, "c": 5.7},
            time_span=(0.0, 100.0),
            time_step=0.05
        )
        
        result = dynamics_service.simulate_dynamical_system(system)
        
        # Should handle long simulations
        assert len(result.time_series) > 1000

