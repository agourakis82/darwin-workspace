"""
MicroCT-KEC Integrator Service
Integration between MicroCT analysis and KEC parameter calculation
"""

import asyncio
import logging
import time
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

import numpy as np

# Import existing services
# from .microct_validation import MicroCTData, MicroCTValidator
from .kec_calculator import KECCalculatorService

logger = logging.getLogger(__name__)


@dataclass
class KECParameters:
    """Parâmetros KEC"""
    mean_curvature_um: float
    structural_entropy: float
    structural_coherence: float


@dataclass
class MicroCTData:
    """Dados MicroCT simulados"""
    sample_id: str
    material_type: str
    voxel_size_um: float
    porosity_percent: float
    mean_curvature_um: float
    structural_entropy: float
    structural_coherence: float


@dataclass
class IntegrationResult:
    """Result of MicroCT-KEC integration"""
    success: bool
    microct_data: MicroCTData
    kec_parameters: KECParameters
    mapping_metrics: Dict[str, float]
    validation_scores: Dict[str, float]
    processing_time: float
    message: str = ""


@dataclass
class MappingRule:
    """Rule for mapping MicroCT parameters to KEC parameters"""
    microct_parameter: str
    kec_parameter: str
    mapping_function: str  # "linear", "logarithmic", "exponential", "custom"
    coefficients: Dict[str, float]
    validation_range: Tuple[float, float]


