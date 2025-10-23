"""
Add SMILES structures to ULTIMATE_DATASET using PubChem API
Required for Hugging Face ChemBERTa transfer learning
"""

import requests
import json
import time
from pathlib import Path
import logging

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_smiles_from_pubchem(drug_name: str, cid: int = None) -> str:
    """Get SMILES from PubChem API"""
    
    try:
        if cid:
            url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/property/CanonicalSMILES/JSON"
        else:
            # Search by name
            url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{requests.utils.quote(drug_name)}/property/CanonicalSMILES/JSON"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        smiles = data['PropertyTable']['Properties'][0]['CanonicalSMILES']
        return smiles
    
    except Exception as e:
        logger.debug(f"Failed to get SMILES for {drug_name}: {e}")
        return None


def add_smiles_to_dataset(input_file: Path, output_file: Path):
    """Add SMILES to all drugs in dataset"""
    
    logger.info(f"\n{'='*80}")
    logger.info(f"ADDING SMILES TO DATASET")
    logger.info(f"{'='*80}\n")
    logger.info(f"Input: {input_file}")
    logger.info(f"Output: {output_file}")
    
    # Load dataset
    with open(input_file, 'r') as f:
        data = json.load(f)
    
    logger.info(f"Total drugs: {len(data)}")
    
    # Add SMILES
    updated_count = 0
    skipped_count = 0
    failed_count = 0
    
    for i, drug in enumerate(data):
        name = drug.get('drug_name') or drug.get('DrugName') or drug.get('name')
        
        if not name:
            failed_count += 1
            continue
        
        # Check if SMILES already exists
        if drug.get('smiles') and drug.get('smiles') != 'N/A':
            skipped_count += 1
            continue
        
        logger.info(f"[{i+1}/{len(data)}] Fetching SMILES for: {name}")
        
        # Try to get SMILES
        cid = drug.get('CID')
        smiles = get_smiles_from_pubchem(name, cid)
        
        if smiles:
            drug['smiles'] = smiles
            drug['smiles_source'] = 'PubChem'
            updated_count += 1
            logger.info(f"   ✓ SMILES: {smiles[:60]}...")
        else:
            failed_count += 1
            logger.warning(f"   ❌ Failed to fetch SMILES")
        
        time.sleep(0.2)  # Rate limit
    
    # Save updated dataset
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    logger.info(f"\n{'='*80}")
    logger.info(f"SMILES ADDITION COMPLETE")
    logger.info(f"{'='*80}\n")
    logger.info(f"✅ Updated: {updated_count}")
    logger.info(f"⏭️  Skipped (already had SMILES): {skipped_count}")
    logger.info(f"❌ Failed: {failed_count}")
    logger.info(f"💾 Saved: {output_file}")


if __name__ == "__main__":
    input_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    output_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized_with_smiles.json"
    
    add_smiles_to_dataset(input_path, output_path)

