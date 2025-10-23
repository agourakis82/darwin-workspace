"""
Neural Data Analysis Service for Neuroscience Plugin

This service provides analysis of neural data including spike trains,
local field potentials, and neural network activity.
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
from sklearn.decomposition import PCA, ICA
from sklearn.cluster import KMeans
import networkx as nx

logger = logging.getLogger(__name__)

class NeuralDataType(Enum):
    """Types of neural data"""
    SPIKE_TRAIN = "spike_train"
    LOCAL_FIELD_POTENTIAL = "local_field_potential"
    ELECTROCORTICOGRAM = "electrocorticogram"
    FUNCTIONAL_MRI = "functional_mri"
    ELECTROENCEPHALOGRAM = "electroencephalogram"
    MAGNETOENCEPHALOGRAM = "magnetoencephalogram"
    CALCIUM_IMAGING = "calcium_imaging"
    MULTI_UNIT_ACTIVITY = "multi_unit_activity"

class AnalysisMethod(Enum):
    """Analysis methods"""
    SPIKE_SORTING = "spike_sorting"
    RATE_ANALYSIS = "rate_analysis"
    CORRELATION_ANALYSIS = "correlation_analysis"
    SPECTRAL_ANALYSIS = "spectral_analysis"
    COHERENCE_ANALYSIS = "coherence_analysis"
    PHASE_ANALYSIS = "phase_analysis"
    NETWORK_ANALYSIS = "network_analysis"
    DIMENSIONALITY_REDUCTION = "dimensionality_reduction"

class FrequencyBand(Enum):
    """Neural frequency bands"""
    DELTA = "delta"  # 0.5-4 Hz
    THETA = "theta"  # 4-8 Hz
    ALPHA = "alpha"  # 8-13 Hz
    BETA = "beta"    # 13-30 Hz
    GAMMA = "gamma"  # 30-100 Hz
    HIGH_GAMMA = "high_gamma"  # 100-200 Hz

@dataclass
class SpikeTrain:
    """Spike train data"""
    timestamps: List[float]
    neuron_id: str
    sampling_rate: float
    duration: float
    spike_count: int
    firing_rate: float

@dataclass
class NeuralSignal:
    """Neural signal data"""
    data: np.ndarray
    timestamps: np.ndarray
    sampling_rate: float
    channels: List[str]
    signal_type: NeuralDataType
    duration: float

@dataclass
class SpectralAnalysis:
    """Spectral analysis results"""
    frequencies: np.ndarray
    power_spectrum: np.ndarray
    phase_spectrum: np.ndarray
    coherence: np.ndarray
    frequency_bands: Dict[str, Dict[str, float]]
    dominant_frequencies: List[float]

@dataclass
class NetworkAnalysis:
    """Network analysis results"""
    connectivity_matrix: np.ndarray
    graph: nx.Graph
    centrality_measures: Dict[str, np.ndarray]
    community_structure: Dict[str, List[int]]
    small_world_properties: Dict[str, float]
    network_metrics: Dict[str, float]

@dataclass
class NeuralAnalysis:
    """Comprehensive neural analysis"""
    data_type: NeuralDataType
    analysis_methods: List[AnalysisMethod]
    spike_analysis: Optional[Dict[str, Any]] = None
    spectral_analysis: Optional[SpectralAnalysis] = None
    network_analysis: Optional[NetworkAnalysis] = None
    correlation_analysis: Optional[Dict[str, Any]] = None
    dimensionality_reduction: Optional[Dict[str, Any]] = None

class NeuralDataAnalysisService:
    """Service for neural data analysis"""
    
    def __init__(self):
        self.frequency_bands = {
            FrequencyBand.DELTA: (0.5, 4),
            FrequencyBand.THETA: (4, 8),
            FrequencyBand.ALPHA: (8, 13),
            FrequencyBand.BETA: (13, 30),
            FrequencyBand.GAMMA: (30, 100),
            FrequencyBand.HIGH_GAMMA: (100, 200)
        }
        
        # Analysis parameters
        self.default_sampling_rate = 1000.0  # Hz
        self.default_window_size = 1.0  # seconds
        self.default_overlap = 0.5  # 50% overlap
    
    def analyze_neural_data(
        self,
        data: Union[SpikeTrain, NeuralSignal],
        analysis_methods: List[AnalysisMethod],
        parameters: Dict[str, Any] = None
    ) -> NeuralAnalysis:
        """
        Analyze neural data using specified methods
        
        Args:
            data: Neural data to analyze
            analysis_methods: List of analysis methods to apply
            parameters: Analysis parameters
            
        Returns:
            Comprehensive neural analysis
        """
        try:
            parameters = parameters or {}
            
            # Initialize analysis
            analysis = NeuralAnalysis(
                data_type=data.signal_type if isinstance(data, NeuralSignal) else NeuralDataType.SPIKE_TRAIN,
                analysis_methods=analysis_methods
            )
            
            # Perform spike analysis
            if AnalysisMethod.SPIKE_SORTING in analysis_methods or AnalysisMethod.RATE_ANALYSIS in analysis_methods:
                analysis.spike_analysis = self._analyze_spike_data(data, parameters)
            
            # Perform spectral analysis
            if AnalysisMethod.SPECTRAL_ANALYSIS in analysis_methods or AnalysisMethod.COHERENCE_ANALYSIS in analysis_methods:
                analysis.spectral_analysis = self._analyze_spectral_data(data, parameters)
            
            # Perform network analysis
            if AnalysisMethod.NETWORK_ANALYSIS in analysis_methods:
                analysis.network_analysis = self._analyze_network_data(data, parameters)
            
            # Perform correlation analysis
            if AnalysisMethod.CORRELATION_ANALYSIS in analysis_methods:
                analysis.correlation_analysis = self._analyze_correlations(data, parameters)
            
            # Perform dimensionality reduction
            if AnalysisMethod.DIMENSIONALITY_REDUCTION in analysis_methods:
                analysis.dimensionality_reduction = self._analyze_dimensionality_reduction(data, parameters)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing neural data: {e}")
            raise
    
    def _analyze_spike_data(
        self,
        data: Union[SpikeTrain, NeuralSignal],
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze spike train data"""
        spike_analysis = {}
        
        if isinstance(data, SpikeTrain):
            # Analyze spike train
            spike_analysis["firing_rate"] = data.firing_rate
            spike_analysis["spike_count"] = data.spike_count
            spike_analysis["duration"] = data.duration
            
            # Calculate interspike intervals
            isis = np.diff(data.timestamps)
            spike_analysis["mean_isi"] = np.mean(isis)
            spike_analysis["std_isi"] = np.std(isis)
            spike_analysis["cv_isi"] = spike_analysis["std_isi"] / spike_analysis["mean_isi"]
            
            # Calculate firing rate over time
            window_size = parameters.get("window_size", 0.1)  # 100 ms
            time_bins = np.arange(0, data.duration, window_size)
            firing_rates = []
            
            for i in range(len(time_bins) - 1):
                start_time = time_bins[i]
                end_time = time_bins[i + 1]
                spikes_in_window = [t for t in data.timestamps if start_time <= t < end_time]
                firing_rate = len(spikes_in_window) / window_size
                firing_rates.append(firing_rate)
            
            spike_analysis["firing_rate_over_time"] = firing_rates
            spike_analysis["time_bins"] = time_bins[:-1].tolist()
            
            # Calculate burst detection
            burst_threshold = parameters.get("burst_threshold", 0.01)  # 10 ms
            bursts = self._detect_bursts(data.timestamps, burst_threshold)
            spike_analysis["bursts"] = bursts
            spike_analysis["burst_count"] = len(bursts)
            
        elif isinstance(data, NeuralSignal):
            # Extract spikes from continuous signal
            spike_threshold = parameters.get("spike_threshold", 3.0)  # 3 standard deviations
            spikes = self._extract_spikes_from_signal(data, spike_threshold)
            
            if spikes:
                spike_analysis["extracted_spikes"] = spikes
                spike_analysis["spike_count"] = len(spikes)
                spike_analysis["firing_rate"] = len(spikes) / data.duration
            else:
                spike_analysis["extracted_spikes"] = []
                spike_analysis["spike_count"] = 0
                spike_analysis["firing_rate"] = 0.0
        
        return spike_analysis
    
    def _detect_bursts(self, timestamps: List[float], threshold: float) -> List[Dict[str, Any]]:
        """Detect bursts in spike train"""
        bursts = []
        current_burst = []
        
        for i in range(len(timestamps) - 1):
            isi = timestamps[i + 1] - timestamps[i]
            
            if isi <= threshold:
                if not current_burst:
                    current_burst = [timestamps[i]]
                current_burst.append(timestamps[i + 1])
            else:
                if len(current_burst) >= 3:  # Minimum 3 spikes for a burst
                    bursts.append({
                        "start_time": current_burst[0],
                        "end_time": current_burst[-1],
                        "duration": current_burst[-1] - current_burst[0],
                        "spike_count": len(current_burst),
                        "spikes": current_burst
                    })
                current_burst = []
        
        # Check for burst at the end
        if len(current_burst) >= 3:
            bursts.append({
                "start_time": current_burst[0],
                "end_time": current_burst[-1],
                "duration": current_burst[-1] - current_burst[0],
                "spike_count": len(current_burst),
                "spikes": current_burst
            })
        
        return bursts
    
    def _extract_spikes_from_signal(
        self,
        signal: NeuralSignal,
        threshold: float
    ) -> List[float]:
        """Extract spikes from continuous signal"""
        spikes = []
        
        # Calculate threshold
        signal_std = np.std(signal.data)
        signal_mean = np.mean(signal.data)
        spike_threshold = signal_mean + threshold * signal_std
        
        # Find peaks above threshold
        peaks, _ = signal.find_peaks(signal.data, height=spike_threshold)
        
        # Convert peak indices to timestamps
        for peak in peaks:
            timestamp = signal.timestamps[peak]
            spikes.append(timestamp)
        
        return spikes
    
    def _analyze_spectral_data(
        self,
        data: Union[SpikeTrain, NeuralSignal],
        parameters: Dict[str, Any]
    ) -> SpectralAnalysis:
        """Analyze spectral properties of neural data"""
        if isinstance(data, SpikeTrain):
            # Convert spike train to continuous signal
            signal_data = self._spike_train_to_signal(data, parameters)
        else:
            signal_data = data.data
        
        # Calculate power spectral density
        frequencies, power_spectrum = signal.welch(
            signal_data,
            fs=data.sampling_rate,
            nperseg=int(data.sampling_rate * parameters.get("window_size", 1.0)),
            noverlap=int(data.sampling_rate * parameters.get("window_size", 1.0) * parameters.get("overlap", 0.5))
        )
        
        # Calculate phase spectrum
        _, phase_spectrum = signal.periodogram(signal_data, fs=data.sampling_rate)
        
        # Calculate coherence (simplified)
        coherence = np.ones_like(frequencies)  # Placeholder
        
        # Analyze frequency bands
        frequency_bands = {}
        for band_name, (low_freq, high_freq) in self.frequency_bands.items():
            band_mask = (frequencies >= low_freq) & (frequencies <= high_freq)
            band_power = np.trapz(power_spectrum[band_mask], frequencies[band_mask])
            
            frequency_bands[band_name.value] = {
                "power": band_power,
                "peak_frequency": frequencies[band_mask][np.argmax(power_spectrum[band_mask])],
                "relative_power": band_power / np.trapz(power_spectrum, frequencies)
            }
        
        # Find dominant frequencies
        dominant_frequencies = []
        for band_name, band_data in frequency_bands.items():
            if band_data["relative_power"] > 0.1:  # 10% threshold
                dominant_frequencies.append(band_data["peak_frequency"])
        
        return SpectralAnalysis(
            frequencies=frequencies,
            power_spectrum=power_spectrum,
            phase_spectrum=phase_spectrum,
            coherence=coherence,
            frequency_bands=frequency_bands,
            dominant_frequencies=dominant_frequencies
        )
    
    def _spike_train_to_signal(
        self,
        spike_train: SpikeTrain,
        parameters: Dict[str, Any]
    ) -> np.ndarray:
        """Convert spike train to continuous signal"""
        duration = spike_train.duration
        sampling_rate = spike_train.sampling_rate
        num_samples = int(duration * sampling_rate)
        
        # Create time vector
        time_vector = np.linspace(0, duration, num_samples)
        
        # Create signal
        signal_data = np.zeros(num_samples)
        
        # Add spikes
        for spike_time in spike_train.timestamps:
            spike_index = int(spike_time * sampling_rate)
            if 0 <= spike_index < num_samples:
                signal_data[spike_index] = 1.0
        
        return signal_data
    
    def _analyze_network_data(
        self,
        data: Union[SpikeTrain, NeuralSignal],
        parameters: Dict[str, Any]
    ) -> NetworkAnalysis:
        """Analyze neural network properties"""
        if isinstance(data, SpikeTrain):
            # Single neuron - create simple network
            connectivity_matrix = np.array([[0]])
            graph = nx.Graph()
            graph.add_node(0)
        else:
            # Multi-channel data - analyze connectivity
            connectivity_matrix = self._calculate_connectivity_matrix(data, parameters)
            graph = self._create_network_graph(connectivity_matrix, parameters)
        
        # Calculate centrality measures
        centrality_measures = self._calculate_centrality_measures(graph)
        
        # Detect community structure
        community_structure = self._detect_communities(graph)
        
        # Calculate small-world properties
        small_world_properties = self._calculate_small_world_properties(graph)
        
        # Calculate network metrics
        network_metrics = self._calculate_network_metrics(graph)
        
        return NetworkAnalysis(
            connectivity_matrix=connectivity_matrix,
            graph=graph,
            centrality_measures=centrality_measures,
            community_structure=community_structure,
            small_world_properties=small_world_properties,
            network_metrics=network_metrics
        )
    
    def _calculate_connectivity_matrix(
        self,
        signal: NeuralSignal,
        parameters: Dict[str, Any]
    ) -> np.ndarray:
        """Calculate connectivity matrix from neural signal"""
        num_channels = len(signal.channels)
        connectivity_matrix = np.zeros((num_channels, num_channels))
        
        # Calculate pairwise correlations
        for i in range(num_channels):
            for j in range(i + 1, num_channels):
                if signal.data.ndim > 1:
                    corr, _ = pearsonr(signal.data[i], signal.data[j])
                else:
                    corr = 1.0  # Single channel
                
                connectivity_matrix[i, j] = corr
                connectivity_matrix[j, i] = corr
        
        # Set diagonal to 1
        np.fill_diagonal(connectivity_matrix, 1.0)
        
        return connectivity_matrix
    
    def _create_network_graph(
        self,
        connectivity_matrix: np.ndarray,
        parameters: Dict[str, Any]
    ) -> nx.Graph:
        """Create network graph from connectivity matrix"""
        threshold = parameters.get("connectivity_threshold", 0.3)
        
        # Create graph
        graph = nx.Graph()
        
        # Add nodes
        num_nodes = connectivity_matrix.shape[0]
        for i in range(num_nodes):
            graph.add_node(i)
        
        # Add edges based on threshold
        for i in range(num_nodes):
            for j in range(i + 1, num_nodes):
                if abs(connectivity_matrix[i, j]) > threshold:
                    graph.add_edge(i, j, weight=connectivity_matrix[i, j])
        
        return graph
    
    def _calculate_centrality_measures(self, graph: nx.Graph) -> Dict[str, np.ndarray]:
        """Calculate centrality measures for network"""
        centrality_measures = {}
        
        if graph.number_of_nodes() > 0:
            # Degree centrality
            centrality_measures["degree"] = np.array(list(nx.degree_centrality(graph).values()))
            
            # Betweenness centrality
            centrality_measures["betweenness"] = np.array(list(nx.betweenness_centrality(graph).values()))
            
            # Closeness centrality
            centrality_measures["closeness"] = np.array(list(nx.closeness_centrality(graph).values()))
            
            # Eigenvector centrality
            try:
                centrality_measures["eigenvector"] = np.array(list(nx.eigenvector_centrality(graph).values()))
            except:
                centrality_measures["eigenvector"] = np.zeros(graph.number_of_nodes())
        else:
            centrality_measures["degree"] = np.array([])
            centrality_measures["betweenness"] = np.array([])
            centrality_measures["closeness"] = np.array([])
            centrality_measures["eigenvector"] = np.array([])
        
        return centrality_measures
    
    def _detect_communities(self, graph: nx.Graph) -> Dict[str, List[int]]:
        """Detect community structure in network"""
        if graph.number_of_nodes() == 0:
            return {"communities": []}
        
        try:
            # Use Louvain algorithm for community detection
            communities = nx.community.louvain_communities(graph)
            
            community_structure = {}
            for i, community in enumerate(communities):
                community_structure[f"community_{i}"] = list(community)
            
            return community_structure
        except:
            # Fallback: each node is its own community
            return {f"community_{i}": [i] for i in range(graph.number_of_nodes())}
    
    def _calculate_small_world_properties(self, graph: nx.Graph) -> Dict[str, float]:
        """Calculate small-world properties"""
        if graph.number_of_nodes() < 3:
            return {"clustering_coefficient": 0.0, "average_path_length": 0.0, "small_world_coefficient": 0.0}
        
        try:
            # Clustering coefficient
            clustering_coefficient = nx.average_clustering(graph)
            
            # Average path length
            if nx.is_connected(graph):
                average_path_length = nx.average_shortest_path_length(graph)
            else:
                # For disconnected graphs, calculate for largest component
                largest_cc = max(nx.connected_components(graph), key=len)
                subgraph = graph.subgraph(largest_cc)
                average_path_length = nx.average_shortest_path_length(subgraph)
            
            # Small-world coefficient (simplified)
            small_world_coefficient = clustering_coefficient / (average_path_length + 1e-10)
            
            return {
                "clustering_coefficient": clustering_coefficient,
                "average_path_length": average_path_length,
                "small_world_coefficient": small_world_coefficient
            }
        except:
            return {"clustering_coefficient": 0.0, "average_path_length": 0.0, "small_world_coefficient": 0.0}
    
    def _calculate_network_metrics(self, graph: nx.Graph) -> Dict[str, float]:
        """Calculate additional network metrics"""
        metrics = {}
        
        if graph.number_of_nodes() > 0:
            metrics["num_nodes"] = graph.number_of_nodes()
            metrics["num_edges"] = graph.number_of_edges()
            metrics["density"] = nx.density(graph)
            metrics["average_degree"] = 2 * graph.number_of_edges() / graph.number_of_nodes()
            
            # Assortativity
            try:
                metrics["assortativity"] = nx.degree_assortativity_coefficient(graph)
            except:
                metrics["assortativity"] = 0.0
            
            # Transitivity
            try:
                metrics["transitivity"] = nx.transitivity(graph)
            except:
                metrics["transitivity"] = 0.0
        else:
            metrics["num_nodes"] = 0
            metrics["num_edges"] = 0
            metrics["density"] = 0.0
            metrics["average_degree"] = 0.0
            metrics["assortativity"] = 0.0
            metrics["transitivity"] = 0.0
        
        return metrics
    
    def _analyze_correlations(
        self,
        data: Union[SpikeTrain, NeuralSignal],
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze correlations in neural data"""
        correlation_analysis = {}
        
        if isinstance(data, NeuralSignal) and data.data.ndim > 1:
            # Multi-channel data
            num_channels = data.data.shape[0]
            correlation_matrix = np.corrcoef(data.data)
            
            correlation_analysis["correlation_matrix"] = correlation_matrix.tolist()
            correlation_analysis["mean_correlation"] = np.mean(correlation_matrix[np.triu_indices_from(correlation_matrix, k=1)])
            correlation_analysis["std_correlation"] = np.std(correlation_matrix[np.triu_indices_from(correlation_matrix, k=1)])
            
            # Find highly correlated pairs
            threshold = parameters.get("correlation_threshold", 0.7)
            high_corr_pairs = []
            for i in range(num_channels):
                for j in range(i + 1, num_channels):
                    if abs(correlation_matrix[i, j]) > threshold:
                        high_corr_pairs.append({
                            "channel1": data.channels[i],
                            "channel2": data.channels[j],
                            "correlation": correlation_matrix[i, j]
                        })
            
            correlation_analysis["high_correlation_pairs"] = high_corr_pairs
            
        else:
            # Single channel or spike train
            correlation_analysis["correlation_matrix"] = [[1.0]]
            correlation_analysis["mean_correlation"] = 1.0
            correlation_analysis["std_correlation"] = 0.0
            correlation_analysis["high_correlation_pairs"] = []
        
        return correlation_analysis
    
    def _analyze_dimensionality_reduction(
        self,
        data: Union[SpikeTrain, NeuralSignal],
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Perform dimensionality reduction on neural data"""
        dimensionality_analysis = {}
        
        if isinstance(data, NeuralSignal) and data.data.ndim > 1:
            # Multi-channel data
            num_components = parameters.get("num_components", 3)
            
            # PCA
            pca = PCA(n_components=num_components)
            pca_result = pca.fit_transform(data.data.T)
            
            dimensionality_analysis["pca"] = {
                "components": pca_result.tolist(),
                "explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
                "cumulative_variance_ratio": np.cumsum(pca.explained_variance_ratio_).tolist()
            }
            
            # ICA
            try:
                ica = ICA(n_components=num_components, random_state=42)
                ica_result = ica.fit_transform(data.data.T)
                
                dimensionality_analysis["ica"] = {
                    "components": ica_result.tolist(),
                    "mixing_matrix": ica.mixing_.tolist()
                }
            except:
                dimensionality_analysis["ica"] = {"components": [], "mixing_matrix": []}
            
            # Calculate intrinsic dimensionality
            intrinsic_dim = self._calculate_intrinsic_dimensionality(data.data)
            dimensionality_analysis["intrinsic_dimensionality"] = intrinsic_dim
            
        else:
            # Single channel or spike train
            dimensionality_analysis["pca"] = {"components": [], "explained_variance_ratio": [], "cumulative_variance_ratio": []}
            dimensionality_analysis["ica"] = {"components": [], "mixing_matrix": []}
            dimensionality_analysis["intrinsic_dimensionality"] = 1
        
        return dimensionality_analysis
    
    def _calculate_intrinsic_dimensionality(self, data: np.ndarray) -> int:
        """Calculate intrinsic dimensionality of data"""
        try:
            # Use PCA to estimate intrinsic dimensionality
            pca = PCA()
            pca.fit(data.T)
            
            # Find number of components that explain 95% of variance
            cumulative_variance = np.cumsum(pca.explained_variance_ratio_)
            intrinsic_dim = np.argmax(cumulative_variance >= 0.95) + 1
            
            return min(intrinsic_dim, data.shape[0])
        except:
            return 1
    
    def create_spike_train(
        self,
        timestamps: List[float],
        neuron_id: str,
        sampling_rate: float = 1000.0
    ) -> SpikeTrain:
        """
        Create a spike train object
        
        Args:
            timestamps: List of spike timestamps
            neuron_id: Identifier for the neuron
            sampling_rate: Sampling rate in Hz
            
        Returns:
            Spike train object
        """
        duration = max(timestamps) if timestamps else 0.0
        spike_count = len(timestamps)
        firing_rate = spike_count / duration if duration > 0 else 0.0
        
        return SpikeTrain(
            timestamps=timestamps,
            neuron_id=neuron_id,
            sampling_rate=sampling_rate,
            duration=duration,
            spike_count=spike_count,
            firing_rate=firing_rate
        )
    
    def create_neural_signal(
        self,
        data: np.ndarray,
        timestamps: np.ndarray,
        sampling_rate: float,
        channels: List[str],
        signal_type: NeuralDataType
    ) -> NeuralSignal:
        """
        Create a neural signal object
        
        Args:
            data: Neural signal data
            timestamps: Time points
            sampling_rate: Sampling rate in Hz
            channels: Channel names
            signal_type: Type of neural signal
            
        Returns:
            Neural signal object
        """
        duration = timestamps[-1] - timestamps[0] if len(timestamps) > 1 else 0.0
        
        return NeuralSignal(
            data=data,
            timestamps=timestamps,
            sampling_rate=sampling_rate,
            channels=channels,
            signal_type=signal_type,
            duration=duration
        )
    
    def get_frequency_bands(self) -> Dict[str, Tuple[float, float]]:
        """Get neural frequency bands"""
        return {band.value: (low, high) for band, (low, high) in self.frequency_bands.items()}
    
    def get_analysis_methods(self) -> List[str]:
        """Get available analysis methods"""
        return [method.value for method in AnalysisMethod]
    
    def get_neural_data_types(self) -> List[str]:
        """Get available neural data types"""
        return [data_type.value for data_type in NeuralDataType]



