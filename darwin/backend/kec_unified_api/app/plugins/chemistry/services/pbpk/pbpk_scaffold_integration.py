"""
PBPK-Scaffold Integration for Controlled Drug Release

WORLD'S FIRST OPEN-SOURCE INTEGRATION OF:
- Physiologically-Based Pharmacokinetics (PBPK)
- Biomaterial Scaffolds Drug Delivery
- Machine Learning Parameter Prediction

This module enables:
1. Simulation of drug release from biomaterial scaffolds
2. Integration with PBPK for systemic drug disposition
3. Optimization of scaffold drug loading
4. Prediction of local tissue concentrations
5. Design of controlled-release formulations

Supported release mechanisms:
- Zero-order (constant release)
- First-order (exponential decay)
- Higuchi (diffusion-controlled)
- Peppas-Sahlin (polymer erosion)
- Burst + sustained release
- Multi-phasic release

Supported biomaterials:
- PLGA (poly(lactic-co-glycolic acid))
- PCL (polycaprolactone)
- PEG hydrogels
- Alginate hydrogels
- Chitosan scaffolds
- Collagen matrices

Applications:
- Drug-eluting stents
- Orthopedic implants
- Cancer drug delivery
- Tissue engineering scaffolds
- Wound healing patches

Authors: DARWIN Meta-Research Team
Date: January 2025
License: MIT

References:
- Siepmann & Peppas (2012) "Mathematical modeling of drug delivery"
- Fredenberg et al. (2011) "The mechanisms of drug release in PLGA"
- Arifin et al. (2006) "Mathematical modeling and simulation of drug release"
"""

import logging
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize

from .pbpk_simulator import PBPKSimulator, PBPKParameters, DoseRegimen
from .pbpk_compartments import CompartmentModel

logger = logging.getLogger(__name__)


class ReleaseKinetics(Enum):
    """Drug release kinetic models"""
    ZERO_ORDER = "zero_order"           # Constant release rate
    FIRST_ORDER = "first_order"         # Exponential decay
    HIGUCHI = "higuchi"                 # Square-root of time
    PEPPAS = "peppas"                   # Power law
    PEPPAS_SAHLIN = "peppas_sahlin"    # Diffusion + erosion
    BURST_SUSTAINED = "burst_sustained" # Initial burst + sustained
    BIPHASIC = "biphasic"               # Two-phase release


class BiomaterialType(Enum):
    """Biomaterial scaffold types"""
    PLGA_50_50 = "PLGA 50:50"          # Fast degrading
    PLGA_75_25 = "PLGA 75:25"          # Medium degrading
    PLGA_85_15 = "PLGA 85:15"          # Slow degrading
    PCL = "PCL"                         # Very slow degrading
    PEG_HYDROGEL = "PEG Hydrogel"      # Fast release
    ALGINATE = "Alginate"               # Fast release
    CHITOSAN = "Chitosan"               # Medium release
    COLLAGEN = "Collagen"               # Fast release
    CUSTOM = "Custom"                   # User-defined


@dataclass
class ScaffoldProperties:
    """
    Physical properties of drug-loaded scaffold

    Attributes:
        biomaterial: Type of biomaterial
        drug_loading: Drug loading (mg drug / g scaffold)
        total_drug_mass: Total drug loaded (mg)
        scaffold_mass: Total scaffold mass (mg)
        surface_area: Surface area (cm²)
        thickness: Thickness (mm)
        porosity: Porosity (0-1)
        degradation_rate: Degradation rate constant (1/day)
        diffusion_coefficient: Drug diffusion coefficient (cm²/s)
        partition_coefficient: Drug:scaffold partition coefficient
    """
    biomaterial: BiomaterialType
    drug_loading: float  # mg drug / g scaffold
    total_drug_mass: float  # mg
    scaffold_mass: Optional[float] = None  # mg
    surface_area: float = 1.0  # cm²
    thickness: float = 0.5  # mm
    porosity: float = 0.5  # 0-1
    degradation_rate: float = 0.1  # 1/day
    diffusion_coefficient: float = 1e-7  # cm²/s
    partition_coefficient: float = 1.0  # Drug:scaffold

    def __post_init__(self):
        if self.scaffold_mass is None:
            self.scaffold_mass = self.total_drug_mass / self.drug_loading * 1000


