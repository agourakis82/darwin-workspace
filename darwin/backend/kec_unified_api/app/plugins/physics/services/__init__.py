"""Service layer for Physics plugin computations."""

from .classical_mechanics import ClassicalMechanicsService
from .quantum_mechanics import QuantumMechanicsService
from .thermodynamics import ThermodynamicsService

__all__ = [
    "ClassicalMechanicsService",
    "QuantumMechanicsService",
    "ThermodynamicsService",
]
