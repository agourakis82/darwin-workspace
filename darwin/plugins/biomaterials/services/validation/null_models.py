"""
Null Models for KEC Validation

Implements:
- Maslov-Sneppen double-edge swap (degree-preserving randomization)
- Bootstrap resampling
- Statistical significance testing

References:
- Maslov & Sneppen 2002 (Science)
- Humphries & Gurney 2008 (PLoS ONE)
"""
import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


def maslov_sneppen_null(
    G: nx.Graph,
    n_swaps: Optional[int] = None,
    preserve_weights: bool = True,
    preserve_connectivity: bool = True,
    seed: Optional[int] = None,
    max_tries_per_swap: int = 100
) -> nx.Graph:
    """
    Generate degree-preserving randomized graph via Maslov-Sneppen algorithm.
    
    Uses double-edge swap: (u-v, x-y) → (u-y, x-v) while preserving degree sequence.
    
    Args:
        G: Input graph
        n_swaps: Number of swaps (default: 10 * num_edges)
        preserve_weights: If True, randomize edge positions but keep weight distribution
        preserve_connectivity: If True, only accept swaps that maintain connectivity
        seed: Random seed for reproducibility
        max_tries_per_swap: Max attempts per swap before giving up
        
    Returns:
        Randomized graph with same degree sequence
        
    References:
        Maslov & Sneppen (2002) "Specificity and stability in topology of protein networks"
    """
    if seed is not None:
        np.random.seed(seed)
    
    G_null = G.copy()
    
    if n_swaps is None:
        n_swaps = 10 * G.number_of_edges()
    
    # Extract weights if preserving
    if preserve_weights:
        weights = [data.get('weight', 1.0) for u, v, data in G.edges(data=True)]
        weight_pool = list(weights)
        np.random.shuffle(weight_pool)
    
    successful_swaps = 0
    attempts = 0
    max_total_attempts = n_swaps * max_tries_per_swap
    
    while successful_swaps < n_swaps and attempts < max_total_attempts:
        attempts += 1
        
        # Select two random edges
        edges = list(G_null.edges())
        if len(edges) < 2:
            break
        
        idx1, idx2 = np.random.choice(len(edges), size=2, replace=False)
        u, v = edges[idx1]
        x, y = edges[idx2]
        
        # Check if swap is valid (no duplicate edges, no self-loops)
        if len({u, v, x, y}) != 4:  # All nodes must be distinct
            continue
        
        if G_null.has_edge(u, y) or G_null.has_edge(x, v):
            continue
        
        # Store original weights
        if preserve_weights:
            w_uv = G_null[u][v].get('weight', 1.0)
            w_xy = G_null[x][y].get('weight', 1.0)
        
        # Perform swap
        G_null.remove_edge(u, v)
        G_null.remove_edge(x, y)
        G_null.add_edge(u, y)
        G_null.add_edge(x, v)
        
        # Check connectivity if required
        if preserve_connectivity and not nx.is_connected(G_null):
            # Undo swap
            G_null.remove_edge(u, y)
            G_null.remove_edge(x, v)
            G_null.add_edge(u, v)
            G_null.add_edge(x, y)
            continue
        
        # Restore weights
        if preserve_weights:
            G_null[u][y]['weight'] = w_uv
            G_null[x][v]['weight'] = w_xy
        
        successful_swaps += 1
    
    if successful_swaps < n_swaps * 0.5:
        logger.warning(
            f"Maslov-Sneppen: only {successful_swaps}/{n_swaps} swaps successful "
            f"after {attempts} attempts"
        )
    else:
        logger.info(f"Maslov-Sneppen: {successful_swaps} swaps completed")
    
    return G_null


def generate_null_ensemble(
    G: nx.Graph,
    n_nulls: int = 50,
    preserve_weights: bool = True,
    preserve_connectivity: bool = True,
    seed: Optional[int] = None
) -> List[nx.Graph]:
    """
    Generate ensemble of null graphs via Maslov-Sneppen.
    
    Args:
        G: Input graph
        n_nulls: Number of null graphs to generate
        preserve_weights: Preserve weight distribution
        preserve_connectivity: Ensure graph stays connected
        seed: Random seed
        
    Returns:
        List of null graphs
    """
    nulls = []
    
    for i in range(n_nulls):
        null_seed = None if seed is None else seed + i
        G_null = maslov_sneppen_null(
            G,
            preserve_weights=preserve_weights,
            preserve_connectivity=preserve_connectivity,
            seed=null_seed
        )
        nulls.append(G_null)
    
    logger.info(f"Generated {len(nulls)} null graphs")
    return nulls


