"""
Biocompatibility Assessment (Plausibility Scores)

⚠️ CRITICAL DISCLAIMER:
This module provides COMPUTATIONAL PLAUSIBILITY SCORES only.
It does NOT replace:
- ISO 10993 testing
- Cytotoxicity assays (MTT, LDH)
- In vivo animal studies
- Clinical trials
- Regulatory approval

All scores are based on literature heuristics and should be validated experimentally.

References:
- ISO 10993-5:2009 (Cytotoxicity)
- ISO 10993-13:2010 (Degradation)
- Williams 2008 (Biocompatibility definitions)
"""
import numpy as np
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

# Evidence-based biocompatibility database
BIOCOMPATIBILITY_DB = {
    'PCL': {
        'cytotoxicity_score': 0.9,  # 0-1 (1=non-toxic)
        'degradation_rate': 'very_slow',  # very_slow/slow/medium/fast
        'iso_10993_approved': True,
        'fda_status': 'approved_devices',
        'pH_change': 'minimal',  # minimal/low/moderate/high
        'inflammatory_response': 'mild',  # minimal/mild/moderate/severe
        'cell_adhesion_score': 0.8,
        'osteoconductivity': 'moderate',
        'references': ['Woodruff 2010', 'Lam 2008']
    },
    'PLA': {
        'cytotoxicity_score': 0.85,
        'degradation_rate': 'medium',
        'iso_10993_approved': True,
        'fda_status': 'approved_devices',
        'pH_change': 'moderate',  # Lactic acid byproduct
        'inflammatory_response': 'mild',
        'cell_adhesion_score': 0.75,
        'osteoconductivity': 'moderate',
        'references': ['Anderson 2008', 'Gunatillake 2006']
    },
    'PLGA': {
        'cytotoxicity_score': 0.80,
        'degradation_rate': 'fast',
        'iso_10993_approved': True,
        'fda_status': 'approved_devices',
        'pH_change': 'high',  # Acidic degradation products
        'inflammatory_response': 'moderate',
        'cell_adhesion_score': 0.70,
        'osteoconductivity': 'low',
        'references': ['Makadia 2011', 'Danhier 2012']
    },
    'Collagen': {
        'cytotoxicity_score': 0.95,
        'degradation_rate': 'fast',
        'iso_10993_approved': True,
        'fda_status': 'approved_biologics',
        'pH_change': 'minimal',
        'inflammatory_response': 'minimal',
        'cell_adhesion_score': 0.95,
        'osteoconductivity': 'high',
        'references': ['Shoulders 2009', 'Lee 2001']
    },
    'Hydroxyapatite': {
        'cytotoxicity_score': 0.95,
        'degradation_rate': 'very_slow',
        'iso_10993_approved': True,
        'fda_status': 'approved_devices',
        'pH_change': 'minimal',
        'inflammatory_response': 'minimal',
        'cell_adhesion_score': 0.85,
        'osteoconductivity': 'excellent',
        'references': ['LeGeros 2008', 'Dorozhkin 2010']
    }
}

# Tissue-specific requirements
TISSUE_REQUIREMENTS = {
    'bone': {
        'min_cell_adhesion': 0.7,
        'preferred_osteoconductivity': 'high',
        'max_inflammatory': 'moderate',
        'preferred_degradation': 'slow',
        'min_pore_size_um': 100,
        'max_pore_size_um': 400
    },
    'cartilage': {
        'min_cell_adhesion': 0.8,
        'preferred_osteoconductivity': 'none',
        'max_inflammatory': 'mild',
        'preferred_degradation': 'medium',
        'min_pore_size_um': 50,
        'max_pore_size_um': 200
    },
    'skin': {
        'min_cell_adhesion': 0.85,
        'preferred_osteoconductivity': 'none',
        'max_inflammatory': 'mild',
        'preferred_degradation': 'fast',
        'min_pore_size_um': 20,
        'max_pore_size_um': 100
    },
    'vascular': {
        'min_cell_adhesion': 0.9,
        'preferred_osteoconductivity': 'none',
        'max_inflammatory': 'minimal',
        'preferred_degradation': 'slow',
        'min_pore_size_um': 10,
        'max_pore_size_um': 50
    }
}


