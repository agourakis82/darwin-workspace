"""
Meta-Discovery Plugin - Experiment Designer Service
Designs multi-domain experiments with feasibility validation and plugin integration
"""

import logging
import asyncio
import uuid
import random
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum

from ..models.meta_discovery_models import (
    ExperimentDesign, ExperimentDesignRequest, ExperimentDesignResponse,
    ExperimentType, StudyDesign, DataCollectionMethod, AnalysisMethod,
    FeasibilityLevel, ResourceRequirement, Timeline
)

logger = logging.getLogger(__name__)


class ExperimentDesigner:
    """Service for designing multi-domain experiments with feasibility validation"""
    
    def __init__(self):
        self.plugin_endpoints = {
            "biomaterials": "http://localhost:8091/api/v1/plugins/biomaterials",
            "chemistry": "http://localhost:8091/api/v1/plugins/chemistry",
            "physics": "http://localhost:8091/api/v1/plugins/physics",
            "psychiatry": "http://localhost:8091/api/v1/plugins/psychiatry",
            "internal_medicine": "http://localhost:8091/api/v1/plugins/internal_medicine",
            "philosophy": "http://localhost:8091/api/v1/plugins/philosophy",
            "complex_systems": "http://localhost:8091/api/v1/plugins/complex_systems",
            "heliobiology": "http://localhost:8091/api/v1/plugins/heliobiology",
            "huggingface": "http://localhost:8091/api/v1/plugins/huggingface",
            "q1_scholar": "http://localhost:8091/api/v1/plugins/q1_scholar"
        }
        
        # Experiment design templates
        self.design_templates = {
            ExperimentType.CROSS_DOMAIN: {
                "study_design": StudyDesign.COHORT,
                "data_collection": [DataCollectionMethod.OBSERVATIONAL, DataCollectionMethod.EXPERIMENTAL],
                "analysis_methods": [AnalysisMethod.CORRELATIONAL, AnalysisMethod.CAUSAL_INFERENCE],
                "sample_size_range": (50, 500),
                "duration_range": (4, 24)  # weeks
            },
            ExperimentType.MECHANISTIC: {
                "study_design": StudyDesign.EXPERIMENTAL,
                "data_collection": [DataCollectionMethod.EXPERIMENTAL, DataCollectionMethod.LABORATORY],
                "analysis_methods": [AnalysisMethod.CAUSAL_INFERENCE, AnalysisMethod.MECHANISTIC],
                "sample_size_range": (20, 200),
                "duration_range": (2, 12)  # weeks
            },
            ExperimentType.CORRELATIONAL: {
                "study_design": StudyDesign.CROSS_SECTIONAL,
                "data_collection": [DataCollectionMethod.OBSERVATIONAL, DataCollectionMethod.SURVEY],
                "analysis_methods": [AnalysisMethod.CORRELATIONAL, AnalysisMethod.REGRESSION],
                "sample_size_range": (100, 1000),
                "duration_range": (1, 8)  # weeks
            },
            ExperimentType.INTERVENTION: {
                "study_design": StudyDesign.RANDOMIZED_CONTROLLED,
                "data_collection": [DataCollectionMethod.EXPERIMENTAL, DataCollectionMethod.CLINICAL],
                "analysis_methods": [AnalysisMethod.CAUSAL_INFERENCE, AnalysisMethod.EFFECT_SIZE],
                "sample_size_range": (30, 300),
                "duration_range": (8, 52)  # weeks
            }
        }
        
        # Resource requirements by domain
        self.domain_resources = {
            "biomaterials": {
                "equipment": ["MicroCT scanner", "Mechanical testing", "Cell culture facilities"],
                "materials": ["Scaffold materials", "Cell lines", "Culture media"],
                "personnel": ["Biomaterials engineer", "Cell biologist", "Lab technician"],
                "estimated_cost_per_sample": 500
            },
            "chemistry": {
                "equipment": ["HPLC", "Mass spectrometer", "Synthesis equipment"],
                "materials": ["Reagents", "Solvents", "Standards"],
                "personnel": ["Chemist", "Analytical chemist", "Lab technician"],
                "estimated_cost_per_sample": 200
            },
            "psychiatry": {
                "equipment": ["Neuroimaging scanner", "Assessment tools", "Data collection software"],
                "materials": ["Questionnaires", "Assessment batteries", "Consent forms"],
                "personnel": ["Psychiatrist", "Clinical psychologist", "Research coordinator"],
                "estimated_cost_per_sample": 300
            },
            "internal_medicine": {
                "equipment": ["Clinical lab equipment", "Imaging equipment", "Monitoring devices"],
                "materials": ["Lab reagents", "Imaging contrast", "Medical supplies"],
                "personnel": ["Internal medicine physician", "Lab technician", "Nurse"],
                "estimated_cost_per_sample": 400
            }
        }
        
        logger.info("🔬 Experiment Designer initialized")

    async def design_experiment(self, request: ExperimentDesignRequest) -> ExperimentDesignResponse:
        """Design a multi-domain experiment based on the request"""
        try:
            start_time = datetime.now()
            request_id = str(uuid.uuid4())
            
            # Generate experiment design
            experiment_design = await self._generate_experiment_design(request)
            
            # Validate feasibility
            feasibility_assessment = await self._assess_feasibility(experiment_design, request.domains)
            
            # Generate resource requirements
            resource_requirements = await self._calculate_resource_requirements(experiment_design, request.domains)
            
            # Create timeline
            timeline = await self._create_timeline(experiment_design, resource_requirements)
            
            # Generate analysis plan
            analysis_plan = await self._generate_analysis_plan(experiment_design, request.domains)
            
            # Calculate total cost
            total_cost = sum(req.estimated_cost for req in resource_requirements)
            
            # Build response
            response = ExperimentDesignResponse(
                request_id=request_id,
                experiment_design=experiment_design,
                feasibility_assessment=feasibility_assessment,
                resource_requirements=resource_requirements,
                timeline=timeline,
                analysis_plan=analysis_plan,
                total_estimated_cost=total_cost,
                design_metadata={
                    "domains_involved": request.domains,
                    "design_complexity": self._assess_design_complexity(request.domains),
                    "estimated_duration_weeks": timeline.total_duration_weeks,
                    "design_timestamp": start_time.isoformat()
                }
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error designing experiment: {e}")
            raise

    async def _generate_experiment_design(self, request: ExperimentDesignRequest) -> ExperimentDesign:
        """Generate the core experiment design"""
        try:
            # Select experiment type if not specified
            experiment_type = request.experiment_type or random.choice(list(ExperimentType))
            
            # Get design template
            template = self.design_templates[experiment_type]
            
            # Generate study design
            study_design = template["study_design"]
            
            # Generate data collection methods
            data_collection_methods = random.sample(
                template["data_collection"], 
                min(2, len(template["data_collection"]))
            )
            
            # Calculate sample size
            sample_size = self._calculate_sample_size(
                template["sample_size_range"],
                request.domains,
                experiment_type
            )
            
            # Calculate duration
            duration_weeks = random.randint(*template["duration_range"])
            
            # Generate experimental protocol
            protocol = await self._generate_experimental_protocol(
                request.domains,
                experiment_type,
                study_design
            )
            
            # Generate controls and variables
            controls = await self._generate_controls(request.domains, experiment_type)
            variables = await self._generate_variables(request.domains, experiment_type)
            
            # Create experiment design
            design = ExperimentDesign(
                experiment_id=f"exp_{uuid.uuid4().hex[:8]}",
                title=f"{experiment_type.value.title()} Study: {', '.join(request.domains)}",
                description=f"Multi-domain {experiment_type.value} study investigating {', '.join(request.domains)} interactions",
                experiment_type=experiment_type,
                study_design=study_design,
                domains=request.domains,
                sample_size=sample_size,
                duration_weeks=duration_weeks,
                data_collection_methods=data_collection_methods,
                experimental_protocol=protocol,
                controls=controls,
                variables=variables,
                inclusion_criteria=await self._generate_inclusion_criteria(request.domains),
                exclusion_criteria=await self._generate_exclusion_criteria(request.domains),
                primary_endpoints=await self._generate_primary_endpoints(request.domains, experiment_type),
                secondary_endpoints=await self._generate_secondary_endpoints(request.domains, experiment_type)
            )
            
            return design
            
        except Exception as e:
            logger.error(f"Error generating experiment design: {e}")
            raise

    async def _assess_feasibility(self, design: ExperimentDesign, domains: List[str]) -> Dict[str, Any]:
        """Assess the feasibility of the experiment design"""
        try:
            feasibility_factors = {
                "sample_size_feasible": design.sample_size <= 500,
                "duration_reasonable": design.duration_weeks <= 24,
                "domain_complexity": len(domains) <= 3,
                "resource_availability": True,  # Would check actual resource availability
                "ethical_approval_required": any(d in ["psychiatry", "internal_medicine"] for d in domains),
                "technical_complexity": len(domains) > 2
            }
            
            feasibility_score = sum(feasibility_factors.values()) / len(feasibility_factors)
            
            if feasibility_score >= 0.8:
                feasibility_level = FeasibilityLevel.IMMEDIATE
            elif feasibility_score >= 0.6:
                feasibility_level = FeasibilityLevel.HIGH
            elif feasibility_score >= 0.4:
                feasibility_level = FeasibilityLevel.MEDIUM
            else:
                feasibility_level = FeasibilityLevel.LOW
            
            return {
                "feasibility_level": feasibility_level,
                "feasibility_score": feasibility_score,
                "feasibility_factors": feasibility_factors,
                "recommendations": self._generate_feasibility_recommendations(feasibility_factors),
                "risk_factors": self._identify_risk_factors(design, domains)
            }
            
        except Exception as e:
            logger.error(f"Error assessing feasibility: {e}")
            return {"feasibility_level": FeasibilityLevel.LOW, "error": str(e)}

    async def _calculate_resource_requirements(self, design: ExperimentDesign, domains: List[str]) -> List[ResourceRequirement]:
        """Calculate resource requirements for the experiment"""
        requirements = []
        
        for domain in domains:
            if domain in self.domain_resources:
                domain_resources = self.domain_resources[domain]
                
                # Calculate costs based on sample size
                cost_per_sample = domain_resources["estimated_cost_per_sample"]
                total_cost = cost_per_sample * design.sample_size
                
                requirement = ResourceRequirement(
                    domain=domain,
                    equipment=domain_resources["equipment"],
                    materials=domain_resources["materials"],
                    personnel=domain_resources["personnel"],
                    estimated_cost=total_cost,
                    quantity_needed=design.sample_size,
                    availability_status="available"  # Would check actual availability
                )
                requirements.append(requirement)
        
        return requirements

    async def _create_timeline(self, design: ExperimentDesign, resources: List[ResourceRequirement]) -> Timeline:
        """Create a detailed timeline for the experiment"""
        try:
            # Calculate phases
            preparation_weeks = max(2, len(design.domains))
            recruitment_weeks = max(4, design.sample_size // 50)
            data_collection_weeks = design.duration_weeks
            analysis_weeks = max(4, len(design.domains) * 2)
            
            total_weeks = preparation_weeks + recruitment_weeks + data_collection_weeks + analysis_weeks
            
            timeline = Timeline(
                total_duration_weeks=total_weeks,
                phases=[
                    {
                        "phase": "Preparation",
                        "duration_weeks": preparation_weeks,
                        "activities": ["Protocol development", "Ethics approval", "Resource setup"]
                    },
                    {
                        "phase": "Recruitment",
                        "duration_weeks": recruitment_weeks,
                        "activities": ["Participant recruitment", "Screening", "Baseline measurements"]
                    },
                    {
                        "phase": "Data Collection",
                        "duration_weeks": data_collection_weeks,
                        "activities": ["Experimental procedures", "Data collection", "Quality control"]
                    },
                    {
                        "phase": "Analysis",
                        "duration_weeks": analysis_weeks,
                        "activities": ["Data analysis", "Statistical testing", "Report writing"]
                    }
                ],
                milestones=[
                    {"milestone": "Ethics approval", "week": preparation_weeks},
                    {"milestone": "Recruitment complete", "week": preparation_weeks + recruitment_weeks},
                    {"milestone": "Data collection complete", "week": preparation_weeks + recruitment_weeks + data_collection_weeks},
                    {"milestone": "Analysis complete", "week": total_weeks}
                ]
            )
            
            return timeline
            
        except Exception as e:
            logger.error(f"Error creating timeline: {e}")
            raise

    async def _generate_analysis_plan(self, design: ExperimentDesign, domains: List[str]) -> Dict[str, Any]:
        """Generate a comprehensive analysis plan"""
        try:
            # Get analysis methods from template
            template = self.design_templates[design.experiment_type]
            analysis_methods = template["analysis_methods"]
            
            # Add domain-specific analyses
            domain_analyses = []
            for domain in domains:
                if domain == "biomaterials":
                    domain_analyses.extend(["morphological_analysis", "mechanical_testing", "biocompatibility_assessment"])
                elif domain == "chemistry":
                    domain_analyses.extend(["chemical_analysis", "spectroscopic_analysis", "kinetic_analysis"])
                elif domain == "psychiatry":
                    domain_analyses.extend(["psychometric_analysis", "neuroimaging_analysis", "behavioral_analysis"])
                elif domain == "internal_medicine":
                    domain_analyses.extend(["clinical_analysis", "biomarker_analysis", "imaging_analysis"])
            
            analysis_plan = {
                "primary_analyses": analysis_methods,
                "domain_specific_analyses": domain_analyses,
                "statistical_tests": [
                    "descriptive_statistics",
                    "correlation_analysis",
                    "regression_analysis",
                    "multivariate_analysis"
                ],
                "power_analysis": {
                    "target_power": 0.8,
                    "alpha_level": 0.05,
                    "effect_size": "medium",
                    "estimated_sample_size": design.sample_size
                },
                "data_management": {
                    "data_storage": "secure_database",
                    "backup_procedures": "daily_automated",
                    "data_sharing": "controlled_access"
                }
            }
            
            return analysis_plan
            
        except Exception as e:
            logger.error(f"Error generating analysis plan: {e}")
            return {"error": str(e)}

    def _calculate_sample_size(self, size_range: Tuple[int, int], domains: List[str], experiment_type: ExperimentType) -> int:
        """Calculate appropriate sample size based on domains and experiment type"""
        base_size = random.randint(*size_range)
        
        # Adjust for domain complexity
        domain_multiplier = 1 + (len(domains) - 1) * 0.2
        
        # Adjust for experiment type
        type_multipliers = {
            ExperimentType.CROSS_DOMAIN: 1.2,
            ExperimentType.MECHANISTIC: 0.8,
            ExperimentType.CORRELATIONAL: 1.5,
            ExperimentType.INTERVENTION: 1.0
        }
        
        adjusted_size = int(base_size * domain_multiplier * type_multipliers.get(experiment_type, 1.0))
        return min(adjusted_size, 1000)  # Cap at 1000

    async def _generate_experimental_protocol(self, domains: List[str], experiment_type: ExperimentType, study_design: StudyDesign) -> Dict[str, Any]:
        """Generate experimental protocol"""
        protocol = {
            "overview": f"Multi-domain {experiment_type.value} study using {study_design.value} design",
            "procedures": [],
            "measurements": [],
            "quality_control": []
        }
        
        for domain in domains:
            if domain == "biomaterials":
                protocol["procedures"].extend([
                    "Scaffold preparation and characterization",
                    "Cell seeding and culture",
                    "Mechanical testing"
                ])
                protocol["measurements"].extend([
                    "Morphological parameters",
                    "Mechanical properties",
                    "Cell viability"
                ])
            elif domain == "chemistry":
                protocol["procedures"].extend([
                    "Sample preparation",
                    "Chemical analysis",
                    "Spectroscopic measurements"
                ])
                protocol["measurements"].extend([
                    "Chemical composition",
                    "Reaction kinetics",
                    "Product yield"
                ])
            elif domain == "psychiatry":
                protocol["procedures"].extend([
                    "Clinical assessment",
                    "Neuropsychological testing",
                    "Behavioral observation"
                ])
                protocol["measurements"].extend([
                    "Symptom severity",
                    "Cognitive performance",
                    "Behavioral measures"
                ])
        
        protocol["quality_control"] = [
            "Standardized procedures",
            "Blinded assessments",
            "Data validation",
            "Inter-rater reliability"
        ]
        
        return protocol

    async def _generate_controls(self, domains: List[str], experiment_type: ExperimentType) -> List[str]:
        """Generate appropriate controls for the experiment"""
        controls = ["Baseline measurements", "Negative controls"]
        
        if experiment_type == ExperimentType.INTERVENTION:
            controls.extend(["Placebo control", "Active control"])
        
        if len(domains) > 1:
            controls.extend(["Cross-domain controls", "Domain-specific controls"])
        
        return controls

    async def _generate_variables(self, domains: List[str], experiment_type: ExperimentType) -> Dict[str, List[str]]:
        """Generate independent and dependent variables"""
        variables = {
            "independent": [],
            "dependent": [],
            "confounding": []
        }
        
        for domain in domains:
            if domain == "biomaterials":
                variables["independent"].extend(["scaffold_porosity", "material_type", "surface_treatment"])
                variables["dependent"].extend(["cell_viability", "mechanical_strength", "degradation_rate"])
            elif domain == "chemistry":
                variables["independent"].extend(["reaction_temperature", "catalyst_concentration", "reaction_time"])
                variables["dependent"].extend(["product_yield", "reaction_rate", "purity"])
            elif domain == "psychiatry":
                variables["independent"].extend(["treatment_type", "dosage", "duration"])
                variables["dependent"].extend(["symptom_severity", "quality_of_life", "functional_impairment"])
        
        variables["confounding"] = ["age", "gender", "baseline_characteristics", "environmental_factors"]
        
        return variables

    async def _generate_inclusion_criteria(self, domains: List[str]) -> List[str]:
        """Generate inclusion criteria"""
        criteria = ["Age 18-65 years", "Informed consent"]
        
        for domain in domains:
            if domain == "psychiatry":
                criteria.extend(["Diagnosed condition", "Stable medication"])
            elif domain == "internal_medicine":
                criteria.extend(["Specific medical condition", "Adequate organ function"])
            elif domain == "biomaterials":
                criteria.extend(["No allergies to materials", "Adequate tissue quality"])
        
        return criteria

    async def _generate_exclusion_criteria(self, domains: List[str]) -> List[str]:
        """Generate exclusion criteria"""
        criteria = ["Pregnancy", "Severe medical conditions", "Inability to provide consent"]
        
        for domain in domains:
            if domain == "psychiatry":
                criteria.extend(["Active substance abuse", "Severe cognitive impairment"])
            elif domain == "internal_medicine":
                criteria.extend(["Contraindications", "Recent surgery"])
            elif domain == "biomaterials":
                criteria.extend(["Previous adverse reactions", "Contraindicated conditions"])
        
        return criteria

    async def _generate_primary_endpoints(self, domains: List[str], experiment_type: ExperimentType) -> List[str]:
        """Generate primary endpoints"""
        endpoints = []
        
        if experiment_type == ExperimentType.CROSS_DOMAIN:
            endpoints.append("Cross-domain interaction effect")
        elif experiment_type == ExperimentType.MECHANISTIC:
            endpoints.append("Mechanistic pathway validation")
        elif experiment_type == ExperimentType.CORRELATIONAL:
            endpoints.append("Correlation strength")
        elif experiment_type == ExperimentType.INTERVENTION:
            endpoints.append("Treatment effect size")
        
        return endpoints

    async def _generate_secondary_endpoints(self, domains: List[str], experiment_type: ExperimentType) -> List[str]:
        """Generate secondary endpoints"""
        endpoints = []
        
        for domain in domains:
            if domain == "biomaterials":
                endpoints.extend(["Biocompatibility", "Mechanical properties"])
            elif domain == "chemistry":
                endpoints.extend(["Chemical stability", "Reaction efficiency"])
            elif domain == "psychiatry":
                endpoints.extend(["Quality of life", "Functional improvement"])
            elif domain == "internal_medicine":
                endpoints.extend(["Biomarker changes", "Clinical outcomes"])
        
        return endpoints

    def _assess_design_complexity(self, domains: List[str]) -> str:
        """Assess the complexity of the experimental design"""
        if len(domains) <= 2:
            return "low"
        elif len(domains) <= 4:
            return "medium"
        else:
            return "high"

    def _generate_feasibility_recommendations(self, feasibility_factors: Dict[str, bool]) -> List[str]:
        """Generate recommendations based on feasibility assessment"""
        recommendations = []
        
        if not feasibility_factors["sample_size_feasible"]:
            recommendations.append("Consider reducing sample size or using stratified sampling")
        
        if not feasibility_factors["duration_reasonable"]:
            recommendations.append("Consider breaking into phases or reducing scope")
        
        if feasibility_factors["domain_complexity"]:
            recommendations.append("Consider focusing on fewer domains initially")
        
        if feasibility_factors["ethical_approval_required"]:
            recommendations.append("Ensure early ethics committee submission")
        
        return recommendations

    def _identify_risk_factors(self, design: ExperimentDesign, domains: List[str]) -> List[str]:
        """Identify potential risk factors"""
        risks = []
        
        if design.sample_size > 300:
            risks.append("Large sample size may impact recruitment timeline")
        
        if len(domains) > 3:
            risks.append("Multi-domain complexity may increase protocol deviations")
        
        if design.duration_weeks > 12:
            risks.append("Long duration may increase dropout rates")
        
        if any(d in ["psychiatry", "internal_medicine"] for d in domains):
            risks.append("Clinical domains require additional regulatory oversight")
        
        return risks
