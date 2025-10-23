"""
PBPK Simulator - Core Simulation Engine

Solves physiologically-based pharmacokinetic differential equations using
scipy ODE solvers. Supports:
- Multiple dosing routes (IV, oral, dermal, inhalation)
- Multi-compartment models
- First-pass metabolism
- Renal/hepatic clearance
- Drug-drug interactions
- Metabolite kinetics

Based on:
- Nestorov (2003) "Whole-body PBPK modeling"
- Rowland & Tozer (2010) "Clinical Pharmacokinetics and Pharmacodynamics"
- Simcyp Simulator methodology
"""

import logging
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize

from .pbpk_compartments import CompartmentModel, TissueCompartment
from .pbpk_datasets import get_pbpk_dataset_manager

logger = logging.getLogger(__name__)


@dataclass
class DoseRegimen:
    """
    Dosing regimen specification

    Attributes:
        dose: Dose amount in mg
        route: Route of administration ('iv', 'oral', 'dermal', 'inhalation')
        interval: Dosing interval in hours (0 for single dose)
        n_doses: Number of doses (1 for single dose)
        infusion_duration: Infusion duration in hours (0 for bolus)
        bioavailability: Oral bioavailability fraction (0-1)
        absorption_rate: First-order absorption rate constant (1/h) for oral
    """
    dose: float  # mg
    route: str = "oral"  # 'iv', 'oral', 'dermal', 'inhalation'
    interval: float = 0.0  # hours
    n_doses: int = 1
    infusion_duration: float = 0.0  # hours (for IV)
    bioavailability: float = 1.0  # F (0-1)
    absorption_rate: float = 1.0  # ka (1/h) for oral


@dataclass
class PBPKParameters:
    """
    PBPK model parameters

    Attributes:
        molecular_weight: Drug molecular weight (g/mol)
        logp: Lipophilicity (octanol-water partition coefficient)
        fu_plasma: Fraction unbound in plasma (0-1)
        blood_plasma_ratio: Blood:plasma concentration ratio
        clearance_hepatic: Hepatic clearance (L/h)
        clearance_renal: Renal clearance (L/h)
        partition_coefficients: Dict of tissue:plasma partition coefficients (Kp)
        permeability: Membrane permeability coefficient
    """
    molecular_weight: float  # g/mol
    logp: float
    fu_plasma: float = 1.0  # Fraction unbound (0-1)
    blood_plasma_ratio: float = 1.0  # Blood:plasma ratio
    clearance_hepatic: float = 0.0  # L/h
    clearance_renal: float = 0.0  # L/h
    partition_coefficients: Optional[Dict[str, float]] = None  # Kp values
    permeability: float = 1.0

    def __post_init__(self):
        if self.molecular_weight is None or self.molecular_weight <= 0:
            raise ValueError("molecular_weight must be positive")
        if self.fu_plasma is not None and not (0 <= self.fu_plasma <= 1):
            raise ValueError("fu_plasma must be between 0 and 1")
        for attr in (
            "clearance_hepatic",
            "clearance_renal",
            "permeability",
        ):
            value = getattr(self, attr, None)
            if value is not None and value < 0:
                raise ValueError(f"{attr} cannot be negative")
        if self.partition_coefficients:
            for name, value in self.partition_coefficients.items():
                if value <= 0:
                    raise ValueError(f"Partition coefficient for {name} must be positive")