def assess_biocompatibility(
    material: str,
    porosity: float,
    pore_size_um: float,
    target_tissue: str = "bone",
    surface_modification: Optional[str] = None
) -> Dict:
    """
    Assess biocompatibility plausibility.
    
    ⚠️ DISCLAIMER: This is a COMPUTATIONAL SCREENING tool.
    All predictions must be validated experimentally.
    
    Args:
        material: Material name
        porosity: Porosity fraction (0-1)
        pore_size_um: Average pore size (μm)
        target_tissue: Target tissue type
        surface_modification: e.g., "RGD", "collagen_coating", None
        
    Returns:
        {
            'material': str,
            'target_tissue': str,
            'cytotoxicity': {...},
            'degradation': {...},
            'cell_adhesion': {...},
            'inflammatory_response': {...},
            'tissue_compatibility': {...},
            'overall_score': float (0-100),
            'recommendation': str,
            'disclaimers': List[str],
            'required_testing': List[str]
        }
    """
    results = {
        'material': material,
        'target_tissue': target_tissue,
        'surface_modification': surface_modification
    }
    
    # Get material biocompat data
    if material not in BIOCOMPATIBILITY_DB:
        logger.warning(f"Material {material} not in database, using PCL")
        material = "PCL"
    
    mat_bio = BIOCOMPATIBILITY_DB[material]
    tissue_req = TISSUE_REQUIREMENTS.get(target_tissue, TISSUE_REQUIREMENTS['bone'])
    
    # 1. Cytotoxicity (from literature)
    cyto_score = mat_bio['cytotoxicity_score']
    if surface_modification == 'collagen_coating':
        cyto_score = min(1.0, cyto_score + 0.05)  # Small improvement
    
    results['cytotoxicity'] = {
        'score': cyto_score,
        'rating': _score_to_rating(cyto_score),
        'iso_10993_approved': mat_bio['iso_10993_approved'],
        'fda_status': mat_bio['fda_status'],
        'interpretation': (
            'Non-cytotoxic' if cyto_score > 0.85 else
            'Low cytotoxicity' if cyto_score > 0.7 else
            'Moderate cytotoxicity - requires testing'
        )
    }
    
    # 2. Degradation kinetics
    results['degradation'] = {
        'rate': mat_bio['degradation_rate'],
        'pH_change': mat_bio['pH_change'],
        'compatibility_with_tissue': _check_degradation_compatibility(
            mat_bio['degradation_rate'],
            tissue_req['preferred_degradation']
        ),
        'note': (
            'Fast degradation may cause local pH drop and inflammation. '
            'Monitor in vitro.'
        ) if mat_bio['pH_change'] in ['moderate', 'high'] else 'Acceptable'
    }
    
    # 3. Cell adhesion (structural + material)
    base_adhesion = mat_bio['cell_adhesion_score']
    
    # Porosity effect (optimal ~70-85%)
    porosity_pct = porosity * 100
    porosity_factor = _calculate_porosity_factor(porosity_pct)
    
    # Pore size effect
    pore_factor = _calculate_pore_size_factor(pore_size_um, tissue_req)
    
    # Surface modification boost
    surface_boost = 0.0
    if surface_modification:
        if surface_modification in ['RGD', 'collagen_coating', 'fibronectin']:
            surface_boost = 0.15
        elif surface_modification in ['plasma_treatment', 'NaOH_etching']:
            surface_boost = 0.10
    
    final_adhesion = min(1.0, base_adhesion * porosity_factor * pore_factor + surface_boost)
    
    results['cell_adhesion'] = {
        'base_score': base_adhesion,
        'porosity_factor': porosity_factor,
        'pore_size_factor': pore_factor,
        'surface_modification_boost': surface_boost,
        'final_score': final_adhesion,
        'rating': _score_to_rating(final_adhesion),
        'meets_tissue_requirement': final_adhesion >= tissue_req['min_cell_adhesion']
    }
    
    # 4. Inflammatory response
    inflam_level = mat_bio['inflammatory_response']
    inflam_acceptable = _check_inflammatory_response(inflam_level, tissue_req['max_inflammatory'])
    
    results['inflammatory_response'] = {
        'expected_level': inflam_level,
        'acceptable_for_tissue': inflam_acceptable,
        'max_allowed': tissue_req['max_inflammatory'],
        'note': (
            'Acceptable acute inflammation expected' if inflam_acceptable else
            'May cause excessive inflammation - consider anti-inflammatory coating'
        )
    }
    
    # 5. Tissue-specific compatibility
    osteoconduct = mat_bio.get('osteoconductivity', 'none')
    osteoconduct_match = _check_osteoconductivity(osteoconduct, tissue_req['preferred_osteoconductivity'])
    
    results['tissue_compatibility'] = {
        'osteoconductivity': osteoconduct,
        'osteoconductivity_match': osteoconduct_match,
        'pore_size_appropriate': (
            tissue_req['min_pore_size_um'] <= pore_size_um <= tissue_req['max_pore_size_um']
        ),
        'porosity_appropriate': (60 <= porosity_pct <= 95)
    }
    
    # 6. Overall score (weighted)
    weights = {
        'cytotoxicity': 0.35,
        'cell_adhesion': 0.30,
        'degradation': 0.15,
        'inflammatory': 0.10,
        'tissue_match': 0.10
    }
    
    scores_component = {
        'cytotoxicity': cyto_score,
        'cell_adhesion': final_adhesion,
        'degradation': 1.0 if results['degradation']['compatibility_with_tissue'] else 0.5,
        'inflammatory': 1.0 if inflam_acceptable else 0.5,
        'tissue_match': 1.0 if osteoconduct_match else 0.7
    }
    
    overall_score = sum(weights[k] * scores_component[k] for k in weights.keys()) * 100
    
    results['overall_score'] = overall_score
    results['component_scores'] = scores_component
    results['weights'] = weights
    
    # 7. Recommendation
    if overall_score >= 80:
        recommendation = 'PROMISING - Proceed to in vitro testing'
    elif overall_score >= 60:
        recommendation = 'ACCEPTABLE - Consider optimization before testing'
    else:
        recommendation = 'CAUTION - Significant concerns, redesign recommended'
    
    results['recommendation'] = recommendation
    
    # 8. CRITICAL DISCLAIMERS
    results['disclaimers'] = _get_disclaimers()
    
    # 9. Required experimental testing
    results['required_testing'] = _get_required_testing(material, target_tissue)
    
    logger.info(
        f"Biocompatibility: {material} for {target_tissue} - "
        f"Overall score: {overall_score:.1f}/100 - {recommendation}"
    )
    
    return results


