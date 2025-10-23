"""Biomaterials models package."""

from .biomaterial_properties import (
    MaterialType,
    DegradationType,
    BiomaterialProperties,
    VALIDATED_BIOMATERIALS,
    HAUSSEN_LAB_MATERIALS,
)

__all__ = [
    "MaterialType",
    "DegradationType",
    "BiomaterialProperties",
    "VALIDATED_BIOMATERIALS",
    "HAUSSEN_LAB_MATERIALS",
]
