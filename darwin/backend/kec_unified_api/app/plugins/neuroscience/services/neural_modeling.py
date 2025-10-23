"""
Neural Modeling Service for Neuroscience Plugin

This service provides neural network modeling including spiking neural networks,
rate-based models, and neural population dynamics.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import math
from datetime import datetime
from scipy.integrate import odeint
from scipy.special import expit
import networkx as nx

logger = logging.getLogger(__name__)

class NeuronModel(Enum):
    """Types of neuron models"""
    LEAKY_INTEGRATE_AND_FIRE = "leaky_integrate_and_fire"
    HODGKIN_HUXLEY = "hodgkin_huxley"
    IZHIKEVICH = "izhikevich"
    WILSON_COWAN = "wilson_cowan"
    RATE_BASED = "rate_based"
    SPIKE_RESPONSE_MODEL = "spike_response_model"

class SynapseModel(Enum):
    """Types of synapse models"""
    DELTA_SYNAPSE = "delta_synapse"
    ALPHA_SYNAPSE = "alpha_synapse"
    EXPONENTIAL_SYNAPSE = "exponential_synapse"
    STDP_SYNAPSE = "stdp_synapse"
    PLASTIC_SYNAPSE = "plastic_synapse"

class NetworkTopology(Enum):
    """Types of network topologies"""
    RANDOM = "random"
    SMALL_WORLD = "small_world"
    SCALE_FREE = "scale_free"
    RING = "ring"
    FULLY_CONNECTED = "fully_connected"
    LAYERED = "layered"

@dataclass
class NeuronParameters:
    """Parameters for neuron models"""
    model_type: NeuronModel
    parameters: Dict[str, float]
    initial_conditions: Dict[str, float] = field(default_factory=dict)

@dataclass
class SynapseParameters:
    """Parameters for synapse models"""
    model_type: SynapseModel
    parameters: Dict[str, float]
    delay: float = 0.0
    weight: float = 1.0

@dataclass
class NetworkParameters:
    """Parameters for neural network"""
    num_neurons: int
    topology: NetworkTopology
    neuron_parameters: List[NeuronParameters]
    synapse_parameters: List[SynapseParameters]
    connectivity: np.ndarray
    external_input: Optional[np.ndarray] = None

@dataclass
class SimulationResult:
    """Result of neural network simulation"""
    time_points: np.ndarray
    neuron_states: np.ndarray
    spike_times: List[List[float]]
    network_activity: Dict[str, Any]
    simulation_parameters: NetworkParameters

class NeuralModelingService:
    """Service for neural network modeling"""
    
    def __init__(self):
        # Default neuron parameters
        self.default_neuron_parameters = {
            NeuronModel.LEAKY_INTEGRATE_AND_FIRE: {
                "tau_m": 20.0,  # Membrane time constant (ms)
                "R_m": 1.0,     # Membrane resistance (MΩ)
                "V_rest": -65.0,  # Resting potential (mV)
                "V_thresh": -50.0,  # Threshold potential (mV)
                "V_reset": -65.0,   # Reset potential (mV)
                "tau_ref": 2.0      # Refractory period (ms)
            },
            NeuronModel.IZHIKEVICH: {
                "a": 0.02,      # Recovery time constant
                "b": 0.2,       # Sensitivity of recovery variable
                "c": -65.0,     # After-spike reset value
                "d": 8.0        # After-spike reset of recovery variable
            },
            NeuronModel.WILSON_COWAN: {
                "tau_e": 10.0,  # Excitatory time constant (ms)
                "tau_i": 10.0,  # Inhibitory time constant (ms)
                "w_ee": 1.0,    # E-E connection strength
                "w_ei": 1.0,    # E-I connection strength
                "w_ie": 1.0,    # I-E connection strength
                "w_ii": 0.5     # I-I connection strength
            }
        }
        
        # Default synapse parameters
        self.default_synapse_parameters = {
            SynapseModel.DELTA_SYNAPSE: {
                "weight": 1.0,
                "delay": 1.0
            },
            SynapseModel.ALPHA_SYNAPSE: {
                "weight": 1.0,
                "delay": 1.0,
                "tau": 5.0
            },
            SynapseModel.EXPONENTIAL_SYNAPSE: {
                "weight": 1.0,
                "delay": 1.0,
                "tau": 5.0
            }
        }
    
    def simulate_neural_network(
        self,
        network_params: NetworkParameters,
        simulation_time: float = 1000.0,
        time_step: float = 0.1,
        external_input: Optional[np.ndarray] = None
    ) -> SimulationResult:
        """
        Simulate a neural network
        
        Args:
            network_params: Network parameters
            simulation_time: Simulation time in ms
            time_step: Time step in ms
            external_input: External input to the network
            
        Returns:
            Simulation result
        """
        try:
            # Create time vector
            time_points = np.arange(0, simulation_time, time_step)
            num_time_points = len(time_points)
            num_neurons = network_params.num_neurons
            
            # Initialize neuron states
            neuron_states = np.zeros((num_neurons, num_time_points))
            spike_times = [[] for _ in range(num_neurons)]
            
            # Set initial conditions
            for i, neuron_params in enumerate(network_params.neuron_parameters):
                if i < num_neurons:
                    initial_conditions = neuron_params.initial_conditions
                    if "V" in initial_conditions:
                        neuron_states[i, 0] = initial_conditions["V"]
                    else:
                        neuron_states[i, 0] = self.default_neuron_parameters[neuron_params.model_type].get("V_rest", -65.0)
            
            # Simulate network dynamics
            for t in range(1, num_time_points):
                current_time = time_points[t]
                
                # Update each neuron
                for i in range(num_neurons):
                    neuron_params = network_params.neuron_parameters[i]
                    
                    # Calculate synaptic input
                    synaptic_input = self._calculate_synaptic_input(
                        i, neuron_states, spike_times, network_params, current_time, time_step
                    )
                    
                    # Add external input
                    if external_input is not None and i < external_input.shape[0]:
                        synaptic_input += external_input[i, t]
                    
                    # Update neuron state
                    new_state = self._update_neuron_state(
                        neuron_states[i, t-1], neuron_params, synaptic_input, time_step
                    )
                    
                    # Check for spike
                    if self._check_spike(new_state, neuron_params):
                        new_state = self._reset_neuron(neuron_params)
                        spike_times[i].append(current_time)
                    
                    neuron_states[i, t] = new_state
            
            # Calculate network activity
            network_activity = self._calculate_network_activity(neuron_states, spike_times, time_points)
            
            return SimulationResult(
                time_points=time_points,
                neuron_states=neuron_states,
                spike_times=spike_times,
                network_activity=network_activity,
                simulation_parameters=network_params
            )
            
        except Exception as e:
            logger.error(f"Error simulating neural network: {e}")
            raise
    
    def _calculate_synaptic_input(
        self,
        neuron_index: int,
        neuron_states: np.ndarray,
        spike_times: List[List[float]],
        network_params: NetworkParameters,
        current_time: float,
        time_step: float
    ) -> float:
        """Calculate synaptic input to a neuron"""
        synaptic_input = 0.0
        
        for j in range(network_params.num_neurons):
            if j != neuron_index and network_params.connectivity[j, neuron_index] != 0:
                # Get synapse parameters
                synapse_params = network_params.synapse_parameters[j]
                
                # Calculate synaptic current
                if synapse_params.model_type == SynapseModel.DELTA_SYNAPSE:
                    # Delta synapse - instantaneous
                    for spike_time in spike_times[j]:
                        if abs(current_time - spike_time - synapse_params.delay) < time_step:
                            synaptic_input += synapse_params.weight * network_params.connectivity[j, neuron_index]
                
                elif synapse_params.model_type == SynapseModel.ALPHA_SYNAPSE:
                    # Alpha synapse
                    tau = synapse_params.parameters.get("tau", 5.0)
                    for spike_time in spike_times[j]:
                        if current_time > spike_time + synapse_params.delay:
                            t_syn = current_time - spike_time - synapse_params.delay
                            if t_syn > 0:
                                alpha_current = synapse_params.weight * (t_syn / tau) * np.exp(-t_syn / tau)
                                synaptic_input += alpha_current * network_params.connectivity[j, neuron_index]
                
                elif synapse_params.model_type == SynapseModel.EXPONENTIAL_SYNAPSE:
                    # Exponential synapse
                    tau = synapse_params.parameters.get("tau", 5.0)
                    for spike_time in spike_times[j]:
                        if current_time > spike_time + synapse_params.delay:
                            t_syn = current_time - spike_time - synapse_params.delay
                            if t_syn > 0:
                                exp_current = synapse_params.weight * np.exp(-t_syn / tau)
                                synaptic_input += exp_current * network_params.connectivity[j, neuron_index]
        
        return synaptic_input
    
    def _update_neuron_state(
        self,
        current_state: float,
        neuron_params: NeuronParameters,
        synaptic_input: float,
        time_step: float
    ) -> float:
        """Update neuron state based on model"""
        if neuron_params.model_type == NeuronModel.LEAKY_INTEGRATE_AND_FIRE:
            return self._update_lif_neuron(current_state, neuron_params, synaptic_input, time_step)
        elif neuron_params.model_type == NeuronModel.IZHIKEVICH:
            return self._update_izhikevich_neuron(current_state, neuron_params, synaptic_input, time_step)
        elif neuron_params.model_type == NeuronModel.WILSON_COWAN:
            return self._update_wilson_cowan_neuron(current_state, neuron_params, synaptic_input, time_step)
        else:
            return current_state
    
    def _update_lif_neuron(
        self,
        current_state: float,
        neuron_params: NeuronParameters,
        synaptic_input: float,
        time_step: float
    ) -> float:
        """Update Leaky Integrate-and-Fire neuron"""
        params = neuron_params.parameters
        tau_m = params.get("tau_m", 20.0)
        R_m = params.get("R_m", 1.0)
        V_rest = params.get("V_rest", -65.0)
        
        # LIF equation: dV/dt = (V_rest - V + R_m * I_syn) / tau_m
        dV_dt = (V_rest - current_state + R_m * synaptic_input) / tau_m
        new_state = current_state + dV_dt * time_step
        
        return new_state
    
    def _update_izhikevich_neuron(
        self,
        current_state: float,
        neuron_params: NeuronParameters,
        synaptic_input: float,
        time_step: float
    ) -> float:
        """Update Izhikevich neuron"""
        params = neuron_params.parameters
        a = params.get("a", 0.02)
        b = params.get("b", 0.2)
        c = params.get("c", -65.0)
        d = params.get("d", 8.0)
        
        # Izhikevich model: dv/dt = 0.04*v^2 + 5*v + 140 - u + I
        #                   du/dt = a*(b*v - u)
        v = current_state
        u = neuron_params.initial_conditions.get("u", 0.0)
        
        dv_dt = 0.04 * v**2 + 5 * v + 140 - u + synaptic_input
        du_dt = a * (b * v - u)
        
        new_v = v + dv_dt * time_step
        new_u = u + du_dt * time_step
        
        # Update initial conditions for next step
        neuron_params.initial_conditions["u"] = new_u
        
        return new_v
    
    def _update_wilson_cowan_neuron(
        self,
        current_state: float,
        neuron_params: NeuronParameters,
        synaptic_input: float,
        time_step: float
    ) -> float:
        """Update Wilson-Cowan neuron"""
        params = neuron_params.parameters
        tau = params.get("tau_e", 10.0)
        
        # Wilson-Cowan equation: tau * dr/dt = -r + f(w*r + I)
        r = current_state
        f_input = synaptic_input  # Simplified - should include recurrent connections
        
        # Sigmoid activation function
        f_r = expit(f_input)
        
        dr_dt = (-r + f_r) / tau
        new_state = r + dr_dt * time_step
        
        return new_state
    
    def _check_spike(self, state: float, neuron_params: NeuronParameters) -> bool:
        """Check if neuron has spiked"""
        if neuron_params.model_type == NeuronModel.LEAKY_INTEGRATE_AND_FIRE:
            threshold = neuron_params.parameters.get("V_thresh", -50.0)
            return state >= threshold
        elif neuron_params.model_type == NeuronModel.IZHIKEVICH:
            threshold = 30.0  # Izhikevich threshold
            return state >= threshold
        else:
            return False
    
    def _reset_neuron(self, neuron_params: NeuronParameters) -> float:
        """Reset neuron after spike"""
        if neuron_params.model_type == NeuronModel.LEAKY_INTEGRATE_AND_FIRE:
            return neuron_params.parameters.get("V_reset", -65.0)
        elif neuron_params.model_type == NeuronModel.IZHIKEVICH:
            c = neuron_params.parameters.get("c", -65.0)
            d = neuron_params.parameters.get("d", 8.0)
            # Reset v and update u
            neuron_params.initial_conditions["u"] += d
            return c
        else:
            return neuron_params.parameters.get("V_reset", -65.0)
    
    def _calculate_network_activity(
        self,
        neuron_states: np.ndarray,
        spike_times: List[List[float]],
        time_points: np.ndarray
    ) -> Dict[str, Any]:
        """Calculate network activity metrics"""
        num_neurons = neuron_states.shape[0]
        num_time_points = neuron_states.shape[1]
        
        # Calculate firing rates
        firing_rates = []
        for i in range(num_neurons):
            spike_count = len(spike_times[i])
            duration = time_points[-1] - time_points[0]
            firing_rate = spike_count / duration * 1000.0  # Convert to Hz
            firing_rates.append(firing_rate)
        
        # Calculate population activity
        population_activity = np.mean(neuron_states, axis=0)
        
        # Calculate synchrony
        synchrony = self._calculate_synchrony(neuron_states)
        
        # Calculate network oscillations
        oscillations = self._calculate_oscillations(population_activity, time_points)
        
        return {
            "firing_rates": firing_rates,
            "mean_firing_rate": np.mean(firing_rates),
            "std_firing_rate": np.std(firing_rates),
            "population_activity": population_activity.tolist(),
            "synchrony": synchrony,
            "oscillations": oscillations
        }
    
    def _calculate_synchrony(self, neuron_states: np.ndarray) -> float:
        """Calculate network synchrony"""
        # Calculate pairwise correlations
        correlations = []
        num_neurons = neuron_states.shape[0]
        
        for i in range(num_neurons):
            for j in range(i + 1, num_neurons):
                corr = np.corrcoef(neuron_states[i], neuron_states[j])[0, 1]
                if not np.isnan(corr):
                    correlations.append(corr)
        
        return np.mean(correlations) if correlations else 0.0
    
    def _calculate_oscillations(self, population_activity: np.ndarray, time_points: np.ndarray) -> Dict[str, Any]:
        """Calculate network oscillations"""
        # Calculate power spectral density
        from scipy import signal
        
        frequencies, power_spectrum = signal.welch(population_activity, fs=1000.0, nperseg=256)
        
        # Find dominant frequency
        dominant_freq_idx = np.argmax(power_spectrum)
        dominant_frequency = frequencies[dominant_freq_idx]
        
        # Calculate oscillation strength
        oscillation_strength = np.max(power_spectrum)
        
        return {
            "frequencies": frequencies.tolist(),
            "power_spectrum": power_spectrum.tolist(),
            "dominant_frequency": dominant_frequency,
            "oscillation_strength": oscillation_strength
        }
    
    def create_network_topology(
        self,
        num_neurons: int,
        topology: NetworkTopology,
        parameters: Dict[str, Any] = None
    ) -> np.ndarray:
        """
        Create network topology
        
        Args:
            num_neurons: Number of neurons
            topology: Network topology type
            parameters: Topology parameters
            
        Returns:
            Connectivity matrix
        """
        parameters = parameters or {}
        
        if topology == NetworkTopology.RANDOM:
            return self._create_random_topology(num_neurons, parameters)
        elif topology == NetworkTopology.SMALL_WORLD:
            return self._create_small_world_topology(num_neurons, parameters)
        elif topology == NetworkTopology.SCALE_FREE:
            return self._create_scale_free_topology(num_neurons, parameters)
        elif topology == NetworkTopology.RING:
            return self._create_ring_topology(num_neurons, parameters)
        elif topology == NetworkTopology.FULLY_CONNECTED:
            return self._create_fully_connected_topology(num_neurons, parameters)
        elif topology == NetworkTopology.LAYERED:
            return self._create_layered_topology(num_neurons, parameters)
        else:
            return np.zeros((num_neurons, num_neurons))
    
    def _create_random_topology(self, num_neurons: int, parameters: Dict[str, Any]) -> np.ndarray:
        """Create random network topology"""
        connection_probability = parameters.get("connection_probability", 0.1)
        
        connectivity = np.random.random((num_neurons, num_neurons)) < connection_probability
        np.fill_diagonal(connectivity, False)  # No self-connections
        
        return connectivity.astype(float)
    
    def _create_small_world_topology(self, num_neurons: int, parameters: Dict[str, Any]) -> np.ndarray:
        """Create small-world network topology"""
        k = parameters.get("k", 4)  # Number of nearest neighbors
        p = parameters.get("p", 0.1)  # Rewiring probability
        
        # Create ring lattice
        connectivity = np.zeros((num_neurons, num_neurons))
        for i in range(num_neurons):
            for j in range(1, k // 2 + 1):
                connectivity[i, (i + j) % num_neurons] = 1.0
                connectivity[i, (i - j) % num_neurons] = 1.0
        
        # Rewire edges
        for i in range(num_neurons):
            for j in range(i + 1, num_neurons):
                if connectivity[i, j] == 1.0 and np.random.random() < p:
                    # Rewire edge
                    connectivity[i, j] = 0.0
                    connectivity[j, i] = 0.0
                    
                    # Choose new target
                    new_target = np.random.randint(0, num_neurons)
                    while new_target == i or connectivity[i, new_target] == 1.0:
                        new_target = np.random.randint(0, num_neurons)
                    
                    connectivity[i, new_target] = 1.0
                    connectivity[new_target, i] = 1.0
        
        return connectivity
    
    def _create_scale_free_topology(self, num_neurons: int, parameters: Dict[str, Any]) -> np.ndarray:
        """Create scale-free network topology"""
        m = parameters.get("m", 3)  # Number of edges to add per new node
        
        # Start with m nodes
        connectivity = np.zeros((num_neurons, num_neurons))
        
        # Connect initial nodes
        for i in range(m):
            for j in range(i + 1, m):
                connectivity[i, j] = 1.0
                connectivity[j, i] = 1.0
        
        # Add remaining nodes
        for i in range(m, num_neurons):
            # Calculate degree distribution
            degrees = np.sum(connectivity, axis=1)
            total_degree = np.sum(degrees)
            
            if total_degree > 0:
                # Preferential attachment
                probabilities = degrees / total_degree
                targets = np.random.choice(num_neurons, size=m, replace=False, p=probabilities)
                
                for target in targets:
                    connectivity[i, target] = 1.0
                    connectivity[target, i] = 1.0
        
        return connectivity
    
    def _create_ring_topology(self, num_neurons: int, parameters: Dict[str, Any]) -> np.ndarray:
        """Create ring network topology"""
        connectivity = np.zeros((num_neurons, num_neurons))
        
        for i in range(num_neurons):
            connectivity[i, (i + 1) % num_neurons] = 1.0
            connectivity[i, (i - 1) % num_neurons] = 1.0
        
        return connectivity
    
    def _create_fully_connected_topology(self, num_neurons: int, parameters: Dict[str, Any]) -> np.ndarray:
        """Create fully connected network topology"""
        connectivity = np.ones((num_neurons, num_neurons))
        np.fill_diagonal(connectivity, 0.0)  # No self-connections
        
        return connectivity
    
    def _create_layered_topology(self, num_neurons: int, parameters: Dict[str, Any]) -> np.ndarray:
        """Create layered network topology"""
        num_layers = parameters.get("num_layers", 3)
        neurons_per_layer = num_neurons // num_layers
        
        connectivity = np.zeros((num_neurons, num_neurons))
        
        # Connect layers sequentially
        for layer in range(num_layers - 1):
            start_idx = layer * neurons_per_layer
            end_idx = (layer + 1) * neurons_per_layer
            next_start_idx = (layer + 1) * neurons_per_layer
            next_end_idx = (layer + 2) * neurons_per_layer
            
            # Connect current layer to next layer
            for i in range(start_idx, end_idx):
                for j in range(next_start_idx, next_end_idx):
                    connectivity[i, j] = 1.0
        
        return connectivity
    
    def get_neuron_models(self) -> Dict[str, Any]:
        """Get available neuron models"""
        return {
            "models": [model.value for model in NeuronModel],
            "model_descriptions": {
                "leaky_integrate_and_fire": "Leaky Integrate-and-Fire neuron model",
                "hodgkin_huxley": "Hodgkin-Huxley neuron model",
                "izhikevich": "Izhikevich neuron model",
                "wilson_cowan": "Wilson-Cowan population model",
                "rate_based": "Rate-based neuron model",
                "spike_response_model": "Spike Response Model"
            },
            "default_parameters": {
                model.value: params
                for model, params in self.default_neuron_parameters.items()
            }
        }
    
    def get_synapse_models(self) -> Dict[str, Any]:
        """Get available synapse models"""
        return {
            "models": [model.value for model in SynapseModel],
            "model_descriptions": {
                "delta_synapse": "Delta function synapse",
                "alpha_synapse": "Alpha function synapse",
                "exponential_synapse": "Exponential decay synapse",
                "stdp_synapse": "Spike-timing dependent plasticity synapse",
                "plastic_synapse": "Plastic synapse with learning"
            },
            "default_parameters": {
                model.value: params
                for model, params in self.default_synapse_parameters.items()
            }
        }
    
    def get_network_topologies(self) -> Dict[str, Any]:
        """Get available network topologies"""
        return {
            "topologies": [topology.value for topology in NetworkTopology],
            "topology_descriptions": {
                "random": "Random network with uniform connection probability",
                "small_world": "Small-world network with high clustering and short path lengths",
                "scale_free": "Scale-free network with power-law degree distribution",
                "ring": "Ring network with nearest neighbor connections",
                "fully_connected": "Fully connected network",
                "layered": "Layered network with feedforward connections"
            }
        }