def _score_to_rating(score: float) -> str:
    """Convert 0-1 score to rating."""
    if score >= 0.9:
        return 'excellent'
    elif score >= 0.75:
        return 'good'
    elif score >= 0.6:
        return 'fair'
    else:
        return 'poor'


def _calculate_porosity_factor(porosity_pct: float) -> float:
    """
    Porosity effect on cell adhesion.
    
    Optimal range: 70-85%
    Too low: insufficient space
    Too high: weak structure, poor adhesion sites
    """
    if 70 <= porosity_pct <= 85:
        return 1.0
    elif porosity_pct < 70:
        # Linear penalty below 70%
        return max(0.5, porosity_pct / 70)
    else:  # > 85%
        # Penalty for excessive porosity
        return max(0.7, 1.0 - (porosity_pct - 85) / 30)


def _calculate_pore_size_factor(pore_size_um: float, tissue_req: Dict) -> float:
    """
    Pore size effect on cell infiltration.
    
    Each tissue has optimal pore size range.
    """
    min_pore = tissue_req['min_pore_size_um']
    max_pore = tissue_req['max_pore_size_um']
    
    if min_pore <= pore_size_um <= max_pore:
        return 1.0
    elif pore_size_um < min_pore:
        # Too small: cells cannot penetrate
        return max(0.3, pore_size_um / min_pore)
    else:  # > max_pore
        # Too large: reduced surface area for adhesion
        return max(0.7, 1.0 - (pore_size_um - max_pore) / max_pore)


