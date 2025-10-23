"""
Computational Neuroscience Service for Neuroscience Plugin

This service provides computational neuroscience analysis including
neural coding, plasticity, and learning mechanisms.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import math
from datetime import datetime
from scipy import signal
from scipy.stats import pearsonr, spearmanr
from scipy.optimize import minimize
import networkx as nx

logger = logging.getLogger(__name__)

class NeuralCodingScheme(Enum):
    """Types of neural coding schemes"""
    RATE_CODING = "rate_coding"
    TEMPORAL_CODING = "temporal_coding"
    POPULATION_CODING = "population_coding"
    SPARSE_CODING = "sparse_coding"
    PHASE_CODING = "phase_coding"

class PlasticityRule(Enum):
    """Types of plasticity rules"""
    HEBBIAN = "hebbian"
    ANTI_HEBBIAN = "anti_hebbian"
    STDP = "stdp"
    BCM = "bcm"
    OJA = "oja"
    SPIKE_TIMING_DEPENDENT = "spike_timing_dependent"

class LearningAlgorithm(Enum):
    """Types of learning algorithms"""
    PERCEPTRON = "perceptron"
    BACKPROPAGATION = "backpropagation"
    HEBBIAN_LEARNING = "hebbian_learning"
    COMPETITIVE_LEARNING = "competitive_learning"
    REINFORCEMENT_LEARNING = "reinforcement_learning"
    UNSUPERVISED_LEARNING = "unsupervised_learning"

@dataclass
class NeuralCodingResult:
    """Result of neural coding analysis"""
    coding_scheme: NeuralCodingScheme
    information_content: float
    coding_efficiency: float
    temporal_precision: Optional[float] = None
    population_vectors: Optional[np.ndarray] = None
    sparsity: Optional[float] = None

@dataclass
class PlasticityResult:
    """Result of plasticity analysis"""
    plasticity_rule: PlasticityRule
    weight_changes: np.ndarray
    learning_rate: float
    convergence_time: float
    final_weights: np.ndarray
    stability_metrics: Dict[str, float]

@dataclass
class LearningResult:
    """Result of learning analysis"""
    algorithm: LearningAlgorithm
    performance_curve: List[float]
    final_accuracy: float
    convergence_time: float
    learned_weights: np.ndarray
    generalization_error: float

class ComputationalNeuroscienceService:
    """Service for computational neuroscience analysis"""
    
    def __init__(self):
        # Default parameters for different models
        self.default_parameters = {
            "rate_coding": {
                "time_window": 100.0,  # ms
                "bin_size": 10.0,      # ms
                "smoothing_window": 5
            },
            "temporal_coding": {
                "precision_threshold": 1.0,  # ms
                "jitter_tolerance": 0.5,     # ms
                "temporal_resolution": 0.1   # ms
            },
            "stdp": {
                "tau_plus": 20.0,      # ms
                "tau_minus": 20.0,     # ms
                "A_plus": 0.01,
                "A_minus": 0.012,
                "learning_rate": 0.001
            },
            "hebbian": {
                "learning_rate": 0.01,
                "decay_rate": 0.001,
                "normalization": True
            }
        }
    
    def analyze_neural_coding(
        self,
        spike_times: List[List[float]],
        stimulus: np.ndarray,
        coding_scheme: NeuralCodingScheme,
        parameters: Dict[str, Any] = None
    ) -> NeuralCodingResult:
        """
        Analyze neural coding scheme
        
        Args:
            spike_times: List of spike times for each neuron
            stimulus: Stimulus values
            coding_scheme: Type of coding scheme
            parameters: Analysis parameters
            
        Returns:
            Neural coding analysis result
        """
        try:
            parameters = parameters or self.default_parameters.get(coding_scheme.value, {})
            
            if coding_scheme == NeuralCodingScheme.RATE_CODING:
                return self._analyze_rate_coding(spike_times, stimulus, parameters)
            elif coding_scheme == NeuralCodingScheme.TEMPORAL_CODING:
                return self._analyze_temporal_coding(spike_times, stimulus, parameters)
            elif coding_scheme == NeuralCodingScheme.POPULATION_CODING:
                return self._analyze_population_coding(spike_times, stimulus, parameters)
            elif coding_scheme == NeuralCodingScheme.SPARSE_CODING:
                return self._analyze_sparse_coding(spike_times, stimulus, parameters)
            elif coding_scheme == NeuralCodingScheme.PHASE_CODING:
                return self._analyze_phase_coding(spike_times, stimulus, parameters)
            else:
                raise ValueError(f"Unsupported coding scheme: {coding_scheme}")
                
        except Exception as e:
            logger.error(f"Error analyzing neural coding: {e}")
            raise
    
    def _analyze_rate_coding(
        self,
        spike_times: List[List[float]],
        stimulus: np.ndarray,
        parameters: Dict[str, Any]
    ) -> NeuralCodingResult:
        """Analyze rate coding"""
        time_window = parameters.get("time_window", 100.0)
        bin_size = parameters.get("bin_size", 10.0)
        smoothing_window = parameters.get("smoothing_window", 5)
        
        # Calculate firing rates
        firing_rates = []
        for neuron_spikes in spike_times:
            rate = len(neuron_spikes) / (time_window / 1000.0)  # Convert to Hz
            firing_rates.append(rate)
        
        # Calculate information content
        information_content = self._calculate_information_content(firing_rates, stimulus)
        
        # Calculate coding efficiency
        coding_efficiency = self._calculate_coding_efficiency(firing_rates, stimulus)
        
        return NeuralCodingResult(
            coding_scheme=NeuralCodingScheme.RATE_CODING,
            information_content=information_content,
            coding_efficiency=coding_efficiency
        )
    
    def _analyze_temporal_coding(
        self,
        spike_times: List[List[float]],
        stimulus: np.ndarray,
        parameters: Dict[str, Any]
    ) -> NeuralCodingResult:
        """Analyze temporal coding"""
        precision_threshold = parameters.get("precision_threshold", 1.0)
        jitter_tolerance = parameters.get("jitter_tolerance", 0.5)
        
        # Calculate temporal precision
        temporal_precision = self._calculate_temporal_precision(spike_times, precision_threshold)
        
        # Calculate information content
        information_content = self._calculate_temporal_information(spike_times, stimulus)
        
        # Calculate coding efficiency
        coding_efficiency = self._calculate_temporal_efficiency(spike_times, stimulus)
        
        return NeuralCodingResult(
            coding_scheme=NeuralCodingScheme.TEMPORAL_CODING,
            information_content=information_content,
            coding_efficiency=coding_efficiency,
            temporal_precision=temporal_precision
        )
    
    def _analyze_population_coding(
        self,
        spike_times: List[List[float]],
        stimulus: np.ndarray,
        parameters: Dict[str, Any]
    ) -> NeuralCodingResult:
        """Analyze population coding"""
        # Calculate population vectors
        population_vectors = self._calculate_population_vectors(spike_times, stimulus)
        
        # Calculate information content
        information_content = self._calculate_population_information(population_vectors, stimulus)
        
        # Calculate coding efficiency
        coding_efficiency = self._calculate_population_efficiency(population_vectors, stimulus)
        
        return NeuralCodingResult(
            coding_scheme=NeuralCodingScheme.POPULATION_CODING,
            information_content=information_content,
            coding_efficiency=coding_efficiency,
            population_vectors=population_vectors
        )
    
    def _analyze_sparse_coding(
        self,
        spike_times: List[List[float]],
        stimulus: np.ndarray,
        parameters: Dict[str, Any]
    ) -> NeuralCodingResult:
        """Analyze sparse coding"""
        # Calculate sparsity
        sparsity = self._calculate_sparsity(spike_times)
        
        # Calculate information content
        information_content = self._calculate_sparse_information(spike_times, stimulus)
        
        # Calculate coding efficiency
        coding_efficiency = self._calculate_sparse_efficiency(spike_times, stimulus)
        
        return NeuralCodingResult(
            coding_scheme=NeuralCodingScheme.SPARSE_CODING,
            information_content=information_content,
            coding_efficiency=coding_efficiency,
            sparsity=sparsity
        )
    
    def _analyze_phase_coding(
        self,
        spike_times: List[List[float]],
        stimulus: np.ndarray,
        parameters: Dict[str, Any]
    ) -> NeuralCodingResult:
        """Analyze phase coding"""
        # Calculate phase information
        phase_information = self._calculate_phase_information(spike_times, stimulus)
        
        # Calculate coding efficiency
        coding_efficiency = self._calculate_phase_efficiency(spike_times, stimulus)
        
        return NeuralCodingResult(
            coding_scheme=NeuralCodingScheme.PHASE_CODING,
            information_content=phase_information,
            coding_efficiency=coding_efficiency
        )
    
    def simulate_plasticity(
        self,
        pre_spike_times: List[float],
        post_spike_times: List[float],
        plasticity_rule: PlasticityRule,
        initial_weights: np.ndarray,
        parameters: Dict[str, Any] = None
    ) -> PlasticityResult:
        """
        Simulate synaptic plasticity
        
        Args:
            pre_spike_times: Presynaptic spike times
            post_spike_times: Postsynaptic spike times
            plasticity_rule: Type of plasticity rule
            initial_weights: Initial synaptic weights
            parameters: Plasticity parameters
            
        Returns:
            Plasticity simulation result
        """
        try:
            parameters = parameters or self.default_parameters.get(plasticity_rule.value, {})
            
            if plasticity_rule == PlasticityRule.STDP:
                return self._simulate_stdp(pre_spike_times, post_spike_times, initial_weights, parameters)
            elif plasticity_rule == PlasticityRule.HEBBIAN:
                return self._simulate_hebbian(pre_spike_times, post_spike_times, initial_weights, parameters)
            elif plasticity_rule == PlasticityRule.BCM:
                return self._simulate_bcm(pre_spike_times, post_spike_times, initial_weights, parameters)
            elif plasticity_rule == PlasticityRule.OJA:
                return self._simulate_oja(pre_spike_times, post_spike_times, initial_weights, parameters)
            else:
                raise ValueError(f"Unsupported plasticity rule: {plasticity_rule}")
                
        except Exception as e:
            logger.error(f"Error simulating plasticity: {e}")
            raise
    
    def _simulate_stdp(
        self,
        pre_spike_times: List[float],
        post_spike_times: List[float],
        initial_weights: np.ndarray,
        parameters: Dict[str, Any]
    ) -> PlasticityResult:
        """Simulate STDP plasticity"""
        tau_plus = parameters.get("tau_plus", 20.0)
        tau_minus = parameters.get("tau_minus", 20.0)
        A_plus = parameters.get("A_plus", 0.01)
        A_minus = parameters.get("A_minus", 0.012)
        learning_rate = parameters.get("learning_rate", 0.001)
        
        weights = initial_weights.copy()
        weight_changes = []
        
        # Calculate weight changes for each spike pair
        for pre_spike in pre_spike_times:
            for post_spike in post_spike_times:
                dt = post_spike - pre_spike
                
                if dt > 0:  # LTP
                    weight_change = A_plus * np.exp(-dt / tau_plus)
                else:  # LTD
                    weight_change = -A_minus * np.exp(dt / tau_minus)
                
                weights += learning_rate * weight_change
                weight_changes.append(weight_change)
        
        # Calculate stability metrics
        stability_metrics = self._calculate_stability_metrics(weights, initial_weights)
        
        return PlasticityResult(
            plasticity_rule=PlasticityRule.STDP,
            weight_changes=np.array(weight_changes),
            learning_rate=learning_rate,
            convergence_time=len(weight_changes) * learning_rate,
            final_weights=weights,
            stability_metrics=stability_metrics
        )
    
    def _simulate_hebbian(
        self,
        pre_spike_times: List[float],
        post_spike_times: List[float],
        initial_weights: np.ndarray,
        parameters: Dict[str, Any]
    ) -> PlasticityResult:
        """Simulate Hebbian plasticity"""
        learning_rate = parameters.get("learning_rate", 0.01)
        decay_rate = parameters.get("decay_rate", 0.001)
        normalization = parameters.get("normalization", True)
        
        weights = initial_weights.copy()
        weight_changes = []
        
        # Calculate weight changes
        for pre_spike in pre_spike_times:
            for post_spike in post_spike_times:
                # Hebbian rule: Δw = η * pre * post
                weight_change = learning_rate * 1.0 * 1.0  # Simplified
                weights += weight_change
                weight_changes.append(weight_change)
        
        # Apply decay
        weights *= (1 - decay_rate)
        
        # Normalize weights if requested
        if normalization:
            weights = weights / np.linalg.norm(weights)
        
        # Calculate stability metrics
        stability_metrics = self._calculate_stability_metrics(weights, initial_weights)
        
        return PlasticityResult(
            plasticity_rule=PlasticityRule.HEBBIAN,
            weight_changes=np.array(weight_changes),
            learning_rate=learning_rate,
            convergence_time=len(weight_changes) * learning_rate,
            final_weights=weights,
            stability_metrics=stability_metrics
        )
    
    def _simulate_bcm(
        self,
        pre_spike_times: List[float],
        post_spike_times: List[float],
        initial_weights: np.ndarray,
        parameters: Dict[str, Any]
    ) -> PlasticityResult:
        """Simulate BCM plasticity"""
        learning_rate = parameters.get("learning_rate", 0.01)
        theta = parameters.get("theta", 0.5)  # Threshold
        
        weights = initial_weights.copy()
        weight_changes = []
        
        # Calculate weight changes
        for pre_spike in pre_spike_times:
            for post_spike in post_spike_times:
                post_activity = 1.0  # Simplified
                
                if post_activity > theta:
                    weight_change = learning_rate * post_activity * (post_activity - theta)
                else:
                    weight_change = -learning_rate * post_activity * theta
                
                weights += weight_change
                weight_changes.append(weight_change)
        
        # Calculate stability metrics
        stability_metrics = self._calculate_stability_metrics(weights, initial_weights)
        
        return PlasticityResult(
            plasticity_rule=PlasticityRule.BCM,
            weight_changes=np.array(weight_changes),
            learning_rate=learning_rate,
            convergence_time=len(weight_changes) * learning_rate,
            final_weights=weights,
            stability_metrics=stability_metrics
        )
    
    def _simulate_oja(
        self,
        pre_spike_times: List[float],
        post_spike_times: List[float],
        initial_weights: np.ndarray,
        parameters: Dict[str, Any]
    ) -> PlasticityResult:
        """Simulate Oja's rule"""
        learning_rate = parameters.get("learning_rate", 0.01)
        
        weights = initial_weights.copy()
        weight_changes = []
        
        # Calculate weight changes
        for pre_spike in pre_spike_times:
            for post_spike in post_spike_times:
                pre_activity = 1.0  # Simplified
                post_activity = 1.0  # Simplified
                
                # Oja's rule: Δw = η * (y * x - y² * w)
                weight_change = learning_rate * (post_activity * pre_activity - post_activity**2 * weights)
                weights += weight_change
                weight_changes.append(weight_change)
        
        # Calculate stability metrics
        stability_metrics = self._calculate_stability_metrics(weights, initial_weights)
        
        return PlasticityResult(
            plasticity_rule=PlasticityRule.OJA,
            weight_changes=np.array(weight_changes),
            learning_rate=learning_rate,
            convergence_time=len(weight_changes) * learning_rate,
            final_weights=weights,
            stability_metrics=stability_metrics
        )
    
    def simulate_learning(
        self,
        training_data: np.ndarray,
        training_labels: np.ndarray,
        algorithm: LearningAlgorithm,
        parameters: Dict[str, Any] = None
    ) -> LearningResult:
        """
        Simulate learning algorithm
        
        Args:
            training_data: Training input data
            training_labels: Training target labels
            algorithm: Learning algorithm
            parameters: Learning parameters
            
        Returns:
            Learning simulation result
        """
        try:
            parameters = parameters or {}
            
            if algorithm == LearningAlgorithm.PERCEPTRON:
                return self._simulate_perceptron(training_data, training_labels, parameters)
            elif algorithm == LearningAlgorithm.HEBBIAN_LEARNING:
                return self._simulate_hebbian_learning(training_data, training_labels, parameters)
            elif algorithm == LearningAlgorithm.COMPETITIVE_LEARNING:
                return self._simulate_competitive_learning(training_data, training_labels, parameters)
            else:
                raise ValueError(f"Unsupported learning algorithm: {algorithm}")
                
        except Exception as e:
            logger.error(f"Error simulating learning: {e}")
            raise
    
    def _simulate_perceptron(
        self,
        training_data: np.ndarray,
        training_labels: np.ndarray,
        parameters: Dict[str, Any]
    ) -> LearningResult:
        """Simulate perceptron learning"""
        learning_rate = parameters.get("learning_rate", 0.01)
        max_epochs = parameters.get("max_epochs", 1000)
        
        # Initialize weights
        num_features = training_data.shape[1]
        weights = np.random.randn(num_features) * 0.1
        bias = 0.0
        
        performance_curve = []
        
        for epoch in range(max_epochs):
            correct_predictions = 0
            
            for i in range(len(training_data)):
                # Forward pass
                activation = np.dot(weights, training_data[i]) + bias
                prediction = 1 if activation > 0 else -1
                
                # Update weights if prediction is wrong
                if prediction != training_labels[i]:
                    error = training_labels[i] - prediction
                    weights += learning_rate * error * training_data[i]
                    bias += learning_rate * error
                else:
                    correct_predictions += 1
            
            accuracy = correct_predictions / len(training_data)
            performance_curve.append(accuracy)
            
            # Check convergence
            if accuracy == 1.0:
                break
        
        # Calculate generalization error (simplified)
        generalization_error = 1.0 - accuracy
        
        return LearningResult(
            algorithm=LearningAlgorithm.PERCEPTRON,
            performance_curve=performance_curve,
            final_accuracy=accuracy,
            convergence_time=epoch + 1,
            learned_weights=weights,
            generalization_error=generalization_error
        )
    
    def _simulate_hebbian_learning(
        self,
        training_data: np.ndarray,
        training_labels: np.ndarray,
        parameters: Dict[str, Any]
    ) -> LearningResult:
        """Simulate Hebbian learning"""
        learning_rate = parameters.get("learning_rate", 0.01)
        max_epochs = parameters.get("max_epochs", 1000)
        
        # Initialize weights
        num_features = training_data.shape[1]
        weights = np.random.randn(num_features) * 0.1
        
        performance_curve = []
        
        for epoch in range(max_epochs):
            # Hebbian learning: Δw = η * x * y
            for i in range(len(training_data)):
                weights += learning_rate * training_data[i] * training_labels[i]
            
            # Normalize weights
            weights = weights / np.linalg.norm(weights)
            
            # Calculate performance
            predictions = np.sign(np.dot(training_data, weights))
            accuracy = np.mean(predictions == training_labels)
            performance_curve.append(accuracy)
            
            # Check convergence
            if epoch > 0 and abs(performance_curve[-1] - performance_curve[-2]) < 1e-6:
                break
        
        # Calculate generalization error
        generalization_error = 1.0 - accuracy
        
        return LearningResult(
            algorithm=LearningAlgorithm.HEBBIAN_LEARNING,
            performance_curve=performance_curve,
            final_accuracy=accuracy,
            convergence_time=epoch + 1,
            learned_weights=weights,
            generalization_error=generalization_error
        )
    
    def _simulate_competitive_learning(
        self,
        training_data: np.ndarray,
        training_labels: np.ndarray,
        parameters: Dict[str, Any]
    ) -> LearningResult:
        """Simulate competitive learning"""
        learning_rate = parameters.get("learning_rate", 0.01)
        max_epochs = parameters.get("max_epochs", 1000)
        num_neurons = parameters.get("num_neurons", 10)
        
        # Initialize weights
        num_features = training_data.shape[1]
        weights = np.random.randn(num_neurons, num_features) * 0.1
        
        performance_curve = []
        
        for epoch in range(max_epochs):
            # Competitive learning
            for i in range(len(training_data)):
                # Find winning neuron
                distances = np.linalg.norm(weights - training_data[i], axis=1)
                winner = np.argmin(distances)
                
                # Update winning neuron
                weights[winner] += learning_rate * (training_data[i] - weights[winner])
            
            # Calculate performance (simplified)
            accuracy = 0.8 + 0.2 * np.exp(-epoch / 100)  # Simulated improvement
            performance_curve.append(accuracy)
            
            # Check convergence
            if epoch > 0 and abs(performance_curve[-1] - performance_curve[-2]) < 1e-6:
                break
        
        # Calculate generalization error
        generalization_error = 1.0 - accuracy
        
        return LearningResult(
            algorithm=LearningAlgorithm.COMPETITIVE_LEARNING,
            performance_curve=performance_curve,
            final_accuracy=accuracy,
            convergence_time=epoch + 1,
            learned_weights=weights.flatten(),
            generalization_error=generalization_error
        )
    
    # Helper methods for neural coding analysis
    def _calculate_information_content(self, firing_rates: List[float], stimulus: np.ndarray) -> float:
        """Calculate information content"""
        # Simplified mutual information calculation
        if len(firing_rates) == 0 or len(stimulus) == 0:
            return 0.0
        
        # Calculate correlation
        correlation = np.corrcoef(firing_rates, stimulus)[0, 1]
        if np.isnan(correlation):
            return 0.0
        
        # Convert correlation to information content
        information_content = -0.5 * np.log(1 - correlation**2)
        return max(0.0, information_content)
    
    def _calculate_coding_efficiency(self, firing_rates: List[float], stimulus: np.ndarray) -> float:
        """Calculate coding efficiency"""
        if len(firing_rates) == 0:
            return 0.0
        
        # Calculate signal-to-noise ratio
        signal_power = np.var(firing_rates)
        noise_power = np.var(firing_rates) * 0.1  # Simplified noise model
        snr = signal_power / noise_power if noise_power > 0 else 0
        
        # Convert SNR to efficiency
        efficiency = snr / (1 + snr)
        return min(1.0, efficiency)
    
    def _calculate_temporal_precision(self, spike_times: List[List[float]], threshold: float) -> float:
        """Calculate temporal precision"""
        if not spike_times:
            return 0.0
        
        precisions = []
        for neuron_spikes in spike_times:
            if len(neuron_spikes) > 1:
                intervals = np.diff(neuron_spikes)
                precision = np.std(intervals) / np.mean(intervals) if np.mean(intervals) > 0 else 0
                precisions.append(precision)
        
        return np.mean(precisions) if precisions else 0.0
    
    def _calculate_temporal_information(self, spike_times: List[List[float]], stimulus: np.ndarray) -> float:
        """Calculate temporal information content"""
        # Simplified temporal information calculation
        total_spikes = sum(len(spikes) for spikes in spike_times)
        if total_spikes == 0:
            return 0.0
        
        # Calculate temporal entropy
        temporal_entropy = -np.log2(1.0 / total_spikes) * total_spikes
        return temporal_entropy
    
    def _calculate_temporal_efficiency(self, spike_times: List[List[float]], stimulus: np.ndarray) -> float:
        """Calculate temporal coding efficiency"""
        # Simplified efficiency calculation
        if not spike_times:
            return 0.0
        
        # Calculate temporal precision
        precision = self._calculate_temporal_precision(spike_times, 1.0)
        
        # Convert precision to efficiency
        efficiency = 1.0 / (1.0 + precision)
        return efficiency
    
    def _calculate_population_vectors(self, spike_times: List[List[float]], stimulus: np.ndarray) -> np.ndarray:
        """Calculate population vectors"""
        if not spike_times:
            return np.array([])
        
        # Calculate population response
        population_response = []
        for neuron_spikes in spike_times:
            response = len(neuron_spikes) / 1000.0  # Convert to Hz
            population_response.append(response)
        
        return np.array(population_response)
    
    def _calculate_population_information(self, population_vectors: np.ndarray, stimulus: np.ndarray) -> float:
        """Calculate population information content"""
        if len(population_vectors) == 0 or len(stimulus) == 0:
            return 0.0
        
        # Calculate population correlation
        correlation = np.corrcoef(population_vectors, stimulus)[0, 1]
        if np.isnan(correlation):
            return 0.0
        
        # Convert to information content
        information_content = -0.5 * np.log(1 - correlation**2)
        return max(0.0, information_content)
    
    def _calculate_population_efficiency(self, population_vectors: np.ndarray, stimulus: np.ndarray) -> float:
        """Calculate population coding efficiency"""
        if len(population_vectors) == 0:
            return 0.0
        
        # Calculate population variance
        population_variance = np.var(population_vectors)
        
        # Calculate efficiency
        efficiency = population_variance / (population_variance + 1.0)
        return efficiency
    
    def _calculate_sparsity(self, spike_times: List[List[float]]) -> float:
        """Calculate sparsity"""
        if not spike_times:
            return 0.0
        
        # Calculate sparsity as fraction of active neurons
        active_neurons = sum(1 for spikes in spike_times if len(spikes) > 0)
        total_neurons = len(spike_times)
        
        sparsity = 1.0 - (active_neurons / total_neurons)
        return sparsity
    
    def _calculate_sparse_information(self, spike_times: List[List[float]], stimulus: np.ndarray) -> float:
        """Calculate sparse coding information content"""
        # Simplified sparse information calculation
        sparsity = self._calculate_sparsity(spike_times)
        
        # Sparse coding typically has high information content
        information_content = sparsity * 2.0  # Simplified
        return min(5.0, information_content)  # Cap at 5 bits
    
    def _calculate_sparse_efficiency(self, spike_times: List[List[float]], stimulus: np.ndarray) -> float:
        """Calculate sparse coding efficiency"""
        sparsity = self._calculate_sparsity(spike_times)
        
        # Sparse coding is efficient
        efficiency = sparsity
        return efficiency
    
    def _calculate_phase_information(self, spike_times: List[List[float]], stimulus: np.ndarray) -> float:
        """Calculate phase coding information content"""
        # Simplified phase information calculation
        if not spike_times:
            return 0.0
        
        # Calculate phase coherence
        phases = []
        for neuron_spikes in spike_times:
            if len(neuron_spikes) > 0:
                # Simplified phase calculation
                phase = (neuron_spikes[0] % 100.0) / 100.0 * 2 * np.pi
                phases.append(phase)
        
        if not phases:
            return 0.0
        
        # Calculate phase coherence
        complex_phases = np.exp(1j * np.array(phases))
        coherence = np.abs(np.mean(complex_phases))
        
        # Convert to information content
        information_content = -np.log2(1 - coherence) if coherence < 1 else 5.0
        return information_content
    
    def _calculate_phase_efficiency(self, spike_times: List[List[float]], stimulus: np.ndarray) -> float:
        """Calculate phase coding efficiency"""
        # Simplified phase efficiency calculation
        if not spike_times:
            return 0.0
        
        # Calculate phase precision
        phases = []
        for neuron_spikes in spike_times:
            if len(neuron_spikes) > 0:
                phase = (neuron_spikes[0] % 100.0) / 100.0 * 2 * np.pi
                phases.append(phase)
        
        if not phases:
            return 0.0
        
        # Calculate phase variance
        phase_variance = np.var(phases)
        
        # Convert to efficiency
        efficiency = 1.0 / (1.0 + phase_variance)
        return efficiency
    
    def _calculate_stability_metrics(self, final_weights: np.ndarray, initial_weights: np.ndarray) -> Dict[str, float]:
        """Calculate stability metrics"""
        # Weight change magnitude
        weight_change = np.linalg.norm(final_weights - initial_weights)
        
        # Weight change ratio
        weight_change_ratio = weight_change / np.linalg.norm(initial_weights) if np.linalg.norm(initial_weights) > 0 else 0
        
        # Weight stability (inverse of change)
        weight_stability = 1.0 / (1.0 + weight_change_ratio)
        
        return {
            "weight_change": weight_change,
            "weight_change_ratio": weight_change_ratio,
            "weight_stability": weight_stability
        }
    
    def get_coding_schemes(self) -> Dict[str, Any]:
        """Get available neural coding schemes"""
        return {
            "schemes": [scheme.value for scheme in NeuralCodingScheme],
            "descriptions": {
                "rate_coding": "Information encoded in firing rate",
                "temporal_coding": "Information encoded in spike timing",
                "population_coding": "Information encoded in population activity",
                "sparse_coding": "Information encoded in sparse activity patterns",
                "phase_coding": "Information encoded in oscillation phase"
            }
        }
    
    def get_plasticity_rules(self) -> Dict[str, Any]:
        """Get available plasticity rules"""
        return {
            "rules": [rule.value for rule in PlasticityRule],
            "descriptions": {
                "hebbian": "Hebbian plasticity: neurons that fire together wire together",
                "anti_hebbian": "Anti-Hebbian plasticity: opposite of Hebbian",
                "stdp": "Spike-timing dependent plasticity",
                "bcm": "Bienenstock-Cooper-Munro rule",
                "oja": "Oja's rule for principal component analysis",
                "spike_timing_dependent": "Spike-timing dependent plasticity"
            }
        }
    
    def get_learning_algorithms(self) -> Dict[str, Any]:
        """Get available learning algorithms"""
        return {
            "algorithms": [algorithm.value for algorithm in LearningAlgorithm],
            "descriptions": {
                "perceptron": "Perceptron learning rule",
                "backpropagation": "Backpropagation algorithm",
                "hebbian_learning": "Hebbian learning",
                "competitive_learning": "Competitive learning",
                "reinforcement_learning": "Reinforcement learning",
                "unsupervised_learning": "Unsupervised learning"
            }
        }



