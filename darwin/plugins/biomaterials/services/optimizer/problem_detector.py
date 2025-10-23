"""
Problem Detector - Identify structural issues in scaffolds

Detects problems by comparing metrics against tissue-specific targets
defined in config/kec_targets.yaml
"""
import networkx as nx
import yaml
from pathlib import Path
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


def detect_problems(
    G: nx.Graph,
    kec: Dict,
    morph: Dict,
    mech: Dict,
    biocompat: Dict,
    target_tissue: str = "bone"
) -> List[Dict[str, Any]]:
    """
    Detect structural problems by comparing against tissue-specific targets.
    
    Args:
        G: Pore network graph
        kec: KEC metrics dict
        morph: Morphometry dict
        mech: Mechanical properties dict
        biocompat: Biocompatibility dict
        target_tissue: Target tissue type (bone/cartilage/skin/vascular/nerve)
        
    Returns:
        [
            {
                'type': 'bottleneck',
                'severity': 'high',  # high/medium/low
                'location': {'edge': (123, 456)},
                'metric': 'forman_curvature',
                'value': -4.2,
                'threshold': -2.0,
                'impact': 'Blocks vascularization'
            },
            ...
        ]
    """
    problems = []
    
    # Load targets
    targets = _load_targets(target_tissue)
    
    # 1. Bottlenecks (extreme negative curvature)
    bottleneck_problems = _check_bottlenecks(G, kec, targets)
    problems.extend(bottleneck_problems)
    
    # 2. Porosity issues
    porosity_problems = _check_porosity(morph, targets)
    problems.extend(porosity_problems)
    
    # 3. Pore size issues
    pore_size_problems = _check_pore_size(morph, targets)
    problems.extend(pore_size_problems)
    
    # 4. Low entropy (limited pathways)
    entropy_problems = _check_entropy(kec, targets)
    problems.extend(entropy_problems)
    
    # 5. Low coherence (fragmentation)
    coherence_problems = _check_coherence(kec, targets)
    problems.extend(coherence_problems)
    
    # 6. Mechanical weakness
    mechanical_problems = _check_mechanical(mech, targets)
    problems.extend(mechanical_problems)
    
    # 7. Percolation issues
    percolation_problems = _check_percolation(morph, targets)
    problems.extend(percolation_problems)
    
    # 8. Anisotropy issues
    anisotropy_problems = _check_anisotropy(morph, target_tissue)
    problems.extend(anisotropy_problems)
    
    logger.info(f"Detected {len(problems)} problems for {target_tissue} scaffold")
    
    return problems


def _load_targets(target_tissue: str) -> Dict:
    """Load tissue-specific targets from kec_targets.yaml"""
    targets_path = Path(__file__).parents[2] / "config" / "kec_targets.yaml"
    
    with open(targets_path, 'r') as f:
        all_targets = yaml.safe_load(f)
    
    return all_targets.get(target_tissue, all_targets.get('default', {}))


def _check_bottlenecks(G: nx.Graph, kec: Dict, targets: Dict) -> List[Dict]:
    """Detect bottleneck edges with extreme negative curvature"""
    problems = []
    
    if 'curvature' not in kec:
        return problems
    
    forman_max_neg = targets.get('forman_max_negative', -2.0)
    
    # Check Forman curvature
    forman_stats = kec.get('curvature', {}).get('forman_stats', {})
    
    # Find edges with extreme negative curvature
    for u, v, data in G.edges(data=True):
        curv = data.get('forman_curvature', 0)
        
        if curv < forman_max_neg:
            severity = 'high' if curv < forman_max_neg * 1.5 else 'medium'
            
            problems.append({
                'type': 'bottleneck',
                'severity': severity,
                'location': {'edge': (u, v)},
                'metric': 'forman_curvature',
                'value': float(curv),
                'threshold': forman_max_neg,
                'impact': 'Critical bridge - impedes vascularization and cell migration',
                'recommendation': f'Widen throat or add bypass connections'
            })
    
    return problems


