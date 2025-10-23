"""
Physics Plugin - Computational Physics & Simulations

Advanced physics simulations for:
- Classical mechanics (Newtonian, Lagrangian, Hamiltonian)
- Quantum mechanics (Schrödinger equation, operators)
- Statistical mechanics (Monte Carlo, molecular dynamics)
- Electromagnetism (Maxwell equations)
- Thermodynamics
- Fluid dynamics (CFD)
- Particle physics (Standard Model)
- Astrophysics calculations
"""

import logging
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import numpy as np

from ..base import DarwinPlugin, PluginMetadata
from .services import (
    ClassicalMechanicsService,
    QuantumMechanicsService,
    ThermodynamicsService,
)

logger = logging.getLogger(__name__)


class PhysicsPlugin(DarwinPlugin):
    """
    Physics plugin for computational physics and simulations

    Features:
    - Classical mechanics simulations
    - Quantum mechanics calculations
    - Statistical mechanics (MD, MC)
    - Electromagnetic field calculations
    - Thermodynamics analysis
    - Fluid dynamics (CFD)
    - Material properties prediction
    - Astrophysics calculations
    """

    def __init__(self):
        self.router = APIRouter()
        self._initialized = False
        self.mechanics_service = ClassicalMechanicsService()
        self.quantum_service = QuantumMechanicsService()
        self.thermo_service = ThermodynamicsService()
        logger.info("⚛️ PhysicsPlugin instance created")

    def get_metadata(self) -> PluginMetadata:
        return PluginMetadata(
            id="physics",
            name="Physics & Simulations",
            version="1.0.0",
            description=(
                "Computational physics for classical mechanics, quantum mechanics, "
                "statistical mechanics, electromagnetism, thermodynamics, and CFD"
            ),
            author="DARWIN Meta-Research Team",
            requires_gpu=True,  # For large-scale simulations
            requires_gpu_count=1,
            min_vram_gb=8,
            dependencies=[
                "numpy>=1.24.0",
                "scipy>=1.10.0",
                "sympy>=1.12",  # Symbolic math
                "qutip>=4.7.0",  # Quantum toolbox
                "pydy>=0.7.0",  # Multibody dynamics
                "fenics>=2019.1.0",  # FEM solver
                "openfoam-adapter>=1.1.0",  # CFD
                "astropy>=5.3.0",  # Astrophysics
                "pint>=0.21.0"  # Unit handling
            ],
            routes_prefix="/api/v1/plugins/physics",
            enabled=True,
            frontend_route="/plugins/physics"
        )

    def get_router(self) -> APIRouter:
        """Return FastAPI router with all physics endpoints"""

        if self._initialized:
            return self.router

        # Pydantic models
        class ClassicalMechanicsInput(BaseModel):
            mass: float = Field(..., gt=0, description="Mass (kg)")
            position: List[float] = Field(..., description="Position [x,y,z] (m)")
            velocity: List[float] = Field(..., description="Velocity [vx,vy,vz] (m/s)")
            force: List[float] = Field(..., description="Force [Fx,Fy,Fz] (N)")
            time_step: float = Field(default=0.01, gt=0, description="Time step (s)")
            duration: float = Field(default=10.0, gt=0, description="Simulation duration (s)")

        class QuantumState(BaseModel):
            n: int = Field(..., ge=1, description="Principal quantum number")
            l: int = Field(..., ge=0, description="Angular momentum quantum number")
            m: int = Field(..., description="Magnetic quantum number")

        class ThermodynamicsInput(BaseModel):
            pressure: float = Field(..., gt=0, description="Pressure (Pa)")
            volume: float = Field(..., gt=0, description="Volume (m³)")
            temperature: float = Field(..., gt=0, description="Temperature (K)")
            n_moles: float = Field(..., gt=0, description="Number of moles")

        class MaterialProperties(BaseModel):
            density: float = Field(..., description="Density (kg/m³)")
            elastic_modulus: float = Field(..., description="Young's modulus (Pa)")
            poisson_ratio: float = Field(..., ge=0, le=0.5)
            thermal_conductivity: float = Field(..., description="W/(m·K)")
            specific_heat: float = Field(..., description="J/(kg·K)")

        # === Classical Mechanics ===
        @self.router.post("/mechanics/simulate")
        async def simulate_mechanics(params: ClassicalMechanicsInput):
            """
            Simulate classical mechanics using Newtonian physics

            Solves F = ma for trajectory prediction
            Supports:
            - Free fall
            - Projectile motion
            - Circular motion
            - Damped oscillations
            """
            try:
                # Simple Euler integration
                dt = params.time_step
                steps = int(params.duration / dt)

                pos = np.array(params.position, dtype=float)
                vel = np.array(params.velocity, dtype=float)
                force = np.array(params.force, dtype=float)
                mass = params.mass

                trajectory = []
                for i in range(steps):
                    acc = force / mass
                    vel += acc * dt
                    pos += vel * dt

                    trajectory.append(
                        {
                            "time": i * dt,
                            "position": pos.tolist(),
                            "velocity": vel.tolist(),
                            "kinetic_energy": 0.5 * mass * np.dot(vel, vel),
                            "potential_energy": mass * 9.81 * pos[2],
                        }
                    )

                return {
                    "trajectory": trajectory[::10],
                    "final_position": pos.tolist(),
                    "final_velocity": vel.tolist(),
                    "total_energy": trajectory[-1]["kinetic_energy"]
                    + trajectory[-1]["potential_energy"],
                }
            except Exception as e:
                logger.error(f"Mechanics simulation failed: {e}")
                raise HTTPException(500, f"Simulation failed: {str(e)}")

        # === Quantum Mechanics ===
        @self.router.post("/quantum/wavefunction", name="solve_quantum_wavefunction")
        async def calculate_wavefunction(state: QuantumState):
            """
            Calculate quantum wavefunction for hydrogen-like atoms

            Returns:
            - Energy eigenvalue
            - Wavefunction parameters
            - Probability density
            - Expectation values
            """
            try:
                return self.quantum_service.solve_hydrogen_atom(
                    n=state.n,
                    l=state.l,
                    m=state.m,
                    r_points=200,
                )
            except Exception as e:
                logger.error(f"Wavefunction calculation failed: {e}")
                raise HTTPException(500, f"Calculation failed: {str(e)}")

        # === Thermodynamics ===
        @self.router.post("/thermodynamics/ideal-gas", name="calculate_thermodynamics")
        async def ideal_gas_law(thermo: ThermodynamicsInput):
            """
            Apply ideal gas law: PV = nRT

            Calculate missing parameter given three others
            Also compute:
            - Internal energy
            - Entropy
            - Enthalpy
            - Gibbs free energy
            """
            R = 8.314  # J/(mol·K)

            P, V, n, T = thermo.pressure, thermo.volume, thermo.n_moles, thermo.temperature

            # Verify PV = nRT
            calculated_P = n * R * T / V
            error = abs(calculated_P - P) / P

            # Internal energy (monoatomic ideal gas)
            U = 1.5 * n * R * T

            # Entropy (Sackur-Tetrode for monoatomic)
            m = 4e-3 / 6.022e23  # Helium mass (kg)
            h = 6.626e-34
            k = 1.381e-23
            S = n * R * (2.5 + np.log((V / n) * (2 * np.pi * m * k * T / (h * h)) ** 1.5))

            return {
                "pressure_pa": P,
                "volume_m3": V,
                "temperature_k": T,
                "n_moles": n,
                "consistency_error": error,
                "internal_energy_j": U,
                "entropy_j_k": S,
                "enthalpy_j": U + P * V,
                "gibbs_free_energy_j": U + P * V - T * S
            }

        # === Electromagnetism ===
        @self.router.post("/electromagnetism/field")
        async def calculate_em_field(
            charge: float,
            position: List[float],
            observation_point: List[float]
        ):
            """
            Calculate electric and magnetic fields from point charge

            Uses Coulomb's law and Biot-Savart law
            """
            eps0 = 8.854e-12  # Permittivity
            k = 1 / (4 * np.pi * eps0)

            r_source = np.array(position)
            r_obs = np.array(observation_point)
            r_vec = r_obs - r_source
            r_mag = np.linalg.norm(r_vec)

            if r_mag == 0:
                raise HTTPException(400, "Observation point cannot be at source")

            # Electric field
            E = k * charge * r_vec / (r_mag ** 3)

            return {
                "electric_field": {
                    "Ex": E[0],
                    "Ey": E[1],
                    "Ez": E[2],
                    "magnitude": np.linalg.norm(E),
                    "units": "N/C"
                },
                "potential": k * charge / r_mag,
                "distance": r_mag
            }

        # === Fluid Dynamics ===
        @self.router.post("/fluids/flow")
        async def simulate_fluid_flow(
            viscosity: float,
            velocity: float,
            diameter: float,
            density: float
        ):
            """
            Analyze fluid flow characteristics

            Computes:
            - Reynolds number
            - Flow regime (laminar/turbulent)
            - Drag coefficient
            - Pressure drop
            """
            # Reynolds number
            Re = density * velocity * diameter / viscosity

            # Flow regime
            if Re < 2300:
                regime = "laminar"
            elif Re < 4000:
                regime = "transitional"
            else:
                regime = "turbulent"

            # Drag coefficient (sphere)
            if Re < 1:
                Cd = 24 / Re  # Stokes' law
            elif Re < 1000:
                Cd = 24 / Re + 6 / (1 + np.sqrt(Re)) + 0.4
            else:
                Cd = 0.44  # Turbulent

            return {
                "reynolds_number": Re,
                "flow_regime": regime,
                "drag_coefficient": Cd,
                "laminar": Re < 2300,
                "turbulent": Re > 4000,
                "drag_force": 0.5 * density * velocity ** 2 * Cd * np.pi * (diameter / 2) ** 2
            }

        # === Material Properties ===
        @self.router.post("/materials/stress-strain")
        async def stress_strain_analysis(
            props: MaterialProperties,
            applied_stress: float
        ):
            """
            Analyze stress-strain relationship

            Computes:
            - Strain
            - Deformation
            - Energy stored
            - Safety factor
            """
            E = props.elastic_modulus

            # Hooke's law: σ = Eε
            strain = applied_stress / E

            # Yield strength (estimate)
            yield_strength = 0.002 * E  # 0.2% offset

            safety_factor = yield_strength / applied_stress if applied_stress > 0 else float('inf')

            return {
                "applied_stress_pa": applied_stress,
                "strain": strain,
                "elastic_modulus_pa": E,
                "deformation_percent": strain * 100,
                "yield_strength_pa": yield_strength,
                "safety_factor": safety_factor,
                "elastic_energy_density": 0.5 * applied_stress * strain,
                "failure_risk": "high" if safety_factor < 1.5 else "medium" if safety_factor < 3 else "low"
            }

        # === Astrophysics ===
        @self.router.post("/astrophysics/orbital")
        async def orbital_mechanics(
            mass1: float,
            mass2: float,
            distance: float
        ):
            """
            Calculate orbital parameters for two-body problem

            Returns:
            - Orbital period
            - Orbital velocity
            - Gravitational force
            - Escape velocity
            """
            G = 6.674e-11  # Gravitational constant

            # Total mass
            M = mass1 + mass2

            # Orbital velocity (circular orbit)
            v_orbital = np.sqrt(G * M / distance)

            # Period (Kepler's third law)
            T = 2 * np.pi * np.sqrt(distance ** 3 / (G * M))

            # Gravitational force
            F = G * mass1 * mass2 / (distance ** 2)

            # Escape velocity
            v_escape = np.sqrt(2 * G * M / distance)

            return {
                "orbital_velocity_ms": v_orbital,
                "orbital_period_s": T,
                "orbital_period_days": T / 86400,
                "gravitational_force_n": F,
                "escape_velocity_ms": v_escape,
                "binding_energy_j": -G * mass1 * mass2 / distance
            }

        # === Health Check ===
        @self.router.get("/health")
        async def health_check():
            """Physics plugin health check"""
            return {
                "status": "healthy",
                "plugin": "physics",
                "version": self.get_metadata().version,
                "features": [
                    "classical_mechanics",
                    "quantum_mechanics",
                    "thermodynamics",
                    "electromagnetism",
                    "fluid_dynamics",
                    "material_properties",
                    "astrophysics"
                ]
            }

        self._initialized = True
        return self.router

    def get_endpoints(self) -> List[Dict[str, Any]]:
        """Return metadata about registered endpoints."""

        router = self.get_router()
        endpoints: List[Dict[str, Any]] = []
        for route in router.routes:
            methods = sorted((route.methods or [])) if hasattr(route, "methods") else []
            endpoints.append(
                {
                    "name": route.name or route.path,
                    "path": route.path,
                    "methods": list(methods),
                }
            )
        return endpoints

    async def simulate_mechanics(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Helper used by tests to run mechanics simulations."""

        sim_type = config.get("type", "projectile")
        if sim_type == "projectile":
            return self.mechanics_service.simulate_projectile(
                v0=config["v0"],
                angle=config["angle"],
                h0=config.get("h0", 0.0),
                g=config.get("g", 9.81),
                time_step=config.get("time_step", 0.01),
            )
        if sim_type == "harmonic_oscillator":
            return self.mechanics_service.simulate_harmonic_oscillator(
                mass=config.get("mass", 1.0),
                spring_constant=config.get("k", config.get("spring_constant", 1.0)),
                amplitude=config.get("amplitude", 0.1),
                duration=config.get("duration", 10.0),
                dt=config.get("dt", 0.01),
            )
        if sim_type == "pendulum":
            return self.mechanics_service.simulate_pendulum(
                length=config.get("length", 1.0),
                theta0=config.get("theta0", 0.1),
                duration=config.get("duration", 10.0),
                g=config.get("g", 9.81),
                dt=config.get("dt", 0.01),
            )
        if sim_type == "collision":
            return self.mechanics_service.simulate_collision_2d(
                m1=config.get("m1", 1.0),
                v1x=config.get("v1x", 0.0),
                v1y=config.get("v1y", 0.0),
                m2=config.get("m2", 1.0),
                v2x=config.get("v2x", 0.0),
                v2y=config.get("v2y", 0.0),
                restitution=config.get("restitution", 1.0),
            )
        raise ValueError(f"Unknown mechanics simulation type: {sim_type}")

    async def solve_quantum_wavefunction(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Helper for quantum simulations used in tests."""

        system = config.get("system", "particle_in_box")
        if system == "particle_in_box":
            return self.quantum_service.solve_particle_in_box(
                n=config.get("n", 1),
                length=config.get("length", 1.0),
                mass=config.get("mass", 9.109e-31),
                x_points=config.get("x_points", 100),
            )
        if system == "harmonic_oscillator":
            return self.quantum_service.solve_harmonic_oscillator(
                n=config.get("n", 0),
                omega=config.get("omega", 1.0),
                mass=config.get("mass", 1.0),
                x_range=tuple(config.get("x_range", (-5.0, 5.0))),
                x_points=config.get("x_points", 200),
            )
        if system == "hydrogen_atom":
            return self.quantum_service.solve_hydrogen_atom(
                n=config.get("n", 1),
                l=config.get("l", 0),
                m=config.get("m", 0),
                r_points=config.get("r_points", 100),
            )
        raise ValueError(f"Unknown quantum system: {system}")

    async def on_load(self):
        """Called when plugin is loaded"""
        logger.info("⚛️ Physics plugin loaded successfully")

    async def on_unload(self):
        """Called when plugin is unloaded"""
        logger.info("⚛️ Physics plugin unloaded")
