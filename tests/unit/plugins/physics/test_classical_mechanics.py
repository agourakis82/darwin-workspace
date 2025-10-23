"""
Unit Tests for Classical Mechanics Service (Physics Plugin)
Tests Vector3D, kinematics, dynamics, and energy calculations
"""

import pytest
import math
from darwin.backend.kec_unified_api.app.plugins.physics.services.classical_mechanics import (
    Vector3D,
    Position,
    Velocity,
    Acceleration,
    Force,
    Mass,
    MotionType,
    ForceType,
    EnergyType
)


class TestVector3D:
    """Test suite for Vector3D"""

    def test_vector_creation(self):
        """Test creating a 3D vector"""
        v = Vector3D(3.0, 4.0, 0.0)
        assert v.x == 3.0
        assert v.y == 4.0
        assert v.z == 0.0

    def test_vector_magnitude(self):
        """Test vector magnitude calculation"""
        v = Vector3D(3.0, 4.0, 0.0)
        assert v.magnitude() == 5.0  # 3-4-5 triangle
        
        v2 = Vector3D(1.0, 0.0, 0.0)
        assert v2.magnitude() == 1.0

    def test_vector_unit_vector(self):
        """Test unit vector calculation"""
        v = Vector3D(3.0, 4.0, 0.0)
        unit = v.unit_vector()
        
        assert math.isclose(unit.magnitude(), 1.0, rel_tol=1e-9)
        assert math.isclose(unit.x, 0.6, rel_tol=1e-9)
        assert math.isclose(unit.y, 0.8, rel_tol=1e-9)

    def test_vector_zero_magnitude(self):
        """Test zero vector"""
        v = Vector3D(0.0, 0.0, 0.0)
        assert v.magnitude() == 0.0
        
        unit = v.unit_vector()
        assert unit.x == 0.0
        assert unit.y == 0.0
        assert unit.z == 0.0

    def test_vector_dot_product(self):
        """Test dot product calculation"""
        v1 = Vector3D(1.0, 0.0, 0.0)
        v2 = Vector3D(0.0, 1.0, 0.0)
        
        # Perpendicular vectors have dot product = 0
        assert v1.dot_product(v2) == 0.0
        
        v3 = Vector3D(1.0, 1.0, 0.0)
        v4 = Vector3D(1.0, 1.0, 0.0)
        
        # Parallel vectors
        assert v3.dot_product(v4) == 2.0

    def test_vector_cross_product(self):
        """Test cross product calculation"""
        # i × j = k
        i = Vector3D(1.0, 0.0, 0.0)
        j = Vector3D(0.0, 1.0, 0.0)
        k = i.cross_product(j)
        
        assert k.x == 0.0
        assert k.y == 0.0
        assert k.z == 1.0
        
        # Parallel vectors have zero cross product
        v1 = Vector3D(2.0, 0.0, 0.0)
        v2 = Vector3D(4.0, 0.0, 0.0)
        result = v1.cross_product(v2)
        
        assert result.magnitude() == 0.0


class TestMotionDataClasses:
    """Test suite for Position, Velocity, Acceleration"""

    def test_position_creation(self):
        """Test creating a position"""
        pos = Position(x=10.0, y=5.0, z=2.0, timestamp=1.0)
        
        assert pos.x == 10.0
        assert pos.y == 5.0
        assert pos.z == 2.0
        assert pos.timestamp == 1.0

    def test_velocity_creation(self):
        """Test creating a velocity"""
        vel = Velocity(vx=5.0, vy=3.0, vz=0.0, timestamp=1.0)
        
        assert vel.vx == 5.0
        assert vel.vy == 3.0
        assert vel.vz == 0.0

    def test_acceleration_creation(self):
        """Test creating an acceleration"""
        acc = Acceleration(ax=9.8, ay=0.0, az=0.0, timestamp=1.0)
        
        assert acc.ax == 9.8
        assert acc.ay == 0.0


class TestForce:
    """Test suite for Force"""

    def test_force_creation(self):
        """Test creating a force"""
        force = Force(
            fx=10.0,
            fy=0.0,
            fz=0.0,
            force_type=ForceType.APPLIED
        )
        
        assert force.fx == 10.0
        assert force.force_type == ForceType.APPLIED
        assert force.magnitude == 10.0

    def test_force_magnitude_calculation(self):
        """Test automatic magnitude calculation"""
        force = Force(
            fx=3.0,
            fy=4.0,
            fz=0.0,
            force_type=ForceType.APPLIED
        )
        
        assert force.magnitude == 5.0

    def test_force_types(self):
        """Test all force types"""
        force_types = [
            ForceType.GRAVITATIONAL,
            ForceType.FRICTION,
            ForceType.NORMAL,
            ForceType.TENSION
        ]
        
        for ftype in force_types:
            force = Force(fx=10.0, fy=0.0, fz=0.0, force_type=ftype)
            assert force.force_type == ftype


class TestMass:
    """Test suite for Mass"""

    def test_mass_creation(self):
        """Test creating a mass"""
        mass = Mass(value=5.0, unit="kg")
        
        assert mass.value == 5.0
        assert mass.unit == "kg"

    def test_mass_default_unit(self):
        """Test default unit is kg"""
        mass = Mass(value=10.0)
        
        assert mass.unit == "kg"


class TestEnums:
    """Test suite for physics enums"""

    def test_motion_type_enum(self):
        """Test MotionType enum values"""
        assert MotionType.LINEAR.value == "linear"
        assert MotionType.CIRCULAR.value == "circular"
        assert MotionType.PARABOLIC.value == "parabolic"
        assert MotionType.HARMONIC.value == "harmonic"

    def test_force_type_enum(self):
        """Test ForceType enum values"""
        assert ForceType.GRAVITATIONAL.value == "gravitational"
        assert ForceType.FRICTION.value == "friction"
        assert ForceType.NORMAL.value == "normal"

    def test_energy_type_enum(self):
        """Test EnergyType enum values"""
        assert EnergyType.KINETIC.value == "kinetic"
        assert EnergyType.POTENTIAL.value == "potential"
        assert EnergyType.MECHANICAL.value == "mechanical"


class TestVector3DIntegration:
    """Integration tests for Vector3D operations"""

    def test_vector_operations_chain(self):
        """Test chaining vector operations"""
        v1 = Vector3D(3.0, 0.0, 0.0)
        v2 = Vector3D(0.0, 4.0, 0.0)
        
        # Dot product
        dot = v1.dot_product(v2)
        assert dot == 0.0  # Perpendicular
        
        # Cross product
        cross = v1.cross_product(v2)
        assert cross.z > 0  # Points in +z direction
        assert cross.magnitude() == 12.0  # |3| * |4| * sin(90°)

    def test_multiple_vectors(self):
        """Test operations with multiple vectors"""
        vectors = [
            Vector3D(1.0, 0.0, 0.0),
            Vector3D(0.0, 1.0, 0.0),
            Vector3D(0.0, 0.0, 1.0)
        ]
        
        # All should be unit vectors
        for v in vectors:
            assert math.isclose(v.magnitude(), 1.0)
        
        # All should be mutually perpendicular
        assert vectors[0].dot_product(vectors[1]) == 0.0
        assert vectors[1].dot_product(vectors[2]) == 0.0
        assert vectors[0].dot_product(vectors[2]) == 0.0

