"""
PBPK Compartment Models

Defines physiological compartments and their properties for PBPK modeling.
Based on ICRP (International Commission on Radiological Protection) reference values.
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class TissueCompartment:
    """
    Represents a physiological tissue compartment

    Attributes:
        name: Tissue name (e.g., 'liver', 'brain')
        volume: Tissue volume in L
        blood_flow: Blood flow rate in L/h
        partition_coefficient: Tissue:plasma partition coefficient (Kp)
        permeability: Tissue permeability coefficient
    """
    name: str
    volume: float  # L
    blood_flow: float  # L/h
    partition_coefficient: float  # Kp (tissue:plasma)
    permeability: float = 1.0  # Permeability coefficient

    def __post_init__(self):
        if self.volume <= 0:
            raise ValueError(f"Volume must be positive: {self.volume}")
        if self.blood_flow < 0:
            raise ValueError(f"Blood flow cannot be negative: {self.blood_flow}")


class CompartmentModel:
    """
    Multi-compartment PBPK model

    Supports different levels of complexity:
    - 2-compartment (central, peripheral)
    - Minimal PBPK (blood, liver, kidney, rest of body)
    - Full PBPK (14 compartments)
    """

    def __init__(self, model_type: str = "minimal_pbpk", body_weight: float = 70.0):
        """
        Initialize compartment model

        Args:
            model_type: "two_compartment", "minimal_pbpk", or "full_pbpk"
            body_weight: Body weight in kg
        """
        self.model_type = model_type
        self.body_weight = body_weight
        self.compartments: Dict[str, TissueCompartment] = {}

        # Initialize compartments based on model type
        if model_type == "two_compartment":
            self._init_two_compartment()
        elif model_type == "minimal_pbpk":
            self._init_minimal_pbpk()
        elif model_type == "full_pbpk":
            self._init_full_pbpk()
        else:
            raise ValueError(f"Unknown model type: {model_type}")

    def _init_two_compartment(self):
        """Initialize 2-compartment model (central + peripheral)"""
        # Simplified PK model
        self.compartments = {
            "central": TissueCompartment(
                name="central",
                volume=0.1 * self.body_weight,  # ~10% BW
                blood_flow=5.0 * self.body_weight,  # Cardiac output
                partition_coefficient=1.0
            ),
            "peripheral": TissueCompartment(
                name="peripheral",
                volume=0.3 * self.body_weight,  # ~30% BW
                blood_flow=1.0 * self.body_weight,
                partition_coefficient=1.0
            )
        }

    def _init_minimal_pbpk(self):
        """
        Initialize minimal PBPK model

        Compartments:
        - Arterial blood
        - Venous blood
        - Liver (metabolizing organ)
        - Kidney (excretion)
        - Rest of body
        """
        # Physiological parameters for 70 kg adult
        cardiac_output = 5.0 * 60  # L/h (5 L/min × 60 min/h)

        self.compartments = {
            "arterial_blood": TissueCompartment(
                name="arterial_blood",
                volume=0.025 * self.body_weight,  # 2.5% BW
                blood_flow=cardiac_output,
                partition_coefficient=1.0  # Blood:plasma = 1
            ),
            "venous_blood": TissueCompartment(
                name="venous_blood",
                volume=0.055 * self.body_weight,  # 5.5% BW
                blood_flow=cardiac_output,
                partition_coefficient=1.0
            ),
            "liver": TissueCompartment(
                name="liver",
                volume=0.026 * self.body_weight,  # 2.6% BW (~1.8 L)
                blood_flow=0.25 * cardiac_output,  # 25% of CO (hepatic artery + portal vein)
                partition_coefficient=2.0,  # Default Kp
                permeability=0.8  # High permeability
            ),
            "kidney": TissueCompartment(
                name="kidney",
                volume=0.004 * self.body_weight,  # 0.4% BW (~0.3 L)
                blood_flow=0.19 * cardiac_output,  # 19% of CO (renal artery)
                partition_coefficient=1.2,
                permeability=0.9  # High permeability
            ),
            "rest_of_body": TissueCompartment(
                name="rest_of_body",
                volume=0.65 * self.body_weight,  # Remaining ~65% BW
                blood_flow=0.56 * cardiac_output,  # Remaining 56% of CO
                partition_coefficient=1.0,
                permeability=0.5  # Medium permeability
            )
        }

    def _init_full_pbpk(self):
        """
        Initialize full PBPK model (14 compartments)

        Based on ICRP Publication 89 and Brown et al. (1997)

        Compartments:
        - Arterial/venous blood
        - Adipose tissue
        - Bone
        - Brain
        - Gut
        - Heart
        - Kidney
        - Liver
        - Lung
        - Muscle
        - Skin
        - Spleen
        - Rest of body
        """
        cardiac_output = 5.0 * 60  # L/h

        # Fractional tissue volumes (% of body weight)
        # From Brown et al. 1997, ICRP 89
        tissue_fractions = {
            "arterial_blood": 0.025,   # 2.5%
            "venous_blood": 0.055,     # 5.5%
            "adipose": 0.214,          # 21.4%
            "bone": 0.143,             # 14.3%
            "brain": 0.02,             # 2.0%
            "gut": 0.017,              # 1.7%
            "heart": 0.005,            # 0.5%
            "kidney": 0.004,           # 0.4%
            "liver": 0.026,            # 2.6%
            "lung": 0.008,             # 0.8%
            "muscle": 0.4,             # 40.0%
            "skin": 0.043,             # 4.3%
            "spleen": 0.002,           # 0.2%
            "rest": 0.034              # 3.4%
        }

        # Fractional blood flows (% of cardiac output)
        # From Brown et al. 1997
        blood_flow_fractions = {
            "arterial_blood": 1.0,
            "venous_blood": 1.0,
            "adipose": 0.05,           # 5%
            "bone": 0.05,              # 5%
            "brain": 0.12,             # 12%
            "gut": 0.18,               # 18%
            "heart": 0.04,             # 4%
            "kidney": 0.19,            # 19%
            "liver": 0.065,            # 6.5% (hepatic artery only; portal = gut flow)
            "lung": 1.0,               # 100% (receives entire CO)
            "muscle": 0.17,            # 17%
            "skin": 0.05,              # 5%
            "spleen": 0.03,            # 3%
            "rest": 0.115              # 11.5%
        }

        # Default partition coefficients (will be overridden by ML predictions)
        default_kp = {
            "arterial_blood": 1.0,
            "venous_blood": 1.0,
            "adipose": 5.0,      # Lipophilic drugs accumulate
            "bone": 0.5,
            "brain": 1.0,        # Depends on BBB permeability
            "gut": 1.5,
            "heart": 1.2,
            "kidney": 1.3,
            "liver": 2.0,        # High metabolism
            "lung": 1.0,
            "muscle": 1.0,
            "skin": 0.8,
            "spleen": 1.5,
            "rest": 1.0
        }

        # Permeability coefficients (tissue-specific)
        permeability = {
            "arterial_blood": 1.0,
            "venous_blood": 1.0,
            "adipose": 0.3,      # Low permeability
            "bone": 0.2,         # Very low
            "brain": 0.1,        # BBB restriction
            "gut": 0.9,          # High
            "heart": 0.8,
            "kidney": 0.9,       # High (filtration)
            "liver": 0.8,        # High
            "lung": 0.9,         # High (gas exchange)
            "muscle": 0.6,       # Medium
            "skin": 0.4,         # Low
            "spleen": 0.7,
            "rest": 0.5
        }

        # Create compartments
        self.compartments = {}
        for tissue, volume_frac in tissue_fractions.items():
            self.compartments[tissue] = TissueCompartment(
                name=tissue,
                volume=volume_frac * self.body_weight,
                blood_flow=blood_flow_fractions[tissue] * cardiac_output,
                partition_coefficient=default_kp[tissue],
                permeability=permeability[tissue]
            )

    def get_compartment(self, name: str) -> Optional[TissueCompartment]:
        """Get compartment by name"""
        return self.compartments.get(name)

    def get_all_compartments(self) -> Dict[str, TissueCompartment]:
        """Get all compartments"""
        return self.compartments

    def get_total_volume(self) -> float:
        """Calculate total volume of distribution"""
        return sum(c.volume for c in self.compartments.values())

    def get_total_blood_flow(self) -> float:
        """Calculate total blood flow (should equal cardiac output)"""
        # Exclude blood compartments to avoid double counting
        return sum(
            c.blood_flow
            for name, c in self.compartments.items()
            if "blood" not in name
        )

    def update_partition_coefficients(self, kp_dict: Dict[str, float]):
        """
        Update partition coefficients (e.g., from ML predictions)

        Args:
            kp_dict: Dictionary mapping tissue names to Kp values
        """
        for tissue, kp in kp_dict.items():
            if tissue in self.compartments:
                self.compartments[tissue].partition_coefficient = kp
                logger.debug(f"Updated Kp for {tissue}: {kp:.3f}")
            else:
                logger.warning(f"Tissue {tissue} not found in model")

    def scale_to_body_weight(self, new_weight: float):
        """
        Scale compartment volumes and blood flows to new body weight

        Uses allometric scaling:
        - Volume scales linearly with weight
        - Blood flow scales with weight^0.75 (allometric exponent)

        Args:
            new_weight: New body weight in kg
        """
        scale_factor = new_weight / self.body_weight
        flow_scale = scale_factor ** 0.75  # Allometric scaling

        for comp in self.compartments.values():
            comp.volume *= scale_factor
            comp.blood_flow *= flow_scale

        self.body_weight = new_weight
        logger.info(f"Scaled model to {new_weight} kg (volume: {scale_factor:.2f}x, flow: {flow_scale:.2f}x)")

    def get_summary(self) -> Dict:
        """Get model summary statistics"""
        return {
            "model_type": self.model_type,
            "body_weight": self.body_weight,
            "n_compartments": len(self.compartments),
            "total_volume": self.get_total_volume(),
            "compartments": {
                name: {
                    "volume_L": comp.volume,
                    "blood_flow_L_h": comp.blood_flow,
                    "kp": comp.partition_coefficient,
                    "permeability": comp.permeability
                }
                for name, comp in self.compartments.items()
            }
        }


# Singleton instances for common models
_minimal_pbpk_model = None
_full_pbpk_model = None

def get_minimal_pbpk_model(body_weight: float = 70.0) -> CompartmentModel:
    """Get singleton minimal PBPK model"""
    global _minimal_pbpk_model
    if _minimal_pbpk_model is None or abs(_minimal_pbpk_model.body_weight - body_weight) > 0.1:
        _minimal_pbpk_model = CompartmentModel("minimal_pbpk", body_weight)
    return _minimal_pbpk_model

def get_full_pbpk_model(body_weight: float = 70.0) -> CompartmentModel:
    """Get singleton full PBPK model"""
    global _full_pbpk_model
    if _full_pbpk_model is None or abs(_full_pbpk_model.body_weight - body_weight) > 0.1:
        _full_pbpk_model = CompartmentModel("full_pbpk", body_weight)
    return _full_pbpk_model
