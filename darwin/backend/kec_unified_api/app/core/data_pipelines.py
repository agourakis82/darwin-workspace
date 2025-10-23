"""
Data Pipelines

Scientific data processing pipelines for cross-plugin workflows.
Supports common scientific workflows like:
- MicroCT → KEC → Optimization → Validation
- Literature → Hypothesis → Experiment → Publication
- Clinical → Diagnosis → Treatment → Outcome
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class PipelineStatus(Enum):
    """Pipeline execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class StepStatus(Enum):
    """Pipeline step status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

@dataclass
class PipelineStep:
    """Single step in a data pipeline"""
    id: str
    name: str
    plugin: str
    operation: str
    input_mapping: Dict[str, str]  # Map from pipeline data to plugin parameters
    output_mapping: Dict[str, str]  # Map from plugin results to pipeline data
    condition: Optional[Callable] = None  # Optional condition to execute step
    on_error: str = "fail"  # "fail", "skip", "retry"
    retry_count: int = 0
    max_retries: int = 3
    timeout: Optional[float] = None
    status: StepStatus = StepStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

@dataclass
class Pipeline:
    """Data processing pipeline"""
    id: str
    name: str
    description: str
    steps: List[PipelineStep]
    initial_data: Dict[str, Any] = field(default_factory=dict)
    pipeline_data: Dict[str, Any] = field(default_factory=dict)
    status: PipelineStatus = PipelineStatus.PENDING
    progress: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None

class DataPipelineManager:
    """
    Manager for scientific data processing pipelines
    
    Features:
    - Pipeline definition and execution
    - Data flow between steps
    - Error handling and recovery
    - Progress tracking
    - Result persistence
    """
    
    def __init__(self, plugin_orchestrator=None):
        self.pipelines: Dict[str, Pipeline] = {}
        self.orchestrator = plugin_orchestrator
        self.pipeline_templates: Dict[str, Callable] = {}
        
        # Register common pipelines
        self._register_common_pipelines()
        
        logger.info("Data Pipeline Manager initialized")
    
    def _register_common_pipelines(self):
        """Register commonly used pipeline templates"""
        self.pipeline_templates.update({
            "biomaterials_workflow": self._create_biomaterials_pipeline,
            "literature_discovery": self._create_literature_pipeline,
            "clinical_workflow": self._create_clinical_pipeline,
            "drug_discovery": self._create_drug_discovery_pipeline
        })
    
    def create_pipeline(
        self,
        name: str,
        description: str,
        steps: List[Dict[str, Any]],
        initial_data: Dict[str, Any] = None,
        pipeline_id: Optional[str] = None
    ) -> Pipeline:
        """
        Create a new pipeline
        
        Args:
            name: Pipeline name
            description: Pipeline description
            steps: List of step configurations
            initial_data: Initial data for the pipeline
            pipeline_id: Optional pipeline ID
            
        Returns:
            Created pipeline
        """
        if pipeline_id is None:
            pipeline_id = f"pipeline_{datetime.now().timestamp()}"
        
        # Create steps
        pipeline_steps = []
        for i, step_config in enumerate(steps):
            step = PipelineStep(
                id=f"{pipeline_id}_step_{i}",
                name=step_config.get("name", f"Step {i+1}"),
                plugin=step_config["plugin"],
                operation=step_config["operation"],
                input_mapping=step_config.get("input_mapping", {}),
                output_mapping=step_config.get("output_mapping", {}),
                condition=step_config.get("condition"),
                on_error=step_config.get("on_error", "fail"),
                max_retries=step_config.get("max_retries", 3),
                timeout=step_config.get("timeout")
            )
            pipeline_steps.append(step)
        
        pipeline = Pipeline(
            id=pipeline_id,
            name=name,
            description=description,
            steps=pipeline_steps,
            initial_data=initial_data or {},
            pipeline_data=initial_data.copy() if initial_data else {}
        )
        
        self.pipelines[pipeline_id] = pipeline
        logger.info(f"Pipeline created: {name} ({pipeline_id})")
        
        return pipeline
    
    def create_pipeline_from_template(
        self,
        template_name: str,
        parameters: Dict[str, Any] = None
    ) -> Pipeline:
        """
        Create a pipeline from a predefined template
        
        Args:
            template_name: Name of the template
            parameters: Template parameters
            
        Returns:
            Created pipeline
        """
        if template_name not in self.pipeline_templates:
            raise ValueError(f"Template not found: {template_name}")
        
        template_func = self.pipeline_templates[template_name]
        return template_func(parameters or {})
    
    async def execute_pipeline(
        self,
        pipeline_id: str,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Execute a pipeline
        
        Args:
            pipeline_id: Pipeline ID
            progress_callback: Optional callback for progress updates
            
        Returns:
            Pipeline execution results
        """
        pipeline = self.pipelines.get(pipeline_id)
        if not pipeline:
            raise ValueError(f"Pipeline not found: {pipeline_id}")
        
        pipeline.status = PipelineStatus.RUNNING
        pipeline.started_at = datetime.now()
        
        try:
            for i, step in enumerate(pipeline.steps):
                # Check condition
                if step.condition and not step.condition(pipeline.pipeline_data):
                    step.status = StepStatus.SKIPPED
                    logger.info(f"Step skipped: {step.name}")
                    continue
                
                # Update progress
                pipeline.progress = (i / len(pipeline.steps)) * 100
                if progress_callback:
                    await progress_callback({
                        "pipeline_id": pipeline_id,
                        "step": i + 1,
                        "total_steps": len(pipeline.steps),
                        "step_name": step.name,
                        "progress": pipeline.progress
                    })
                
                # Execute step
                try:
                    result = await self._execute_step(step, pipeline)
                    step.status = StepStatus.COMPLETED
                    step.result = result
                    step.completed_at = datetime.now()
                    
                    # Update pipeline data with step results
                    self._update_pipeline_data(pipeline, step, result)
                    
                except Exception as e:
                    step.status = StepStatus.FAILED
                    step.error = str(e)
                    logger.error(f"Step failed: {step.name} - {e}")
                    
                    # Handle error
                    if step.on_error == "fail":
                        pipeline.status = PipelineStatus.FAILED
                        pipeline.error = f"Step {step.name} failed: {e}"
                        raise
                    elif step.on_error == "skip":
                        logger.warning(f"Skipping failed step: {step.name}")
                        continue
                    elif step.on_error == "retry":
                        if step.retry_count < step.max_retries:
                            step.retry_count += 1
                            logger.info(f"Retrying step: {step.name} (attempt {step.retry_count})")
                            # Retry the step
                            result = await self._execute_step(step, pipeline)
                            step.status = StepStatus.COMPLETED
                            step.result = result
                            self._update_pipeline_data(pipeline, step, result)
                        else:
                            pipeline.status = PipelineStatus.FAILED
                            pipeline.error = f"Step {step.name} failed after {step.max_retries} retries"
                            raise
            
            # Pipeline completed
            pipeline.status = PipelineStatus.COMPLETED
            pipeline.progress = 100.0
            pipeline.completed_at = datetime.now()
            
            logger.info(f"Pipeline completed: {pipeline.name}")
            
            return {
                "status": "completed",
                "pipeline_id": pipeline_id,
                "results": pipeline.pipeline_data,
                "duration": (pipeline.completed_at - pipeline.started_at).total_seconds()
            }
            
        except Exception as e:
            pipeline.status = PipelineStatus.FAILED
            pipeline.error = str(e)
            pipeline.completed_at = datetime.now()
            
            logger.error(f"Pipeline failed: {pipeline.name} - {e}")
            
            return {
                "status": "failed",
                "pipeline_id": pipeline_id,
                "error": str(e),
                "partial_results": pipeline.pipeline_data
            }
    
    async def _execute_step(
        self,
        step: PipelineStep,
        pipeline: Pipeline
    ) -> Any:
        """Execute a single pipeline step"""
        step.status = StepStatus.RUNNING
        step.started_at = datetime.now()
        
        logger.info(f"Executing step: {step.name}")
        
        # Map pipeline data to step inputs
        step_inputs = {}
        for param_name, data_key in step.input_mapping.items():
            if data_key in pipeline.pipeline_data:
                step_inputs[param_name] = pipeline.pipeline_data[data_key]
            else:
                logger.warning(f"Missing pipeline data: {data_key}")
        
        # Execute step via orchestrator
        if self.orchestrator:
            task = self.orchestrator.create_task(
                plugin_name=step.plugin,
                operation=step.operation,
                parameters=step_inputs,
                timeout=step.timeout
            )
            result = await self.orchestrator._execute_task(task)
        else:
            # Mock execution if no orchestrator
            await asyncio.sleep(0.1)
            result = {
                "status": "success",
                "data": step_inputs
            }
        
        return result
    
    def _update_pipeline_data(
        self,
        pipeline: Pipeline,
        step: PipelineStep,
        result: Any
    ):
        """Update pipeline data with step results"""
        if not step.output_mapping:
            # If no output mapping, store entire result
            pipeline.pipeline_data[f"{step.id}_result"] = result
            return
        
        # Map step outputs to pipeline data
        if isinstance(result, dict):
            for result_key, data_key in step.output_mapping.items():
                if result_key in result:
                    pipeline.pipeline_data[data_key] = result[result_key]
                else:
                    logger.warning(f"Missing step output: {result_key}")
        else:
            # If result is not a dict, use first output mapping key
            if step.output_mapping:
                first_key = list(step.output_mapping.values())[0]
                pipeline.pipeline_data[first_key] = result
    
    # ==================== Pipeline Templates ====================
    
    def _create_biomaterials_pipeline(self, params: Dict[str, Any]) -> Pipeline:
        """
        Create biomaterials workflow pipeline:
        MicroCT → KEC Analysis → Geometry Optimization → Validation
        """
        steps = [
            {
                "name": "MicroCT Analysis",
                "plugin": "biomaterials",
                "operation": "analyze_microct",
                "input_mapping": {
                    "image_data": "microct_data",
                    "resolution": "resolution"
                },
                "output_mapping": {
                    "morphology": "morphology_data",
                    "porosity": "porosity"
                }
            },
            {
                "name": "KEC Calculation",
                "plugin": "biomaterials",
                "operation": "calculate_kec",
                "input_mapping": {
                    "morphology": "morphology_data"
                },
                "output_mapping": {
                    "curvature": "curvature",
                    "entropy": "entropy",
                    "coherence": "coherence"
                }
            },
            {
                "name": "Geometry Optimization",
                "plugin": "biomaterials",
                "operation": "optimize_geometry",
                "input_mapping": {
                    "target_kec": "kec_targets",
                    "constraints": "constraints"
                },
                "output_mapping": {
                    "optimized_geometry": "optimized_scaffold",
                    "optimization_metrics": "metrics"
                }
            },
            {
                "name": "Validation",
                "plugin": "biomaterials",
                "operation": "validate_scaffold",
                "input_mapping": {
                    "geometry": "optimized_scaffold",
                    "reference_data": "validation_data"
                },
                "output_mapping": {
                    "validation_results": "validation",
                    "quality_score": "quality"
                }
            }
        ]
        
        return self.create_pipeline(
            name="Biomaterials Workflow",
            description="Complete biomaterials design and validation pipeline",
            steps=steps,
            initial_data=params
        )
    
    def _create_literature_pipeline(self, params: Dict[str, Any]) -> Pipeline:
        """
        Create literature discovery pipeline:
        Literature Search → Citation Analysis → Hypothesis Generation → Research Synthesis
        """
        steps = [
            {
                "name": "Literature Search",
                "plugin": "q1_scholar",
                "operation": "search_literature",
                "input_mapping": {
                    "query": "search_query",
                    "databases": "databases",
                    "filters": "filters"
                },
                "output_mapping": {
                    "publications": "publications",
                    "total_results": "result_count"
                }
            },
            {
                "name": "Citation Analysis",
                "plugin": "q1_scholar",
                "operation": "analyze_citations",
                "input_mapping": {
                    "publications": "publications"
                },
                "output_mapping": {
                    "citation_network": "citations",
                    "key_papers": "influential_papers",
                    "trends": "research_trends"
                }
            },
            {
                "name": "Hypothesis Generation",
                "plugin": "meta_discovery",
                "operation": "generate_hypotheses",
                "input_mapping": {
                    "literature": "publications",
                    "trends": "research_trends",
                    "domain": "research_domain"
                },
                "output_mapping": {
                    "hypotheses": "generated_hypotheses",
                    "novelty_scores": "novelty"
                }
            },
            {
                "name": "Research Synthesis",
                "plugin": "meta_discovery",
                "operation": "synthesize_research",
                "input_mapping": {
                    "literature": "publications",
                    "hypotheses": "generated_hypotheses"
                },
                "output_mapping": {
                    "synthesis": "research_synthesis",
                    "recommendations": "next_steps"
                }
            }
        ]
        
        return self.create_pipeline(
            name="Literature Discovery Pipeline",
            description="Automated literature review and hypothesis generation",
            steps=steps,
            initial_data=params
        )
    
    def _create_clinical_pipeline(self, params: Dict[str, Any]) -> Pipeline:
        """
        Create clinical workflow pipeline:
        Clinical Assessment → Diagnosis → Treatment Planning → Outcome Prediction
        """
        steps = [
            {
                "name": "Clinical Assessment",
                "plugin": "psychiatry",
                "operation": "clinical_assessment",
                "input_mapping": {
                    "patient_data": "patient_data",
                    "assessment_type": "assessment"
                },
                "output_mapping": {
                    "scores": "assessment_scores",
                    "severity": "severity_level"
                }
            },
            {
                "name": "Diagnosis",
                "plugin": "internal_medicine",
                "operation": "generate_diagnosis",
                "input_mapping": {
                    "symptoms": "symptoms",
                    "lab_results": "lab_data",
                    "assessment": "assessment_scores"
                },
                "output_mapping": {
                    "diagnosis": "primary_diagnosis",
                    "differential": "differential_diagnosis",
                    "confidence": "diagnosis_confidence"
                }
            },
            {
                "name": "Treatment Planning",
                "plugin": "psychiatry",
                "operation": "recommend_treatment",
                "input_mapping": {
                    "diagnosis": "primary_diagnosis",
                    "severity": "severity_level",
                    "patient_profile": "patient_data"
                },
                "output_mapping": {
                    "treatment_plan": "treatment",
                    "medications": "prescriptions",
                    "therapy": "therapy_recommendations"
                }
            },
            {
                "name": "Outcome Prediction",
                "plugin": "psychiatry",
                "operation": "predict_outcome",
                "input_mapping": {
                    "diagnosis": "primary_diagnosis",
                    "treatment": "treatment",
                    "patient_factors": "patient_data"
                },
                "output_mapping": {
                    "predicted_outcome": "outcome_prediction",
                    "success_probability": "success_rate",
                    "risk_factors": "risks"
                }
            }
        ]
        
        return self.create_pipeline(
            name="Clinical Workflow",
            description="Complete clinical assessment and treatment pipeline",
            steps=steps,
            initial_data=params
        )
    
    def _create_drug_discovery_pipeline(self, params: Dict[str, Any]) -> Pipeline:
        """
        Create drug discovery pipeline:
        Target Identification → Compound Screening → ADMET → PBPK Modeling
        """
        steps = [
            {
                "name": "Target Identification",
                "plugin": "chemistry",
                "operation": "identify_targets",
                "input_mapping": {
                    "disease": "disease",
                    "pathway": "pathway_data"
                },
                "output_mapping": {
                    "targets": "protein_targets",
                    "binding_sites": "sites"
                }
            },
            {
                "name": "Virtual Screening",
                "plugin": "chemistry",
                "operation": "screen_compounds",
                "input_mapping": {
                    "targets": "protein_targets",
                    "library": "compound_library"
                },
                "output_mapping": {
                    "hits": "candidate_compounds",
                    "binding_affinity": "affinity_scores"
                }
            },
            {
                "name": "ADMET Prediction",
                "plugin": "chemistry",
                "operation": "predict_admet",
                "input_mapping": {
                    "compounds": "candidate_compounds"
                },
                "output_mapping": {
                    "admet_properties": "admet",
                    "drug_like": "drug_likeness"
                }
            },
            {
                "name": "PBPK Modeling",
                "plugin": "chemistry",
                "operation": "pbpk_simulation",
                "input_mapping": {
                    "compound": "lead_compound",
                    "admet": "admet",
                    "dosing": "dose_regimen"
                },
                "output_mapping": {
                    "pk_profile": "pharmacokinetics",
                    "tissue_distribution": "distribution",
                    "safety_margin": "safety"
                }
            }
        ]
        
        return self.create_pipeline(
            name="Drug Discovery Pipeline",
            description="Integrated drug discovery and development workflow",
            steps=steps,
            initial_data=params
        )
    
    def get_pipeline(self, pipeline_id: str) -> Optional[Pipeline]:
        """Get a pipeline by ID"""
        return self.pipelines.get(pipeline_id)
    
    def list_pipelines(self) -> List[Dict[str, Any]]:
        """List all pipelines"""
        return [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "status": p.status.value,
                "progress": p.progress,
                "steps": len(p.steps),
                "created_at": p.created_at,
                "completed_at": p.completed_at
            }
            for p in self.pipelines.values()
        ]
    
    def get_pipeline_templates(self) -> List[str]:
        """Get list of available pipeline templates"""
        return list(self.pipeline_templates.keys())