def bootstrap_metric(
    G: nx.Graph,
    metric_func,
    n_bootstrap: int = 200,
    sample_frac: float = 0.8,
    seed: Optional[int] = None,
    ci: List[float] = None
) -> Dict:
    """
    Bootstrap confidence intervals for a graph metric.
    
    Args:
        G: Input graph
        metric_func: Function that takes a graph and returns a metric value
        n_bootstrap: Number of bootstrap samples
        sample_frac: Fraction of nodes to sample (default: 80%)
        seed: Random seed
        ci: Confidence intervals to compute (default: [0.05, 0.95] = 90% CI)
        
    Returns:
        {
            'mean': float,
            'std': float,
            'ci_low': float,
            'ci_high': float,
            'samples': List[float]
        }
    """
    if ci is None:
        ci = [0.05, 0.95]
    
    if seed is not None:
        np.random.seed(seed)
    
    nodes = list(G.nodes())
    n_sample = max(int(len(nodes) * sample_frac), 10)  # At least 10 nodes
    
    metric_values = []
    
    for i in range(n_bootstrap):
        # Sample nodes with replacement
        sampled_nodes = np.random.choice(nodes, size=n_sample, replace=True)
        
        # Create subgraph
        G_sub = G.subgraph(sampled_nodes).copy()
        
        # Skip if disconnected
        if not nx.is_connected(G_sub):
            # Take largest component
            largest_cc = max(nx.connected_components(G_sub), key=len)
            G_sub = G_sub.subgraph(largest_cc).copy()
        
        # Calculate metric
        try:
            value = metric_func(G_sub)
            metric_values.append(value)
        except Exception as e:
            logger.warning(f"Bootstrap sample {i} failed: {e}")
            continue
    
    if not metric_values:
        logger.error("All bootstrap samples failed")
        return {
            'mean': 0,
            'std': 0,
            'ci_low': 0,
            'ci_high': 0,
            'samples': []
        }
    
    metric_arr = np.array(metric_values)
    
    return {
        'mean': float(np.mean(metric_arr)),
        'std': float(np.std(metric_arr)),
        'ci_low': float(np.percentile(metric_arr, ci[0] * 100)),
        'ci_high': float(np.percentile(metric_arr, ci[1] * 100)),
        'n_samples': len(metric_values),
        'samples': metric_values
    }


def z_score_vs_null(
    metric_real: float,
    metrics_null: List[float]
) -> Dict:
    """
    Calculate z-score and p-value of real metric vs null distribution.
    
    Args:
        metric_real: Metric value from real graph
        metrics_null: Metric values from null ensemble
        
    Returns:
        {
            'z_score': float,
            'p_value': float,  # Two-tailed
            'mean_null': float,
            'std_null': float,
            'significant': bool  # p < 0.05
        }
    """
    metrics_arr = np.array(metrics_null)
    
    mean_null = np.mean(metrics_arr)
    std_null = np.std(metrics_arr)
    
    if std_null == 0:
        logger.warning("Null std = 0, cannot compute z-score")
        return {
            'z_score': 0,
            'p_value': 1.0,
            'mean_null': mean_null,
            'std_null': 0,
            'significant': False
        }
    
    z_score = (metric_real - mean_null) / std_null
    
    # Two-tailed p-value (normal approximation)
    from scipy.stats import norm
    p_value = 2 * (1 - norm.cdf(abs(z_score)))
    
    return {
        'z_score': float(z_score),
        'p_value': float(p_value),
        'mean_null': float(mean_null),
        'std_null': float(std_null),
        'significant': p_value < 0.05
    }


def validate_kec_vs_nulls(
    G: nx.Graph,
    kec_metrics: Dict,
    n_nulls: int = 50,
    seed: Optional[int] = None
) -> Dict:
    """
    Validate KEC metrics against Maslov-Sneppen null ensemble.
    
    Args:
        G: Input graph
        kec_metrics: KEC metrics from real graph
        n_nulls: Number of null graphs
        seed: Random seed
        
    Returns:
        {
            'H_vN': {'z_score': ..., 'p_value': ..., 'significant': ...},
            'sigma': {...},
            'swp': {...},
            ...
        }
    """
    # Generate null ensemble
    nulls = generate_null_ensemble(
        G,
        n_nulls=n_nulls,
        preserve_weights=True,
        preserve_connectivity=True,
        seed=seed
    )
    
    # Import KEC calculator
    from ..kec_metrics import calculate_kec_metrics
    
    # Calculate metrics on nulls
    null_metrics = []
    for G_null in nulls:
        try:
            kec_null = calculate_kec_metrics(G_null, include_ollivier_ricci=False)
            null_metrics.append(kec_null)
        except Exception as e:
            logger.warning(f"Failed to calculate KEC on null graph: {e}")
            continue
    
    if not null_metrics:
        logger.error("All null metric calculations failed")
        return {}
    
    # Extract metric values
    results = {}
    
    # H_vN (entropy)
    H_vN_real = kec_metrics.get('entropy', {}).get('H_spectral', 0)
    H_vN_nulls = [m.get('entropy', {}).get('H_spectral', 0) for m in null_metrics]
    results['H_vN'] = z_score_vs_null(H_vN_real, H_vN_nulls)
    
    # Sigma (small-world)
    sigma_real = kec_metrics.get('coherence', {}).get('sigma', 0)
    sigma_nulls = [m.get('coherence', {}).get('sigma', 0) for m in null_metrics]
    results['sigma'] = z_score_vs_null(sigma_real, sigma_nulls)
    
    # SWP (small-world propensity)
    swp_real = kec_metrics.get('coherence', {}).get('swp', 0)
    swp_nulls = [m.get('coherence', {}).get('swp', 0) for m in null_metrics]
    results['swp'] = z_score_vs_null(swp_real, swp_nulls)
    
    # Forman curvature mean
    forman_real = kec_metrics.get('curvature', {}).get('forman_stats', {}).get('mean', 0)
    forman_nulls = [
        m.get('curvature', {}).get('forman_stats', {}).get('mean', 0)
        for m in null_metrics
    ]
    results['forman_mean'] = z_score_vs_null(forman_real, forman_nulls)
    
    logger.info(f"KEC validation vs {len(null_metrics)} nulls complete")
    
    return results

