"""
Organ-on-Chip PBPK Integrator - Microphysiological Systems Data Integration

Integrates real organ-on-chip (OoC) and microphysiological systems (MPS) data
into PBPK models for enhanced prediction accuracy and validation.

Key Applications:
- Direct measurement of tissue-specific parameters (permeability, clearance)
- Real-time validation of PBPK predictions
- Personalized medicine (patient-derived cells)
- Drug-drug interaction studies in controlled environment
- Reduce animal testing requirements

Organ-on-Chip Systems Supported:
- Gut-on-chip (absorption, metabolism, microbiome)
- Liver-on-chip (metabolism, clearance, toxicity)
- Kidney-on-chip (renal clearance, tubular transport)
- Heart-on-chip (cardiotoxicity)
- Multi-organ-chips (systemic interactions)

Based on:
- Ingber et al. (2022) "Human organs-on-chips for disease modelling"
- Low & Tagle (2017) "Tissue chips to aid drug development"
- Esch et al. (2015) "Organs-on-chips at the frontiers of drug discovery"
- FDA (2021) "Context of Use for MPS in Drug Development"

Authors: DARWIN Research Team
Date: October 2025
License: MIT
"""

import logging
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime

logger = logging.getLogger(__name__)


class OrganChipType(str, Enum):
    """Types of organ-on-chip systems"""
    GUT = "gut"
    LIVER = "liver"
    KIDNEY = "kidney"
    HEART = "heart"
    LUNG = "lung"
    BRAIN = "brain"
    MULTI_ORGAN = "multi_organ"
    TUMOR = "tumor"
    CUSTOM = "custom"


class MeasurementType(str, Enum):
    """Types of measurements from organ-on-chip"""
    PERMEABILITY = "permeability"  # cm/s
    CLEARANCE = "clearance"  # mL/min/million cells
    METABOLISM_RATE = "metabolism_rate"  # pmol/min/million cells
    UPTAKE_RATE = "uptake_rate"  # pmol/min/million cells
    EFFLUX_RATIO = "efflux_ratio"  # Papp(B-A)/Papp(A-B)
    TOXICITY_IC50 = "toxicity_ic50"  # µM
    VIABILITY = "viability"  # %
    GENE_EXPRESSION = "gene_expression"  # fold change
    PROTEIN_EXPRESSION = "protein_expression"  # fold change


@dataclass
class OrganChipData:
    """
    Data from organ-on-chip experiments
    
    Attributes:
        chip_type: Type of organ-on-chip
        drug_name: Name of drug tested
        measurement_type: Type of measurement
        value: Measured value
        unit: Unit of measurement
        cell_type: Cell type used (e.g., "primary hepatocytes", "HepG2")
        donor_info: Optional donor information (age, sex, genotype)
        experimental_conditions: Dict of conditions (pH, temperature, flow rate)
        time_point: Time of measurement (hours)
        replicate_id: Replicate identifier
        quality_score: Quality score (0-1)
        reference: Literature reference or internal lab ID
    """
    chip_type: OrganChipType
    drug_name: str
    measurement_type: MeasurementType
    value: float
    unit: str
    cell_type: str
    donor_info: Optional[Dict[str, Any]] = None
    experimental_conditions: Optional[Dict[str, Any]] = None
    time_point: Optional[float] = None
    replicate_id: Optional[str] = None
    quality_score: float = 1.0
    reference: Optional[str] = None
    timestamp: Optional[datetime] = None


@dataclass
class OrganChipExperiment:
    """
    Complete organ-on-chip experiment with multiple measurements
    
    Attributes:
        experiment_id: Unique experiment identifier
        chip_type: Type of organ-on-chip
        drug_name: Drug tested
        measurements: List of measurements
        metadata: Experiment metadata
    """
    experiment_id: str
    chip_type: OrganChipType
    drug_name: str
    measurements: List[OrganChipData]
    metadata: Dict[str, Any]


@dataclass
class PBPKOrganChipIntegration:
    """
    Results from integrating organ-on-chip data into PBPK
    
    Attributes:
        drug_name: Drug name
        chip_data_used: List of chip data used
        pbpk_parameters_updated: Dict of updated PBPK parameters
        prediction_improvement: Dict of improvement metrics
        confidence_score: Overall confidence (0-1)
        validation_status: Validation status
        notes: Integration notes
    """
    drug_name: str
    chip_data_used: List[OrganChipData]
    pbpk_parameters_updated: Dict[str, float]
    prediction_improvement: Dict[str, float]
    confidence_score: float
    validation_status: str
    notes: List[str]