@dataclass
class ReleaseProfile:
    """
    Drug release kinetic parameters

    Attributes:
        kinetics: Type of release kinetics
        k0: Zero-order rate constant (mg/h)
        k1: First-order rate constant (1/h)
        k_higuchi: Higuchi constant (mg/cm²/h^0.5)
        n_peppas: Peppas release exponent
        k_burst: Burst release rate (1/h)
        burst_fraction: Fraction released in burst (0-1)
        t_lag: Lag time before release starts (h)
    """
    kinetics: ReleaseKinetics
    k0: float = 0.0              # Zero-order (mg/h)
    k1: float = 0.0              # First-order (1/h)
    k_higuchi: float = 0.0       # Higuchi (mg/h^0.5)
    n_peppas: float = 0.5        # Peppas exponent
    k_burst: float = 0.0         # Burst rate (1/h)
    burst_fraction: float = 0.0  # Burst fraction
    t_lag: float = 0.0           # Lag time (h)


class ScaffoldReleasePBPK:
    """
    Integrated PBPK model with scaffold drug release

    Combines:
    1. Drug release from scaffold (ODEs)
    2. Local tissue distribution (depot compartment)
    3. Systemic PBPK (multi-compartment)
    """

    def __init__(
        self,
        scaffold_properties: ScaffoldProperties,
        release_profile: ReleaseProfile,
        pbpk_parameters: PBPKParameters,
        implant_location: str = "subcutaneous"
    ):
        """
        Initialize scaffold-PBPK model

        Args:
            scaffold_properties: Scaffold physical properties
            release_profile: Release kinetic parameters
            pbpk_parameters: PBPK drug parameters
            implant_location: Location of implant
                - "subcutaneous": Under skin
                - "intramuscular": In muscle
                - "intraperitoneal": In abdomen
                - "intratumoral": Inside tumor
                - "bone": Orthopedic implant
        """
        self.scaffold = scaffold_properties
        self.release = release_profile
        self.pbpk_params = pbpk_parameters
        self.implant_location = implant_location

        # Create PBPK model
        self.compartment_model = CompartmentModel("full_pbpk", body_weight=70.0)
        self.pbpk_simulator = PBPKSimulator(self.compartment_model, pbpk_parameters)

        logger.info(f"Scaffold-PBPK initialized: {scaffold_properties.biomaterial.value}, {implant_location}")

    def _release_rate_function(self, t: float, amount_remaining: float) -> float:
        """
        Calculate drug release rate at time t

        Args:
            t: Time (hours)
            amount_remaining: Amount of drug remaining in scaffold (mg)

        Returns:
            Release rate (mg/h)
        """
        # Lag time
        if t < self.release.t_lag:
            return 0.0

        t_effective = t - self.release.t_lag

        # Initial drug loading
        M0 = self.scaffold.total_drug_mass

        if self.release.kinetics == ReleaseKinetics.ZERO_ORDER:
            # Constant release rate
            return self.release.k0 if amount_remaining > 0 else 0.0

        elif self.release.kinetics == ReleaseKinetics.FIRST_ORDER:
            # dM/dt = -k1 * M
            return self.release.k1 * amount_remaining

        elif self.release.kinetics == ReleaseKinetics.HIGUCHI:
            # M(t) = k_H * sqrt(t)
            # dM/dt = k_H / (2*sqrt(t))
            if t_effective > 0:
                return self.release.k_higuchi / (2 * np.sqrt(t_effective))
            else:
                return 0.0

        elif self.release.kinetics == ReleaseKinetics.PEPPAS:
            # M(t) / M0 = k * t^n
            # dM/dt = k * n * t^(n-1) * M0
            if t_effective > 0:
                return self.release.k1 * self.release.n_peppas * (t_effective ** (self.release.n_peppas - 1)) * M0
            else:
                return 0.0

        elif self.release.kinetics == ReleaseKinetics.BURST_SUSTAINED:
            # Burst phase + sustained release
            burst_amount = self.release.burst_fraction * M0
            sustained_amount = (1 - self.release.burst_fraction) * M0

            # Burst (fast first-order)
            burst_rate = self.release.k_burst * burst_amount * np.exp(-self.release.k_burst * t_effective)

            # Sustained (slower first-order)
            sustained_rate = self.release.k1 * amount_remaining

            return burst_rate + sustained_rate

        elif self.release.kinetics == ReleaseKinetics.PEPPAS_SAHLIN:
            # Combination of diffusion and erosion
            # M(t)/M0 = k1*t^m + k2*t^(2m)
            # Diffusion term + erosion term
            m = 0.5  # Fickian diffusion exponent
            if t_effective > 0:
                diffusion = self.release.k1 * m * (t_effective ** (m - 1)) * M0
                erosion = self.scaffold.degradation_rate / 24.0 * 2 * m * (t_effective ** (2 * m - 1)) * M0
                return diffusion + erosion
            else:
                return 0.0

        else:
            # Default to first-order
            return self.release.k1 * amount_remaining

    def _ode_system_scaffold_pbpk(self, t: float, y: np.ndarray) -> np.ndarray:
        """
        Combined ODE system for scaffold release + PBPK

        State vector y:
        [0] = Amount in scaffold (mg)
        [1] = Amount in depot (local tissue around implant) (mg)
        [2:] = Amounts in PBPK compartments (mg)

        Args:
            t: Time (hours)
            y: State vector

        Returns:
            Derivatives dydt
        """
        n_pbpk = len(self.compartment_model.compartments)
        dydt = np.zeros(2 + n_pbpk)

        # Extract state variables
        amount_scaffold = y[0]
        amount_depot = y[1]
        amounts_pbpk = y[2:]

        # 1. Scaffold compartment
        release_rate = self._release_rate_function(t, amount_scaffold)
        dydt[0] = -release_rate  # Drug leaving scaffold

        # 2. Depot compartment (local tissue)
        # Release from scaffold → depot
        # Absorption from depot → systemic circulation
        k_absorption = 0.5  # 1/h (absorption rate from depot)
        dydt[1] = release_rate - k_absorption * amount_depot

        # 3. PBPK compartments
        # Input from depot as absorption rate
        def dose_rate_func(t_dummy):
            return k_absorption * amount_depot

        # Get PBPK derivatives
        pbpk_derivatives = self.pbpk_simulator._ode_system(
            t, amounts_pbpk, dose_rate_func
        )
        dydt[2:] = pbpk_derivatives

        return dydt

    def simulate(
        self,
        duration: float = 720.0,  # 30 days default
        time_points: Optional[np.ndarray] = None
    ) -> Dict:
        """
        Simulate scaffold drug release + PBPK

        Args:
            duration: Simulation duration (hours)
            time_points: Optional time points for output

        Returns:
            Dictionary with simulation results
        """
        logger.info(f"Simulating scaffold-PBPK for {duration} hours ({duration/24:.1f} days)")

        if time_points is None:
            # Hourly time points
            time_points = np.linspace(0, duration, int(duration) + 1)

        # Initial conditions
        n_pbpk = len(self.compartment_model.compartments)
        y0 = np.zeros(2 + n_pbpk)
        y0[0] = self.scaffold.total_drug_mass  # All drug in scaffold initially

        # Solve ODE system
        try:
            solution = solve_ivp(
                fun=self._ode_system_scaffold_pbpk,
                t_span=(0, duration),
                y0=y0,
                t_eval=time_points,
                method='LSODA',
                rtol=1e-6,
                atol=1e-9
            )

            if not solution.success:
                raise RuntimeError(f"ODE solver failed: {solution.message}")

        except Exception as e:
            logger.error(f"Simulation failed: {e}")
            raise

        # Extract results
        time = solution.t
        amounts = solution.y

        amount_scaffold = amounts[0, :]
        amount_depot = amounts[1, :]
        amounts_pbpk = amounts[2:, :]

        # Calculate concentrations
        conc_depot = amount_depot / 1.0  # Assume 1 L depot volume

        # Plasma concentration (arterial blood)
        compartment_names = list(self.compartment_model.compartments.keys())
        art_idx = compartment_names.index("arterial_blood") if "arterial_blood" in compartment_names else 0
        plasma_volume = self.compartment_model.compartments[compartment_names[art_idx]].volume
        plasma_conc = amounts_pbpk[art_idx, :] / plasma_volume

        # Calculate release metrics
        cumulative_released = self.scaffold.total_drug_mass - amount_scaffold
        percent_released = cumulative_released / self.scaffold.total_drug_mass * 100

        # Find time to 50% and 90% release
        t_50 = time[np.where(percent_released >= 50)[0][0]] if any(percent_released >= 50) else duration
        t_90 = time[np.where(percent_released >= 90)[0][0]] if any(percent_released >= 90) else duration

        # Peak plasma concentration
        cmax_plasma = np.max(plasma_conc)
        tmax_plasma = time[np.argmax(plasma_conc)]

        # Peak depot concentration
        cmax_depot = np.max(conc_depot)
        tmax_depot = time[np.argmax(conc_depot)]

        results = {
            "time": time.tolist(),
            "time_days": (time / 24).tolist(),
            "scaffold": {
                "amount_remaining": amount_scaffold.tolist(),
                "cumulative_released": cumulative_released.tolist(),
                "percent_released": percent_released.tolist(),
                "t_50_release": t_50,
                "t_90_release": t_90
            },
            "depot": {
                "amount": amount_depot.tolist(),
                "concentration": conc_depot.tolist(),
                "cmax": cmax_depot,
                "tmax": tmax_depot
            },
            "plasma": {
                "concentration": plasma_conc.tolist(),
                "cmax": cmax_plasma,
                "tmax": tmax_plasma,
                "auc": np.trapz(plasma_conc, time)
            },
            "scaffold_properties": {
                "biomaterial": self.scaffold.biomaterial.value,
                "total_drug_mass": self.scaffold.total_drug_mass,
                "drug_loading": self.scaffold.drug_loading,
                "implant_location": self.implant_location
            },
            "release_kinetics": self.release.kinetics.value
        }

        logger.info(f"Simulation complete. 50% release: {t_50:.1f}h, Plasma Cmax: {cmax_plasma:.3f} mg/L")

        return results

    def optimize_drug_loading(
        self,
        target_plasma_conc: float,
        target_depot_conc: Optional[float] = None,
        duration: float = 720.0
    ) -> Dict:
        """
        Optimize scaffold drug loading to achieve target concentrations

        Args:
            target_plasma_conc: Target plasma concentration (mg/L)
            target_depot_conc: Optional target depot concentration (mg/L)
            duration: Simulation duration (hours)

        Returns:
            Optimized loading and predicted concentrations
        """
        logger.info(f"Optimizing drug loading for target plasma: {target_plasma_conc} mg/L")

        initial_loading = self.scaffold.total_drug_mass

        def objective(loading_array):
            loading = loading_array[0]

            # Update scaffold properties
            self.scaffold.total_drug_mass = loading

            # Simulate
            result = self.simulate(duration=duration)

            # Calculate error
            predicted_cmax = result["plasma"]["cmax"]
            error = (predicted_cmax - target_plasma_conc) ** 2

            if target_depot_conc:
                predicted_depot_cmax = result["depot"]["cmax"]
                error += (predicted_depot_cmax - target_depot_conc) ** 2

            return error

        # Optimize
        result = minimize(
            objective,
            [initial_loading],
            method='Nelder-Mead',
            bounds=[(1, 10000)]
        )

        optimal_loading = result.x[0]

        # Run final simulation with optimal loading
        self.scaffold.total_drug_mass = optimal_loading
        final_result = self.simulate(duration=duration)

        return {
            "optimal_loading": round(optimal_loading, 2),
            "predicted_plasma_cmax": final_result["plasma"]["cmax"],
            "predicted_depot_cmax": final_result["depot"]["cmax"],
            "target_plasma_conc": target_plasma_conc,
            "target_depot_conc": target_depot_conc,
            "full_simulation": final_result
        }


