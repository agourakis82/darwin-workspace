"""
Extract Time-Concentration Curves from PK-DB scatters.csv (fallback)

Heuristics:
- Parse rows with array-like x_value/y_value.
- Identify time axis by unit (hr/h/min/s) or label contains 'time'/'hr'.
- Identify concentration axis by unit (gram / liter, mg/L, ug/L, ng/mL) or label contains 'conc'.
- Normalize time → hours; concentration → ng/mL.
- Save up to N curves per drug to RESULTS_DIR/pkdb_timecourses_from_csv.json.
"""

import ast
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


TIME_UNITS = {"h", "hr", "hrs", "hour", "hours", "min", "minute", "minutes", "s", "sec", "second", "seconds"}
CONC_UNIT_HINTS = {"gram / liter", "milligram per liter", "mg/l", "microgram per liter", "ug/l", "µg/l", "ng/ml", "nanogram per milliliter"}


def to_hours(val: float, unit: str) -> Optional[float]:
    try:
        u = (unit or '').strip().lower()
        v = float(val)
        if u in ("h", "hr", "hrs", "hour", "hours"):
            return v
        if u in ("min", "minute", "minutes"):
            return v / 60.0
        if u in ("s", "sec", "second", "seconds"):
            return v / 3600.0
        # Unknown: assume hours
        return v
    except Exception:
        return None


def to_ng_ml(val: float, unit: str) -> Optional[float]:
    try:
        u = (unit or '').strip().lower()
        v = float(val)
        if u in ("ng/ml", "nanogram per milliliter"):
            return v
        if u in ("mg/l", "milligram per liter", "milligram/liter"):
            return v * 1000.0
        if u in ("ug/l", "µg/l", "microgram per liter"):
            return v  # µg/L ~ ng/mL
        if u in ("g/l", "gram / liter", "gram per liter"):
            return v * 1_000_000.0
        # Fallback: if values look tiny (<1e-3), assume g/L -> convert
        if v < 1e-3:
            return v * 1_000_000.0
        return v
    except Exception:
        return None


def is_time_axis(label: str, unit: str) -> bool:
    if (unit or '').strip().lower() in TIME_UNITS:
        return True
    lb = (label or '').strip().lower()
    return ("time" in lb) or ("hr" in lb) or ("hour" in lb)


def is_conc_axis(label: str, unit: str) -> bool:
    if (unit or '').strip().lower() in CONC_UNIT_HINTS:
        return True
    lb = (label or '').strip().lower()
    return ("conc" in lb) or ("cmax" in lb) or ("plasma" in lb)


def parse_array(s: str) -> Optional[List[float]]:
    if not isinstance(s, str):
        return None
    s = s.strip()
    if not s.startswith('[') or not s.endswith(']'):
        return None
    try:
        arr = ast.literal_eval(s)
        if isinstance(arr, list) and len(arr) >= 3:
            return [float(x) for x in arr]
        return None
    except Exception:
        return None


def extract_curves(max_curves: int = 50) -> List[Dict]:
    scatters = DATASETS_DIR / "scatters.csv"
    if not scatters.exists():
        logger.error(f"File not found: {scatters}")
        return []

    df = pd.read_csv(scatters)
    logger.info(f"Loaded scatters: {len(df)} rows")

    curves: List[Dict] = []

    for _, row in df.iterrows():
        x_vals = parse_array(row.get('x_value'))
        y_vals = parse_array(row.get('y_value'))
        if not x_vals or not y_vals:
            continue
        if len(x_vals) != len(y_vals):
            continue

        x_unit = str(row.get('x_unit') or '').strip()
        y_unit = str(row.get('y_unit') or '').strip()
        x_label = str(row.get('x_label') or '').strip()
        y_label = str(row.get('y_label') or '').strip()
        drug = str(row.get('x_substance_label') or row.get('y_substance_label') or 'Unknown').strip()

        # Determine which axis is time vs concentration
        time_is_x = is_time_axis(x_label, x_unit)
        time_is_y = is_time_axis(y_label, y_unit)
        conc_is_x = is_conc_axis(x_label, x_unit)
        conc_is_y = is_conc_axis(y_label, y_unit)

        time_arr = None
        conc_arr = None
        time_unit = None
        conc_unit = None

        if time_is_x and (conc_is_y or y_unit.lower() in CONC_UNIT_HINTS):
            time_arr = x_vals
            time_unit = x_unit
            conc_arr = y_vals
            conc_unit = y_unit
        elif time_is_y and (conc_is_x or x_unit.lower() in CONC_UNIT_HINTS):
            time_arr = y_vals
            time_unit = y_unit
            conc_arr = x_vals
            conc_unit = x_unit
        else:
            # Try fallback: if units clearly indicate time vs conc
            if x_unit.lower() in TIME_UNITS and y_unit.lower() in CONC_UNIT_HINTS:
                time_arr, time_unit = x_vals, x_unit
                conc_arr, conc_unit = y_vals, y_unit
            elif y_unit.lower() in TIME_UNITS and x_unit.lower() in CONC_UNIT_HINTS:
                time_arr, time_unit = y_vals, y_unit
                conc_arr, conc_unit = x_vals, x_unit
            else:
                continue

        # Normalize
        t_h = [to_hours(v, time_unit) for v in time_arr]
        c_ng_ml = [to_ng_ml(v, conc_unit) for v in conc_arr]
        if any(v is None for v in t_h) or any(v is None for v in c_ng_ml):
            continue
        if len(t_h) < 3:
            continue
        # Require plausible concentration magnitude
        if max(c_ng_ml) <= 0:
            continue

        curves.append({
            'drug_name': drug,
            'study': row.get('study_name') or row.get('study_sid') or 'unknown',
            'route': row.get('x_tissue_label') or row.get('y_tissue_label') or 'plasma',
            'dose_mg': None,
            'time_h': t_h,
            'conc_ng_ml': c_ng_ml,
            'time_unit_raw': time_unit,
            'conc_unit_raw': conc_unit,
            'source': 'scatters.csv'
        })
        if len(curves) >= max_curves:
            break

    logger.info(f"Extracted curves: {len(curves)}")
    return curves


def main():
    curves = extract_curves(max_curves=60)
    out = RESULTS_DIR / 'pkdb_timecourses_from_csv.json'
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(curves, f, indent=2)
    logger.info(f"Saved: {out}")


if __name__ == '__main__':
    main()



