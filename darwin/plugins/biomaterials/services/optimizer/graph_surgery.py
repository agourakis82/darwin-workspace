"""
Graph Surgery - Apply geometric corrections to pore network

Implements graph-level modifications that translate to volumetric changes:
- Remove bottlenecks
- Increase throat diameters
- Add bypass connections
- Merge pores
"""
import networkx as nx
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


def perform_graph_surgery(
    G: nx.Graph,
    binary_vol: np.ndarray,
    problems: List[Dict],
    suggestions: List[Dict],
    output_dir: Path,
    voxel_size_um: float = 10.0
) -> Tuple[nx.Graph, Optional[Path], Dict]:
    """
    Apply geometric corrections to graph.
    
    Args:
        G: Original pore network graph
        binary_vol: Binary volume (for STL generation)
        problems: List of detected problems
        suggestions: List of optimization suggestions
        output_dir: Directory to save outputs
        voxel_size_um: Voxel size in microns
        
    Returns:
        (G_optimized, stl_path, improvements_dict)
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    G_opt = G.copy()
    
    # Track metrics before
    metrics_before = _compute_metrics(G)
    
    # Apply corrections
    modifications_log = []
    
    for sug in suggestions:
        action = sug.get('action', '')
        priority = sug.get('priority', 'medium')
        
        # Only apply high/critical priority automatically
        if priority not in ['critical', 'high']:
            continue
        
        try:
            if 'increase_diameter' in action.lower():
                _apply_increase_diameter(G_opt, sug, modifications_log)
            
            elif 'add_bypass' in action.lower():
                _apply_add_bypass(G_opt, sug, modifications_log)
            
            elif 'add_connections' in action.lower():
                _apply_add_connections(G_opt, modifications_log)
            
            elif 'connect_components' in action.lower():
                _apply_connect_components(G_opt, modifications_log)
            
            elif 'increase_min_throat' in action.lower():
                _apply_increase_min_throat(G_opt, sug, modifications_log)
            
            # Other actions are geometric hints, not graph operations
        
        except Exception as e:
            logger.warning(f"Failed to apply {action}: {e}")
    
    # Track metrics after
    metrics_after = _compute_metrics(G_opt)
    
    # Calculate improvements
    improvements = _calculate_improvements(metrics_before, metrics_after)
    improvements['modifications'] = modifications_log
    
    # Generate optimized STL (optional, requires reconstruction_3d)
    stl_path = None
    try:
        from ..reconstruction_3d import graph_to_stl
        stl_path = output_dir / "optimized_scaffold.stl"
        graph_to_stl(G_opt, binary_vol, stl_path, voxel_size_um)
        logger.info(f"Optimized STL saved: {stl_path}")
    except Exception as e:
        logger.warning(f"STL generation failed: {e}")
    
    logger.info(
        f"Graph surgery complete: {len(modifications_log)} modifications, "
        f"{improvements.get('num_edges_delta', 0):+d} edges"
    )
    
    return G_opt, stl_path, improvements


def _compute_metrics(G: nx.Graph) -> Dict:
    """Compute key metrics for comparison"""
    try:
        # Basic metrics
        metrics = {
            'num_nodes': G.number_of_nodes(),
            'num_edges': G.number_of_edges(),
            'avg_degree': sum(dict(G.degree()).values()) / G.number_of_nodes() if G.number_of_nodes() > 0 else 0,
            'density': nx.density(G)
        }
        
        # Connectivity
        if G.number_of_nodes() > 0:
            if nx.is_connected(G):
                metrics['num_components'] = 1
                metrics['diameter'] = nx.diameter(G)
                metrics['avg_path_length'] = nx.average_shortest_path_length(G)
            else:
                components = list(nx.connected_components(G))
                metrics['num_components'] = len(components)
                metrics['largest_component_size'] = len(max(components, key=len))
        
        # Throat diameters
        diameters = [data.get('diameter_um', 0) for u, v, data in G.edges(data=True) if 'diameter_um' in data]
        if diameters:
            metrics['avg_throat_diameter_um'] = np.mean(diameters)
            metrics['min_throat_diameter_um'] = np.min(diameters)
            metrics['max_throat_diameter_um'] = np.max(diameters)
        
        return metrics
    
    except Exception as e:
        logger.warning(f"Metric computation failed: {e}")
        return {'num_nodes': G.number_of_nodes(), 'num_edges': G.number_of_edges()}


def _apply_increase_diameter(G: nx.Graph, sug: Dict, log: List):
    """Increase diameter of a specific throat"""
    edge = sug.get('target_edge')
    new_diameter = sug.get('to_value', 55)
    
    if edge and G.has_edge(*edge):
        old_diameter = G.edges[edge].get('diameter_um', 0)
        G.edges[edge]['diameter_um'] = new_diameter
        
        log.append({
            'action': 'increase_diameter',
            'edge': edge,
            'from': old_diameter,
            'to': new_diameter
        })
        logger.debug(f"Increased diameter of edge {edge} from {old_diameter} to {new_diameter} μm")


def _apply_add_bypass(G: nx.Graph, sug: Dict, log: List):
    """Add bypass connection around bottleneck"""
    edge = sug.get('target_edge')
    
    if edge and G.has_edge(*edge):
        u, v = edge
        
        # Find neighbors
        neighbors_u = set(G.neighbors(u))
        neighbors_v = set(G.neighbors(v))
        
        # Try to add shortcut
        added = 0
        for nu in neighbors_u:
            if nu != v and nu not in neighbors_v:
                # Add edge from nu to a neighbor of v
                for nv in neighbors_v:
                    if nv != u and not G.has_edge(nu, nv):
                        G.add_edge(nu, nv, diameter_um=50, length_um=100, bypass=True)
                        added += 1
                        log.append({
                            'action': 'add_bypass',
                            'around': edge,
                            'new_edge': (nu, nv)
                        })
                        break
            if added > 0:
                break
        
        if added > 0:
            logger.debug(f"Added {added} bypass connection(s) around edge {edge}")


def _apply_add_connections(G: nx.Graph, log: List, n_connections: int = 5):
    """Add random connections to increase entropy"""
    nodes = list(G.nodes())
    
    if len(nodes) < 2:
        return
    
    added = 0
    max_attempts = n_connections * 10
    
    for _ in range(max_attempts):
        if added >= n_connections:
            break
        
        u, v = np.random.choice(nodes, size=2, replace=False)
        
        # Check if already connected or too close
        if not G.has_edge(u, v):
            try:
                path_length = nx.shortest_path_length(G, u, v)
                # Only add if path is long (creates shortcut)
                if path_length > 3:
                    G.add_edge(u, v, diameter_um=50, length_um=150, shortcut=True)
                    added += 1
                    log.append({
                        'action': 'add_connection',
                        'edge': (u, v),
                        'path_length_before': path_length
                    })
            except nx.NetworkXNoPath:
                # Connect different components
                G.add_edge(u, v, diameter_um=50, length_um=150, bridge=True)
                added += 1
                log.append({
                    'action': 'add_connection',
                    'edge': (u, v),
                    'type': 'bridge'
                })
    
    if added > 0:
        logger.debug(f"Added {added} shortcut connections")


def _apply_connect_components(G: nx.Graph, log: List):
    """Connect disconnected components"""
    if nx.is_connected(G):
        logger.debug("Graph already connected")
        return
    
    components = list(nx.connected_components(G))
    
    if len(components) < 2:
        return
    
    # Sort by size (largest first)
    components = sorted(components, key=len, reverse=True)
    
    # Connect each component to the main one
    main_component = components[0]
    
    for comp in components[1:]:
        # Find closest pair of nodes
        min_dist = float('inf')
        best_pair = None
        
        # Sample to avoid O(n²)
        main_sample = list(main_component)[:min(50, len(main_component))]
        comp_sample = list(comp)[:min(50, len(comp))]
        
        for u in main_sample:
            u_coords = G.nodes[u].get('coords')
            if u_coords is None:
                continue
            
            for v in comp_sample:
                v_coords = G.nodes[v].get('coords')
                if v_coords is None:
                    continue
                
                dist = np.linalg.norm(np.array(u_coords) - np.array(v_coords))
                if dist < min_dist:
                    min_dist = dist
                    best_pair = (u, v)
        
        if best_pair:
            G.add_edge(*best_pair, diameter_um=50, length_um=min_dist, component_bridge=True)
            log.append({
                'action': 'connect_components',
                'edge': best_pair,
                'distance': min_dist
            })
            logger.debug(f"Connected components via edge {best_pair}")


def _apply_increase_min_throat(G: nx.Graph, sug: Dict, log: List):
    """Increase all throats below minimum threshold"""
    target = sug.get('to_value', 50)
    
    modified = 0
    for u, v, data in G.edges(data=True):
        current_diameter = data.get('diameter_um', 0)
        
        if current_diameter < target:
            data['diameter_um'] = target
            modified += 1
    
    if modified > 0:
        log.append({
            'action': 'increase_min_throat',
            'num_modified': modified,
            'new_min': target
        })
        logger.debug(f"Increased {modified} throats to minimum {target} μm")


def _calculate_improvements(before: Dict, after: Dict) -> Dict:
    """Calculate improvements"""
    improvements = {}
    
    for key in before.keys():
        if key in after and isinstance(before[key], (int, float)):
            delta = after[key] - before[key]
            improvements[f'{key}_before'] = before[key]
            improvements[f'{key}_after'] = after[key]
            improvements[f'{key}_delta'] = delta
    
    return improvements

