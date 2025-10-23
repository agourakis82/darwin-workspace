"""
Percolation Diameter (d_perc) Calculation

Implements BFS face-to-face connectivity test to find minimum
diameter threshold that allows percolation across the scaffold.

References:
- Ashworth et al. 2015 (Acta Biomaterialia)
- Palmroth et al. 2020 (J. R. Soc. Interface)
"""
import numpy as np
import networkx as nx
from typing import List, Tuple, Dict, Set
import logging

logger = logging.getLogger(__name__)


def calculate_d_perc(
    G: nx.Graph,
    vol_shape: Tuple[int, int, int],
    diameter_attr: str = "diameter",
    thresholds_um: List[float] = None,
    voxel_size_um: float = 10.0
) -> Dict:
    """
    Calculate percolation diameter using BFS face-to-face connectivity.
    
    Args:
        G: Pore network graph with node positions and edge diameters
        vol_shape: (Z, Y, X) shape of original volume
        diameter_attr: Edge attribute name for diameter (µm)
        thresholds_um: List of diameter thresholds to test
        voxel_size_um: Voxel size in microns
        
    Returns:
        {
            'd_perc_um': int,           # Percolation diameter
            'percolates_at': List[int], # All percolating thresholds
            'largest_cluster_size': int,
            'largest_cluster_pct': float,
            'method': 'bfs_face_to_face',
            'axes_tested': List[str],
            'thresholds_tested': List[float]
        }
    """
    if thresholds_um is None:
        thresholds_um = [50, 75, 100, 125, 150, 200, 250, 300]
    
    Z, Y, X = vol_shape
    
    def get_face_nodes(axis: str) -> Tuple[Set, Set]:
        """Get nodes near opposite faces along axis."""
        positions = nx.get_node_attributes(G, "position")
        
        if not positions:
            # Fallback: use node indices (split in half)
            all_nodes = list(G.nodes())
            mid = len(all_nodes) // 2
            logger.warning("No node positions found, using index-based split")
            return set(all_nodes[:mid]), set(all_nodes[mid:])
        
        # Define faces (10% margins on each side)
        if axis == "z":
            threshold_low = Z * 0.1
            threshold_high = Z * 0.9
            face_0 = {n for n, pos in positions.items() if pos[0] < threshold_low}
            face_1 = {n for n, pos in positions.items() if pos[0] > threshold_high}
        elif axis == "y":
            threshold_low = Y * 0.1
            threshold_high = Y * 0.9
            face_0 = {n for n, pos in positions.items() if pos[1] < threshold_low}
            face_1 = {n for n, pos in positions.items() if pos[1] > threshold_high}
        else:  # x
            threshold_low = X * 0.1
            threshold_high = X * 0.9
            face_0 = {n for n, pos in positions.items() if pos[2] < threshold_low}
            face_1 = {n for n, pos in positions.items() if pos[2] > threshold_high}
        
        return face_0, face_1
    
    def has_percolation(d_min: float, axes: List[str] = None) -> Tuple[bool, str]:
        """
        Check if network percolates with min diameter d_min.
        
        Returns:
            (percolates, axis_success)
        """
        if axes is None:
            axes = ["z", "y", "x"]
        
        # Create subgraph with edges >= d_min
        edges_valid = [
            (u, v) for u, v, data in G.edges(data=True)
            if data.get(diameter_attr, 0) >= d_min
        ]
        
        if not edges_valid:
            return False, "none"
        
        G_filtered = G.edge_subgraph(edges_valid).copy()
        
        # Check connectivity between opposite faces (try all 3 axes)
        for axis in axes:
            face_0, face_1 = get_face_nodes(axis)
            
            if not face_0 or not face_1:
                logger.warning(f"Empty faces for axis {axis}, skipping")
                continue
            
            # BFS from face_0 to face_1
            for start_node in face_0:
                if start_node not in G_filtered:
                    continue
                
                try:
                    # Check reachability
                    reachable = set(nx.single_source_shortest_path_length(
                        G_filtered, start_node
                    ).keys())
                    
                    if reachable & face_1:
                        return True, axis
                        
                except nx.NodeNotFound:
                    continue
        
        return False, "none"
    
    # Find percolation diameter
    percolates_at = []
    d_perc = -1
    percolating_axis = "none"
    axes_tested = ["z", "y", "x"]
    
    for d in sorted(thresholds_um):
        percolates, axis = has_percolation(d, axes_tested)
        
        if percolates:
            percolates_at.append(d)
            if d_perc == -1:
                d_perc = d
                percolating_axis = axis
    
    # Calculate largest cluster size at d_perc
    if d_perc > 0:
        edges_valid = [
            (u, v) for u, v, data in G.edges(data=True)
            if data.get(diameter_attr, 0) >= d_perc
        ]
        G_filtered = G.edge_subgraph(edges_valid).copy()
        
        if G_filtered.number_of_nodes() > 0:
            largest_cluster = max(nx.connected_components(G_filtered), key=len)
            largest_size = len(largest_cluster)
            largest_pct = (largest_size / G.number_of_nodes()) * 100
        else:
            largest_size = 0
            largest_pct = 0.0
    else:
        largest_size = 0
        largest_pct = 0.0
    
    logger.info(
        f"Percolation: d_perc={d_perc}µm (axis={percolating_axis}), "
        f"largest_cluster={largest_size} ({largest_pct:.1f}%)"
    )
    
    return {
        "d_perc_um": d_perc,
        "percolates_at": percolates_at,
        "percolating_axis": percolating_axis,
        "largest_cluster_size": largest_size,
        "largest_cluster_pct": round(largest_pct, 2),
        "method": "bfs_face_to_face",
        "axes_tested": axes_tested,
        "thresholds_tested": thresholds_um
    }


def calculate_bottleneck_stats(
    G: nx.Graph,
    diameter_attr: str = "diameter",
    percentiles: List[float] = None
) -> Dict:
    """
    Calculate bottleneck statistics from edge diameters.
    
    Args:
        G: Pore network graph
        diameter_attr: Edge attribute name for diameter
        percentiles: Percentiles to calculate (default: [5, 10, 25, 50, 75, 90, 95])
        
    Returns:
        {
            'min_um': float,
            'max_um': float,
            'mean_um': float,
            'median_um': float,
            'p05_um': float,  # 5th percentile (worst bottlenecks)
            'p25_um': float,
            'p75_um': float,
            'p95_um': float,
            'n_edges': int
        }
    """
    if percentiles is None:
        percentiles = [5, 10, 25, 50, 75, 90, 95]
    
    diameters = [
        data.get(diameter_attr, 0)
        for u, v, data in G.edges(data=True)
    ]
    
    if not diameters:
        return {
            'min_um': 0,
            'max_um': 0,
            'mean_um': 0,
            'median_um': 0,
            'n_edges': 0
        }
    
    diameters_arr = np.array(diameters)
    
    stats = {
        'min_um': float(np.min(diameters_arr)),
        'max_um': float(np.max(diameters_arr)),
        'mean_um': float(np.mean(diameters_arr)),
        'median_um': float(np.median(diameters_arr)),
        'n_edges': len(diameters)
    }
    
    # Calculate percentiles
    for p in percentiles:
        stats[f'p{int(p):02d}_um'] = float(np.percentile(diameters_arr, p))
    
    return stats

