"""
PMC Auto Collector: Find PMCID candidates for target drugs and fetch supplementary tables

- Uses NCBI E-utilities (esearch) to search PMC for candidate articles
- Filters by presence of 'supplement' terms in page when possible
- Invokes pmc_supp_downloader.run to download and parse CSV/XLSX tables
"""

import re
import time
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path

import requests

from pmc_supp_downloader import run as run_downloader

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PMC_BASE = "https://www.ncbi.nlm.nih.gov/pmc/articles"


def esearch_pmc_ids(query: str, retmax: int = 20) -> List[str]:
    params = {
        'db': 'pmc',
        'term': query,
        'retmode': 'json',
        'retmax': str(retmax)
    }
    try:
        r = requests.get(ESEARCH, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        ids = data.get('esearchresult', {}).get('idlist', [])
        # Prefix with PMC
        pmcids = [f"PMC{id_}" for id_ in ids]
        return pmcids
    except Exception as e:
        logger.warning(f"esearch failed for '{query}': {e}")
        return []


def filter_with_supp(pmcids: List[str], max_check: int = 50) -> List[str]:
    out = []
    for pmcid in pmcids[:max_check]:
        try:
            url = f"{PMC_BASE}/{pmcid}/"
            r = requests.get(url, timeout=10)
            if r.status_code != 200:
                continue
            text = r.text.lower()
            if any(k in text for k in ['supplement', 'suppl', 'supplementary material']):
                out.append(pmcid)
        except Exception:
            continue
        time.sleep(0.2)
    return out


def collect_for_drugs(drugs: List[str], per_drug: int = 15) -> List[str]:
    all_pmcids: List[str] = []
    for drug in drugs:
        # Focus queries
        queries = [
            f"{drug} pharmacokinetics supplementary",
            f"{drug} concentration time supplementary",
            f"{drug} plasma concentration time data"
        ]
        pmcids: List[str] = []
        for q in queries:
            ids = esearch_pmc_ids(q, retmax=per_drug)
            pmcids.extend(ids)
            time.sleep(0.2)
        # Deduplicate
        pmcids = list(dict.fromkeys(pmcids))
        logger.info(f"{drug}: {len(pmcids)} PMCID candidates")
        # Optional filter by supplement mention
        pmcids = filter_with_supp(pmcids, max_check=per_drug)
        logger.info(f"{drug}: {len(pmcids)} with supplement mention")
        all_pmcids.extend(pmcids)
    # Dedup global
    all_pmcids = list(dict.fromkeys(all_pmcids))
    logger.info(f"Total PMCIDs to fetch: {len(all_pmcids)}")
    return all_pmcids


def main():
    seed_drugs = [
        'Midazolam', 'Caffeine', 'Metoprolol', 'Omeprazole', 'Warfarin',
        'Talinolol', 'Digoxin', 'Simvastatin', 'Losartan', 'Diazepam'
    ]
    pmcids = collect_for_drugs(seed_drugs, per_drug=20)
    if not pmcids:
        logger.info("No PMCIDs found")
        return
    # Run downloader
    run_downloader(pmcids)


if __name__ == '__main__':
    main()



