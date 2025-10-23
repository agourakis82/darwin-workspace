"""
Neuroscience Plugin Router

This router provides API endpoints for neuroscience analysis including
neural data analysis, neural modeling, and computational neuroscience.
"""

import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from datetime import datetime

from .core.neuroscience_core import (
    NeuroscienceCoreService,
    NeuroscienceAnalysisRequest,
    NeuroscienceAnalysisResult
)

logger = logging.getLogger(__name__)

# Create router
neuroscience_router = APIRouter(prefix="/neuroscience", tags=["neuroscience"])

# Initialize core service
neuroscience_core = NeuroscienceCoreService()

# Pydantic models for request/response
class EEGDataRequest(BaseModel):
    """Request model for EEG data analysis"""
    eeg_data: List[List[float]] = Field(..., description="EEG data array")
    sampling_rate: float = Field(250.0, description="Sampling rate in Hz")
    channels: List[str] = Field(..., description="Channel names")
    frequency_bands: Optional[Dict[str, List[float]]] = Field(None, description="Frequency bands for analysis")
    artifact_removal: Optional[bool] = Field(True, description="Whether to remove artifacts")
    connectivity_analysis: Optional[bool] = Field(True, description="Whether to perform connectivity analysis")

class FMRIDataRequest(BaseModel):
    """Request model for fMRI data analysis"""
    fmri_data: List[List[List[List[float]]]] = Field(..., description="4D fMRI data array")
    tr: float = Field(2.0, description="Repetition time in seconds")
    voxel_size: List[float] = Field([3.0, 3.0, 3.0], description="Voxel size in mm")
    preprocessing: Optional[Dict[str, Any]] = Field(None, description="Preprocessing parameters")
    statistical_threshold: Optional[float] = Field(0.05, description="Statistical threshold")
    connectivity_analysis: Optional[bool] = Field(True, description="Whether to perform connectivity analysis")

class NeuralNetworkSimulationRequest(BaseModel):
    """Request model for neural network simulation"""
    num_neurons: int = Field(100, description="Number of neurons")
    topology: str = Field("random", description="Network topology")
    neuron_models: List[str] = Field(["leaky_integrate_and_fire"], description="Neuron models")
    synapse_models: List[str] = Field(["delta_synapse"], description="Synapse models")
    simulation_time: float = Field(1000.0, description="Simulation time in ms")
    time_step: float = Field(0.1, description="Time step in ms")
    external_input: Optional[List[List[float]]] = Field(None, description="External input")
    topology_parameters: Optional[Dict[str, Any]] = Field(None, description="Topology parameters")
    neuron_parameters: Optional[Dict[str, Dict[str, float]]] = Field(None, description="Neuron parameters")
    synapse_parameters: Optional[Dict[str, Dict[str, float]]] = Field(None, description="Synapse parameters")
    initial_conditions: Optional[Dict[int, Dict[str, float]]] = Field(None, description="Initial conditions")

class NeuralCodingAnalysisRequest(BaseModel):
    """Request model for neural coding analysis"""
    spike_times: List[List[float]] = Field(..., description="Spike times for each neuron")
    stimulus: List[float] = Field(..., description="Stimulus values")
    coding_scheme: str = Field("rate_coding", description="Neural coding scheme")
    analysis_parameters: Optional[Dict[str, Any]] = Field(None, description="Analysis parameters")

class PlasticitySimulationRequest(BaseModel):
    """Request model for plasticity simulation"""
    pre_spike_times: List[float] = Field(..., description="Presynaptic spike times")
    post_spike_times: List[float] = Field(..., description="Postsynaptic spike times")
    initial_weights: List[float] = Field([1.0], description="Initial synaptic weights")
    plasticity_rule: str = Field("stdp", description="Plasticity rule")
    learning_rate: Optional[float] = Field(0.001, description="Learning rate")
    plasticity_parameters: Optional[Dict[str, Any]] = Field(None, description="Plasticity parameters")

class LearningSimulationRequest(BaseModel):
    """Request model for learning simulation"""
    training_data: List[List[float]] = Field(..., description="Training input data")
    training_labels: List[float] = Field(..., description="Training target labels")
    algorithm: str = Field("perceptron", description="Learning algorithm")
    learning_rate: Optional[float] = Field(0.01, description="Learning rate")
    max_epochs: Optional[int] = Field(1000, description="Maximum number of epochs")
    learning_parameters: Optional[Dict[str, Any]] = Field(None, description="Learning parameters")

class ComprehensiveAnalysisRequest(BaseModel):
    """Request model for comprehensive neuroscience analysis"""
    analysis_type: str = Field(..., description="Type of analysis")
    data: Dict[str, Any] = Field(..., description="Analysis data")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Analysis parameters")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")

