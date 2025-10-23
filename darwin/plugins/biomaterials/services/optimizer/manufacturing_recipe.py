"""
Manufacturing Recipe Generator

Generates manufacturing parameters for different fabrication methods:
- 3D Printing (FDM/SLA)
- Freeze-casting
- Electrospinning
- Salt leaching
"""
import networkx as nx
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

# Manufacturing parameters database
MANUFACTURING_DB = {
    'PCL': {
        '3d_printing': {
            'method': 'FDM (Fused Deposition Modeling)',
            'nozzle_temp_C': 210,
            'bed_temp_C': 60,
            'print_speed_mm_s': 40,
            'layer_height_um': 200,
            'infill_pattern': 'gyroid',
            'wall_thickness_um': 800,
            'notes': 'PCL melts at ~60°C, prints well at 210°C'
        },
        'freeze_casting': {
            'method': 'Directional freeze-casting',
            'freezing_temp_C': -80,
            'cooling_rate_C_min': 5,
            'ice_crystal_size_um': [50, 200],
            'solvent': 'water or dioxane',
            'notes': 'Produces aligned porous structure'
        },
        'electrospinning': {
            'method': 'Electrospinning',
            'voltage_kV': 15,
            'distance_cm': 15,
            'flow_rate_ml_h': 1.0,
            'solvent': 'chloroform:methanol (3:1)',
            'fiber_diameter_um': [0.5, 5],
            'notes': 'Creates fibrous mat, high surface area'
        }
    },
    'PLA': {
        '3d_printing': {
            'method': 'FDM',
            'nozzle_temp_C': 200,
            'bed_temp_C': 60,
            'print_speed_mm_s': 50,
            'layer_height_um': 200,
            'infill_pattern': 'cubic',
            'wall_thickness_um': 800,
            'notes': 'PLA is stiff, prints reliably'
        },
        'freeze_casting': {
            'method': 'Freeze-casting',
            'freezing_temp_C': -80,
            'cooling_rate_C_min': 3,
            'solvent': 'dioxane',
            'notes': 'Requires organic solvent'
        }
    },
    'PLGA': {
        '3d_printing': {
            'method': 'SLA (Stereolithography)',
            'laser_power_mW': 50,
            'exposure_time_s': 5,
            'layer_height_um': 50,
            'resin': 'PLGA dissolved in NMP',
            'notes': 'Challenging, requires specialized resin'
        },
        'salt_leaching': {
            'method': 'Salt leaching',
            'salt_particle_size_um': [200, 400],
            'salt_fraction': 0.75,
            'leaching_time_h': 24,
            'notes': 'Simple but limited control'
        }
    },
    'Collagen': {
        'freeze_casting': {
            'method': 'Freeze-drying',
            'freezing_temp_C': -20,
            'sublimation_temp_C': -10,
            'sublimation_time_h': 48,
            'collagen_conc_mg_ml': 10,
            'notes': 'Gold standard for collagen scaffolds'
        }
    }
}