class PBPKSimulator:
    """
    PBPK Simulator for pharmacokinetic modeling

    Solves mass balance differential equations for multi-compartment PBPK models
    """

    def __init__(
        self,
        compartment_model: CompartmentModel,
        parameters: PBPKParameters
    ):
        """
        Initialize PBPK simulator

        Args:
            compartment_model: CompartmentModel defining physiological compartments
            parameters: PBPKParameters with drug-specific properties
        """
        self.model = compartment_model
        self.params = parameters

        # Update partition coefficients if provided
        if parameters.partition_coefficients:
            self.model.update_partition_coefficients(parameters.partition_coefficients)

        # Initialize state vector
        self.n_compartments = len(self.model.compartments)
        self.compartment_names = list(self.model.compartments.keys())

        logger.info(f"PBPK Simulator initialized with {self.n_compartments} compartments")

    def _ode_system(self, t: float, y: np.ndarray, dose_rate_func: Callable) -> np.ndarray:
        """
        Define ODE system for PBPK model

        Mass balance equations for each compartment:
        dA/dt = Q_in * C_in - Q_out * C_out - CL * C + Dose_rate

        Where:
        - A = Amount of drug in compartment (mg)
        - Q = Blood flow (L/h)
        - C = Concentration (mg/L)
        - CL = Clearance (L/h)

        Args:
            t: Time (hours)
            y: State vector [amounts in each compartment] (mg)
            dose_rate_func: Function returning dose rate at time t

        Returns:
            dydt: Derivatives (mg/h)
        """
        dydt = np.zeros(self.n_compartments)

        # Get current dose rate (mg/h)
        dose_rate = dose_rate_func(t)

        # Concentrations in each compartment
        # C = A / (V * Kp) where A=amount, V=volume, Kp=partition coefficient
        concentrations = {}
        for i, name in enumerate(self.compartment_names):
            comp = self.model.compartments[name]
            # Concentration in tissue (mg/L)
            C_tissue = y[i] / comp.volume if comp.volume > 0 else 0
            # Concentration in plasma equilibrated with tissue
            C_plasma = C_tissue / comp.partition_coefficient if comp.partition_coefficient > 0 else C_tissue
            concentrations[name] = C_plasma

        # For minimal PBPK model
        if self.model.model_type == "minimal_pbpk":
            # Arterial blood
            i_art = self.compartment_names.index("arterial_blood")
            # Venous blood
            i_ven = self.compartment_names.index("venous_blood")
            # Liver
            i_liv = self.compartment_names.index("liver")
            # Kidney
            i_kid = self.compartment_names.index("kidney")
            # Rest of body
            i_rob = self.compartment_names.index("rest_of_body")

            Q_total = self.model.compartments["arterial_blood"].blood_flow  # Cardiac output
            Q_liv = self.model.compartments["liver"].blood_flow
            Q_kid = self.model.compartments["kidney"].blood_flow
            Q_rob = self.model.compartments["rest_of_body"].blood_flow

            C_art = concentrations["arterial_blood"]
            C_ven = concentrations["venous_blood"]
            C_liv = concentrations["liver"]
            C_kid = concentrations["kidney"]
            C_rob = concentrations["rest_of_body"]

            # Arterial blood: receives from lung (venous blood)
            dydt[i_art] = Q_total * (C_ven - C_art) + dose_rate

            # Liver: receives from arterial blood, cleared by hepatic metabolism
            dydt[i_liv] = Q_liv * (C_art - C_liv) - self.params.clearance_hepatic * C_liv

            # Kidney: receives from arterial blood, cleared by renal excretion
            dydt[i_kid] = Q_kid * (C_art - C_kid) - self.params.clearance_renal * C_kid

            # Rest of body: receives from arterial blood
            dydt[i_rob] = Q_rob * (C_art - C_rob)

            # Venous blood: receives return from all tissues
            dydt[i_ven] = (Q_liv * C_liv + Q_kid * C_kid + Q_rob * C_rob) - Q_total * C_ven

        # For full PBPK model
        elif self.model.model_type == "full_pbpk":
            # More complex flow patterns (arterial → tissues → venous → lung → arterial)
            i_art = self.compartment_names.index("arterial_blood")
            i_ven = self.compartment_names.index("venous_blood")

            C_art = concentrations["arterial_blood"]
            venous_return = 0.0
            total_flow = 0.0

            # Each tissue compartment
            for i, name in enumerate(self.compartment_names):
                if "blood" in name:
                    continue  # Skip blood compartments

                comp = self.model.compartments[name]
                Q = comp.blood_flow
                C_tissue = concentrations[name]

                # Arterial input, venous output
                dydt[i] = Q * (C_art - C_tissue)

                # Add clearance for metabolizing/excreting organs
                if name == "liver":
                    dydt[i] -= self.params.clearance_hepatic * C_tissue
                elif name == "kidney":
                    dydt[i] -= self.params.clearance_renal * C_tissue

                # Accumulate venous return
                venous_return += Q * C_tissue
                total_flow += Q

            # Arterial blood receives from venous (via lung)
            dydt[i_art] = venous_return - total_flow * C_art + dose_rate

            # Venous blood (mixing compartment)
            dydt[i_ven] = total_flow * C_art - venous_return

        # For 2-compartment model (simpler)
        elif self.model.model_type == "two_compartment":
            i_central = self.compartment_names.index("central")
            i_periph = self.compartment_names.index("peripheral")

            V_c = self.model.compartments["central"].volume
            V_p = self.model.compartments["peripheral"].volume
            Q = self.model.compartments["peripheral"].blood_flow  # Inter-compartmental clearance

            C_c = y[i_central] / V_c
            C_p = y[i_periph] / V_p

            # Central compartment
            dydt[i_central] = dose_rate - Q * (C_c - C_p) - \
                              (self.params.clearance_hepatic + self.params.clearance_renal) * C_c

            # Peripheral compartment
            dydt[i_periph] = Q * (C_c - C_p)

        return dydt

    def simulate(
        self,
        dose_regimen: DoseRegimen,
        duration: float = 24.0,
        time_points: Optional[np.ndarray] = None
    ) -> Dict:
        """
        Run PBPK simulation

        Args:
            dose_regimen: Dosing regimen specification
            duration: Simulation duration in hours
            time_points: Optional array of time points for output (hours)

        Returns:
            Dictionary with simulation results:
            - time: Time points (hours)
            - concentrations: Dict of concentration time-courses by compartment
            - amounts: Dict of amount time-courses by compartment
            - plasma_concentration: Plasma concentration time-course
            - pk_parameters: Calculated PK parameters (Cmax, Tmax, AUC, etc.)
        """
        logger.info(f"Starting PBPK simulation: {dose_regimen.dose} mg {dose_regimen.route}, {duration} hours")

        # Time points for output
        if time_points is None:
            time_points = np.linspace(0, duration, int(duration * 60))  # 1-min resolution

        # Initial conditions (all compartments empty)
        y0 = np.zeros(self.n_compartments)

        # Define dose rate function based on route and regimen
        dose_rate_func = self._create_dose_rate_function(dose_regimen)

        # Solve ODE system
        try:
            solution = solve_ivp(
                fun=lambda t, y: self._ode_system(t, y, dose_rate_func),
                t_span=(0, duration),
                y0=y0,
                t_eval=time_points,
                method='LSODA',  # Stiff ODE solver
                rtol=1e-6,
                atol=1e-9
            )

            if not solution.success:
                raise RuntimeError(f"ODE solver failed: {solution.message}")

        except Exception as e:
            logger.error(f"Simulation failed: {e}")
            raise

        self._validate_solution(solution)

        # Extract results
        time = solution.t
        amounts = solution.y  # Shape: (n_compartments, n_timepoints)

        # Calculate concentrations
        concentrations = {}
        for i, name in enumerate(self.compartment_names):
            comp = self.model.compartments[name]
            # Tissue concentration
            C_tissue = amounts[i, :] / comp.volume
            # Plasma concentration (accounting for partition coefficient)
            C_plasma = C_tissue / comp.partition_coefficient
            concentrations[name] = C_plasma

        # Plasma concentration (from arterial or central blood)
        if "arterial_blood" in concentrations:
            plasma_conc = concentrations["arterial_blood"]
        elif "central" in concentrations:
            plasma_conc = concentrations["central"]
        else:
            plasma_conc = concentrations[self.compartment_names[0]]

        # Calculate PK parameters
        pk_params = self._calculate_pk_parameters(time, plasma_conc, dose_regimen.dose)

        logger.info(f"Simulation complete: Cmax={pk_params['cmax']:.3f} mg/L, AUC={pk_params['auc']:.1f}")

        return {
            "time": time.tolist(),
            "concentrations": {k: v.tolist() for k, v in concentrations.items()},
            "amounts": {name: amounts[i, :].tolist() for i, name in enumerate(self.compartment_names)},
            "plasma_concentration": plasma_conc.tolist(),
            "pk_parameters": pk_params,
            "dose_regimen": {
                "dose": dose_regimen.dose,
                "route": dose_regimen.route,
                "bioavailability": dose_regimen.bioavailability
            }
        }

    def _validate_solution(self, solution) -> None:
        values = solution.y
        if values.size == 0:
            raise ValueError("Simulation produced no state values")
        if np.any(np.isnan(values)) or np.any(np.isinf(values)):
            raise ValueError("Simulation produced invalid numeric values")
        if float(values.min()) < -1e-6:
            raise ValueError("Simulation produced negative compartment amounts")

    def _create_dose_rate_function(self, regimen: DoseRegimen) -> Callable:
        """
        Create dose rate function for different routes of administration

        Returns function: dose_rate(t) -> mg/h
        """
        if regimen.route == "iv":
            if regimen.infusion_duration > 0:
                # IV infusion
                def dose_rate(t):
                    # Multiple doses
                    for i in range(regimen.n_doses):
                        t_start = i * regimen.interval
                        t_end = t_start + regimen.infusion_duration
                        if t_start <= t < t_end:
                            return regimen.dose / regimen.infusion_duration
                    return 0.0
            else:
                # IV bolus (instantaneous - handled via initial condition in real implementation)
                def dose_rate(t):
                    # For practical purposes, very fast infusion
                    for i in range(regimen.n_doses):
                        t_dose = i * regimen.interval
                        if abs(t - t_dose) < 0.01:  # Within 1 minute
                            return regimen.dose / 0.01
                    return 0.0

        elif regimen.route == "oral":
            # First-order absorption from GI tract
            ka = regimen.absorption_rate
            F = regimen.bioavailability

            def dose_rate(t):
                rate = 0.0
                for i in range(regimen.n_doses):
                    t_dose = i * regimen.interval
                    if t >= t_dose:
                        # Amount remaining in GI tract
                        A_gi = regimen.dose * F * np.exp(-ka * (t - t_dose))
                        # Absorption rate = ka * A_gi
                        rate += ka * A_gi
                return rate

        else:
            # Default (instantaneous absorption)
            def dose_rate(t):
                for i in range(regimen.n_doses):
                    t_dose = i * regimen.interval
                    if abs(t - t_dose) < 0.01:
                        return regimen.dose * regimen.bioavailability / 0.01
                return 0.0

        return dose_rate

    def _calculate_pk_parameters(self, time: np.ndarray, plasma_conc: np.ndarray, dose: float) -> Dict:
        """
        Calculate standard PK parameters

        Args:
            time: Time array (hours)
            plasma_conc: Plasma concentration array (mg/L)
            dose: Dose amount (mg)

        Returns:
            Dictionary with PK parameters
        """
        # Cmax and Tmax
        cmax_idx = np.argmax(plasma_conc)
        cmax = plasma_conc[cmax_idx]
        tmax = time[cmax_idx]

        # AUC (trapezoidal rule)
        auc = np.trapz(plasma_conc, time)  # mg*h/L

        # AUC_inf (extrapolation assuming first-order elimination)
        # Find terminal phase
        if len(time) > 10:
            # Use last 30% of data for terminal phase
            n_terminal = int(0.3 * len(time))
            t_term = time[-n_terminal:]
            c_term = plasma_conc[-n_terminal:]

            # Log-linear regression
            log_c = np.log(c_term[c_term > 0])
            t_log = t_term[c_term > 0]

            if len(log_c) > 2:
                # Linear fit
                coeffs = np.polyfit(t_log, log_c, 1)
                lambda_z = -coeffs[0]  # Elimination rate constant (1/h)
                c_last = plasma_conc[-1]
                auc_inf = auc + c_last / lambda_z if lambda_z > 0 else auc
                t_half = np.log(2) / lambda_z if lambda_z > 0 else 0
            else:
                auc_inf = auc
                lambda_z = 0
                t_half = 0
        else:
            auc_inf = auc
            lambda_z = 0
            t_half = 0

        # Clearance: CL = Dose / AUC
        clearance = dose / auc_inf if auc_inf > 0 else 0

        # Volume of distribution (steady-state): Vss = CL / lambda_z
        vd_ss = clearance / lambda_z if lambda_z > 0 else 0

        # MRT (Mean Residence Time): MRT = AUMC / AUC
        aumc = np.trapz(time * plasma_conc, time)
        mrt = aumc / auc if auc > 0 else 0

        return {
            "cmax": round(cmax, 4),  # mg/L
            "tmax": round(tmax, 2),  # hours
            "auc": round(auc, 2),  # mg*h/L
            "auc_inf": round(auc_inf, 2),  # mg*h/L
            "clearance": round(clearance, 2),  # L/h
            "vd_ss": round(vd_ss, 2),  # L
            "half_life": round(t_half, 2),  # hours
            "elimination_rate": round(lambda_z, 4),  # 1/h
            "mrt": round(mrt, 2)  # hours
        }

    def optimize_dose(
        self,
        target_cmax: float,
        target_auc: Optional[float] = None,
        route: str = "oral",
        duration: float = 24.0
    ) -> Dict:
        """
        Optimize dose to achieve target plasma concentrations

        Args:
            target_cmax: Target Cmax (mg/L)
            target_auc: Optional target AUC (mg*h/L)
            route: Route of administration
            duration: Simulation duration

        Returns:
            Optimized dose regimen and predicted PK
        """
        def objective(dose_array):
            dose = dose_array[0]
            regimen = DoseRegimen(dose=dose, route=route)

            result = self.simulate(regimen, duration=duration)
            pk = result["pk_parameters"]

            # Minimize distance to target
            error = (pk["cmax"] - target_cmax) ** 2
            if target_auc:
                error += (pk["auc"] - target_auc) ** 2

            return error

        # Initial guess
        dose_guess = target_cmax * 10  # Rough estimate

        # Optimize
        result = minimize(objective, [dose_guess], method='Nelder-Mead', bounds=[(1, 10000)])

        optimal_dose = result.x[0]

        # Run simulation with optimal dose
        optimal_regimen = DoseRegimen(dose=optimal_dose, route=route)
        optimal_result = self.simulate(optimal_regimen, duration=duration)

        logger.info(f"Optimized dose: {optimal_dose:.1f} mg (target Cmax: {target_cmax})")

        return {
            "optimal_dose": round(optimal_dose, 1),
            "predicted_pk": optimal_result["pk_parameters"],
            "target_cmax": target_cmax,
            "target_auc": target_auc
        }