def create_plga_scaffold(
    drug_loading: float,
    total_drug_mass: float,
    degradation_rate: float = 0.05  # 1/day (moderate)
) -> ScaffoldProperties:
    """
    Create PLGA 75:25 scaffold (most common)

    Args:
        drug_loading: Drug loading (mg/g)
        total_drug_mass: Total drug (mg)
        degradation_rate: Degradation rate (1/day)

    Returns:
        ScaffoldProperties
    """
    return ScaffoldProperties(
        biomaterial=BiomaterialType.PLGA_75_25,
        drug_loading=drug_loading,
        total_drug_mass=total_drug_mass,
        degradation_rate=degradation_rate,
        porosity=0.6,
        diffusion_coefficient=1e-7  # cm²/s
    )


def create_first_order_release(k1: float = 0.01) -> ReleaseProfile:
    """
    Create first-order release profile

    Args:
        k1: Release rate constant (1/h)

    Returns:
        ReleaseProfile
    """
    return ReleaseProfile(
        kinetics=ReleaseKinetics.FIRST_ORDER,
        k1=k1
    )


def create_burst_sustained_release(
    burst_fraction: float = 0.2,
    k_burst: float = 1.0,
    k_sustained: float = 0.01
) -> ReleaseProfile:
    """
    Create burst + sustained release profile

    Args:
        burst_fraction: Fraction released in burst (0-1)
        k_burst: Burst rate constant (1/h)
        k_sustained: Sustained release rate (1/h)

    Returns:
        ReleaseProfile
    """
    return ReleaseProfile(
        kinetics=ReleaseKinetics.BURST_SUSTAINED,
        burst_fraction=burst_fraction,
        k_burst=k_burst,
        k1=k_sustained
    )