def generate_recipe(
    G: nx.Graph,
    material: str,
    morphometry: Dict,
    suggestions: List[Dict],
    preferred_method: Optional[str] = None
) -> Dict:
    """
    Generate manufacturing recipe.
    
    Args:
        G: Optimized pore network graph
        material: Material name (PCL/PLA/etc)
        morphometry: Morphometry dict
        suggestions: Applied suggestions
        preferred_method: Optional preferred fabrication method
        
    Returns:
        {
            'material': str,
            'method': str,
            'parameters': {...},
            'gcode_hints': [...] (for 3D printing),
            'post_processing': [...],
            'quality_control': [...],
            'estimated_time_h': float,
            'difficulty': 'easy'/'medium'/'hard'
        }
    """
    recipe = {
        'material': material,
        'morphometry_targets': {
            'porosity_pct': morphometry.get('porosity', 0) * 100,
            'avg_pore_size_um': morphometry.get('pore_size_distribution', {}).get('mean_um', 0),
            'connectivity': G.number_of_edges() / G.number_of_nodes() if G.number_of_nodes() > 0 else 0
        }
    }
    
    # Select method
    method = _select_method(material, morphometry, preferred_method)
    recipe['method'] = method
    
    # Get base parameters
    if material in MANUFACTURING_DB:
        mat_methods = MANUFACTURING_DB[material]
        if method in mat_methods:
            recipe['parameters'] = mat_methods[method].copy()
        else:
            # Fallback to first available
            first_method = list(mat_methods.keys())[0]
            recipe['parameters'] = mat_methods[first_method].copy()
            recipe['warning'] = f'{method} not available for {material}, using {first_method}'
    else:
        recipe['parameters'] = {'error': f'Material {material} not in database'}
    
    # Adjust parameters based on morphometry
    _adjust_parameters(recipe, morphometry)
    
    # Generate method-specific outputs
    if '3d_printing' in method.lower():
        recipe['gcode_hints'] = _generate_gcode_hints(recipe, morphometry)
        recipe['estimated_time_h'] = _estimate_print_time(morphometry)
        recipe['difficulty'] = 'easy'
    
    elif 'freeze' in method.lower():
        recipe['freeze_protocol'] = _generate_freeze_protocol(recipe)
        recipe['estimated_time_h'] = 72  # Freezing + lyophilization
        recipe['difficulty'] = 'medium'
    
    elif 'electrospin' in method.lower():
        recipe['electrospinning_protocol'] = _generate_electrospinning_protocol(recipe)
        recipe['estimated_time_h'] = 4
        recipe['difficulty'] = 'hard'
    
    # Post-processing
    recipe['post_processing'] = _generate_post_processing(material, method)
    
    # Quality control
    recipe['quality_control'] = _generate_qc_steps(morphometry)
    
    # Safety notes
    recipe['safety_notes'] = _generate_safety_notes(material, method)
    
    logger.info(f"Generated {method} recipe for {material}")
    
    return recipe


def _select_method(
    material: str,
    morphometry: Dict,
    preferred: Optional[str]
) -> str:
    """Select best manufacturing method"""
    if preferred:
        return preferred
    
    porosity = morphometry.get('porosity', 0) * 100
    pore_size = morphometry.get('pore_size_distribution', {}).get('mean_um', 0)
    
    # Decision logic
    if pore_size > 300 and porosity > 70:
        return '3d_printing'  # Large, controlled pores
    elif pore_size < 50 and porosity > 85:
        return 'electrospinning'  # Small pores, high porosity
    elif 50 <= pore_size <= 300:
        return 'freeze_casting'  # Medium pores, anisotropic
    else:
        return '3d_printing'  # Default


def _adjust_parameters(recipe: Dict, morphometry: Dict):
    """Adjust parameters based on target morphometry"""
    params = recipe.get('parameters', {})
    method = recipe.get('method', '')
    
    pore_size = morphometry.get('pore_size_distribution', {}).get('mean_um', 200)
    
    if '3d_printing' in method.lower():
        # Adjust layer height to pore size
        params['layer_height_um'] = max(100, min(pore_size / 2, 300))
        
        # Adjust print speed for finer details
        if pore_size < 150:
            params['print_speed_mm_s'] = max(30, params.get('print_speed_mm_s', 40) * 0.75)
    
    elif 'freeze' in method.lower():
        # Adjust cooling rate for pore size control
        # Faster cooling → smaller ice crystals → smaller pores
        target_ice_size = pore_size
        if target_ice_size < 100:
            params['cooling_rate_C_min'] = 10  # Fast
        elif target_ice_size > 200:
            params['cooling_rate_C_min'] = 2   # Slow
    
    recipe['parameters'] = params


def _generate_gcode_hints(recipe: Dict, morphometry: Dict) -> List[str]:
    """Generate G-code hints for 3D printing"""
    params = recipe['parameters']
    
    hints = [
        f"; Darwin Biomaterials - Optimized Scaffold",
        f"; Material: {recipe['material']}",
        f"; Target porosity: {morphometry.get('porosity', 0)*100:.1f}%",
        f"",
        f"M104 S{params.get('nozzle_temp_C', 210)} ; Set hotend temp",
        f"M140 S{params.get('bed_temp_C', 60)}   ; Set bed temp",
        f"M190 S{params.get('bed_temp_C', 60)}   ; Wait for bed",
        f"M109 S{params.get('nozzle_temp_C', 210)} ; Wait for hotend",
        f"",
        f"G21 ; Set units to mm",
        f"G90 ; Absolute positioning",
        f"M82 ; Absolute extrusion",
        f"",
        f"; Recommended settings:",
        f"; - Layer height: {params.get('layer_height_um', 200)}μm",
        f"; - Print speed: {params.get('print_speed_mm_s', 40)}mm/s",
        f"; - Infill: {params.get('infill_pattern', 'gyroid')}",
        f"; - Wall thickness: {params.get('wall_thickness_um', 800)}μm"
    ]
    
    return hints