# Singleton instance
_pbpk_simulator = None

def get_pbpk_simulator(
    model_type: str = "minimal_pbpk",
    body_weight: float = 70.0,
    parameters: Optional[PBPKParameters] = None,
    scaffold_id: Optional[str] = None,
) -> PBPKSimulator:
    """
    Get PBPK simulator instance

    Args:
        model_type: Type of compartment model
        body_weight: Body weight (kg)
        parameters: Optional PBPK parameters

    Returns:
        PBPKSimulator instance
    """
    # Default parameters if not provided
    if parameters is None:
        parameters = PBPKParameters(
            molecular_weight=250.0,
            logp=2.0,
            fu_plasma=0.1,
            clearance_hepatic=5.0,
            clearance_renal=1.0
        )

    if scaffold_id:
        try:
            manager = get_pbpk_dataset_manager()
            profile = manager.get_scaffold_profile(scaffold_id)
            if profile and profile.get("recommendations"):
                from .pbpk_microct_adapter import apply_scaffold_recommendations

                parameters = apply_scaffold_recommendations(
                    parameters, profile["recommendations"]
                )
        except Exception as exc:  # pragma: no cover
            logger.debug("Failed to apply scaffold profile %s: %s", scaffold_id, exc)

    model = CompartmentModel(model_type, body_weight)
    return PBPKSimulator(model, parameters)
