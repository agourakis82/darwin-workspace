"""
Suggestion Engine - Generate actionable optimization suggestions

Uses Hugging Face TGI (optional) for LLM-powered suggestions,
with rule-based fallback for offline mode.
"""
import networkx as nx
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    from ..hf_adapter import HuggingFaceAdapter
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False
    logger.warning("HuggingFaceAdapter not available, using rule-based suggestions only")


def generate_suggestions(
    problems: List[Dict],
    G: nx.Graph,
    material: str,
    target_tissue: str,
    use_llm: bool = False
) -> List[Dict[str, Any]]:
    """
    Generate actionable optimization suggestions.
    
    Args:
        problems: List of detected problems
        G: Pore network graph
        material: Material name (PCL/PLA/etc)
        target_tissue: Target tissue type
        use_llm: Use LLM for suggestions (requires HF TGI)
        
    Returns:
        [
            {
                'action': 'increase_diameter',
                'target': 'edge_123_456',
                'target_edge': (123, 456),
                'from_value': 30,
                'to_value': 55,
                'rationale': 'Widen bottleneck to improve percolation',
                'priority': 'high',
                'estimated_impact': '+15% H_vN, +20% d_perc'
            },
            ...
        ]
    """
    suggestions = []
    
    # Rule-based suggestions (always available)
    rule_suggestions = _generate_rule_based_suggestions(problems, G, material, target_tissue)
    suggestions.extend(rule_suggestions)
    
    # LLM-powered suggestions (optional enhancement)
    if use_llm and HF_AVAILABLE:
        try:
            llm_suggestions = _generate_llm_suggestions(problems, material, target_tissue)
            suggestions.extend(llm_suggestions)
        except Exception as e:
            logger.warning(f"LLM suggestions failed: {e}, using rule-based only")
    
    # Rank by priority
    suggestions = _rank_suggestions(suggestions)
    
    logger.info(f"Generated {len(suggestions)} optimization suggestions")
    
    return suggestions


def _generate_rule_based_suggestions(
    problems: List[Dict],
    G: nx.Graph,
    material: str,
    target_tissue: str
) -> List[Dict]:
    """Generate suggestions using rule-based logic"""
    suggestions = []
    
    for prob in problems:
        prob_type = prob.get('type')
        severity = prob.get('severity', 'medium')
        
        # Map problem types to actions
        if prob_type == 'bottleneck':
            # Widen throat or add bypass
            edge = prob.get('location', {}).get('edge')
            if edge:
                suggestions.append({
                    'action': 'increase_diameter',
                    'target': f'edge_{edge[0]}_{edge[1]}',
                    'target_edge': edge,
                    'from_value': prob.get('value', 0),
                    'to_value': 55,  # Safe minimum for most cells
                    'rationale': f'Widen critical bottleneck (curvature {prob.get("value", 0):.2f})',
                    'priority': severity,
                    'estimated_impact': '+10-15% percolation, improved vascularization'
                })
                
                # Also suggest bypass
                suggestions.append({
                    'action': 'add_bypass',
                    'target': f'edge_{edge[0]}_{edge[1]}',
                    'target_edge': edge,
                    'rationale': 'Add alternative route to bypass critical bridge',
                    'priority': severity,
                    'estimated_impact': '+5-10% H_vN, increased redundancy'
                })
        
        elif prob_type == 'low_porosity':
            target_min = prob.get('target_range', [60, 90])[0]
            current = prob.get('value', 0)
            delta = target_min - current
            
            suggestions.append({
                'action': 'increase_porosity',
                'from_value': current,
                'to_value': target_min,
                'delta': delta,
                'rationale': f'Increase porosity from {current:.1f}% to {target_min}%',
                'priority': severity,
                'estimated_impact': 'Improved cell infiltration and nutrient diffusion',
                'methods': [
                    'Reduce strut thickness',
                    'Increase pore size',
                    'Remove interior walls'
                ]
            })
        
        elif prob_type == 'high_porosity':
            target_max = prob.get('target_range', [60, 90])[1]
            current = prob.get('value', 0)
            
            suggestions.append({
                'action': 'decrease_porosity',
                'from_value': current,
                'to_value': target_max,
                'rationale': f'Reduce porosity from {current:.1f}% to {target_max}% for mechanical stability',
                'priority': severity,
                'estimated_impact': 'Improved mechanical strength',
                'methods': [
                    'Increase strut thickness',
                    'Add internal supports',
                    'Reduce pore size'
                ]
            })
        
        elif prob_type == 'small_pores':
            target_min = prob.get('target_range', [100, 400])[0]
            current = prob.get('value', 0)
            
            suggestions.append({
                'action': 'increase_pore_size',
                'from_value': current,
                'to_value': target_min,
                'rationale': f'Increase pore size from {current:.1f}μm to ≥{target_min}μm',
                'priority': severity,
                'estimated_impact': 'Enable cell penetration',
                'methods': [
                    'Dilate pore regions',
                    'Merge adjacent small pores',
                    'Widen throats'
                ]
            })
        
        elif prob_type == 'low_entropy':
            suggestions.append({
                'action': 'add_connections',
                'rationale': 'Increase connectivity to add alternative pathways',
                'priority': severity,
                'estimated_impact': f'+{(prob.get("threshold", 1.0) - prob.get("value", 0)):.2f} entropy bits',
                'methods': [
                    'Add cross-links between struts',
                    'Create shortcut connections',
                    'Increase coordination number'
                ]
            })
        
        elif prob_type in ['low_coherence_sigma', 'low_coherence_swp']:
            suggestions.append({
                'action': 'optimize_topology',
                'rationale': 'Restructure to achieve small-world properties',
                'priority': severity,
                'estimated_impact': 'More uniform cell distribution',
                'methods': [
                    'Add long-range connections',
                    'Maintain local clustering',
                    'Balance path lengths'
                ]
            })
        
        elif prob_type == 'weak_mechanical':
            target_min = prob.get('target_range', [50, 500])[0]
            current = prob.get('value', 0)
            
            suggestions.append({
                'action': 'increase_stiffness',
                'from_value': current,
                'to_value': target_min,
                'rationale': f'Increase modulus from {current:.1f} to {target_min} MPa',
                'priority': severity,
                'estimated_impact': 'Withstand physiological loads',
                'methods': [
                    f'Switch material to stiffer alternative' if current < target_min * 0.5 else 'Increase strut thickness',
                    'Add diagonal bracing',
                    'Reduce porosity slightly'
                ]
            })
        
        elif prob_type == 'low_percolation':
            target = prob.get('threshold', 50)
            
            suggestions.append({
                'action': 'increase_min_throat_diameter',
                'from_value': prob.get('value', 0),
                'to_value': target,
                'rationale': f'Ensure all throats ≥{target}μm for full percolation',
                'priority': severity,
                'estimated_impact': 'Enable complete cell infiltration',
                'methods': [
                    'Widen narrowest throats',
                    'Remove thin barriers',
                    'Smooth constrictions'
                ]
            })
        
        elif prob_type == 'non_percolating':
            suggestions.append({
                'action': 'connect_components',
                'rationale': 'Add channels to connect isolated regions',
                'priority': 'critical',
                'estimated_impact': 'Enable continuous pathways across scaffold',
                'methods': [
                    'Identify disconnected components',
                    'Add bridging channels',
                    'Remove blocking walls'
                ]
            })
    
    return suggestions


