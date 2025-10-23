"""
Neuroscience Core Service

This service orchestrates all neuroscience analysis including neural data analysis,
neural modeling, and computational neuroscience.
"""

import logging
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
import numpy as np
from datetime import datetime

from ..services.neural_data_analysis import NeuralDataAnalysisService
from ..services.neural_modeling import (
    NeuralModelingService, 
    NetworkParameters, 
    NeuronParameters, 
    SynapseParameters,
    NeuronModel,
    SynapseModel,
    NetworkTopology
)
from ..services.computational_neuroscience import (
    ComputationalNeuroscienceService,
    NeuralCodingScheme,
    PlasticityRule,
    LearningAlgorithm
)

logger = logging.getLogger(__name__)

@dataclass
class NeuroscienceAnalysisRequest:
    """Request for neuroscience analysis"""
    analysis_type: str
    data: Dict[str, Any]
    parameters: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class NeuroscienceAnalysisResult:
    """Result of neuroscience analysis"""
    analysis_type: str
    results: Dict[str, Any]
    metadata: Dict[str, Any]
    timestamp: datetime
    processing_time: float

class NeuroscienceCoreService:
    """Core service for neuroscience analysis"""
    
    def __init__(self):
        self.neural_data_analysis = NeuralDataAnalysisService()
        self.neural_modeling = NeuralModelingService()
        self.computational_neuroscience = ComputationalNeuroscienceService()
        
        # Analysis capabilities
        self.capabilities = {
            "neural_data_analysis": [
                "eeg_analysis",
                "fmri_analysis",
                "neural_connectivity",
                "brain_network_analysis"
            ],
            "neural_modeling": [
                "spiking_neural_networks",
                "rate_based_models",
                "neural_population_dynamics",
                "network_simulation"
            ],
            "computational_neuroscience": [
                "neural_coding_analysis",
                "plasticity_simulation",
                "learning_algorithms",
                "neural_computation"
            ]
        }
    
    def analyze_neural_data(
        self,
        data_type: str,
        data: Dict[str, Any],
        analysis_parameters: Dict[str, Any] = None
    ) -> NeuroscienceAnalysisResult:
        """
        Analyze neural data
        
        Args:
            data_type: Type of neural data (eeg, fmri, etc.)
            data: Neural data
            analysis_parameters: Analysis parameters
            
        Returns:
            Analysis result
        """
        start_time = datetime.now()
        
        try:
            if data_type.lower() == "eeg":
                result = self._analyze_eeg_data(data, analysis_parameters)
            elif data_type.lower() == "fmri":
                result = self._analyze_fmri_data(data, analysis_parameters)
            else:
                raise ValueError(f"Unsupported data type: {data_type}")
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return NeuroscienceAnalysisResult(
                analysis_type=f"neural_data_analysis_{data_type}",
                results=result,
                metadata={
                    "data_type": data_type,
                    "analysis_parameters": analysis_parameters or {},
                    "capabilities_used": self.capabilities["neural_data_analysis"]
                },
                timestamp=start_time,
                processing_time=processing_time
            )
            
        except Exception as e:
            logger.error(f"Error analyzing neural data: {e}")
            raise
    
    def simulate_neural_network(
        self,
        network_config: Dict[str, Any],
        simulation_parameters: Dict[str, Any] = None
    ) -> NeuroscienceAnalysisResult:
        """
        Simulate neural network
        
        Args:
            network_config: Network configuration
            simulation_parameters: Simulation parameters
            
        Returns:
            Simulation result
        """
        start_time = datetime.now()
        
        try:
            # Create network parameters
            network_params = self._create_network_parameters(network_config)
            
            # Run simulation
            simulation_result = self.neural_modeling.simulate_neural_network(
                network_params,
                simulation_parameters.get("simulation_time", 1000.0),
                simulation_parameters.get("time_step", 0.1),
                simulation_parameters.get("external_input")
            )
            
            # Convert result to dictionary
            result_dict = {
                "time_points": simulation_result.time_points.tolist(),
                "neuron_states": simulation_result.neuron_states.tolist(),
                "spike_times": simulation_result.spike_times,
                "network_activity": simulation_result.network_activity,
                "simulation_parameters": {
                    "num_neurons": simulation_result.simulation_parameters.num_neurons,
                    "topology": simulation_result.simulation_parameters.topology.value,
                    "neuron_models": [n.model_type.value for n in simulation_result.simulation_parameters.neuron_parameters],
                    "synapse_models": [s.model_type.value for s in simulation_result.simulation_parameters.synapse_parameters]
                }
            }
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return NeuroscienceAnalysisResult(
                analysis_type="neural_network_simulation",
                results=result_dict,
                metadata={
                    "network_config": network_config,
                    "simulation_parameters": simulation_parameters or {},
                    "capabilities_used": self.capabilities["neural_modeling"]
                },
                timestamp=start_time,
                processing_time=processing_time
            )
            
        except Exception as e:
            logger.error(f"Error simulating neural network: {e}")
            raise
    
    def analyze_neural_coding(
        self,
        spike_data: Dict[str, Any],
        coding_parameters: Dict[str, Any] = None
    ) -> NeuroscienceAnalysisResult:
        """
        Analyze neural coding
        
        Args:
            spike_data: Spike time data
            coding_parameters: Coding analysis parameters
            
        Returns:
            Coding analysis result
        """
        start_time = datetime.now()
        
        try:
            # Extract spike times and stimulus
            spike_times = spike_data.get("spike_times", [])
            stimulus = np.array(spike_data.get("stimulus", []))
            
            # Get coding scheme
            coding_scheme = NeuralCodingScheme(coding_parameters.get("coding_scheme", "rate_coding"))
            
            # Analyze coding
            coding_result = self.computational_neuroscience.analyze_neural_coding(
                spike_times, stimulus, coding_scheme, coding_parameters
            )
            
            # Convert result to dictionary
            result_dict = {
                "coding_scheme": coding_result.coding_scheme.value,
                "information_content": coding_result.information_content,
                "coding_efficiency": coding_result.coding_efficiency,
                "temporal_precision": coding_result.temporal_precision,
                "sparsity": coding_result.sparsity,
                "population_vectors": coding_result.population_vectors.tolist() if coding_result.population_vectors is not None else None
            }
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return NeuroscienceAnalysisResult(
                analysis_type="neural_coding_analysis",
                results=result_dict,
                metadata={
                    "spike_data": spike_data,
                    "coding_parameters": coding_parameters or {},
                    "capabilities_used": self.capabilities["computational_neuroscience"]
                },
                timestamp=start_time,
                processing_time=processing_time
            )
            
        except Exception as e:
            logger.error(f"Error analyzing neural coding: {e}")
            raise
    
    def simulate_plasticity(
        self,
        plasticity_config: Dict[str, Any],
        plasticity_parameters: Dict[str, Any] = None
    ) -> NeuroscienceAnalysisResult:
        """
        Simulate synaptic plasticity
        
        Args:
            plasticity_config: Plasticity configuration
            plasticity_parameters: Plasticity parameters
            
        Returns:
            Plasticity simulation result
        """
        start_time = datetime.now()
        
        try:
            # Extract data
            pre_spike_times = plasticity_config.get("pre_spike_times", [])
            post_spike_times = plasticity_config.get("post_spike_times", [])
            initial_weights = np.array(plasticity_config.get("initial_weights", [1.0]))
            
            # Get plasticity rule
            plasticity_rule = PlasticityRule(plasticity_parameters.get("plasticity_rule", "stdp"))
            
            # Simulate plasticity
            plasticity_result = self.computational_neuroscience.simulate_plasticity(
                pre_spike_times, post_spike_times, plasticity_rule, initial_weights, plasticity_parameters
            )
            
            # Convert result to dictionary
            result_dict = {
                "plasticity_rule": plasticity_result.plasticity_rule.value,
                "weight_changes": plasticity_result.weight_changes.tolist(),
                "learning_rate": plasticity_result.learning_rate,
                "convergence_time": plasticity_result.convergence_time,
                "final_weights": plasticity_result.final_weights.tolist(),
                "stability_metrics": plasticity_result.stability_metrics
            }
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return NeuroscienceAnalysisResult(
                analysis_type="plasticity_simulation",
                results=result_dict,
                metadata={
                    "plasticity_config": plasticity_config,
                    "plasticity_parameters": plasticity_parameters or {},
                    "capabilities_used": self.capabilities["computational_neuroscience"]
                },
                timestamp=start_time,
                processing_time=processing_time
            )
            
        except Exception as e:
            logger.error(f"Error simulating plasticity: {e}")
            raise
    
    def simulate_learning(
        self,
        learning_config: Dict[str, Any],
        learning_parameters: Dict[str, Any] = None
    ) -> NeuroscienceAnalysisResult:
        """
        Simulate learning algorithm
        
        Args:
            learning_config: Learning configuration
            learning_parameters: Learning parameters
            
        Returns:
            Learning simulation result
        """
        start_time = datetime.now()
        
        try:
            # Extract data
            training_data = np.array(learning_config.get("training_data", []))
            training_labels = np.array(learning_config.get("training_labels", []))
            
            # Get learning algorithm
            algorithm = LearningAlgorithm(learning_parameters.get("algorithm", "perceptron"))
            
            # Simulate learning
            learning_result = self.computational_neuroscience.simulate_learning(
                training_data, training_labels, algorithm, learning_parameters
            )
            
            # Convert result to dictionary
            result_dict = {
                "algorithm": learning_result.algorithm.value,
                "performance_curve": learning_result.performance_curve,
                "final_accuracy": learning_result.final_accuracy,
                "convergence_time": learning_result.convergence_time,
                "learned_weights": learning_result.learned_weights.tolist(),
                "generalization_error": learning_result.generalization_error
            }
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return NeuroscienceAnalysisResult(
                analysis_type="learning_simulation",
                results=result_dict,
                metadata={
                    "learning_config": learning_config,
                    "learning_parameters": learning_parameters or {},
                    "capabilities_used": self.capabilities["computational_neuroscience"]
                },
                timestamp=start_time,
                processing_time=processing_time
            )
            
        except Exception as e:
            logger.error(f"Error simulating learning: {e}")
            raise
    
    def get_comprehensive_neuroscience_analysis(
        self,
        analysis_request: NeuroscienceAnalysisRequest
    ) -> NeuroscienceAnalysisResult:
        """
        Get comprehensive neuroscience analysis
        
        Args:
            analysis_request: Analysis request
            
        Returns:
            Comprehensive analysis result
        """
        start_time = datetime.now()
        
        try:
            analysis_type = analysis_request.analysis_type
            data = analysis_request.data
            parameters = analysis_request.parameters
            
            if analysis_type == "neural_data_analysis":
                return self.analyze_neural_data(
                    data.get("data_type", "eeg"),
                    data,
                    parameters
                )
            elif analysis_type == "neural_network_simulation":
                return self.simulate_neural_network(data, parameters)
            elif analysis_type == "neural_coding_analysis":
                return self.analyze_neural_coding(data, parameters)
            elif analysis_type == "plasticity_simulation":
                return self.simulate_plasticity(data, parameters)
            elif analysis_type == "learning_simulation":
                return self.simulate_learning(data, parameters)
            else:
                raise ValueError(f"Unsupported analysis type: {analysis_type}")
                
        except Exception as e:
            logger.error(f"Error in comprehensive neuroscience analysis: {e}")
            raise
    
    def _analyze_eeg_data(self, data: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze EEG data"""
        eeg_data = data.get("eeg_data", [])
        sampling_rate = data.get("sampling_rate", 250.0)
        channels = data.get("channels", [])
        
        # Perform EEG analysis
        eeg_result = self.neural_data_analysis.analyze_eeg_data(
            eeg_data, sampling_rate, channels, parameters
        )
        
        return {
            "eeg_analysis": eeg_result,
            "data_info": {
                "num_channels": len(channels),
                "sampling_rate": sampling_rate,
                "data_length": len(eeg_data[0]) if eeg_data else 0
            }
        }
    
    def _analyze_fmri_data(self, data: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze fMRI data"""
        fmri_data = data.get("fmri_data", [])
        tr = data.get("tr", 2.0)
        voxel_size = data.get("voxel_size", [3.0, 3.0, 3.0])
        
        # Perform fMRI analysis
        fmri_result = self.neural_data_analysis.analyze_fmri_data(
            fmri_data, tr, voxel_size, parameters
        )
        
        return {
            "fmri_analysis": fmri_result,
            "data_info": {
                "tr": tr,
                "voxel_size": voxel_size,
                "data_shape": np.array(fmri_data).shape if fmri_data else [0, 0, 0, 0]
            }
        }
    
    def _create_network_parameters(self, network_config: Dict[str, Any]) -> NetworkParameters:
        """Create network parameters from configuration"""
        num_neurons = network_config.get("num_neurons", 100)
        topology_type = NetworkTopology(network_config.get("topology", "random"))
        
        # Create connectivity matrix
        connectivity = self.neural_modeling.create_network_topology(
            num_neurons, topology_type, network_config.get("topology_parameters", {})
        )
        
        # Create neuron parameters
        neuron_models = network_config.get("neuron_models", ["leaky_integrate_and_fire"])
        neuron_parameters = []
        for i in range(num_neurons):
            model_type = NeuronModel(neuron_models[i % len(neuron_models)])
            parameters = network_config.get("neuron_parameters", {}).get(model_type.value, {})
            neuron_params = NeuronParameters(
                model_type=model_type,
                parameters=parameters,
                initial_conditions=network_config.get("initial_conditions", {}).get(i, {})
            )
            neuron_parameters.append(neuron_params)
        
        # Create synapse parameters
        synapse_models = network_config.get("synapse_models", ["delta_synapse"])
        synapse_parameters = []
        for i in range(num_neurons):
            model_type = SynapseModel(synapse_models[i % len(synapse_models)])
            parameters = network_config.get("synapse_parameters", {}).get(model_type.value, {})
            synapse_params = SynapseParameters(
                model_type=model_type,
                parameters=parameters,
                delay=network_config.get("synapse_delay", 1.0),
                weight=network_config.get("synapse_weight", 1.0)
            )
            synapse_parameters.append(synapse_params)
        
        return NetworkParameters(
            num_neurons=num_neurons,
            topology=topology_type,
            neuron_parameters=neuron_parameters,
            synapse_parameters=synapse_parameters,
            connectivity=connectivity,
            external_input=network_config.get("external_input")
        )
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get neuroscience analysis capabilities"""
        return {
            "capabilities": self.capabilities,
            "neuron_models": self.neural_modeling.get_neuron_models(),
            "synapse_models": self.neural_modeling.get_synapse_models(),
            "network_topologies": self.neural_modeling.get_network_topologies(),
            "coding_schemes": self.computational_neuroscience.get_coding_schemes(),
            "plasticity_rules": self.computational_neuroscience.get_plasticity_rules(),
            "learning_algorithms": self.computational_neuroscience.get_learning_algorithms()
        }
    
    def get_analysis_templates(self) -> Dict[str, Any]:
        """Get analysis templates for common neuroscience tasks"""
        return {
            "eeg_analysis": {
                "description": "Analyze EEG data for brain activity patterns",
                "required_data": ["eeg_data", "sampling_rate", "channels"],
                "optional_parameters": ["frequency_bands", "artifact_removal", "connectivity_analysis"],
                "outputs": ["power_spectrum", "connectivity_matrix", "artifact_info"]
            },
            "fmri_analysis": {
                "description": "Analyze fMRI data for brain activation and connectivity",
                "required_data": ["fmri_data", "tr", "voxel_size"],
                "optional_parameters": ["preprocessing", "statistical_threshold", "connectivity_analysis"],
                "outputs": ["activation_maps", "connectivity_matrix", "statistical_results"]
            },
            "neural_network_simulation": {
                "description": "Simulate neural network dynamics",
                "required_data": ["num_neurons", "topology", "neuron_models"],
                "optional_parameters": ["simulation_time", "time_step", "external_input"],
                "outputs": ["neuron_states", "spike_times", "network_activity"]
            },
            "neural_coding_analysis": {
                "description": "Analyze neural coding schemes",
                "required_data": ["spike_times", "stimulus"],
                "optional_parameters": ["coding_scheme", "analysis_parameters"],
                "outputs": ["information_content", "coding_efficiency", "temporal_precision"]
            },
            "plasticity_simulation": {
                "description": "Simulate synaptic plasticity",
                "required_data": ["pre_spike_times", "post_spike_times", "initial_weights"],
                "optional_parameters": ["plasticity_rule", "learning_rate"],
                "outputs": ["weight_changes", "final_weights", "stability_metrics"]
            },
            "learning_simulation": {
                "description": "Simulate learning algorithms",
                "required_data": ["training_data", "training_labels"],
                "optional_parameters": ["algorithm", "learning_rate", "max_epochs"],
                "outputs": ["performance_curve", "final_accuracy", "learned_weights"]
            }
        }