def _check_degradation_compatibility(actual: str, preferred: str) -> bool:
    """Check if degradation rate is compatible."""
    rate_hierarchy = ['very_slow', 'slow', 'medium', 'fast', 'very_fast']
    
    try:
        actual_idx = rate_hierarchy.index(actual)
        preferred_idx = rate_hierarchy.index(preferred)
        
        # Allow ±1 level
        return abs(actual_idx - preferred_idx) <= 1
    except ValueError:
        return True  # Unknown, assume compatible


def _check_inflammatory_response(actual: str, max_allowed: str) -> bool:
    """Check if inflammatory response is acceptable."""
    inflam_hierarchy = ['minimal', 'mild', 'moderate', 'severe']
    
    try:
        actual_idx = inflam_hierarchy.index(actual)
        max_idx = inflam_hierarchy.index(max_allowed)
        
        return actual_idx <= max_idx
    except ValueError:
        return True


def _check_osteoconductivity(actual: str, preferred: str) -> bool:
    """Check osteoconductivity match."""
    levels = {'none': 0, 'low': 1, 'moderate': 2, 'high': 3, 'excellent': 4}
    
    actual_val = levels.get(actual, 0)
    preferred_val = levels.get(preferred, 0)
    
    # For bone: prefer high/excellent
    # For others: prefer none/low
    if preferred in ['high', 'excellent']:
        return actual_val >= 2
    elif preferred in ['none', 'low']:
        return actual_val <= 1
    else:
        return True


def _get_disclaimers() -> List[str]:
    """Critical disclaimers for biocompatibility assessment."""
    return [
        "⚠️ COMPUTATIONAL SCREENING ONLY - NOT A SUBSTITUTE FOR EXPERIMENTAL TESTING",
        "All scores are based on literature heuristics and material datasheets",
        "ISO 10993 testing is REQUIRED before any in vivo or clinical use",
        "Cytotoxicity must be confirmed via MTT, LDH, or Live/Dead assays",
        "Inflammatory response varies with patient, implantation site, and technique",
        "Degradation kinetics depend on pH, temperature, enzymatic activity in vivo",
        "Surface modifications must be validated for stability and biocompatibility",
        "This tool does NOT provide medical advice or regulatory approval",
        "Consult biomaterials experts and regulatory agencies before proceeding",
        "For research use only - not for diagnostic or therapeutic purposes"
    ]


def _get_required_testing(material: str, target_tissue: str) -> List[str]:
    """List required experimental tests."""
    base_tests = [
        "ISO 10993-5: Cytotoxicity (MTT assay, 24-72h)",
        "ISO 10993-6: Implantation test (subcutaneous, 4-12 weeks)",
        "ISO 10993-13: Degradation kinetics (in vitro, PBS, 37°C)",
        "Cell adhesion assay (SEM imaging, 24h)",
        "Cell proliferation assay (DNA quantification, 1-7 days)",
        "Live/Dead staining (fluorescence microscopy)"
    ]
    
    tissue_specific = {
        'bone': [
            "Alkaline phosphatase (ALP) activity",
            "Calcium deposition (Alizarin Red S)",
            "Osteogenic gene expression (RT-PCR: RUNX2, OCN, OPN)",
            "Micro-CT of explants (8-12 weeks in vivo)"
        ],
        'cartilage': [
            "Chondrogenic differentiation (Alcian Blue, GAG quantification)",
            "Gene expression (SOX9, COL2A1, ACAN)",
            "Histology (H&E, Safranin O)"
        ],
        'skin': [
            "Keratinocyte and fibroblast co-culture",
            "Wound healing scratch assay",
            "Histology (H&E, collagen staining)"
        ]
    }
    
    return base_tests + tissue_specific.get(target_tissue, [])

