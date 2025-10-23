"""
Parse PK-DB Real Time-Course Data for PINN Training

Extracts concentration-time profiles from scatters.csv and individuals.csv
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
import ast
import logging

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def parse_scatters_to_timecourse(scatters_file: Path) -> list:
    """
    Parse scatters.csv to extract concentration-time curves
    
    Returns:
    List of dicts with:
    - drug_name
    - time_points (array)
    - concentrations (array)
    - unit
    - measurement_type
    """
    logger.info(f"Loading scatters from: {scatters_file}")
    df = pd.read_csv(scatters_file)
    
    logger.info(f"Total scatters: {len(df)}")
    logger.info(f"Columns: {df.columns.tolist()}")
    
    timecourse_data = []
    
    for idx, row in df.iterrows():
        try:
            # Check if x-axis is time
            x_measurement = row.get('x_measurement_type')
            y_measurement = row.get('y_measurement_type')
            
            # We want concentration vs time
            # x could be time, y could be concentration
            # OR vice versa
            
            x_label = str(row.get('x_label', '')).lower()
            y_label = str(row.get('y_label', '')).lower()
            
            # Check if this is concentration-time data
            is_time_x = 'time' in x_label or x_measurement == 'time'
            is_time_y = 'time' in y_label or y_measurement == 'time'
            
            is_conc_x = 'conc' in x_label or 'auc' in x_label or 'cmax' in x_label
            is_conc_y = 'conc' in y_label or 'auc' in y_label or 'cmax' in y_label
            
            if (is_time_x and is_conc_y) or (is_time_y and is_conc_x):
                # Extract arrays
                if is_time_x:
                    time_values = row.get('x_value')
                    conc_values = row.get('y_value')
                    time_unit = row.get('x_unit')
                    conc_unit = row.get('y_unit')
                else:
                    time_values = row.get('y_value')
                    conc_values = row.get('x_value')
                    time_unit = row.get('y_unit')
                    conc_unit = row.get('x_unit')
                
                # Parse arrays (they're strings like "[1.0, 2.0, 3.0]")
                if isinstance(time_values, str) and time_values.startswith('['):
                    time_array = ast.literal_eval(time_values)
                    conc_array = ast.literal_eval(conc_values)
                    
                    if len(time_array) > 0 and len(conc_array) > 0:
                        timecourse_data.append({
                            'study_name': row.get('study_name'),
                            'substance': row.get('x_substance_label') or row.get('y_substance_label'),
                            'time_points': time_array,
                            'concentrations': conc_array,
                            'time_unit': time_unit,
                            'conc_unit': conc_unit,
                            'n_points': len(time_array),
                            'measurement_type': y_label if is_time_x else x_label
                        })
        except Exception as e:
            continue
    
    logger.info(f"✓ Extracted {len(timecourse_data)} concentration-time curves")
    
    return timecourse_data


def summarize_timecourse_data(timecourse_data: list):
    """Print summary statistics"""
    
    logger.info(f"\n{'='*80}")
    logger.info(f"PK-DB TIME-COURSE DATA SUMMARY")
    logger.info(f"{'='*80}\n")
    
    logger.info(f"Total curves: {len(timecourse_data)}")
    
    # Unique substances
    substances = set(str(d['substance']) for d in timecourse_data if d['substance'])
    logger.info(f"Unique substances: {len(substances)}")
    logger.info(f"Top 10: {list(substances)[:10]}")
    
    # Points per curve
    n_points = [d['n_points'] for d in timecourse_data]
    logger.info(f"\nPoints per curve:")
    logger.info(f"  Mean: {np.mean(n_points):.1f}")
    logger.info(f"  Median: {np.median(n_points):.1f}")
    logger.info(f"  Range: {min(n_points)} - {max(n_points)}")
    
    # Units
    conc_units = set(str(d['conc_unit']) for d in timecourse_data)
    time_units = set(str(d['time_unit']) for d in timecourse_data)
    logger.info(f"\nConcentration units: {conc_units}")
    logger.info(f"Time units: {time_units}")
    
    # Sample data
    logger.info(f"\n📊 Sample Curves (first 5):")
    for i, curve in enumerate(timecourse_data[:5]):
        logger.info(f"\n{i+1}. {curve['substance']} ({curve['study_name']})")
        logger.info(f"   Time points: {curve['time_points'][:5]}... ({curve['n_points']} total)")
        logger.info(f"   Concentrations: {curve['concentrations'][:5]}...")
        logger.info(f"   Units: {curve['conc_unit']} vs {curve['time_unit']}")


def save_for_pinn_training(timecourse_data: list, output_file: Path):
    """Save in format suitable for PINN training"""
    
    # Convert to format PINN expects
    pinn_data = []
    
    for curve in timecourse_data:
        # Only include curves with reasonable data
        if curve['n_points'] >= 3:  # At least 3 time points
            pinn_data.append({
                'drug_name': str(curve['substance']),
                'study': curve['study_name'],
                'time': curve['time_points'],
                'concentration': curve['concentrations'],
                'time_unit': str(curve['time_unit']),
                'conc_unit': str(curve['conc_unit']),
                'n_points': curve['n_points']
            })
    
    # Save
    with open(output_file, 'w') as f:
        json.dump(pinn_data, f, indent=2)
    
    logger.info(f"\n💾 Saved {len(pinn_data)} curves for PINN training")
    logger.info(f"   File: {output_file}")
    logger.info(f"   Size: {output_file.stat().st_size / 1024:.1f} KB")


def main():
    """Parse PK-DB data for PINN"""
    
    scatters_file = DATASETS_DIR / "scatters.csv"
    
    if not scatters_file.exists():
        logger.error(f"❌ File not found: {scatters_file}")
        logger.error(f"   Extract PK-DB data first!")
        return
    
    # Parse
    timecourse_data = parse_scatters_to_timecourse(scatters_file)
    
    # Summarize
    summarize_timecourse_data(timecourse_data)
    
    # Save for PINN
    output_file = RESULTS_DIR / "pkdb_timecourse_for_pinn.json"
    save_for_pinn_training(timecourse_data, output_file)
    
    logger.info(f"\n✅ READY FOR PINN TRAINING")
    logger.info(f"   {len(timecourse_data)} concentration-time curves")
    logger.info(f"   Real data from PK-DB")
    logger.info(f"   No synthetic data!")


if __name__ == "__main__":
    main()