def _estimate_print_time(morphometry: Dict) -> float:
    """Estimate 3D print time in hours"""
    # Simplified estimation
    volume_mm3 = 1000  # Assume 10x10x10mm scaffold
    porosity = morphometry.get('porosity', 0.7)
    solid_volume = volume_mm3 * (1 - porosity)
    
    # ~10 mm³/minute printing speed
    print_time_min = solid_volume / 10
    
    return print_time_min / 60


def _generate_freeze_protocol(recipe: Dict) -> List[str]:
    """Generate freeze-casting protocol"""
    params = recipe['parameters']
    
    protocol = [
        f"1. Prepare {recipe['material']} solution in {params.get('solvent', 'solvent')}",
        f"2. Pour into mold and pre-cool to 4°C for 1h",
        f"3. Place in freezer at {params.get('freezing_temp_C', -80)}°C",
        f"4. Freeze at cooling rate of {params.get('cooling_rate_C_min', 5)}°C/min",
        f"5. Maintain at {params.get('freezing_temp_C', -80)}°C for 24h",
        f"6. Lyophilize at -10°C, <0.1 mBar for 48h",
        f"7. Warm to room temperature slowly"
    ]
    
    return protocol


def _generate_electrospinning_protocol(recipe: Dict) -> List[str]:
    """Generate electrospinning protocol"""
    params = recipe['parameters']
    
    protocol = [
        f"1. Dissolve {recipe['material']} in {params.get('solvent', 'solvent')}",
        f"2. Load solution into syringe",
        f"3. Set voltage: {params.get('voltage_kV', 15)}kV",
        f"4. Set tip-to-collector distance: {params.get('distance_cm', 15)}cm",
        f"5. Set flow rate: {params.get('flow_rate_ml_h', 1.0)}mL/h",
        f"6. Spin for desired thickness (typically 2-4h)",
        f"7. Dry in vacuum to remove solvent",
        f"Expected fiber diameter: {params.get('fiber_diameter_um', [0.5, 5])}μm"
    ]
    
    return protocol


def _generate_post_processing(material: str, method: str) -> List[str]:
    """Generate post-processing steps"""
    steps = []
    
    if '3d_printing' in method.lower():
        steps = [
            "Remove support material (if any)",
            "Clean with isopropanol",
            "Post-cure under UV (for photopolymers) or anneal",
            "Sterilize via ethanol/UV or autoclave (check material compatibility)"
        ]
    
    elif 'freeze' in method.lower():
        steps = [
            "Crosslink if needed (EDC/NHS for collagen)",
            "Wash thoroughly to remove salts",
            "Dry under vacuum",
            "Sterilize via ethylene oxide or gamma irradiation"
        ]
    
    elif 'electrospin' in method.lower():
        steps = [
            "Vacuum dry to remove residual solvent (48h)",
            "Crosslink if needed",
            "Cut to desired shape",
            "Sterilize via ethylene oxide (avoid heat)"
        ]
    
    return steps


def _generate_qc_steps(morphometry: Dict) -> List[str]:
    """Generate quality control steps"""
    return [
        "Visual inspection for defects",
        f"Verify porosity via μCT or mercury porosimetry (target: {morphometry.get('porosity', 0)*100:.1f}%)",
        f"Measure pore size distribution via SEM",
        "Mechanical testing (compression, target modulus per design)",
        "Sterility testing (if for implantation)",
        "Endotoxin testing (<0.5 EU/mL)"
    ]


def _generate_safety_notes(material: str, method: str) -> List[str]:
    """Generate safety considerations"""
    notes = [
        "Wear appropriate PPE (gloves, safety glasses, lab coat)"
    ]
    
    if 'electrospin' in method.lower():
        notes.append("⚠️  HIGH VOLTAGE - Trained personnel only")
        notes.append("⚠️  Flammable solvents - Use fume hood, no ignition sources")
    
    if material in ['PCL', 'PLA']:
        notes.append("Heated nozzle - burn hazard")
    
    if 'freeze' in method.lower():
        notes.append("Cryogenic hazard - use insulated gloves")
    
    notes.append("Dispose of waste according to institutional guidelines")
    
    return notes