def _check_porosity(morph: Dict, targets: Dict) -> List[Dict]:
    """Check if porosity is within target range"""
    problems = []
    
    porosity = morph.get('porosity', 0)
    porosity_pct = porosity * 100
    
    p_min, p_max = targets.get('porosity_range_pct', [60, 90])
    
    if porosity_pct < p_min:
        severity = 'high' if porosity_pct < p_min * 0.8 else 'medium'
        
        problems.append({
            'type': 'low_porosity',
            'severity': severity,
            'value': porosity_pct,
            'target_range': (p_min, p_max),
            'impact': 'Insufficient space for cell infiltration and nutrient diffusion',
            'recommendation': f'Increase porosity to {p_min}%-{p_max}% range'
        })
    
    elif porosity_pct > p_max:
        problems.append({
            'type': 'high_porosity',
            'severity': 'medium',
            'value': porosity_pct,
            'target_range': (p_min, p_max),
            'impact': 'Mechanical weakness - scaffold may collapse under load',
            'recommendation': f'Reduce porosity to {p_min}%-{p_max}% range or increase strut thickness'
        })
    
    return problems


def _check_pore_size(morph: Dict, targets: Dict) -> List[Dict]:
    """Check if pore size is appropriate for tissue"""
    problems = []
    
    pore_size = morph.get('pore_size_distribution', {}).get('mean_um', 0)
    
    if pore_size == 0:
        # Try alternative key
        pore_size = morph.get('avg_pore_diameter_um', 0)
    
    ps_min, ps_max = targets.get('pore_size_um', [100, 400])
    
    if pore_size < ps_min:
        problems.append({
            'type': 'small_pores',
            'severity': 'high',
            'value': pore_size,
            'target_range': (ps_min, ps_max),
            'impact': f'Pores too small - cells ({ps_min}μm+) cannot penetrate',
            'recommendation': f'Increase pore size to {ps_min}-{ps_max}μm range'
        })
    
    elif pore_size > ps_max:
        problems.append({
            'type': 'large_pores',
            'severity': 'medium',
            'value': pore_size,
            'target_range': (ps_min, ps_max),
            'impact': 'Pores too large - reduced surface area for cell adhesion',
            'recommendation': f'Reduce pore size to {ps_min}-{ps_max}μm range'
        })
    
    return problems


def _check_entropy(kec: Dict, targets: Dict) -> List[Dict]:
    """Check if entropy is sufficient"""
    problems = []
    
    H = kec.get('entropy', {}).get('H_vN', 0)
    
    if H == 0:
        # Try alternative key
        H = kec.get('entropy', {}).get('H_spectral', 0)
    
    H_min = targets.get('H_vN_min', 1.0)
    
    if H < H_min:
        problems.append({
            'type': 'low_entropy',
            'severity': 'medium',
            'value': float(H),
            'threshold': H_min,
            'impact': 'Limited pathways - poor diffusion, potential stagnant regions',
            'recommendation': 'Increase connectivity and add alternative routes'
        })
    
    return problems


def _check_coherence(kec: Dict, targets: Dict) -> List[Dict]:
    """Check if small-world properties are adequate"""
    problems = []
    
    sigma = kec.get('coherence', {}).get('sigma', 0)
    swp = kec.get('coherence', {}).get('swp', 0)
    
    sigma_min = targets.get('sigma_min', 2.0)
    swp_min = targets.get('swp_min', 0.55)
    
    if sigma < sigma_min:
        problems.append({
            'type': 'low_coherence_sigma',
            'severity': 'medium',
            'value': float(sigma),
            'threshold': sigma_min,
            'impact': 'Not small-world - fragmented structure, non-uniform filling',
            'recommendation': 'Add long-range connections while maintaining local clustering'
        })
    
    if swp < swp_min:
        problems.append({
            'type': 'low_coherence_swp',
            'severity': 'medium',
            'value': float(swp),
            'threshold': swp_min,
            'impact': 'Low small-world propensity - inefficient network topology',
            'recommendation': 'Optimize balance between clustering and path length'
        })
    
    return problems


def _check_mechanical(mech: Dict, targets: Dict) -> List[Dict]:
    """Check mechanical properties"""
    problems = []
    
    E_mod = mech.get('elastic_modulus_MPa', 0)
    E_min, E_max = targets.get('E_modulus_MPa', [50, 500])
    
    if E_mod < E_min:
        severity = 'high' if E_mod < E_min * 0.5 else 'medium'
        
        problems.append({
            'type': 'weak_mechanical',
            'severity': severity,
            'value': E_mod,
            'target_range': (E_min, E_max),
            'impact': 'Cannot support physiological loads - may collapse in vivo',
            'recommendation': f'Increase modulus to {E_min}-{E_max} MPa via denser struts or stiffer material'
        })
    
    elif E_mod > E_max:
        problems.append({
            'type': 'stiff_mechanical',
            'severity': 'medium',
            'value': E_mod,
            'target_range': (E_min, E_max),
            'impact': 'Too stiff - may cause stress shielding or poor integration',
            'recommendation': f'Reduce modulus to {E_min}-{E_max} MPa'
        })
    
    return problems