class MicroCTKECIntegrator:
    """
    Integrator between MicroCT analysis and KEC parameter calculation
    
    Features:
    - Automatic mapping of MicroCT parameters to KEC parameters
    - Validation of mapping accuracy
    - Cross-validation with literature data
    - Adaptive mapping based on material type
    - Quality assessment of integration
    """
    
    def __init__(self):
        """Initialize MicroCT-KEC integrator"""
        # self.microct_validator = MicroCTValidator()
        self.kec_calculator = KECCalculatorService()
        
        # Mapping rules for different material types
        self.mapping_rules = self._initialize_mapping_rules()
        
        # Validation datasets
        self.validation_datasets = self._initialize_validation_datasets()
        
        logger.info("MicroCT-KEC Integrator initialized")
    
    async def microct_to_kec(
        self,
        microct_data: MicroCTData,
        material_type: Optional[str] = None
    ) -> IntegrationResult:
        """
        Convert MicroCT data to KEC parameters
        
        Args:
            microct_data: MicroCT analysis data
            material_type: Material type for mapping rules
            
        Returns:
            IntegrationResult with KEC parameters
        """
        start_time = time.time()
        
        try:
            logger.info(f"Converting MicroCT data to KEC parameters for material: {material_type}")
            
            # Determine material type
            if material_type is None:
                material_type = microct_data.material_type or "generic"
            
            # Get mapping rules for material type
            rules = self.mapping_rules.get(material_type, self.mapping_rules["generic"])
            
            # Apply mapping rules
            kec_parameters = await self._apply_mapping_rules(microct_data, rules)
            
            # Calculate mapping metrics
            mapping_metrics = await self._calculate_mapping_metrics(microct_data, kec_parameters, rules)
            
            # Validate against literature data
            validation_scores = await self._validate_against_literature(microct_data, kec_parameters, material_type)
            
            result = IntegrationResult(
                success=True,
                microct_data=microct_data,
                kec_parameters=kec_parameters,
                mapping_metrics=mapping_metrics,
                validation_scores=validation_scores,
                processing_time=time.time() - start_time,
                message="MicroCT to KEC conversion completed successfully"
            )
            
            logger.info(f"MicroCT to KEC conversion completed in {result.processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"MicroCT to KEC conversion failed: {e}")
            return IntegrationResult(
                success=False,
                microct_data=microct_data,
                kec_parameters=KECParameters(
                mean_curvature_um=0.01,
                structural_entropy=4.0,
                structural_coherence=0.8
            ),
                mapping_metrics={},
                validation_scores={},
                processing_time=time.time() - start_time,
                message=str(e)
            )
    
    async def kec_to_microct(
        self,
        kec_parameters: KECParameters,
        material_type: str = "generic"
    ) -> Dict[str, float]:
        """
        Convert KEC parameters back to MicroCT-like parameters
        
        Args:
            kec_parameters: KEC parameters
            material_type: Material type for reverse mapping
            
        Returns:
            Dictionary with estimated MicroCT parameters
        """
        try:
            logger.info(f"Converting KEC parameters to MicroCT parameters for material: {material_type}")
            
            # Get reverse mapping rules
            rules = self.mapping_rules.get(material_type, self.mapping_rules["generic"])
            
            # Apply reverse mapping
            microct_params = await self._apply_reverse_mapping(kec_parameters, rules)
            
            logger.info("KEC to MicroCT conversion completed")
            return microct_params
            
        except Exception as e:
            logger.error(f"KEC to MicroCT conversion failed: {e}")
            return {}
    
    async def validate_integration(
        self,
        microct_data: MicroCTData,
        kec_parameters: KECParameters,
        material_type: str = "generic"
    ) -> Dict[str, float]:
        """
        Validate integration between MicroCT and KEC parameters
        
        Args:
            microct_data: Original MicroCT data
            kec_parameters: Calculated KEC parameters
            material_type: Material type
            
        Returns:
            Dictionary with validation scores
        """
        try:
            logger.info("Validating MicroCT-KEC integration")
            
            # Convert KEC back to MicroCT parameters
            estimated_microct = await self.kec_to_microct(kec_parameters, material_type)
            
            # Calculate validation metrics
            validation_scores = {}
            
            # Porosity validation
            if microct_data.porosity_percent is not None and "porosity_percent" in estimated_microct:
                porosity_error = abs(microct_data.porosity_percent - estimated_microct["porosity_percent"])
                validation_scores["porosity_accuracy"] = 1.0 - (porosity_error / 100.0)
            
            # Pore size validation
            if microct_data.pore_size_mean_um is not None and "pore_size_mean_um" in estimated_microct:
                pore_size_error = abs(microct_data.pore_size_mean_um - estimated_microct["pore_size_mean_um"])
                validation_scores["pore_size_accuracy"] = 1.0 - (pore_size_error / microct_data.pore_size_mean_um)
            
            # Connectivity validation
            if microct_data.connectivity_percent is not None and "connectivity_percent" in estimated_microct:
                connectivity_error = abs(microct_data.connectivity_percent - estimated_microct["connectivity_percent"])
                validation_scores["connectivity_accuracy"] = 1.0 - (connectivity_error / 100.0)
            
            # Overall validation score
            if validation_scores:
                validation_scores["overall_accuracy"] = np.mean(list(validation_scores.values()))
            else:
                validation_scores["overall_accuracy"] = 0.0
            
            logger.info(f"Integration validation completed with overall accuracy: {validation_scores['overall_accuracy']:.3f}")
            return validation_scores
            
        except Exception as e:
            logger.error(f"Integration validation failed: {e}")
            return {"overall_accuracy": 0.0}
    
    async def cross_validate_with_literature(
        self,
        microct_data: MicroCTData,
        kec_parameters: KECParameters,
        material_type: str = "generic"
    ) -> Dict[str, Any]:
        """
        Cross-validate with literature data
        
        Args:
            microct_data: MicroCT data
            kec_parameters: KEC parameters
            material_type: Material type
            
        Returns:
            Dictionary with cross-validation results
        """
        try:
            logger.info("Cross-validating with literature data")
            
            # Get literature data for material type
            literature_data = self.validation_datasets.get(material_type, {})
            
            if not literature_data:
                logger.warning(f"No literature data available for material type: {material_type}")
                return {"status": "no_data", "accuracy": 0.0}
            
            # Compare with literature values
            comparison_results = {}
            
            for param_name, literature_value in literature_data.items():
                if hasattr(kec_parameters, param_name):
                    calculated_value = getattr(kec_parameters, param_name)
                    error = abs(calculated_value - literature_value)
                    relative_error = error / literature_value if literature_value != 0 else 0
                    
                    comparison_results[param_name] = {
                        "literature_value": literature_value,
                        "calculated_value": calculated_value,
                        "absolute_error": error,
                        "relative_error": relative_error,
                        "accuracy": 1.0 - relative_error
                    }
            
            # Calculate overall accuracy
            if comparison_results:
                accuracies = [result["accuracy"] for result in comparison_results.values()]
                overall_accuracy = np.mean(accuracies)
            else:
                overall_accuracy = 0.0
            
            result = {
                "status": "completed",
                "overall_accuracy": overall_accuracy,
                "parameter_comparisons": comparison_results,
                "literature_source": "validated_datasets"
            }
            
            logger.info(f"Cross-validation completed with overall accuracy: {overall_accuracy:.3f}")
            return result
            
        except Exception as e:
            logger.error(f"Cross-validation failed: {e}")
            return {"status": "failed", "accuracy": 0.0, "error": str(e)}
    
    async def _apply_mapping_rules(
        self,
        microct_data: MicroCTData,
        rules: List[MappingRule]
    ) -> KECParameters:
        """Apply mapping rules to convert MicroCT data to KEC parameters"""
        kec_params = KECParameters(
            mean_curvature_um=0.01,
            structural_entropy=4.0,
            structural_coherence=0.8
        )
        
        for rule in rules:
            try:
                # Get MicroCT parameter value
                microct_value = getattr(microct_data, rule.microct_parameter, None)
                if microct_value is None:
                    continue
                
                # Apply mapping function
                kec_value = self._apply_mapping_function(
                    microct_value,
                    rule.mapping_function,
                    rule.coefficients
                )
                
                # Validate range
                if rule.validation_range[0] <= kec_value <= rule.validation_range[1]:
                    setattr(kec_params, rule.kec_parameter, kec_value)
                else:
                    logger.warning(f"KEC parameter {rule.kec_parameter} out of range: {kec_value}")
                    
            except Exception as e:
                logger.warning(f"Failed to apply mapping rule {rule.microct_parameter} -> {rule.kec_parameter}: {e}")
        
        return kec_params
    
    def _apply_mapping_function(
        self,
        input_value: float,
        function_type: str,
        coefficients: Dict[str, float]
    ) -> float:
        """Apply mapping function to convert parameter value"""
        try:
            if function_type == "linear":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 0.0)
                return a * input_value + b
            
            elif function_type == "logarithmic":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 0.0)
                return a * np.log(input_value + 1e-8) + b
            
            elif function_type == "exponential":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 0.0)
                return a * np.exp(b * input_value)
            
            elif function_type == "power":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 1.0)
                return a * (input_value ** b)
            
            else:
                logger.warning(f"Unknown mapping function: {function_type}")
                return input_value
                
        except Exception as e:
            logger.warning(f"Mapping function application failed: {e}")
            return input_value
    
    async def _apply_reverse_mapping(
        self,
        kec_parameters: KECParameters,
        rules: List[MappingRule]
    ) -> Dict[str, float]:
        """Apply reverse mapping to convert KEC parameters to MicroCT parameters"""
        microct_params = {}
        
        for rule in rules:
            try:
                # Get KEC parameter value
                kec_value = getattr(kec_parameters, rule.kec_parameter, None)
                if kec_value is None:
                    continue
                
                # Apply reverse mapping function
                microct_value = self._apply_reverse_mapping_function(
                    kec_value,
                    rule.mapping_function,
                    rule.coefficients
                )
                
                microct_params[rule.microct_parameter] = microct_value
                
            except Exception as e:
                logger.warning(f"Failed to apply reverse mapping rule {rule.kec_parameter} -> {rule.microct_parameter}: {e}")
        
        return microct_params
    
    def _apply_reverse_mapping_function(
        self,
        input_value: float,
        function_type: str,
        coefficients: Dict[str, float]
    ) -> float:
        """Apply reverse mapping function"""
        try:
            if function_type == "linear":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 0.0)
                return (input_value - b) / a if a != 0 else input_value
            
            elif function_type == "logarithmic":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 0.0)
                return np.exp((input_value - b) / a) - 1e-8 if a != 0 else input_value
            
            elif function_type == "exponential":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 0.0)
                return np.log(input_value / a) / b if a != 0 and b != 0 else input_value
            
            elif function_type == "power":
                a = coefficients.get("a", 1.0)
                b = coefficients.get("b", 1.0)
                return (input_value / a) ** (1.0 / b) if a != 0 and b != 0 else input_value
            
            else:
                logger.warning(f"Unknown reverse mapping function: {function_type}")
                return input_value
                
        except Exception as e:
            logger.warning(f"Reverse mapping function application failed: {e}")
            return input_value
    
    async def _calculate_mapping_metrics(
        self,
        microct_data: MicroCTData,
        kec_parameters: KECParameters,
        rules: List[MappingRule]
    ) -> Dict[str, float]:
        """Calculate metrics for mapping quality"""
        metrics = {}
        
        try:
            # Count successful mappings
            successful_mappings = 0
            total_mappings = len(rules)
            
            for rule in rules:
                microct_value = getattr(microct_data, rule.microct_parameter, None)
                kec_value = getattr(kec_parameters, rule.kec_parameter, None)
                
                if microct_value is not None and kec_value is not None:
                    successful_mappings += 1
            
            metrics["mapping_success_rate"] = successful_mappings / total_mappings if total_mappings > 0 else 0
            
            # Calculate parameter coverage
            microct_params = [attr for attr in dir(microct_data) if not attr.startswith('_')]
            mapped_params = [rule.microct_parameter for rule in rules]
            coverage = len(set(mapped_params) & set(microct_params)) / len(microct_params) if microct_params else 0
            metrics["parameter_coverage"] = coverage
            
            # Overall mapping quality
            metrics["mapping_quality"] = (metrics["mapping_success_rate"] + metrics["parameter_coverage"]) / 2
            
        except Exception as e:
            logger.warning(f"Error calculating mapping metrics: {e}")
            metrics = {"mapping_quality": 0.0}
        
        return metrics
    
    async def _validate_against_literature(
        self,
        microct_data: MicroCTData,
        kec_parameters: KECParameters,
        material_type: str
    ) -> Dict[str, float]:
        """Validate against literature data"""
        try:
            # Get literature data
            literature_data = self.validation_datasets.get(material_type, {})
            
            if not literature_data:
                return {"literature_validation": 0.0}
            
            # Compare with literature
            validation_scores = []
            
            for param_name, literature_value in literature_data.items():
                if hasattr(kec_parameters, param_name):
                    calculated_value = getattr(kec_parameters, param_name)
                    error = abs(calculated_value - literature_value)
                    relative_error = error / literature_value if literature_value != 0 else 0
                    accuracy = 1.0 - relative_error
                    validation_scores.append(accuracy)
            
            if validation_scores:
                return {"literature_validation": np.mean(validation_scores)}
            else:
                return {"literature_validation": 0.0}
                
        except Exception as e:
            logger.warning(f"Literature validation failed: {e}")
            return {"literature_validation": 0.0}
    
    def _initialize_mapping_rules(self) -> Dict[str, List[MappingRule]]:
        """Initialize mapping rules for different material types"""
        rules = {}
        
        # Generic mapping rules
        rules["generic"] = [
            MappingRule(
                microct_parameter="porosity_percent",
                kec_parameter="structural_entropy",
                mapping_function="linear",
                coefficients={"a": 0.1, "b": 2.0},
                validation_range=(1.0, 8.0)
            ),
            MappingRule(
                microct_parameter="pore_size_mean_um",
                kec_parameter="mean_curvature_um",
                mapping_function="power",
                coefficients={"a": 0.01, "b": -0.5},
                validation_range=(0.001, 0.1)
            ),
            MappingRule(
                microct_parameter="connectivity_percent",
                kec_parameter="structural_coherence",
                mapping_function="linear",
                coefficients={"a": 0.01, "b": 0.0},
                validation_range=(0.0, 1.0)
            )
        ]
        
        # PCL-specific mapping rules
        rules["PCL"] = [
            MappingRule(
                microct_parameter="porosity_percent",
                kec_parameter="structural_entropy",
                mapping_function="linear",
                coefficients={"a": 0.08, "b": 2.5},
                validation_range=(1.0, 8.0)
            ),
            MappingRule(
                microct_parameter="pore_size_mean_um",
                kec_parameter="mean_curvature_um",
                mapping_function="power",
                coefficients={"a": 0.012, "b": -0.6},
                validation_range=(0.001, 0.1)
            )
        ]
        
        # PLGA-specific mapping rules
        rules["PLGA"] = [
            MappingRule(
                microct_parameter="porosity_percent",
                kec_parameter="structural_entropy",
                mapping_function="linear",
                coefficients={"a": 0.12, "b": 1.8},
                validation_range=(1.0, 8.0)
            ),
            MappingRule(
                microct_parameter="pore_size_mean_um",
                kec_parameter="mean_curvature_um",
                mapping_function="power",
                coefficients={"a": 0.008, "b": -0.4},
                validation_range=(0.001, 0.1)
            )
        ]
        
        # Hydroxyapatite-specific mapping rules
        rules["Hydroxyapatite"] = [
            MappingRule(
                microct_parameter="porosity_percent",
                kec_parameter="structural_entropy",
                mapping_function="linear",
                coefficients={"a": 0.06, "b": 3.0},
                validation_range=(1.0, 8.0)
            ),
            MappingRule(
                microct_parameter="pore_size_mean_um",
                kec_parameter="mean_curvature_um",
                mapping_function="power",
                coefficients={"a": 0.015, "b": -0.7},
                validation_range=(0.001, 0.1)
            )
        ]
        
        return rules
    
    def _initialize_validation_datasets(self) -> Dict[str, Dict[str, float]]:
        """Initialize validation datasets from literature"""
        datasets = {}
        
        # PCL validation data
        datasets["PCL"] = {
            "mean_curvature_um": 0.012,
            "structural_entropy": 4.2,
            "structural_coherence": 0.82
        }
        
        # PLGA validation data
        datasets["PLGA"] = {
            "mean_curvature_um": 0.009,
            "structural_entropy": 5.1,
            "structural_coherence": 0.75
        }
        
        # Hydroxyapatite validation data
        datasets["Hydroxyapatite"] = {
            "mean_curvature_um": 0.018,
            "structural_entropy": 3.8,
            "structural_coherence": 0.88
        }
        
        return datasets
    
    def get_integration_stats(self) -> Dict[str, Any]:
        """Get integration statistics"""
        return {
            "mapping_rules_count": sum(len(rules) for rules in self.mapping_rules.values()),
            "material_types": list(self.mapping_rules.keys()),
            "validation_datasets": list(self.validation_datasets.keys())
        }


# Singleton instance
_microct_kec_integrator: Optional[MicroCTKECIntegrator] = None


def get_microct_kec_integrator() -> MicroCTKECIntegrator:
    """Get or create singleton MicroCT-KEC integrator"""
    global _microct_kec_integrator
    if _microct_kec_integrator is None:
        _microct_kec_integrator = MicroCTKECIntegrator()
    return _microct_kec_integrator
