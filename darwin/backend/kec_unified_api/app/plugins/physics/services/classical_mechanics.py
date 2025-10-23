"""
Classical Mechanics Service for Physics Plugin

This service provides analysis and calculations for classical mechanics
including kinematics, dynamics, and energy systems.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import math
from datetime import datetime

logger = logging.getLogger(__name__)

class MotionType(Enum):
    """Types of motion"""
    LINEAR = "linear"
    CIRCULAR = "circular"
    PARABOLIC = "parabolic"
    HARMONIC = "harmonic"
    ROTATIONAL = "rotational"
    OSCILLATORY = "oscillatory"

class ForceType(Enum):
    """Types of forces"""
    GRAVITATIONAL = "gravitational"
    ELECTROMAGNETIC = "electromagnetic"
    NORMAL = "normal"
    FRICTION = "friction"
    TENSION = "tension"
    SPRING = "spring"
    CENTRIPETAL = "centripetal"
    APPLIED = "applied"

class EnergyType(Enum):
    """Types of energy"""
    KINETIC = "kinetic"
    POTENTIAL = "potential"
    MECHANICAL = "mechanical"
    THERMAL = "thermal"
    ELECTRICAL = "electrical"
    MAGNETIC = "magnetic"
    GRAVITATIONAL = "gravitational"
    ELASTIC = "elastic"

@dataclass
class Vector3D:
    """3D vector representation"""
    x: float
    y: float
    z: float
    
    def magnitude(self) -> float:
        """Calculate vector magnitude"""
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def unit_vector(self) -> 'Vector3D':
        """Get unit vector"""
        mag = self.magnitude()
        if mag == 0:
            return Vector3D(0, 0, 0)
        return Vector3D(self.x/mag, self.y/mag, self.z/mag)
    
    def dot_product(self, other: 'Vector3D') -> float:
        """Calculate dot product with another vector"""
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def cross_product(self, other: 'Vector3D') -> 'Vector3D':
        """Calculate cross product with another vector"""
        return Vector3D(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )

@dataclass
class Position:
    """Position in 3D space"""
    x: float
    y: float
    z: float
    timestamp: float = 0.0

@dataclass
class Velocity:
    """Velocity in 3D space"""
    vx: float
    vy: float
    vz: float
    timestamp: float = 0.0

@dataclass
class Acceleration:
    """Acceleration in 3D space"""
    ax: float
    ay: float
    az: float
    timestamp: float = 0.0

@dataclass
class Force:
    """Force vector"""
    fx: float
    fy: float
    fz: float
    force_type: ForceType
    magnitude: float = 0.0
    
    def __post_init__(self):
        if self.magnitude == 0.0:
            self.magnitude = math.sqrt(self.fx**2 + self.fy**2 + self.fz**2)

@dataclass
class Mass:
    """Mass properties"""
    value: float
    unit: str = "kg"
    center_of_mass: Vector3D = field(default_factory=lambda: Vector3D(0, 0, 0))
    moment_of_inertia: Dict[str, float] = field(default_factory=dict)

@dataclass
class MotionState:
    """Complete motion state"""
    position: Position
    velocity: Velocity
    acceleration: Acceleration
    forces: List[Force] = field(default_factory=list)
    mass: Mass = field(default_factory=lambda: Mass(1.0))
    energy: Dict[EnergyType, float] = field(default_factory=dict)

@dataclass
class MotionAnalysis:
    """Analysis of motion"""
    motion_type: MotionType
    trajectory: List[Position]
    velocity_profile: List[Velocity]
    acceleration_profile: List[Acceleration]
    energy_analysis: Dict[str, Any]
    force_analysis: Dict[str, Any]
    kinematic_equations: Dict[str, Any]
    conservation_laws: Dict[str, Any]

class ClassicalMechanicsService:
    """Service for classical mechanics calculations and analysis"""
    
    def __init__(self):
        self.gravitational_constant = 6.67430e-11  # m³/kg/s²
        self.earth_gravity = 9.81  # m/s²
        self.earth_mass = 5.972e24  # kg
        self.earth_radius = 6.371e6  # m
        
    def analyze_motion(
        self,
        initial_position: Position,
        initial_velocity: Velocity,
        forces: List[Force],
        mass: Mass,
        time_span: float,
        time_step: float = 0.01
    ) -> MotionAnalysis:
        """
        Analyze motion under given forces
        
        Args:
            initial_position: Initial position
            initial_velocity: Initial velocity
            forces: List of forces acting on the object
            mass: Mass of the object
            time_span: Total time to simulate
            time_step: Time step for simulation
            
        Returns:
            Motion analysis
        """
        try:
            # Generate trajectory
            trajectory, velocity_profile, acceleration_profile = self._simulate_motion(
                initial_position, initial_velocity, forces, mass, time_span, time_step
            )
            
            # Determine motion type
            motion_type = self._determine_motion_type(trajectory, velocity_profile, acceleration_profile)
            
            # Analyze energy
            energy_analysis = self._analyze_energy(trajectory, velocity_profile, forces, mass)
            
            # Analyze forces
            force_analysis = self._analyze_forces(forces, trajectory, velocity_profile, acceleration_profile, mass)
            
            # Generate kinematic equations
            kinematic_equations = self._generate_kinematic_equations(
                trajectory, velocity_profile, acceleration_profile
            )
            
            # Check conservation laws
            conservation_laws = self._check_conservation_laws(
                trajectory, velocity_profile, forces, mass
            )
            
            return MotionAnalysis(
                motion_type=motion_type,
                trajectory=trajectory,
                velocity_profile=velocity_profile,
                acceleration_profile=acceleration_profile,
                energy_analysis=energy_analysis,
                force_analysis=force_analysis,
                kinematic_equations=kinematic_equations,
                conservation_laws=conservation_laws
            )
            
        except Exception as e:
            logger.error(f"Error analyzing motion: {e}")
            raise
    
    def _simulate_motion(
        self,
        initial_position: Position,
        initial_velocity: Velocity,
        forces: List[Force],
        mass: Mass,
        time_span: float,
        time_step: float
    ) -> Tuple[List[Position], List[Velocity], List[Acceleration]]:
        """Simulate motion using numerical integration"""
        trajectory = [initial_position]
        velocity_profile = [initial_velocity]
        acceleration_profile = []
        
        current_pos = Position(initial_position.x, initial_position.y, initial_position.z, 0.0)
        current_vel = Velocity(initial_velocity.vx, initial_velocity.vy, initial_velocity.vz, 0.0)
        
        time_points = np.arange(0, time_span + time_step, time_step)
        
        for i, t in enumerate(time_points[1:], 1):
            # Calculate net force
            net_force = self._calculate_net_force(forces, current_pos, current_vel, t)
            
            # Calculate acceleration
            accel = Acceleration(
                net_force.fx / mass.value,
                net_force.fy / mass.value,
                net_force.fz / mass.value,
                t
            )
            acceleration_profile.append(accel)
            
            # Update velocity (Euler method)
            new_vel = Velocity(
                current_vel.vx + accel.ax * time_step,
                current_vel.vy + accel.ay * time_step,
                current_vel.vz + accel.az * time_step,
                t
            )
            velocity_profile.append(new_vel)
            
            # Update position
            new_pos = Position(
                current_pos.x + current_vel.vx * time_step + 0.5 * accel.ax * time_step**2,
                current_pos.y + current_vel.vy * time_step + 0.5 * accel.ay * time_step**2,
                current_pos.z + current_vel.vz * time_step + 0.5 * accel.az * time_step**2,
                t
            )
            trajectory.append(new_pos)
            
            # Update current state
            current_pos = new_pos
            current_vel = new_vel
        
        return trajectory, velocity_profile, acceleration_profile
    
    def _calculate_net_force(
        self,
        forces: List[Force],
        position: Position,
        velocity: Velocity,
        time: float
    ) -> Force:
        """Calculate net force at given position and time"""
        net_fx = 0.0
        net_fy = 0.0
        net_fz = 0.0
        
        for force in forces:
            # Calculate force components (may be position/time dependent)
            fx, fy, fz = self._calculate_force_components(force, position, velocity, time)
            net_fx += fx
            net_fy += fy
            net_fz += fz
        
        return Force(net_fx, net_fy, net_fz, ForceType.APPLIED)
    
    def _calculate_force_components(
        self,
        force: Force,
        position: Position,
        velocity: Velocity,
        time: float
    ) -> Tuple[float, float, float]:
        """Calculate force components based on force type and current state"""
        if force.force_type == ForceType.GRAVITATIONAL:
            # Gravitational force (simplified - always downward)
            return 0.0, 0.0, -self.earth_gravity * 1.0  # Assuming 1kg mass
        
        elif force.force_type == ForceType.SPRING:
            # Spring force (Hooke's law)
            # Assuming spring is at origin
            k = 10.0  # Spring constant
            displacement = math.sqrt(position.x**2 + position.y**2 + position.z**2)
            if displacement > 0:
                return -k * position.x, -k * position.y, -k * position.z
            return 0.0, 0.0, 0.0
        
        elif force.force_type == ForceType.FRICTION:
            # Friction force (opposite to velocity direction)
            friction_coefficient = 0.1
            speed = math.sqrt(velocity.vx**2 + velocity.vy**2 + velocity.vz**2)
            if speed > 0:
                return -friction_coefficient * velocity.vx, -friction_coefficient * velocity.vy, -friction_coefficient * velocity.vz
            return 0.0, 0.0, 0.0
        
        elif force.force_type == ForceType.CENTRIPETAL:
            # Centripetal force (toward center of circular motion)
            # Assuming circular motion in xy plane
            radius = math.sqrt(position.x**2 + position.y**2)
            if radius > 0:
                speed = math.sqrt(velocity.vx**2 + velocity.vy**2)
                centripetal_accel = speed**2 / radius
                return -centripetal_accel * position.x / radius, -centripetal_accel * position.y / radius, 0.0
            return 0.0, 0.0, 0.0
        
        else:
            # Constant force
            return force.fx, force.fy, force.fz
    
    def _determine_motion_type(
        self,
        trajectory: List[Position],
        velocity_profile: List[Velocity],
        acceleration_profile: List[Acceleration]
    ) -> MotionType:
        """Determine the type of motion from trajectory data"""
        if len(trajectory) < 3:
            return MotionType.LINEAR
        
        # Check for circular motion
        if self._is_circular_motion(trajectory):
            return MotionType.CIRCULAR
        
        # Check for parabolic motion
        if self._is_parabolic_motion(trajectory):
            return MotionType.PARABOLIC
        
        # Check for harmonic motion
        if self._is_harmonic_motion(trajectory):
            return MotionType.HARMONIC
        
        # Check for oscillatory motion
        if self._is_oscillatory_motion(trajectory):
            return MotionType.OSCILLATORY
        
        # Default to linear
        return MotionType.LINEAR
    
    def _is_circular_motion(self, trajectory: List[Position]) -> bool:
        """Check if motion is circular"""
        if len(trajectory) < 10:
            return False
        
        # Calculate distances from potential center
        center_x = sum(pos.x for pos in trajectory) / len(trajectory)
        center_y = sum(pos.y for pos in trajectory) / len(trajectory)
        
        distances = []
        for pos in trajectory:
            dist = math.sqrt((pos.x - center_x)**2 + (pos.y - center_y)**2)
            distances.append(dist)
        
        # Check if distances are approximately constant
        avg_distance = sum(distances) / len(distances)
        variance = sum((d - avg_distance)**2 for d in distances) / len(distances)
        
        return variance < (avg_distance * 0.1)**2  # 10% tolerance
    
    def _is_parabolic_motion(self, trajectory: List[Position]) -> bool:
        """Check if motion is parabolic"""
        if len(trajectory) < 5:
            return False
        
        # Check if y vs x follows a parabola
        x_values = [pos.x for pos in trajectory]
        y_values = [pos.y for pos in trajectory]
        
        # Simple check: if y = ax² + bx + c fits well
        try:
            # Use numpy for polynomial fitting
            coeffs = np.polyfit(x_values, y_values, 2)
            y_fitted = np.polyval(coeffs, x_values)
            
            # Calculate R²
            ss_res = sum((y_values[i] - y_fitted[i])**2 for i in range(len(y_values)))
            ss_tot = sum((y - sum(y_values)/len(y_values))**2 for y in y_values)
            r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
            
            return r_squared > 0.9
        except:
            return False
    
    def _is_harmonic_motion(self, trajectory: List[Position]) -> bool:
        """Check if motion is harmonic (sinusoidal)"""
        if len(trajectory) < 10:
            return False
        
        # Check if position follows sinusoidal pattern
        x_values = [pos.x for pos in trajectory]
        t_values = [pos.timestamp for pos in trajectory]
        
        try:
            # Try to fit sinusoidal function
            # This is a simplified check
            if len(set(x_values)) > 1:  # Not constant
                # Check for periodicity
                return self._has_periodicity(x_values)
        except:
            pass
        
        return False
    
    def _is_oscillatory_motion(self, trajectory: List[Position]) -> bool:
        """Check if motion is oscillatory"""
        if len(trajectory) < 6:
            return False
        
        # Check for back-and-forth motion
        x_values = [pos.x for pos in trajectory]
        
        # Count direction changes
        direction_changes = 0
        for i in range(1, len(x_values) - 1):
            if (x_values[i] > x_values[i-1] and x_values[i+1] < x_values[i]) or \
               (x_values[i] < x_values[i-1] and x_values[i+1] > x_values[i]):
                direction_changes += 1
        
        return direction_changes >= 2
    
    def _has_periodicity(self, values: List[float]) -> bool:
        """Check if values show periodicity"""
        if len(values) < 6:
            return False
        
        # Simple periodicity check
        # Look for repeating patterns
        for period in range(2, len(values) // 2):
            if self._check_period(values, period):
                return True
        
        return False
    
    def _check_period(self, values: List[float], period: int) -> bool:
        """Check if values repeat with given period"""
        if len(values) < 2 * period:
            return False
        
        # Check if first period matches second period
        first_period = values[:period]
        second_period = values[period:2*period]
        
        # Calculate difference
        diff = sum(abs(first_period[i] - second_period[i]) for i in range(period))
        avg_magnitude = sum(abs(v) for v in first_period) / period
        
        return diff < avg_magnitude * 0.1  # 10% tolerance
    
    def _analyze_energy(
        self,
        trajectory: List[Position],
        velocity_profile: List[Velocity],
        forces: List[Force],
        mass: Mass
    ) -> Dict[str, Any]:
        """Analyze energy throughout the motion"""
        energy_analysis = {
            "kinetic_energy": [],
            "potential_energy": [],
            "total_mechanical_energy": [],
            "energy_conservation": False,
            "energy_loss": 0.0,
            "energy_sources": [],
            "energy_sinks": []
        }
        
        for i, (pos, vel) in enumerate(zip(trajectory, velocity_profile)):
            # Kinetic energy
            speed = math.sqrt(vel.vx**2 + vel.vy**2 + vel.vz**2)
            ke = 0.5 * mass.value * speed**2
            energy_analysis["kinetic_energy"].append(ke)
            
            # Potential energy (gravitational)
            pe = mass.value * self.earth_gravity * pos.z
            energy_analysis["potential_energy"].append(pe)
            
            # Total mechanical energy
            total_energy = ke + pe
            energy_analysis["total_mechanical_energy"].append(total_energy)
        
        # Check energy conservation
        if len(energy_analysis["total_mechanical_energy"]) > 1:
            initial_energy = energy_analysis["total_mechanical_energy"][0]
            final_energy = energy_analysis["total_mechanical_energy"][-1]
            energy_change = abs(final_energy - initial_energy)
            energy_analysis["energy_loss"] = energy_change
            energy_analysis["energy_conservation"] = energy_change < initial_energy * 0.05  # 5% tolerance
        
        # Identify energy sources and sinks
        energy_analysis["energy_sources"] = self._identify_energy_sources(forces)
        energy_analysis["energy_sinks"] = self._identify_energy_sinks(forces)
        
        return energy_analysis
    
    def _identify_energy_sources(self, forces: List[Force]) -> List[str]:
        """Identify forces that add energy to the system"""
        sources = []
        for force in forces:
            if force.force_type == ForceType.APPLIED:
                sources.append("Applied force")
            elif force.force_type == ForceType.SPRING:
                sources.append("Spring potential energy")
        return sources
    
    def _identify_energy_sinks(self, forces: List[Force]) -> List[str]:
        """Identify forces that remove energy from the system"""
        sinks = []
        for force in forces:
            if force.force_type == ForceType.FRICTION:
                sinks.append("Friction")
            elif force.force_type == ForceType.NORMAL:
                sinks.append("Normal force (if dissipative)")
        return sinks
    
    def _analyze_forces(
        self,
        forces: List[Force],
        trajectory: List[Position],
        velocity_profile: List[Velocity],
        acceleration_profile: List[Acceleration],
        mass: Mass
    ) -> Dict[str, Any]:
        """Analyze forces throughout the motion"""
        force_analysis = {
            "force_types": [force.force_type.value for force in forces],
            "net_force_magnitude": [],
            "force_components": {
                "x": [],
                "y": [],
                "z": []
            },
            "force_balance": {},
            "dominant_forces": [],
            "force_work": []
        }
        
        for i, (pos, vel, accel) in enumerate(zip(trajectory, velocity_profile, acceleration_profile)):
            # Calculate net force from acceleration
            net_fx = mass.value * accel.ax
            net_fy = mass.value * accel.ay
            net_fz = mass.value * accel.az
            
            net_magnitude = math.sqrt(net_fx**2 + net_fy**2 + net_fz**2)
            force_analysis["net_force_magnitude"].append(net_magnitude)
            
            force_analysis["force_components"]["x"].append(net_fx)
            force_analysis["force_components"]["y"].append(net_fy)
            force_analysis["force_components"]["z"].append(net_fz)
            
            # Calculate work done by forces
            if i > 0:
                displacement = Vector3D(
                    pos.x - trajectory[i-1].x,
                    pos.y - trajectory[i-1].y,
                    pos.z - trajectory[i-1].z
                )
                work = net_fx * displacement.x + net_fy * displacement.y + net_fz * displacement.z
                force_analysis["force_work"].append(work)
        
        # Analyze force balance
        force_analysis["force_balance"] = self._analyze_force_balance(forces)
        
        # Identify dominant forces
        force_analysis["dominant_forces"] = self._identify_dominant_forces(forces)
        
        return force_analysis
    
    def _analyze_force_balance(self, forces: List[Force]) -> Dict[str, Any]:
        """Analyze force balance in the system"""
        balance = {
            "total_forces": len(forces),
            "force_magnitudes": [force.magnitude for force in forces],
            "force_directions": [self._get_force_direction(force) for force in forces],
            "equilibrium": False
        }
        
        # Check for equilibrium
        total_fx = sum(force.fx for force in forces)
        total_fy = sum(force.fy for force in forces)
        total_fz = sum(force.fz for force in forces)
        
        total_magnitude = math.sqrt(total_fx**2 + total_fy**2 + total_fz**2)
        balance["equilibrium"] = total_magnitude < 1e-6  # Near zero
        
        return balance
    
    def _get_force_direction(self, force: Force) -> str:
        """Get direction of force as string"""
        if abs(force.fx) > abs(force.fy) and abs(force.fx) > abs(force.fz):
            return "x" if force.fx > 0 else "-x"
        elif abs(force.fy) > abs(force.fz):
            return "y" if force.fy > 0 else "-y"
        else:
            return "z" if force.fz > 0 else "-z"
    
    def _identify_dominant_forces(self, forces: List[Force]) -> List[str]:
        """Identify the most significant forces"""
        if not forces:
            return []
        
        # Sort by magnitude
        sorted_forces = sorted(forces, key=lambda f: f.magnitude, reverse=True)
        
        dominant = []
        for force in sorted_forces[:3]:  # Top 3 forces
            dominant.append(f"{force.force_type.value} (magnitude: {force.magnitude:.2f})")
        
        return dominant
    
    def _generate_kinematic_equations(
        self,
        trajectory: List[Position],
        velocity_profile: List[Velocity],
        acceleration_profile: List[Acceleration]
    ) -> Dict[str, Any]:
        """Generate kinematic equations from motion data"""
        equations = {
            "position_equations": {},
            "velocity_equations": {},
            "acceleration_equations": {},
            "derived_quantities": {}
        }
        
        if len(trajectory) < 2:
            return equations
        
        # Extract time series
        times = [pos.timestamp for pos in trajectory]
        x_positions = [pos.x for pos in trajectory]
        y_positions = [pos.y for pos in trajectory]
        z_positions = [pos.z for pos in trajectory]
        
        # Try to fit polynomial equations
        try:
            # Position equations
            if len(set(x_positions)) > 1:
                x_coeffs = np.polyfit(times, x_positions, min(3, len(times)-1))
                equations["position_equations"]["x"] = {
                    "coefficients": x_coeffs.tolist(),
                    "equation": self._format_polynomial_equation(x_coeffs, "t")
                }
            
            if len(set(y_positions)) > 1:
                y_coeffs = np.polyfit(times, y_positions, min(3, len(times)-1))
                equations["position_equations"]["y"] = {
                    "coefficients": y_coeffs.tolist(),
                    "equation": self._format_polynomial_equation(y_coeffs, "t")
                }
            
            if len(set(z_positions)) > 1:
                z_coeffs = np.polyfit(times, z_positions, min(3, len(times)-1))
                equations["position_equations"]["z"] = {
                    "coefficients": z_coeffs.tolist(),
                    "equation": self._format_polynomial_equation(z_coeffs, "t")
                }
        except:
            pass
        
        # Calculate derived quantities
        if len(trajectory) > 1:
            total_distance = 0.0
            for i in range(1, len(trajectory)):
                dx = trajectory[i].x - trajectory[i-1].x
                dy = trajectory[i].y - trajectory[i-1].y
                dz = trajectory[i].z - trajectory[i-1].z
                total_distance += math.sqrt(dx**2 + dy**2 + dz**2)
            
            equations["derived_quantities"]["total_distance"] = total_distance
            equations["derived_quantities"]["average_speed"] = total_distance / (times[-1] - times[0]) if times[-1] > times[0] else 0
        
        return equations
    
    def _format_polynomial_equation(self, coeffs: np.ndarray, variable: str) -> str:
        """Format polynomial coefficients as equation string"""
        if len(coeffs) == 0:
            return "0"
        
        terms = []
        for i, coeff in enumerate(coeffs):
            if abs(coeff) < 1e-10:
                continue
            
            if i == 0:
                terms.append(f"{coeff:.3f}")
            elif i == 1:
                terms.append(f"{coeff:.3f}{variable}")
            else:
                terms.append(f"{coeff:.3f}{variable}^{i}")
        
        if not terms:
            return "0"
        
        return " + ".join(terms).replace("+ -", "- ")
    
    def _check_conservation_laws(
        self,
        trajectory: List[Position],
        velocity_profile: List[Velocity],
        forces: List[Force],
        mass: Mass
    ) -> Dict[str, Any]:
        """Check conservation laws"""
        conservation = {
            "momentum_conservation": False,
            "energy_conservation": False,
            "angular_momentum_conservation": False,
            "conservation_violations": []
        }
        
        if len(trajectory) < 2:
            return conservation
        
        # Check momentum conservation
        initial_momentum = Vector3D(
            mass.value * velocity_profile[0].vx,
            mass.value * velocity_profile[0].vy,
            mass.value * velocity_profile[0].vz
        )
        
        final_momentum = Vector3D(
            mass.value * velocity_profile[-1].vx,
            mass.value * velocity_profile[-1].vy,
            mass.value * velocity_profile[-1].vz
        )
        
        momentum_change = Vector3D(
            final_momentum.x - initial_momentum.x,
            final_momentum.y - initial_momentum.y,
            final_momentum.z - initial_momentum.z
        )
        
        momentum_change_magnitude = momentum_change.magnitude()
        initial_momentum_magnitude = initial_momentum.magnitude()
        
        conservation["momentum_conservation"] = momentum_change_magnitude < initial_momentum_magnitude * 0.05
        
        if not conservation["momentum_conservation"]:
            conservation["conservation_violations"].append("Momentum not conserved")
        
        # Check energy conservation (already calculated in energy analysis)
        # This would be set based on the energy analysis results
        
        return conservation
    
    def calculate_projectile_motion(
        self,
        initial_velocity: float,
        launch_angle: float,
        initial_height: float = 0.0,
        time_span: float = 10.0
    ) -> MotionAnalysis:
        """
        Calculate projectile motion
        
        Args:
            initial_velocity: Initial velocity magnitude
            launch_angle: Launch angle in degrees
            initial_height: Initial height
            time_span: Time to simulate
            
        Returns:
            Motion analysis
        """
        # Convert angle to radians
        angle_rad = math.radians(launch_angle)
        
        # Initial velocity components
        vx0 = initial_velocity * math.cos(angle_rad)
        vy0 = initial_velocity * math.sin(angle_rad)
        
        # Initial position and velocity
        initial_pos = Position(0.0, initial_height, 0.0)
        initial_vel = Velocity(vx0, vy0, 0.0)
        
        # Forces (only gravity)
        gravity_force = Force(0.0, 0.0, -self.earth_gravity, ForceType.GRAVITATIONAL)
        forces = [gravity_force]
        
        # Mass
        mass = Mass(1.0)  # 1 kg
        
        return self.analyze_motion(initial_pos, initial_vel, forces, mass, time_span)
    
    def calculate_circular_motion(
        self,
        radius: float,
        angular_velocity: float,
        center: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        time_span: float = 10.0
    ) -> MotionAnalysis:
        """
        Calculate circular motion
        
        Args:
            radius: Radius of circular path
            angular_velocity: Angular velocity in rad/s
            center: Center of circular motion
            time_span: Time to simulate
            
        Returns:
            Motion analysis
        """
        # Initial position (on circle)
        initial_pos = Position(center[0] + radius, center[1], center[2])
        
        # Initial velocity (tangential)
        initial_vel = Velocity(0.0, radius * angular_velocity, 0.0)
        
        # Centripetal force
        centripetal_force = Force(-radius * angular_velocity**2, 0.0, 0.0, ForceType.CENTRIPETAL)
        forces = [centripetal_force]
        
        # Mass
        mass = Mass(1.0)  # 1 kg
        
        return self.analyze_motion(initial_pos, initial_vel, forces, mass, time_span)
    
    def calculate_harmonic_motion(
        self,
        amplitude: float,
        frequency: float,
        phase: float = 0.0,
        time_span: float = 10.0
    ) -> MotionAnalysis:
        """
        Calculate simple harmonic motion
        
        Args:
            amplitude: Amplitude of oscillation
            frequency: Frequency in Hz
            phase: Phase angle in radians
            time_span: Time to simulate
            
        Returns:
            Motion analysis
        """
        # Spring constant from frequency
        mass = Mass(1.0)  # 1 kg
        k = mass.value * (2 * math.pi * frequency)**2
        
        # Initial position and velocity
        initial_pos = Position(amplitude * math.cos(phase), 0.0, 0.0)
        initial_vel = Velocity(-amplitude * 2 * math.pi * frequency * math.sin(phase), 0.0, 0.0)
        
        # Spring force
        spring_force = Force(-k, 0.0, 0.0, ForceType.SPRING)
        forces = [spring_force]
        
        return self.analyze_motion(initial_pos, initial_vel, forces, mass, time_span)
    
    def get_physics_constants(self) -> Dict[str, Any]:
        """Get physics constants"""
        return {
            "gravitational_constant": self.gravitational_constant,
            "earth_gravity": self.earth_gravity,
            "earth_mass": self.earth_mass,
            "earth_radius": self.earth_radius,
            "speed_of_light": 299792458,  # m/s
            "planck_constant": 6.62607015e-34,  # J⋅s
            "boltzmann_constant": 1.380649e-23,  # J/K
            "avogadro_number": 6.02214076e23,  # mol⁻¹
            "elementary_charge": 1.602176634e-19,  # C
            "electron_mass": 9.10938356e-31,  # kg
            "proton_mass": 1.6726219e-27,  # kg
            "neutron_mass": 1.674927471e-27  # kg
        }