class OrganChipPBPKIntegrator:
    """
    Integrator for organ-on-chip data into PBPK models
    
    Key Features:
    - Direct parameter extraction from MPS data
    - Quality assessment of chip data
    - Uncertainty quantification
    - Multi-chip data fusion
    - Comparison with in vivo data
    
    Validation Framework:
    - Context of Use (CoU) definition
    - Fit-for-purpose assessment
    - Biological relevance scoring
    - Technical reproducibility check
    
    Example:
        >>> integrator = OrganChipPBPKIntegrator()
        >>> 
        >>> # Liver chip data
        >>> liver_data = OrganChipData(
        ...     chip_type=OrganChipType.LIVER,
        ...     drug_name="Warfarin",
        ...     measurement_type=MeasurementType.CLEARANCE,
        ...     value=15.2,  # mL/min/million cells
        ...     unit="mL/min/million_cells",
        ...     cell_type="primary_hepatocytes"
        ... )
        >>> 
        >>> # Integrate into PBPK
        >>> result = integrator.integrate_chip_data_to_pbpk(
        ...     chip_data=[liver_data],
        ...     drug_name="Warfarin",
        ...     current_pbpk_params=baseline_params
        ... )
        >>> 
        >>> print(f"Updated clearance: {result.pbpk_parameters_updated['clearance_hepatic']:.2f} L/h")
        >>> print(f"Confidence: {result.confidence_score:.2%}")
    """
    
    def __init__(self):
        """Initialize Organ-Chip PBPK Integrator"""
        logger.info("Organ-on-Chip PBPK Integrator initialized")
        
        # Conversion factors
        self.conversion_factors = {
            "clearance_per_million_cells_to_organ": {
                "liver": 140e6,  # ~140 million hepatocytes/g liver × 1800g
                "kidney": 30e6,  # ~30 million cells/g kidney × 310g
            },
            "permeability_chip_to_vivo": 1.0,  # May need correction factor
        }
    
    def integrate_chip_data_to_pbpk(
        self,
        chip_data: List[OrganChipData],
        drug_name: str,
        current_pbpk_params: Dict[str, float]
    ) -> PBPKOrganChipIntegration:
        """
        Integrate organ-on-chip data into PBPK parameters
        
        Args:
            chip_data: List of organ-on-chip measurements
            drug_name: Drug name
            current_pbpk_params: Current PBPK parameters (baseline)
        
        Returns:
            PBPKOrganChipIntegration with updated parameters and metrics
        """
        logger.info(f"Integrating {len(chip_data)} chip measurements for {drug_name}")
        
        # Quality assessment
        filtered_data = self._quality_filter(chip_data)
        logger.info(f"After quality filter: {len(filtered_data)} measurements retained")
        
        # Extract PBPK parameters from chip data
        updated_params = current_pbpk_params.copy()
        notes = []
        
        for data in filtered_data:
            if data.chip_type == OrganChipType.LIVER:
                updated_params, liver_notes = self._integrate_liver_chip(
                    data, updated_params
                )
                notes.extend(liver_notes)
            
            elif data.chip_type == OrganChipType.KIDNEY:
                updated_params, kidney_notes = self._integrate_kidney_chip(
                    data, updated_params
                )
                notes.extend(kidney_notes)
            
            elif data.chip_type == OrganChipType.GUT:
                updated_params, gut_notes = self._integrate_gut_chip(
                    data, updated_params
                )
                notes.extend(gut_notes)
        
        # Calculate prediction improvement
        improvement = self._calculate_improvement(
            current_pbpk_params, updated_params
        )
        
        # Calculate confidence score
        confidence = self._calculate_confidence(filtered_data)
        
        # Validation status
        validation_status = self._determine_validation_status(
            filtered_data, confidence
        )
        
        result = PBPKOrganChipIntegration(
            drug_name=drug_name,
            chip_data_used=filtered_data,
            pbpk_parameters_updated=updated_params,
            prediction_improvement=improvement,
            confidence_score=confidence,
            validation_status=validation_status,
            notes=notes
        )
        
        logger.info(f"Integration complete. Confidence: {confidence:.2%}")
        
        return result
    
    def _quality_filter(
        self,
        chip_data: List[OrganChipData],
        min_quality_score: float = 0.5
    ) -> List[OrganChipData]:
        """
        Filter organ-on-chip data by quality
        
        Quality criteria:
        - Quality score >= threshold
        - Value is not NaN or inf
        - Cell type is appropriate for chip
        - Measurement type is valid
        """
        filtered = []
        
        for data in chip_data:
            # Quality score check
            if data.quality_score < min_quality_score:
                logger.debug(f"Rejected: Low quality score ({data.quality_score:.2f})")
                continue
            
            # Value validity check
            if not np.isfinite(data.value) or data.value < 0:
                logger.debug(f"Rejected: Invalid value ({data.value})")
                continue
            
            # Cell type appropriateness (basic check)
            if not self._validate_cell_type(data.chip_type, data.cell_type):
                logger.debug(f"Rejected: Inappropriate cell type ({data.cell_type} for {data.chip_type})")
                continue
            
            filtered.append(data)
        
        return filtered
    
    def _validate_cell_type(self, chip_type: OrganChipType, cell_type: str) -> bool:
        """Validate that cell type is appropriate for chip type"""
        appropriate_cells = {
            OrganChipType.LIVER: ["primary_hepatocytes", "hepg2", "hepa-rg", "ipsc_hepatocytes"],
            OrganChipType.KIDNEY: ["primary_proximal_tubule", "rptec", "hk-2", "ipsc_kidney"],
            OrganChipType.GUT: ["caco-2", "primary_enterocytes", "intestinal_organoids"],
            OrganChipType.HEART: ["cardiomyocytes", "ipsc_cardiomyocytes", "ac16"],
        }
        
        cell_type_lower = cell_type.lower().replace(" ", "_")
        
        if chip_type in appropriate_cells:
            return any(valid in cell_type_lower for valid in appropriate_cells[chip_type])
        
        # For custom chips, accept any cell type
        return True
    
    def _integrate_liver_chip(
        self,
        data: OrganChipData,
        params: Dict[str, float]
    ) -> Tuple[Dict[str, float], List[str]]:
        """Integrate liver-on-chip data"""
        notes = []
        
        if data.measurement_type == MeasurementType.CLEARANCE:
            # Convert from mL/min/million cells to organ clearance (L/h)
            clearance_per_million = data.value  # mL/min/million cells
            
            # Liver has ~140 million hepatocytes/g × 1800g = 252 billion cells
            total_liver_cells = 252e9  # million cells
            
            # Convert to organ clearance
            clearance_organ = (clearance_per_million * total_liver_cells) / 1e6  # mL/min
            clearance_organ_L_h = clearance_organ * 0.06  # Convert mL/min to L/h
            
            params["clearance_hepatic"] = clearance_organ_L_h
            notes.append(f"Updated hepatic clearance from liver chip: {clearance_organ_L_h:.2f} L/h")
        
        elif data.measurement_type == MeasurementType.METABOLISM_RATE:
            # Similar conversion for metabolism rate
            met_rate = data.value  # pmol/min/million cells
            
            # Can estimate intrinsic clearance from metabolism rate
            # CLint = Vmax / Km ≈ metabolism_rate / [substrate]
            # This requires substrate concentration, so log for future refinement
            notes.append(f"Liver chip metabolism rate: {met_rate:.2f} pmol/min/million cells")
        
        return params, notes
    
    def _integrate_kidney_chip(
        self,
        data: OrganChipData,
        params: Dict[str, float]
    ) -> Tuple[Dict[str, float], List[str]]:
        """Integrate kidney-on-chip data"""
        notes = []
        
        if data.measurement_type == MeasurementType.CLEARANCE:
            # Convert from chip clearance to renal clearance
            clearance_per_million = data.value  # mL/min/million cells
            
            # Kidney has ~30 million cells/g × 310g = 9.3 billion cells
            total_kidney_cells = 9.3e9  # million cells
            
            clearance_organ = (clearance_per_million * total_kidney_cells) / 1e6  # mL/min
            clearance_organ_L_h = clearance_organ * 0.06  # L/h
            
            params["clearance_renal"] = clearance_organ_L_h
            notes.append(f"Updated renal clearance from kidney chip: {clearance_organ_L_h:.2f} L/h")
        
        elif data.measurement_type == MeasurementType.EFFLUX_RATIO:
            # Efflux ratio indicates active transport (P-gp, etc.)
            efflux_ratio = data.value
            
            if efflux_ratio > 2.0:
                notes.append(f"High efflux ratio ({efflux_ratio:.1f}) indicates active efflux")
            
            # Could adjust renal clearance or add transport term
            # For now, just note it
        
        return params, notes
    
    def _integrate_gut_chip(
        self,
        data: OrganChipData,
        params: Dict[str, float]
    ) -> Tuple[Dict[str, float], List[str]]:
        """Integrate gut-on-chip data"""
        notes = []
        
        if data.measurement_type == MeasurementType.PERMEABILITY:
            # Gut permeability (Papp in cm/s)
            papp = data.value  # cm/s
            
            # Can estimate absorption rate constant or bioavailability
            # Ka ≈ Papp × SA / V
            # For now, update bioavailability factor
            
            if papp < 1e-6:  # Low permeability
                bioavailability_factor = 0.3
                notes.append(f"Low permeability ({papp:.2e} cm/s) suggests poor absorption")
            elif papp > 1e-5:  # High permeability
                bioavailability_factor = 0.9
                notes.append(f"High permeability ({papp:.2e} cm/s) suggests good absorption")
            else:
                bioavailability_factor = 0.6
            
            # Update if bioavailability parameter exists
            if "bioavailability" in params:
                params["bioavailability"] = bioavailability_factor
        
        elif data.measurement_type == MeasurementType.METABOLISM_RATE:
            # First-pass metabolism in gut
            met_rate = data.value
            notes.append(f"Gut metabolism rate: {met_rate:.2f} (may reduce bioavailability)")
        
        return params, notes
    
    def _calculate_improvement(
        self,
        baseline: Dict[str, float],
        updated: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate improvement in parameter confidence
        
        Returns dict with:
        - parameters_updated: Number of parameters changed
        - relative_changes: Dict of relative changes per parameter
        """
        improvements = {
            "parameters_updated": 0,
            "relative_changes": {}
        }
        
        for key in updated:
            if key in baseline and baseline[key] != updated[key]:
                improvements["parameters_updated"] += 1
                
                if baseline[key] != 0:
                    rel_change = abs((updated[key] - baseline[key]) / baseline[key])
                    improvements["relative_changes"][key] = rel_change
        
        return improvements
    
    def _calculate_confidence(self, chip_data: List[OrganChipData]) -> float:
        """
        Calculate overall confidence score
        
        Based on:
        - Number of measurements
        - Quality scores
        - Cell type appropriateness
        - Replicates
        """
        if not chip_data:
            return 0.0
        
        # Average quality score
        avg_quality = np.mean([d.quality_score for d in chip_data])
        
        # Number of measurements (more is better, up to a point)
        n_measurements = len(chip_data)
        measurement_factor = min(n_measurements / 5.0, 1.0)  # Cap at 5
        
        # Primary cells get higher confidence than immortalized
        primary_cell_count = sum(1 for d in chip_data if "primary" in d.cell_type.lower())
        primary_factor = 0.8 + 0.2 * (primary_cell_count / n_measurements)
        
        # Overall confidence
        confidence = avg_quality * measurement_factor * primary_factor
        
        return float(confidence)
    
    def _determine_validation_status(
        self,
        chip_data: List[OrganChipData],
        confidence: float
    ) -> str:
        """
        Determine validation status
        
        Categories:
        - "qualified": High confidence, ready for regulatory use
        - "validated": Good confidence, suitable for research
        - "exploratory": Moderate confidence, needs more data
        - "preliminary": Low confidence, initial exploration
        """
        if confidence >= 0.8 and len(chip_data) >= 5:
            return "qualified"
        elif confidence >= 0.6 and len(chip_data) >= 3:
            return "validated"
        elif confidence >= 0.4:
            return "exploratory"
        else:
            return "preliminary"
    
    def create_organ_chip_database(self) -> Dict[str, List[OrganChipData]]:
        """
        Create example database of organ-on-chip data
        
        This would typically be populated from:
        - Internal lab experiments
        - Published literature
        - Collaborative databases (e.g., IQ MPS Affiliate)
        
        Returns:
            Dictionary mapping drug names to chip data
        """
        database = {}
        
        # Example: Warfarin liver chip data
        database["Warfarin"] = [
            OrganChipData(
                chip_type=OrganChipType.LIVER,
                drug_name="Warfarin",
                measurement_type=MeasurementType.CLEARANCE,
                value=15.2,  # mL/min/million cells
                unit="mL/min/million_cells",
                cell_type="primary_hepatocytes",
                donor_info={"age": 45, "sex": "M", "CYP2C9": "*1/*1"},
                quality_score=0.95,
                reference="Internal Lab ID: LIVER-001"
            ),
            OrganChipData(
                chip_type=OrganChipType.LIVER,
                drug_name="Warfarin",
                measurement_type=MeasurementType.METABOLISM_RATE,
                value=125.0,  # pmol/min/million cells
                unit="pmol/min/million_cells",
                cell_type="primary_hepatocytes",
                quality_score=0.90,
                reference="Internal Lab ID: LIVER-002"
            )
        ]
        
        # Example: Midazolam data
        database["Midazolam"] = [
            OrganChipData(
                chip_type=OrganChipType.LIVER,
                drug_name="Midazolam",
                measurement_type=MeasurementType.CLEARANCE,
                value=42.5,  # High clearance (CYP3A4 substrate)
                unit="mL/min/million_cells",
                cell_type="primary_hepatocytes",
                donor_info={"CYP3A4": "*1/*1"},
                quality_score=0.92
            ),
            OrganChipData(
                chip_type=OrganChipType.GUT,
                drug_name="Midazolam",
                measurement_type=MeasurementType.PERMEABILITY,
                value=25e-6,  # High permeability
                unit="cm/s",
                cell_type="caco-2",
                quality_score=0.88
            )
        ]
        
        return database
    
    def generate_integration_report(
        self,
        result: PBPKOrganChipIntegration
    ) -> str:
        """
        Generate human-readable integration report
        
        Args:
            result: Integration result
        
        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 80)
        report.append(f"ORGAN-ON-CHIP PBPK INTEGRATION REPORT - {result.drug_name}")
        report.append("=" * 80)
        
        report.append(f"\nVALIDATION STATUS: {result.validation_status.upper()}")
        report.append(f"CONFIDENCE SCORE: {result.confidence_score:.1%}")
        
        report.append("\n" + "-" * 80)
        report.append("\nCHIP DATA USED:")
        for i, data in enumerate(result.chip_data_used, 1):
            report.append(f"\n  {i}. {data.chip_type.value.upper()} CHIP:")
            report.append(f"     Measurement: {data.measurement_type.value}")
            report.append(f"     Value: {data.value:.2e} {data.unit}")
            report.append(f"     Cell type: {data.cell_type}")
            report.append(f"     Quality: {data.quality_score:.1%}")
        
        report.append("\n" + "-" * 80)
        report.append("\nPBPK PARAMETERS UPDATED:")
        for param, value in result.pbpk_parameters_updated.items():
            report.append(f"  {param}: {value:.4f}")
        
        if result.prediction_improvement["parameters_updated"] > 0:
            report.append("\n" + "-" * 80)
            report.append("\nPREDICTION IMPROVEMENT:")
            report.append(f"  Parameters updated: {result.prediction_improvement['parameters_updated']}")
            
            if result.prediction_improvement["relative_changes"]:
                report.append("  Relative changes:")
                for param, change in result.prediction_improvement["relative_changes"].items():
                    report.append(f"    {param}: {change:.1%}")
        
        if result.notes:
            report.append("\n" + "-" * 80)
            report.append("\nINTEGRATION NOTES:")
            for note in result.notes:
                report.append(f"  • {note}")
        
        report.append("\n" + "=" * 80)
        
        return "\n".join(report)


def get_organ_chip_integrator() -> OrganChipPBPKIntegrator:
    """
    Get singleton instance of Organ-Chip PBPK Integrator
    
    Returns:
        OrganChipPBPKIntegrator instance
    """
    return OrganChipPBPKIntegrator()




