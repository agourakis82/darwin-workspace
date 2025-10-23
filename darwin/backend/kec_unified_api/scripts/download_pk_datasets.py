"""
Download and integrate PK datasets from public sources

Sources:
1. Therapeutics Data Commons (TDC) - PyTDC library
2. DrugBank (requires API key/license)
3. PK-DB (public database)
4. PBPK Model Repository (Certara)

Usage:
    python scripts/download_pk_datasets.py --source tdc --output data/pk_external/
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
import argparse
import json
import pandas as pd
from typing import Dict, List, Optional

# Import data paths configuration (uses F:\ drive - 7.3TB available!)
from app.config.data_paths import (
    TDC_DATASETS_PATH,
    DRUGBANK_DATASETS_PATH,
    PKDB_DATASETS_PATH,
    get_dataset_path,
    check_storage_space
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def download_tdc_admet_data():
    """
    Download ADMET datasets from Therapeutics Data Commons (TDC)
    
    Requires: pip install PyTDC
    
    Available datasets:
    - Caco2 (permeability)
    - HIA (Human Intestinal Absorption)
    - Bioavailability_Ma
    - Lipophilicity_AstraZeneca
    - Solubility_AqSolDB
    - VDss (Volume of Distribution at Steady State)
    - CYP2D6_Veith (metabolism)
    - Half_Life_Obach
    - Clearance_Hepatocyte_AZ
    """
    try:
        from tdc.single_pred import ADME
        logger.info("✅ PyTDC library found")
    except ImportError:
        logger.error("❌ PyTDC not installed. Install with: pip install PyTDC")
        logger.info("   Alternative: pip install git+https://github.com/mims-harvard/TDC.git")
        return None
    
    datasets = {}
    
    # 1. Volume of Distribution at Steady State (VDss)
    logger.info("Downloading VDss dataset...")
    try:
        vdss_data = ADME(name='VDss_Lombardo')
        vdss_df = vdss_data.get_data()
        datasets['vdss'] = vdss_df
        logger.info(f"  ✅ VDss: {len(vdss_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  VDss failed: {e}")
    
    # 2. Half-life
    logger.info("Downloading Half-Life dataset...")
    try:
        hl_data = ADME(name='Half_Life_Obach')
        hl_df = hl_data.get_data()
        datasets['half_life'] = hl_df
        logger.info(f"  ✅ Half-Life: {len(hl_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  Half-Life failed: {e}")
    
    # 3. Clearance
    logger.info("Downloading Clearance dataset...")
    try:
        cl_data = ADME(name='Clearance_Hepatocyte_AZ')
        cl_df = cl_data.get_data()
        datasets['clearance'] = cl_df
        logger.info(f"  ✅ Clearance: {len(cl_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  Clearance failed: {e}")
    
    # 4. Bioavailability
    logger.info("Downloading Bioavailability dataset...")
    try:
        bioav_data = ADME(name='Bioavailability_Ma')
        bioav_df = bioav_data.get_data()
        datasets['bioavailability'] = bioav_df
        logger.info(f"  ✅ Bioavailability: {len(bioav_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  Bioavailability failed: {e}")
    
    # 5. Lipophilicity (logD)
    logger.info("Downloading Lipophilicity dataset...")
    try:
        lipo_data = ADME(name='Lipophilicity_AstraZeneca')
        lipo_df = lipo_data.get_data()
        datasets['lipophilicity'] = lipo_df
        logger.info(f"  ✅ Lipophilicity: {len(lipo_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  Lipophilicity failed: {e}")
    
    # 6. Solubility
    logger.info("Downloading Solubility dataset...")
    try:
        sol_data = ADME(name='Solubility_AqSolDB')
        sol_df = sol_data.get_data()
        datasets['solubility'] = sol_df
        logger.info(f"  ✅ Solubility: {len(sol_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  Solubility failed: {e}")
    
    # 7. Human Intestinal Absorption
    logger.info("Downloading HIA dataset...")
    try:
        hia_data = ADME(name='HIA_Hou')
        hia_df = hia_data.get_data()
        datasets['hia'] = hia_df
        logger.info(f"  ✅ HIA: {len(hia_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  HIA failed: {e}")
    
    # 8. Caco-2 Permeability
    logger.info("Downloading Caco-2 dataset...")
    try:
        caco2_data = ADME(name='Caco2_Wang')
        caco2_df = caco2_data.get_data()
        datasets['caco2'] = caco2_df
        logger.info(f"  ✅ Caco-2: {len(caco2_df)} compounds")
    except Exception as e:
        logger.warning(f"  ⚠️  Caco-2 failed: {e}")
    
    return datasets


def merge_tdc_datasets(datasets: Dict[str, pd.DataFrame], output_path: Path):
    """
    Merge TDC datasets into a unified PK parameters table
    
    Merges on 'Drug' (name) or 'Drug_ID' (SMILES/identifier)
    """
    logger.info("\n" + "="*80)
    logger.info("MERGING TDC DATASETS")
    logger.info("="*80)
    
    if not datasets:
        logger.error("No datasets to merge")
        return None
    
    # Start with the largest dataset as base
    base_key = max(datasets.keys(), key=lambda k: len(datasets[k]))
    merged_df = datasets[base_key].copy()
    merged_df['source'] = base_key
    
    logger.info(f"Base dataset: {base_key} ({len(merged_df)} compounds)")
    
    # Merge other datasets
    for key, df in datasets.items():
        if key == base_key:
            continue
        
        # Try to merge on 'Drug' column (usually SMILES)
        if 'Drug' in merged_df.columns and 'Drug' in df.columns:
            logger.info(f"Merging {key}...")
            
            # Rename 'Y' column to be specific
            df_renamed = df.rename(columns={'Y': f'{key}_value'})
            
            # Merge
            merged_df = merged_df.merge(
                df_renamed[['Drug', f'{key}_value']],
                on='Drug',
                how='outer',
                suffixes=('', f'_{key}')
            )
            
            logger.info(f"  After merge: {len(merged_df)} compounds")
    
    # Save merged dataset
    output_path.parent.mkdir(parents=True, exist_ok=True)
    merged_df.to_csv(output_path, index=False)
    logger.info(f"\n✅ Merged dataset saved to: {output_path}")
    logger.info(f"   Total compounds: {len(merged_df)}")
    logger.info(f"   Columns: {list(merged_df.columns)}")
    
    # Statistics
    logger.info("\n" + "-"*80)
    logger.info("DATASET STATISTICS:")
    logger.info("-"*80)
    for col in merged_df.columns:
        if col.endswith('_value') or col == 'Y':
            non_null = merged_df[col].notna().sum()
            logger.info(f"  {col}: {non_null} non-null values ({non_null/len(merged_df)*100:.1f}%)")
    
    return merged_df


def map_tdc_to_validation_drugs(merged_df: pd.DataFrame, output_path: Path):
    """
    Map TDC data to our VALIDATION_DRUGS using name synonyms
    
    Creates a JSON file with additional PK parameters for each drug
    """
    logger.info("\n" + "="*80)
    logger.info("MAPPING TDC DATA TO VALIDATION_DRUGS")
    logger.info("="*80)
    
    # Drug name mapping: our_name -> [tdc_synonyms]
    DRUG_SYNONYMS = {
        'aspirin': ['acetylsalicylic acid', 'aspirin', '2-acetoxybenzoic acid'],
        'warfarin': ['warfarin', 'coumadin'],
        'midazolam': ['midazolam'],
        'digoxin': ['digoxin'],
        'caffeine': ['caffeine', '1,3,7-trimethylxanthine'],
        'metoprolol': ['metoprolol'],
        'propranolol': ['propranolol'],
        'ibuprofen': ['ibuprofen'],
        'diclofenac': ['diclofenac'],
        'carbamazepine': ['carbamazepine'],
        'atenolol': ['atenolol'],
        'metformin': ['metformin'],
        'furosemide': ['furosemide', 'frusemide'],
        'theophylline': ['theophylline'],
        'phenytoin': ['phenytoin', 'diphenylhydantoin'],
        'ethanol': ['ethanol', 'ethyl alcohol', 'alcohol'],
        'enalapril': ['enalapril'],
        'clopidogrel': ['clopidogrel'],
        'paracetamol': ['acetaminophen', 'paracetamol', 'n-acetyl-p-aminophenol'],
        'simvastatin': ['simvastatin'],
        'amoxicillin': ['amoxicillin', 'amoxycillin'],
        'omeprazole': ['omeprazole'],
        'fluoxetine': ['fluoxetine', 'prozac'],
        'sertraline': ['sertraline', 'zoloft'],
        'paroxetine': ['paroxetine', 'paxil'],
        'citalopram': ['citalopram', 'celexa'],
        'escitalopram': ['escitalopram', 'lexapro'],
        'venlafaxine': ['venlafaxine', 'effexor'],
        'duloxetine': ['duloxetine', 'cymbalta'],
        'desvenlafaxine': ['desvenlafaxine', 'pristiq'],
        'amitriptyline': ['amitriptyline'],
        'nortriptyline': ['nortriptyline'],
        'bupropion': ['bupropion', 'wellbutrin'],
        'mirtazapine': ['mirtazapine', 'remeron'],
        'alprazolam': ['alprazolam', 'xanax'],
        'lorazepam': ['lorazepam', 'ativan'],
        'zolpidem': ['zolpidem', 'ambien'],
        'risperidone': ['risperidone'],
        'quetiapine': ['quetiapine', 'seroquel'],
        'olanzapine': ['olanzapine', 'zyprexa'],
        'lithium': ['lithium', 'lithium carbonate'],
        'lamotrigine': ['lamotrigine', 'lamictal'],
        'valproic_acid': ['valproic acid', 'valproate', 'divalproex'],
        'methylphenidate': ['methylphenidate', 'ritalin'],
        'atomoxetine': ['atomoxetine', 'strattera'],
        'morphine': ['morphine'],
        'oxycodone': ['oxycodone'],
        'tramadol': ['tramadol'],
        'rivaroxaban': ['rivaroxaban', 'xarelto'],
        'apixaban': ['apixaban', 'eliquis'],
        'verapamil': ['verapamil'],
        'diltiazem': ['diltiazem'],
        'amlodipine': ['amlodipine'],
        'vancomycin': ['vancomycin'],
        'gentamicin': ['gentamicin'],
        'meropenem': ['meropenem'],
        'paclitaxel': ['paclitaxel', 'taxol'],
        'doxorubicin': ['doxorubicin', 'adriamycin'],
        'imatinib': ['imatinib', 'gleevec'],
        'tacrolimus': ['tacrolimus', 'prograf'],
        'cyclosporine': ['cyclosporine', 'cyclosporin', 'ciclosporin'],
        'mycophenolic_acid': ['mycophenolic acid', 'mycophenolate'],
    }
    
    # Load existing validation drugs
    from app.plugins.chemistry.services.pbpk.pbpk_validation import VALIDATION_DRUGS
    
    enriched_data = {}
    matched_count = 0
    
    # Convert TDC Drug_ID to lowercase for case-insensitive matching
    merged_df['Drug_ID_lower'] = merged_df['Drug_ID'].str.lower()
    
    for drug_key, lit_data in VALIDATION_DRUGS.items():
        drug_name = lit_data.drug_name
        synonyms = DRUG_SYNONYMS.get(drug_key, [drug_name.lower()])
        
        # Try to find in merged dataset using synonyms
        match = None
        for synonym in synonyms:
            matches = merged_df[merged_df['Drug_ID_lower'].str.contains(synonym.lower(), case=False, na=False, regex=False)]
            if len(matches) > 0:
                match = matches.iloc[0]
                break
        
        if match is not None:
            enriched_data[drug_key] = {
                'drug_name': drug_name,
                'smiles': match.get('Drug', None),
                'drug_id': match.get('Drug_ID', None),
                'tdc_vdss': float(match['vdss_value']) if pd.notna(match.get('vdss_value')) else None,
                'tdc_half_life': float(match['half_life_value']) if pd.notna(match.get('half_life_value')) else None,
                'tdc_clearance': float(match['clearance_value']) if pd.notna(match.get('clearance_value')) else None,
                'tdc_bioavailability': float(match['bioavailability_value']) if pd.notna(match.get('bioavailability_value')) else None,
                'tdc_lipophilicity': float(match['lipophilicity_value']) if pd.notna(match.get('lipophilicity_value')) else None,
                'tdc_solubility': float(match['solubility_value']) if pd.notna(match.get('solubility_value')) else None,
                'tdc_hia': float(match['hia_value']) if pd.notna(match.get('hia_value')) else None,
                'tdc_caco2': float(match['caco2_value']) if pd.notna(match.get('caco2_value')) else None,
            }
            
            matched_count += 1
            logger.info(f"✅ {drug_name}: Found TDC data (matched via synonym)")
        else:
            logger.info(f"⚠️  {drug_name}: No TDC match found")
            enriched_data[drug_key] = {'drug_name': drug_name, 'tdc_match': False}
    
    # Save enriched data
    with open(output_path, 'w') as f:
        json.dump(enriched_data, f, indent=2)
    
    logger.info(f"\n✅ Enriched data saved to: {output_path}")
    
    matched_count = sum(1 for v in enriched_data.values() if v.get('tdc_match', True))
    logger.info(f"   Matched: {matched_count}/{len(VALIDATION_DRUGS)} drugs")
    
    return enriched_data


def download_drugbank_data(api_key: Optional[str] = None):
    """
    Download data from DrugBank
    
    Requires: DrugBank API key or downloaded XML/CSV files
    
    Note: DrugBank requires account + license (free for academic)
    """
    logger.info("\n" + "="*80)
    logger.info("DRUGBANK DATA DOWNLOAD")
    logger.info("="*80)
    
    if not api_key:
        logger.warning("⚠️  No DrugBank API key provided")
        logger.info("   To get API key:")
        logger.info("   1. Create account at https://go.drugbank.com/")
        logger.info("   2. Request academic license (free)")
        logger.info("   3. Download 'Structured Pharmacology' dataset")
        logger.info("   4. Or use API key with this script")
        return None
    
    # TODO: Implement DrugBank API integration
    logger.info("DrugBank API integration - TO BE IMPLEMENTED")
    logger.info("For now, manually download from: https://go.drugbank.com/datasets")
    
    return None


def main():
    """Main execution"""
    parser = argparse.ArgumentParser(description='Download PK datasets from public sources')
    parser.add_argument('--source', choices=['tdc', 'drugbank', 'all'], default='tdc',
                       help='Data source to download')
    parser.add_argument('--output', type=str, default=None,
                       help='Output directory (default: uses F:\\ drive /mnt/f/datasets/pbpk/)')
    parser.add_argument('--drugbank-key', type=str, default=None,
                       help='DrugBank API key (optional)')
    
    args = parser.parse_args()
    
    logger.info("\n" + "#"*80)
    logger.info("#  DARWIN PBPK - PK Dataset Download")
    logger.info("#"*80 + "\n")
    
    # Check storage space first
    logger.info("Checking storage space...")
    storage = check_storage_space()
    for name, info in storage.items():
        if 'error' not in info:
            logger.info(
                f"  {name}: {info['free_gb']:.1f} GB free / "
                f"{info['total_gb']:.1f} GB total ({info['used_percent']:.1f}% used)"
            )
    
    # Use configured paths if output not specified
    if args.output is None:
        if args.source == 'tdc':
            output_dir = TDC_DATASETS_PATH
        elif args.source == 'drugbank':
            output_dir = DRUGBANK_DATASETS_PATH
        else:
            output_dir = PKDB_DATASETS_PATH
        logger.info(f"\nUsing configured path: {output_dir}")
    else:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"\nUsing custom path: {output_dir}")
    
    logger.info("")
    
    # Download TDC data
    if args.source in ['tdc', 'all']:
        logger.info("📥 Downloading data from Therapeutics Data Commons (TDC)...")
        tdc_datasets = download_tdc_admet_data()
        
        if tdc_datasets:
            # Merge datasets
            merged_path = output_dir / 'tdc_merged_admet.csv'
            merged_df = merge_tdc_datasets(tdc_datasets, merged_path)
            
            # Map to validation drugs
            if merged_df is not None:
                enriched_path = output_dir / 'validation_drugs_tdc_enriched.json'
                map_tdc_to_validation_drugs(merged_df, enriched_path)
    
    # Download DrugBank data
    if args.source in ['drugbank', 'all']:
        logger.info("\n📥 Downloading data from DrugBank...")
        download_drugbank_data(args.drugbank_key)
    
    logger.info("\n" + "#"*80)
    logger.info("#  DOWNLOAD COMPLETE")
    logger.info("#"*80)
    logger.info(f"\nOutput directory: {output_dir.absolute()}")


if __name__ == "__main__":
    main()

