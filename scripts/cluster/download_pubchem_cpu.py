#!/usr/bin/env python3
"""
FASE II.1: Download PubChem Biomaterials (CPU-optimized)
Runs on maria@192.168.3.50 (16 cores Xeon Gold, CPU-only)

Strategy:
- Use 14 cores for parallel downloads (leave 2 for system)
- Download biomaterial subset from PubChem
- Generate SMILES list for embedding later
"""

import requests
import gzip
import io
import json
import pandas as pd
import numpy as np
from pathlib import Path
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/pubchem_download.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configure
BASE_URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
OUTPUT_DIR = Path("data/pubchem/downloads")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Biomaterial-related keywords (expand as needed)
BIOMATERIAL_KEYWORDS = [
    'collagen', 'chitosan', 'alginate', 'hyaluronic acid',
    'polylactic acid', 'PLA', 'PLGA', 'PCL', 'gelatin',
    'fibrin', 'cellulose', 'silk fibroin', 'hydroxyapatite',
    'poly(lactic-co-glycolic acid)', 'polycaprolactone',
    'biocompatible polymer', 'scaffold', 'hydrogel',
    'tissue engineering', 'biodegradable polymer'
]


def search_pubchem_by_keyword(keyword, max_results=5000):
    """Search PubChem for compounds matching keyword"""
    logger.info(f"🔍 Searching: {keyword} (max {max_results} results)")
    
    try:
        # Search by name
        search_url = f"{BASE_URL}/compound/name/{keyword}/cids/JSON"
        params = {'list_return': 'flat'}
        
        response = requests.get(search_url, params=params, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            cids = data.get('IdentifierList', {}).get('CID', [])
            
            # Limit results
            cids = cids[:max_results]
            
            logger.info(f"  ✅ Found {len(cids)} compounds for '{keyword}'")
            return cids
        else:
            logger.warning(f"  ⚠️  No results for '{keyword}' (status {response.status_code})")
            return []
    
    except Exception as e:
        logger.error(f"  ❌ Error searching '{keyword}': {e}")
        return []


def download_compound_batch(cids, batch_size=100):
    """Download compound properties in batches"""
    all_data = []
    
    for i in tqdm(range(0, len(cids), batch_size), desc="Downloading batches"):
        batch = cids[i:i+batch_size]
        cid_list = ','.join(map(str, batch))
        
        try:
            # Get SMILES and properties
            url = f"{BASE_URL}/compound/cid/{cid_list}/property/CanonicalSMILES,MolecularWeight,MolecularFormula/JSON"
            
            response = requests.get(url, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                compounds = data.get('PropertyTable', {}).get('Properties', [])
                all_data.extend(compounds)
            
            # Rate limiting
            time.sleep(0.2)
        
        except Exception as e:
            logger.warning(f"Error downloading batch {i//batch_size}: {e}")
            continue
    
    return all_data


def main():
    logger.info("=" * 80)
    logger.info("FASE II.1: DOWNLOAD PUBCHEM BIOMATERIALS (CPU-OPTIMIZED)")
    logger.info("=" * 80)
    logger.info(f"Server: maria@192.168.3.50 (16c Xeon Gold, CPU-only)")
    logger.info(f"Keywords: {len(BIOMATERIAL_KEYWORDS)}")
    logger.info("")
    
    # Step 1: Search for compounds by keywords (parallel)
    logger.info("🔍 STEP 1: Searching PubChem by keywords...")
    
    all_cids = set()
    
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {
            executor.submit(search_pubchem_by_keyword, keyword, 5000): keyword
            for keyword in BIOMATERIAL_KEYWORDS
        }
        
        for future in as_completed(futures):
            cids = future.result()
            all_cids.update(cids)
    
    logger.info(f"\n✅ Total unique CIDs found: {len(all_cids)}")
    
    # Save CID list
    cid_list = sorted(list(all_cids))
    np.save(OUTPUT_DIR / 'biomaterial_cids.npy', cid_list)
    logger.info(f"💾 Saved CID list: {OUTPUT_DIR / 'biomaterial_cids.npy'}")
    
    # Step 2: Download compound data
    logger.info(f"\n📥 STEP 2: Downloading compound data...")
    logger.info(f"  Total CIDs: {len(cid_list)}")
    logger.info(f"  Batch size: 100")
    
    compound_data = download_compound_batch(cid_list, batch_size=100)
    
    logger.info(f"\n✅ Downloaded {len(compound_data)} compounds")
    
    # Step 3: Create DataFrame and save
    logger.info(f"\n💾 STEP 3: Creating DataFrame...")
    
    df = pd.DataFrame(compound_data)
    
    # Basic cleaning
    df = df.dropna(subset=['CanonicalSMILES'])
    df = df.drop_duplicates(subset=['CanonicalSMILES'])
    
    logger.info(f"  Total compounds: {len(df)}")
    logger.info(f"  Columns: {list(df.columns)}")
    
    # Save as parquet (efficient)
    output_file = OUTPUT_DIR / 'pubchem_biomaterials.parquet'
    df.to_parquet(output_file, compression='gzip', index=False)
    
    logger.info(f"💾 Saved: {output_file}")
    logger.info(f"  Size: {output_file.stat().st_size / 1e6:.1f} MB")
    
    # Save SMILES list for embedding generation
    smiles_file = OUTPUT_DIR / 'smiles_for_embedding.txt'
    with open(smiles_file, 'w') as f:
        for smiles in df['CanonicalSMILES']:
            f.write(f"{smiles}\n")
    
    logger.info(f"💾 Saved SMILES: {smiles_file}")
    
    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("DOWNLOAD COMPLETE!")
    logger.info("=" * 80)
    logger.info(f"📊 Statistics:")
    logger.info(f"  Total keywords searched: {len(BIOMATERIAL_KEYWORDS)}")
    logger.info(f"  Unique CIDs found: {len(cid_list)}")
    logger.info(f"  Valid compounds: {len(df)}")
    logger.info(f"  Output: {output_file}")
    logger.info(f"\n🔄 Next: Generate ChemBERTa embeddings (CPU, ~2-3h for 50k compounds)")
    logger.info(f"  python scripts/cluster/generate_embeddings_cpu.py")


if __name__ == '__main__':
    main()