def _check_percolation(morph: Dict, targets: Dict) -> List[Dict]:
    """Check percolation diameter"""
    problems = []
    
    d_perc = morph.get('percolation', {}).get('d_perc_um', -1)
    
    if d_perc < 0:
        # Not available
        return problems
    
    d_perc_min = targets.get('d_perc_min_um', 50)
    
    if d_perc < d_perc_min:
        problems.append({
            'type': 'low_percolation',
            'severity': 'high',
            'value': d_perc,
            'threshold': d_perc_min,
            'impact': f'Percolation diameter too small - limits cell infiltration depth',
            'recommendation': f'Increase minimum throat diameter to ≥{d_perc_min}μm'
        })
    
    # Check if percolating at all
    is_percolating = morph.get('percolation', {}).get('is_percolating', False)
    
    if not is_percolating:
        problems.append({
            'type': 'non_percolating',
            'severity': 'critical',
            'value': False,
            'threshold': True,
            'impact': 'Scaffold does not percolate - isolated regions will remain unpopulated',
            'recommendation': 'Add connecting channels to create continuous pathways'
        })
    
    return problems


def _check_anisotropy(morph: Dict, target_tissue: str) -> List[Dict]:
    """Check if anisotropy is appropriate for tissue"""
    problems = []
    
    anisotropy = morph.get('anisotropy', {})
    DA = anisotropy.get('degree_of_anisotropy', 0)
    
    # Tissue-specific anisotropy preferences
    anisotropy_preferences = {
        'bone': {'preferred': 'moderate', 'DA_range': (0.2, 0.6)},  # Trabecular bone is somewhat anisotropic
        'cartilage': {'preferred': 'isotropic', 'DA_range': (0.0, 0.3)},  # Mostly isotropic
        'skin': {'preferred': 'moderate', 'DA_range': (0.2, 0.5)},  # Layered structure
        'vascular': {'preferred': 'isotropic', 'DA_range': (0.0, 0.3)},  # Should be uniform
        'nerve': {'preferred': 'high', 'DA_range': (0.6, 0.9)}  # Aligned channels for axon guidance
    }
    
    pref = anisotropy_preferences.get(target_tissue, {'preferred': 'moderate', 'DA_range': (0.2, 0.5)})
    DA_min, DA_max = pref['DA_range']
    
    if DA < DA_min and pref['preferred'] != 'isotropic':
        problems.append({
            'type': 'too_isotropic',
            'severity': 'low',
            'value': float(DA),
            'target_range': (DA_min, DA_max),
            'impact': f'Too isotropic for {target_tissue} - lacks directional guidance',
            'recommendation': f'Introduce directionality (target DA: {DA_min}-{DA_max})'
        })
    
    elif DA > DA_max:
        problems.append({
            'type': 'too_anisotropic',
            'severity': 'medium' if pref['preferred'] == 'isotropic' else 'low',
            'value': float(DA),
            'target_range': (DA_min, DA_max),
            'impact': f'Too anisotropic for {target_tissue} - may limit multidirectional infiltration',
            'recommendation': f'Reduce directionality (target DA: {DA_min}-{DA_max})'
        })
    
    return problems


def summarize_problems(problems: List[Dict]) -> Dict:
    """
    Summarize problems by severity and type.
    
    Returns:
        {
            'total': int,
            'by_severity': {'critical': 2, 'high': 5, 'medium': 3, 'low': 1},
            'by_type': {'bottleneck': 3, 'low_porosity': 1, ...},
            'critical_issues': [...],
            'recommendations': [...]
        }
    """
    summary = {
        'total': len(problems),
        'by_severity': {},
        'by_type': {},
        'critical_issues': [],
        'recommendations': []
    }
    
    for prob in problems:
        # Count by severity
        severity = prob.get('severity', 'unknown')
        summary['by_severity'][severity] = summary['by_severity'].get(severity, 0) + 1
        
        # Count by type
        prob_type = prob.get('type', 'unknown')
        summary['by_type'][prob_type] = summary['by_type'].get(prob_type, 0) + 1
        
        # Collect critical issues
        if severity in ['critical', 'high']:
            summary['critical_issues'].append(prob)
        
        # Collect recommendations
        if 'recommendation' in prob:
            summary['recommendations'].append(prob['recommendation'])
    
    # Remove duplicates from recommendations
    summary['recommendations'] = list(set(summary['recommendations']))
    
    return summary