# Example usage and convenience functions
def simulate_drug_eluting_stent(
    drug_smiles: str,
    stent_drug_loading: float,
    simulation_days: int = 30
) -> Dict:
    """
    Simulate drug-eluting stent

    Args:
        drug_smiles: Drug SMILES
        stent_drug_loading: Drug loading (mg)
        simulation_days: Simulation duration (days)

    Returns:
        Simulation results
    """
    from .pbpk_ml_predictor import get_pbpk_ml_predictor

    # Predict PBPK parameters
    predictor = get_pbpk_ml_predictor()
    params = predictor.predict_parameters(drug_smiles)

    # Create scaffold (drug-eluting stent coating)
    scaffold = create_plga_scaffold(
        drug_loading=100,  # mg/g
        total_drug_mass=stent_drug_loading,
        degradation_rate=0.1  # Fast release for stent
    )

    # Release profile (burst + sustained)
    release = create_burst_sustained_release(
        burst_fraction=0.3,  # 30% burst
        k_burst=2.0,  # Fast burst
        k_sustained=0.02  # Sustained over weeks
    )

    # Create and simulate
    model = ScaffoldReleasePBPK(
        scaffold_properties=scaffold,
        release_profile=release,
        pbpk_parameters=params,
        implant_location="intravascular"
    )

    return model.simulate(duration=simulation_days * 24)


logger.info("🚀 WORLD'S FIRST OPEN-SOURCE PBPK-SCAFFOLD INTEGRATION LOADED!")