def _generate_llm_suggestions(
    problems: List[Dict],
    material: str,
    target_tissue: str
) -> List[Dict]:
    """
    Generate LLM-powered suggestions using HF TGI.
    
    This provides more nuanced, context-aware suggestions.
    """
    try:
        hf_config_path = Path(__file__).parents[2] / "config" / "hf.yaml"
        hf = HuggingFaceAdapter(hf_config_path)
        
        if not hf.is_enabled("tgi"):
            return []
        
        # Construct prompt
        prompt = _build_llm_prompt(problems, material, target_tissue)
        
        # Generate
        response = hf.tgi_generate(prompt, max_new_tokens=512, temperature=0.3)
        
        # Parse response into structured suggestions
        llm_suggestions = _parse_llm_response(response)
        
        return llm_suggestions
        
    except Exception as e:
        logger.warning(f"LLM suggestion generation failed: {e}")
        return []


def _build_llm_prompt(problems: List[Dict], material: str, target_tissue: str) -> str:
    """Build prompt for LLM"""
    problems_summary = "\n".join([
        f"- {p['type']}: {p.get('impact', 'N/A')}"
        for p in problems
    ])
    
    prompt = f"""You are a biomaterials expert. A {material} scaffold for {target_tissue} regeneration has the following issues:

{problems_summary}

Suggest 3 specific design modifications to address these issues. For each:
1. Action (verb phrase)
2. Rationale (one sentence)
3. Estimated impact

Be concise and actionable."""
    
    return prompt


def _parse_llm_response(response: str) -> List[Dict]:
    """Parse LLM response into structured suggestions"""
    # Simplified parser - in production, use more robust parsing
    suggestions = []
    
    lines = response.strip().split('\n')
    
    current_sug = {}
    for line in lines:
        line = line.strip()
        
        if line.startswith('1.') or line.startswith('Action'):
            if current_sug:
                suggestions.append(current_sug)
            current_sug = {'action': line.split(':', 1)[-1].strip() if ':' in line else line}
        elif 'Rationale' in line or line.startswith('2.'):
            current_sug['rationale'] = line.split(':', 1)[-1].strip() if ':' in line else line
        elif 'Impact' in line or line.startswith('3.'):
            current_sug['estimated_impact'] = line.split(':', 1)[-1].strip() if ':' in line else line
            current_sug['priority'] = 'medium'
            current_sug['source'] = 'llm'
    
    if current_sug:
        suggestions.append(current_sug)
    
    return suggestions


def _rank_suggestions(suggestions: List[Dict]) -> List[Dict]:
    """Rank suggestions by priority"""
    priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
    
    return sorted(
        suggestions,
        key=lambda s: priority_order.get(s.get('priority', 'medium'), 2)
    )

