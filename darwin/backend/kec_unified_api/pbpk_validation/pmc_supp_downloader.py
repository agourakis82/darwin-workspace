"""
PMC Supplementary Downloader for Pharmacokinetic Time-Course Tables

Given a list of PMCIDs, downloads supplementary materials, extracts CSV/XLSX tables,
infers time (h) and concentration (ng/mL) columns, and writes a unified JSON file
for curve-level validation.

Usage (example):
  python3 pbpk_validation/pmc_supp_downloader.py PMCXXXXXXXX PMCYYYYYYYY

Outputs:
  RESULTS_DIR/literature_timecourses.json
"""

import os
import re
import sys
import json
import time
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup

try:
    import pandas as pd
except Exception:
    pd = None

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import RESULTS_DIR

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

PMC_BASE = "https://www.ncbi.nlm.nih.gov/pmc/articles"


def fetch_supp_links(pmcid: str) -> List[str]:
    url = f"{PMC_BASE}/{pmcid}/"
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
    except Exception as e:
        logger.warning(f"Failed to fetch PMC page {pmcid}: {e}")
        return []
    soup = BeautifulSoup(r.text, 'html.parser')
    links = []
    # Supplementary Material section
    for a in soup.select('a'):  # heuristic
        href = a.get('href') or ''
        text = (a.text or '').lower()
        if 'supplementary' in text or 'supplement' in text or 'suppl' in text:
            if href.startswith('/'):
                href = f"https://www.ncbi.nlm.nih.gov{href}"
            if href.startswith('http'):
                links.append(href)
    # Also scan for file links to CSV/XLS/XLSX/ZIP
    for a in soup.find_all('a', href=True):
        href = a['href']
        if any(href.lower().endswith(ext) for ext in ('.csv', '.xlsx', '.xls', '.zip')):
            if href.startswith('/'):
                href = f"https://www.ncbi.nlm.nih.gov{href}"
            links.append(href)
    return list(dict.fromkeys(links))


def download_file(url: str, dest_dir: Path) -> Optional[Path]:
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        fname = url.split('/')[-1].split('?')[0]
        if not fname:
            fname = f"file_{int(time.time())}"
        out = dest_dir / fname
        with requests.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            with open(out, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
        return out
    except Exception as e:
        logger.warning(f"Failed download {url}: {e}")
        return None


def parse_tables_to_timecourses(file_path: Path, pmcid: str) -> List[Dict]:
    """Parse CSV/XLS/XLSX and infer time (h) and concentration (ng/mL)."""
    results: List[Dict] = []
    if pd is None:
        logger.error("pandas not available for table parsing")
        return results

    try:
        if file_path.suffix.lower() == '.csv':
            dfs = [pd.read_csv(file_path)]
        elif file_path.suffix.lower() in ('.xls', '.xlsx'):
            xls = pd.ExcelFile(file_path)
            dfs = [xls.parse(sheet) for sheet in xls.sheet_names]
        else:
            return results
    except Exception as e:
        logger.warning(f"Failed to read table {file_path}: {e}")
        return results

    for df in dfs:
        if df is None or df.empty:
            continue
        # Normalize columns
        cols = [str(c).strip().lower() for c in df.columns]
        df.columns = cols
        # Heuristic: find time and concentration columns
        time_cols = [c for c in cols if any(k in c for k in ['time', 't (h)', 't(h)', 'hour', 'hr'])]
        conc_cols = [c for c in cols if any(k in c for k in ['conc', 'plasma', 'c (ng/ml)', 'ng/ml', 'mg/l', 'g/l'])]
        if not time_cols:
            # sometimes time row as first column named like 't'
            time_cols = [c for c in cols if c in ('t',)]
        if not conc_cols:
            # try units header rows
            for c in cols:
                if re.search(r'ng/?m\w+|mg/?l|g/?l', c):
                    conc_cols.append(c)
        if not time_cols or not conc_cols:
            continue
        time_col = time_cols[0]
        for ccol in conc_cols:
            try:
                t = pd.to_numeric(df[time_col], errors='coerce').dropna().astype(float).values
                c = pd.to_numeric(df[ccol], errors='coerce').dropna().astype(float).values
                if len(t) >= 3 and len(t) == len(c):
                    # Unit normalization (heuristic)
                    # Assume time already in hours if max<100 and non-zero; if likely in minutes, convert when mean>10*maxhr? skipped
                    # Concentration: if max<0.01 we guess g/L → convert to ng/mL; if 0.01-10 mg/L → convert to ng/mL
                    t_h = t  # leave as-is
                    c_arr = c
                    cmax = float(np.nanmax(c_arr)) if len(c_arr) else 0.0
                    if cmax < 0.01:
                        # g/L → ng/mL
                        c_arr = c_arr * 1_000_000.0
                    elif cmax < 10.0:
                        # mg/L → ng/mL
                        c_arr = c_arr * 1000.0
                    results.append({
                        'drug_name': 'unknown',
                        'study': pmcid,
                        'route': 'plasma',
                        'dose_mg': None,
                        'time_h': [float(x) for x in t_h],
                        'conc_ng_ml': [float(x) for x in c_arr],
                        'source': str(file_path.name)
                    })
            except Exception:
                continue
    return results


def run(pmcids: List[str]) -> List[Dict]:
    all_curves: List[Dict] = []
    base_dir = RESULTS_DIR / 'pmc_supp'
    base_dir.mkdir(parents=True, exist_ok=True)

    for pmcid in pmcids:
        logger.info(f"PMC: {pmcid}")
        links = fetch_supp_links(pmcid)
        logger.info(f"  Links found: {len(links)}")
        for link in links:
            if not any(link.lower().endswith(ext) for ext in ('.csv', '.xls', '.xlsx')):
                # skip zip/pdf for now
                continue
            fpath = download_file(link, base_dir / pmcid)
            if not fpath:
                continue
            curves = parse_tables_to_timecourses(fpath, pmcid)
            logger.info(f"  Parsed {fpath.name}: {len(curves)} curves")
            all_curves.extend(curves)

    out = RESULTS_DIR / 'literature_timecourses.json'
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(all_curves, f, indent=2)
    logger.info(f"Saved {len(all_curves)} curves → {out}")
    return all_curves


if __name__ == '__main__':
    pmcids = sys.argv[1:]
    if not pmcids:
        logger.info("No PMCIDs provided. Example: PMCXXXXXXXX PMCYYYYYYYY")
        sys.exit(0)
    run(pmcids)



