"""
PBPK Virtual Populations

Generates virtual populations with inter-individual variability for:
- Physiological parameters (organ sizes, blood flows)
- Drug-specific parameters (clearance, protein binding)
- Demographics (age, weight, sex, ethnicity)
- Genetic polymorphisms (CYP450, transporters)

Enables:
- Population PK simulations
- Clinical trial simulations
- Pediatric/geriatric scaling
- Special populations (renal/hepatic impairment)

Based on Simcyp/GastroPlus methodology
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import numpy as np
from scipy.stats import norm, lognorm, truncnorm

from .pbpk_compartments import CompartmentModel
from .pbpk_simulator import PBPKParameters, PBPKSimulator, DoseRegimen

logger = logging.getLogger(__name__)


@dataclass
class IndividualCharacteristics:
    """
    Characteristics of a virtual individual

    Attributes:
        age: Age in years
        weight: Body weight in kg
        height: Height in cm
        sex: "male" or "female"
        bmi: Body mass index (kg/m²)
        bsa: Body surface area (m²)
        ethnicity: Ethnicity code
        genetics: Dict of genetic polymorphisms
    """
    age: float  # years
    weight: float  # kg
    height: float  # cm
    sex: str  # "male" or "female"
    bmi: Optional[float] = None  # kg/m²
    bsa: Optional[float] = None  # m²
    ethnicity: str = "caucasian"
    genetics: Optional[Dict[str, str]] = None  # e.g., {"CYP2D6": "EM"}

    def __post_init__(self):
        """Calculate derived parameters"""
        if self.bmi is None:
            self.bmi = self.weight / (self.height / 100) ** 2

        if self.bsa is None:
            # DuBois formula
            self.bsa = 0.20247 * (self.height / 100) ** 0.725 * self.weight ** 0.425

        if self.genetics is None:
            self.genetics = {}


class VirtualPopulation:
    """
    Generator for virtual populations with physiological variability

    Uses Monte Carlo sampling from physiological distributions
    """

    def __init__(
        self,
        population_type: str = "adult_healthy",
        n_subjects: int = 100,
        random_seed: Optional[int] = None
    ):
        """
        Initialize virtual population

        Args:
            population_type: Type of population
                - "adult_healthy": Healthy adults (18-65 years)
                - "elderly": Elderly (65+ years)
                - "pediatric": Children (2-18 years)
                - "neonatal": Neonates (0-2 years)
                - "renal_impairment": Patients with renal disease
                - "hepatic_impairment": Patients with liver disease
            n_subjects: Number of subjects to generate
            random_seed: Random seed for reproducibility
        """
        self.population_type = population_type
        self.n_subjects = n_subjects

        if random_seed is not None:
            np.random.seed(random_seed)

        # Population characteristics (mean, CV)
        self.population_params = self._get_population_parameters()

        # Generated subjects
        self.subjects: List[IndividualCharacteristics] = []

        logger.info(f"Virtual Population initialized: {population_type}, N={n_subjects}")

    def _get_population_parameters(self) -> Dict:
        """
        Get population parameters (mean, CV) for different populations

        Returns distribution parameters for:
        - Age, weight, height
        - Organ sizes
        - Blood flows
        - Enzyme activities
        """
        params = {
            "adult_healthy": {
                "age": {"mean": 40, "sd": 15, "min": 18, "max": 65},
                "weight_male": {"mean": 78, "cv": 0.20},  # CV = coefficient of variation
                "weight_female": {"mean": 65, "cv": 0.20},
                "height_male": {"mean": 176, "cv": 0.05},
                "height_female": {"mean": 163, "cv": 0.05},
                "sex_ratio_male": 0.5,  # 50% male
                "cardiac_output": {"cv": 0.20},
                "liver_volume": {"cv": 0.25},
                "kidney_volume": {"cv": 0.25},
                "cyp3a4_activity": {"cv": 0.30},  # High variability
                "cyp2d6_activity": {"cv": 0.40}   # Very high variability
            },
            "elderly": {
                "age": {"mean": 75, "sd": 7, "min": 65, "max": 95},
                "weight_male": {"mean": 75, "cv": 0.25},
                "weight_female": {"mean": 62, "cv": 0.25},
                "height_male": {"mean": 173, "cv": 0.05},
                "height_female": {"mean": 160, "cv": 0.05},
                "sex_ratio_male": 0.45,  # Slightly more females
                "cardiac_output": {"cv": 0.25, "fold_change": 0.85},  # 15% reduction
                "liver_volume": {"cv": 0.30, "fold_change": 0.90},    # 10% reduction
                "kidney_volume": {"cv": 0.30, "fold_change": 0.80},   # 20% reduction
                "cyp3a4_activity": {"cv": 0.35, "fold_change": 0.90},
                "cyp2d6_activity": {"cv": 0.45, "fold_change": 0.85}
            },
            "pediatric": {
                "age": {"mean": 10, "sd": 5, "min": 2, "max": 18},
                "weight_male": {"mean": 35, "cv": 0.40},  # High variability
                "weight_female": {"mean": 33, "cv": 0.40},
                "height_male": {"mean": 135, "cv": 0.20},
                "height_female": {"mean": 133, "cv": 0.20},
                "sex_ratio_male": 0.5,
                "cardiac_output": {"cv": 0.30},
                "liver_volume": {"cv": 0.35},
                "kidney_volume": {"cv": 0.35},
                "cyp3a4_activity": {"cv": 0.40, "fold_change": 0.70},  # Lower activity
                "cyp2d6_activity": {"cv": 0.50, "fold_change": 0.60}
            },
            "renal_impairment": {
                "age": {"mean": 60, "sd": 12, "min": 40, "max": 85},
                "weight_male": {"mean": 80, "cv": 0.25},
                "weight_female": {"mean": 68, "cv": 0.25},
                "height_male": {"mean": 175, "cv": 0.05},
                "height_female": {"mean": 162, "cv": 0.05},
                "sex_ratio_male": 0.5,
                "cardiac_output": {"cv": 0.25},
                "liver_volume": {"cv": 0.25},
                "kidney_volume": {"cv": 0.35, "fold_change": 0.60},  # 40% reduction
                "gfr": {"cv": 0.40, "fold_change": 0.40},  # Severely reduced GFR
                "cyp3a4_activity": {"cv": 0.30},
                "cyp2d6_activity": {"cv": 0.40}
            },
            "hepatic_impairment": {
                "age": {"mean": 55, "sd": 15, "min": 30, "max": 80},
                "weight_male": {"mean": 75, "cv": 0.25},
                "weight_female": {"mean": 63, "cv": 0.25},
                "height_male": {"mean": 175, "cv": 0.05},
                "height_female": {"mean": 162, "cv": 0.05},
                "sex_ratio_male": 0.6,  # More males
                "cardiac_output": {"cv": 0.25, "fold_change": 1.10},  # Hyperdynamic
                "liver_volume": {"cv": 0.30, "fold_change": 0.70},    # Reduced
                "kidney_volume": {"cv": 0.25},
                "cyp3a4_activity": {"cv": 0.50, "fold_change": 0.40},  # Severely reduced
                "cyp2d6_activity": {"cv": 0.55, "fold_change": 0.50}
            }
        }

        return params.get(self.population_type, params["adult_healthy"])

    def generate_subjects(self) -> List[IndividualCharacteristics]:
        """
        Generate virtual subjects with physiological variability

        Returns:
            List of IndividualCharacteristics
        """
        params = self.population_params
        subjects = []

        for i in range(self.n_subjects):
            # Determine sex
            is_male = np.random.random() < params["sex_ratio_male"]
            sex = "male" if is_male else "female"

            # Sample age (truncated normal)
            age_params = params["age"]
            age = truncnorm.rvs(
                (age_params["min"] - age_params["mean"]) / age_params["sd"],
                (age_params["max"] - age_params["mean"]) / age_params["sd"],
                loc=age_params["mean"],
                scale=age_params["sd"]
            )

            # Sample weight (lognormal)
            if is_male:
                weight_mean = params["weight_male"]["mean"]
                weight_cv = params["weight_male"]["cv"]
            else:
                weight_mean = params["weight_female"]["mean"]
                weight_cv = params["weight_female"]["cv"]

            weight = self._sample_lognormal(weight_mean, weight_cv)

            # Sample height (lognormal)
            if is_male:
                height_mean = params["height_male"]["mean"]
                height_cv = params["height_male"]["cv"]
            else:
                height_mean = params["height_female"]["mean"]
                height_cv = params["height_female"]["cv"]

            height = self._sample_lognormal(height_mean, height_cv)

            # Sample genetics (simplified)
            genetics = self._sample_genetics()

            # Create individual
            individual = IndividualCharacteristics(
                age=age,
                weight=weight,
                height=height,
                sex=sex,
                ethnicity="caucasian",  # Simplified
                genetics=genetics
            )

            subjects.append(individual)

        self.subjects = subjects
        logger.info(f"Generated {len(subjects)} virtual subjects")

        return subjects

    def _sample_lognormal(self, mean: float, cv: float) -> float:
        """
        Sample from lognormal distribution given mean and CV

        Args:
            mean: Mean value
            cv: Coefficient of variation (SD/mean)

        Returns:
            Sampled value
        """
        # Convert mean and CV to lognormal parameters
        variance = (mean * cv) ** 2
        mu = np.log(mean ** 2 / np.sqrt(variance + mean ** 2))
        sigma = np.sqrt(np.log(1 + variance / mean ** 2))

        return lognorm.rvs(s=sigma, scale=np.exp(mu))

    def _sample_genetics(self) -> Dict[str, str]:
        """
        Sample genetic polymorphisms (CYP450, transporters)

        Returns:
            Dict of genotypes
        """
        # CYP2D6 phenotypes (simplified)
        # UM = ultrarapid metabolizer, EM = extensive, IM = intermediate, PM = poor
        cyp2d6_probs = {
            "UM": 0.05,  # 5%
            "EM": 0.75,  # 75% (normal)
            "IM": 0.15,  # 15%
            "PM": 0.05   # 5%
        }
        cyp2d6 = np.random.choice(list(cyp2d6_probs.keys()), p=list(cyp2d6_probs.values()))

        # CYP3A4 (less polymorphic)
        cyp3a4 = "normal"  # Most people have normal CYP3A4

        return {
            "CYP2D6": cyp2d6,
            "CYP3A4": cyp3a4
        }

    def get_population_statistics(self) -> Dict:
        """Get statistics of generated population"""
        if not self.subjects:
            return {"error": "No subjects generated"}

        ages = [s.age for s in self.subjects]
        weights = [s.weight for s in self.subjects]
        heights = [s.height for s in self.subjects]
        bmis = [s.bmi for s in self.subjects]

        n_male = sum(1 for s in self.subjects if s.sex == "male")
        n_female = len(self.subjects) - n_male

        return {
            "n_subjects": len(self.subjects),
            "sex_distribution": {
                "male": n_male,
                "female": n_female,
                "male_percent": n_male / len(self.subjects) * 100
            },
            "age": {
                "mean": np.mean(ages),
                "sd": np.std(ages),
                "min": np.min(ages),
                "max": np.max(ages)
            },
            "weight": {
                "mean": np.mean(weights),
                "sd": np.std(weights),
                "min": np.min(weights),
                "max": np.max(weights)
            },
            "height": {
                "mean": np.mean(heights),
                "sd": np.std(heights),
                "min": np.min(heights),
                "max": np.max(heights)
            },
            "bmi": {
                "mean": np.mean(bmis),
                "sd": np.std(bmis),
                "min": np.min(bmis),
                "max": np.max(bmis)
            }
        }

    def run_population_simulation(
        self,
        base_parameters: PBPKParameters,
        dose_regimen: DoseRegimen,
        duration: float = 24.0
    ) -> Dict:
        """
        Run PBPK simulation for entire population

        Args:
            base_parameters: Base PBPK parameters (will be scaled per subject)
            dose_regimen: Dosing regimen
            duration: Simulation duration (hours)

        Returns:
            Population PK results with statistics
        """
        if not self.subjects:
            self.generate_subjects()

        logger.info(f"Running population simulation: {len(self.subjects)} subjects")

        # Store results for each subject
        cmax_values = []
        tmax_values = []
        auc_values = []
        clearance_values = []
        half_life_values = []

        for i, subject in enumerate(self.subjects):
            # Scale parameters to individual
            scaled_params = self._scale_parameters(base_parameters, subject)

            # Create model for this subject
            model = CompartmentModel("full_pbpk", body_weight=subject.weight)

            # Run simulation
            simulator = PBPKSimulator(model, scaled_params)
            result = simulator.simulate(dose_regimen, duration=duration)

            # Extract PK parameters
            pk = result["pk_parameters"]
            cmax_values.append(pk["cmax"])
            tmax_values.append(pk["tmax"])
            auc_values.append(pk["auc"])
            clearance_values.append(pk["clearance"])
            half_life_values.append(pk["half_life"])

        # Calculate population statistics
        results = {
            "n_subjects": len(self.subjects),
            "population_type": self.population_type,
            "pk_statistics": {
                "cmax": self._calc_stats(cmax_values),
                "tmax": self._calc_stats(tmax_values),
                "auc": self._calc_stats(auc_values),
                "clearance": self._calc_stats(clearance_values),
                "half_life": self._calc_stats(half_life_values)
            },
            "raw_values": {
                "cmax": cmax_values,
                "tmax": tmax_values,
                "auc": auc_values,
                "clearance": clearance_values,
                "half_life": half_life_values
            }
        }

        logger.info(f"Population simulation complete. Cmax: {results['pk_statistics']['cmax']['mean']:.2f} ± {results['pk_statistics']['cmax']['sd']:.2f}")

        return results

    def _scale_parameters(
        self,
        base_params: PBPKParameters,
        subject: IndividualCharacteristics
    ) -> PBPKParameters:
        """
        Scale PBPK parameters to individual subject

        Accounts for:
        - Body weight (allometric scaling)
        - Age
        - Sex
        - Genetics (CYP450 polymorphisms)
        - Disease state

        Args:
            base_params: Base parameters for 70 kg adult
            subject: Individual characteristics

        Returns:
            Scaled PBPKParameters
        """
        # Allometric scaling for clearance
        # CL_individual = CL_standard * (Weight_individual / 70) ^ 0.75
        weight_factor = (subject.weight / 70.0) ** 0.75

        # Age-related changes
        age_factor = self._get_age_scaling_factor(subject.age)

        # Genetic factors (CYP450)
        genetic_factor = self._get_genetic_scaling_factor(subject.genetics)

        # Disease-related changes
        disease_factor = self._get_disease_scaling_factor()

        # Scale clearances
        cl_hepatic = base_params.clearance_hepatic * weight_factor * age_factor * genetic_factor * disease_factor
        cl_renal = base_params.clearance_renal * weight_factor * age_factor * disease_factor

        # Add inter-individual variability (30% CV for clearance)
        cl_hepatic *= self._sample_lognormal(1.0, 0.30)
        cl_renal *= self._sample_lognormal(1.0, 0.30)

        # Scale Kp values (add 20% variability)
        scaled_kp = {}
        if base_params.partition_coefficients:
            for tissue, kp in base_params.partition_coefficients.items():
                scaled_kp[tissue] = kp * self._sample_lognormal(1.0, 0.20)

        return PBPKParameters(
            molecular_weight=base_params.molecular_weight,
            logp=base_params.logp,
            fu_plasma=base_params.fu_plasma * self._sample_lognormal(1.0, 0.25),  # 25% CV
            blood_plasma_ratio=base_params.blood_plasma_ratio,
            clearance_hepatic=cl_hepatic,
            clearance_renal=cl_renal,
            partition_coefficients=scaled_kp,
            permeability=base_params.permeability
        )

    def _get_age_scaling_factor(self, age: float) -> float:
        """Get age-related scaling factor for clearance"""
        if age < 2:
            return 0.5  # Neonates: reduced clearance
        elif age < 12:
            return 0.7  # Children: reduced clearance
        elif age < 18:
            return 0.9  # Adolescents: slightly reduced
        elif age < 65:
            return 1.0  # Adults: normal
        else:
            # Elderly: gradual decline
            return max(0.7, 1.0 - (age - 65) * 0.01)

    def _get_genetic_scaling_factor(self, genetics: Dict[str, str]) -> float:
        """Get genetic polymorphism scaling factor"""
        cyp2d6 = genetics.get("CYP2D6", "EM")

        # CYP2D6 phenotype affects metabolic clearance
        cyp2d6_factors = {
            "UM": 2.0,   # Ultrarapid: 2x normal
            "EM": 1.0,   # Extensive (normal)
            "IM": 0.5,   # Intermediate: 50% normal
            "PM": 0.1    # Poor: 10% normal
        }

        return cyp2d6_factors.get(cyp2d6, 1.0)

    def _get_disease_scaling_factor(self) -> float:
        """Get disease-related scaling factor"""
        params = self.population_params

        if "hepatic_impairment" in self.population_type:
            return params.get("cyp3a4_activity", {}).get("fold_change", 0.5)
        elif "renal_impairment" in self.population_type:
            return params.get("gfr", {}).get("fold_change", 0.5)
        else:
            return 1.0

    def _calc_stats(self, values: List[float]) -> Dict:
        """Calculate statistics (mean, SD, percentiles)"""
        return {
            "mean": round(float(np.mean(values)), 3),
            "sd": round(float(np.std(values)), 3),
            "cv": round(float(np.std(values) / np.mean(values)), 3),
            "median": round(float(np.median(values)), 3),
            "min": round(float(np.min(values)), 3),
            "max": round(float(np.max(values)), 3),
            "p5": round(float(np.percentile(values, 5)), 3),
            "p95": round(float(np.percentile(values, 95)), 3)
        }


def get_virtual_population(
    population_type: str = "adult_healthy",
    n_subjects: int = 100
) -> VirtualPopulation:
    """
    Get virtual population instance

    Args:
        population_type: Type of population
        n_subjects: Number of subjects

    Returns:
        VirtualPopulation instance
    """
    return VirtualPopulation(population_type, n_subjects)