class AnalysisResponse(BaseModel):
    """Response model for analysis results"""
    analysis_type: str
    results: Dict[str, Any]
    metadata: Dict[str, Any]
    timestamp: datetime
    processing_time: float
    success: bool = True
    message: Optional[str] = None

# API Endpoints

@neuroscience_router.post("/analyze_eeg", response_model=AnalysisResponse)
async def analyze_eeg_data(request: EEGDataRequest):
    """
    Analyze EEG data for brain activity patterns
    
    This endpoint performs comprehensive EEG analysis including:
    - Power spectral analysis
    - Connectivity analysis
    - Artifact detection and removal
    - Frequency band analysis
    """
    try:
        # Prepare data
        data = {
            "eeg_data": request.eeg_data,
            "sampling_rate": request.sampling_rate,
            "channels": request.channels
        }
        
        # Prepare parameters
        parameters = {
            "frequency_bands": request.frequency_bands,
            "artifact_removal": request.artifact_removal,
            "connectivity_analysis": request.connectivity_analysis
        }
        
        # Perform analysis
        result = neuroscience_core.analyze_neural_data(
            "eeg", data, parameters
        )
        
        return AnalysisResponse(
            analysis_type=result.analysis_type,
            results=result.results,
            metadata=result.metadata,
            timestamp=result.timestamp,
            processing_time=result.processing_time,
            success=True,
            message="EEG analysis completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in EEG analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.post("/analyze_fmri", response_model=AnalysisResponse)
async def analyze_fmri_data(request: FMRIDataRequest):
    """
    Analyze fMRI data for brain activation and connectivity
    
    This endpoint performs comprehensive fMRI analysis including:
    - Preprocessing
    - Statistical analysis
    - Activation mapping
    - Connectivity analysis
    """
    try:
        # Prepare data
        data = {
            "fmri_data": request.fmri_data,
            "tr": request.tr,
            "voxel_size": request.voxel_size
        }
        
        # Prepare parameters
        parameters = {
            "preprocessing": request.preprocessing,
            "statistical_threshold": request.statistical_threshold,
            "connectivity_analysis": request.connectivity_analysis
        }
        
        # Perform analysis
        result = neuroscience_core.analyze_neural_data(
            "fmri", data, parameters
        )
        
        return AnalysisResponse(
            analysis_type=result.analysis_type,
            results=result.results,
            metadata=result.metadata,
            timestamp=result.timestamp,
            processing_time=result.processing_time,
            success=True,
            message="fMRI analysis completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in fMRI analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.post("/simulate_neural_network", response_model=AnalysisResponse)
async def simulate_neural_network(request: NeuralNetworkSimulationRequest):
    """
    Simulate neural network dynamics
    
    This endpoint simulates neural network behavior including:
    - Spiking neural networks
    - Rate-based models
    - Network dynamics
    - Activity patterns
    """
    try:
        # Prepare network configuration
        network_config = {
            "num_neurons": request.num_neurons,
            "topology": request.topology,
            "neuron_models": request.neuron_models,
            "synapse_models": request.synapse_models,
            "topology_parameters": request.topology_parameters,
            "neuron_parameters": request.neuron_parameters,
            "synapse_parameters": request.synapse_parameters,
            "initial_conditions": request.initial_conditions,
            "external_input": request.external_input
        }
        
        # Prepare simulation parameters
        simulation_parameters = {
            "simulation_time": request.simulation_time,
            "time_step": request.time_step
        }
        
        # Perform simulation
        result = neuroscience_core.simulate_neural_network(
            network_config, simulation_parameters
        )
        
        return AnalysisResponse(
            analysis_type=result.analysis_type,
            results=result.results,
            metadata=result.metadata,
            timestamp=result.timestamp,
            processing_time=result.processing_time,
            success=True,
            message="Neural network simulation completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in neural network simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.post("/analyze_neural_coding", response_model=AnalysisResponse)
async def analyze_neural_coding(request: NeuralCodingAnalysisRequest):
    """
    Analyze neural coding schemes
    
    This endpoint analyzes neural coding including:
    - Rate coding
    - Temporal coding
    - Population coding
    - Sparse coding
    - Phase coding
    """
    try:
        # Prepare data
        data = {
            "spike_times": request.spike_times,
            "stimulus": request.stimulus
        }
        
        # Prepare parameters
        parameters = {
            "coding_scheme": request.coding_scheme,
            **(request.analysis_parameters or {})
        }
        
        # Perform analysis
        result = neuroscience_core.analyze_neural_coding(data, parameters)
        
        return AnalysisResponse(
            analysis_type=result.analysis_type,
            results=result.results,
            metadata=result.metadata,
            timestamp=result.timestamp,
            processing_time=result.processing_time,
            success=True,
            message="Neural coding analysis completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in neural coding analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.post("/simulate_plasticity", response_model=AnalysisResponse)
async def simulate_plasticity(request: PlasticitySimulationRequest):
    """
    Simulate synaptic plasticity
    
    This endpoint simulates various forms of plasticity including:
    - STDP (Spike-timing dependent plasticity)
    - Hebbian plasticity
    - BCM rule
    - Oja's rule
    """
    try:
        # Prepare plasticity configuration
        plasticity_config = {
            "pre_spike_times": request.pre_spike_times,
            "post_spike_times": request.post_spike_times,
            "initial_weights": request.initial_weights
        }
        
        # Prepare plasticity parameters
        plasticity_parameters = {
            "plasticity_rule": request.plasticity_rule,
            "learning_rate": request.learning_rate,
            **request.plasticity_parameters or {}
        }
        
        # Perform simulation
        result = neuroscience_core.simulate_plasticity(
            plasticity_config, plasticity_parameters
        )
        
        return AnalysisResponse(
            analysis_type=result.analysis_type,
            results=result.results,
            metadata=result.metadata,
            timestamp=result.timestamp,
            processing_time=result.processing_time,
            success=True,
            message="Plasticity simulation completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in plasticity simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.post("/simulate_learning", response_model=AnalysisResponse)
async def simulate_learning(request: LearningSimulationRequest):
    """
    Simulate learning algorithms
    
    This endpoint simulates various learning algorithms including:
    - Perceptron learning
    - Hebbian learning
    - Competitive learning
    - Reinforcement learning
    """
    try:
        # Prepare learning configuration
        learning_config = {
            "training_data": request.training_data,
            "training_labels": request.training_labels
        }
        
        # Prepare learning parameters
        learning_parameters = {
            "algorithm": request.algorithm,
            "learning_rate": request.learning_rate,
            "max_epochs": request.max_epochs,
            **request.learning_parameters or {}
        }
        
        # Perform simulation
        result = neuroscience_core.simulate_learning(
            learning_config, learning_parameters
        )
        
        return AnalysisResponse(
            analysis_type=result.analysis_type,
            results=result.results,
            metadata=result.metadata,
            timestamp=result.timestamp,
            processing_time=result.processing_time,
            success=True,
            message="Learning simulation completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in learning simulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.post("/comprehensive_analysis", response_model=AnalysisResponse)
async def comprehensive_analysis(request: ComprehensiveAnalysisRequest):
    """
    Perform comprehensive neuroscience analysis
    
    This endpoint provides a unified interface for all neuroscience analyses
    """
    try:
        # Create analysis request
        analysis_request = NeuroscienceAnalysisRequest(
            analysis_type=request.analysis_type,
            data=request.data,
            parameters=request.parameters or {},
            metadata=request.metadata or {}
        )
        
        # Perform analysis
        result = neuroscience_core.get_comprehensive_neuroscience_analysis(
            analysis_request
        )
        
        return AnalysisResponse(
            analysis_type=result.analysis_type,
            results=result.results,
            metadata=result.metadata,
            timestamp=result.timestamp,
            processing_time=result.processing_time,
            success=True,
            message="Comprehensive neuroscience analysis completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in comprehensive analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.get("/capabilities")
async def get_capabilities():
    """
    Get neuroscience analysis capabilities
    
    Returns information about available analysis types, models, and parameters
    """
    try:
        capabilities = neuroscience_core.get_capabilities()
        return {
            "success": True,
            "capabilities": capabilities,
            "message": "Capabilities retrieved successfully"
        }
        
    except Exception as e:
        logger.error(f"Error getting capabilities: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.get("/analysis_templates")
async def get_analysis_templates():
    """
    Get analysis templates for common neuroscience tasks
    
    Returns templates and examples for different types of neuroscience analysis
    """
    try:
        templates = neuroscience_core.get_analysis_templates()
        return {
            "success": True,
            "templates": templates,
            "message": "Analysis templates retrieved successfully"
        }
        
    except Exception as e:
        logger.error(f"Error getting analysis templates: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@neuroscience_router.get("/health")
async def health_check():
    """
    Health check endpoint for the neuroscience plugin
    """
    try:
        # Test basic functionality
        test_result = neuroscience_core.get_capabilities()
        
        return {
            "status": "healthy",
            "plugin": "neuroscience",
            "timestamp": datetime.now(),
            "capabilities_count": len(test_result.get("capabilities", {})),
            "message": "Neuroscience plugin is operational"
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))



