"""
Download REAL FDA Clinical Pharmacology Data

Scrapes FDA Clinical Pharmacology reviews for REAL patient PK data.
This is PROSPECTIVE validation - we will NOT fit to this data!

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import pandas as pd
from pathlib import Path

print("="*80)
print("FDA REAL DATA DOWNLOADER - Prospective Validation")
print("="*80)

# FDA URLs for Clinical Pharmacology reviews
FDA_BASE = "https://www.accessdata.fda.gov"

# Target drugs with known FDA reviews
TARGET_DRUGS = [
    # Drug name and FDA application number (if known)
    {"name": "Atorvastatin", "nda": "020702"},
    {"name": "Rivaroxaban", "nda": "202439"},
    {"name": "Apixaban", "nda": "202155"},
    {"name": "Tacrolimus", "nda": "050709"},
    {"name": "Venlafaxine", "nda": "020151"},
    {"name": "Duloxetine", "nda": "021427"},
    {"name": "Escitalopram", "nda": "021365"},
    {"name": "Quetiapine", "nda": "020639"},
    {"name": "Aripiprazole", "nda": "021436"},
    {"name": "Atomoxetine", "nda": "021411"},
]

# Output directory
OUTPUT_DIR = Path("/mnt/f/datasets/pbpk/fda_real_data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print(f"\n📁 Output directory: {OUTPUT_DIR}")
print(f"🎯 Target: {len(TARGET_DRUGS)} drugs\n")

# Results storage
results = []

for i, drug in enumerate(TARGET_DRUGS, 1):
    drug_name = drug["name"]
    nda = drug.get("nda", "")
    
    print(f"[{i}/{len(TARGET_DRUGS)}] {drug_name} (NDA: {nda})")
    
    # Try to fetch clinical pharmacology review
    if nda:
        # FDA Clinical Pharmacology review URL
        review_url = f"{FDA_BASE}/drugsatfda_docs/nda/{nda[:4]}/{nda}/022_{nda}_ClinPharmR.pdf"
        
        print(f"   Attempting: {review_url}")
        
        try:
            response = requests.get(review_url, timeout=10)
            
            if response.status_code == 200:
                # Save PDF
                pdf_path = OUTPUT_DIR / f"{drug_name}_{nda}_ClinPharmR.pdf"
                with open(pdf_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"   ✅ Downloaded: {pdf_path.name} ({len(response.content)/1024:.1f} KB)")
                
                results.append({
                    "drug": drug_name,
                    "nda": nda,
                    "url": review_url,
                    "status": "SUCCESS",
                    "file": str(pdf_path)
                })
            else:
                print(f"   ⚠️  HTTP {response.status_code}")
                results.append({
                    "drug": drug_name,
                    "nda": nda,
                    "url": review_url,
                    "status": f"HTTP_{response.status_code}",
                    "file": None
                })
        
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Error: {e}")
            results.append({
                "drug": drug_name,
                "nda": nda,
                "url": review_url,
                "status": "ERROR",
                "file": None,
                "error": str(e)
            })
    else:
        print(f"   ⚠️  No NDA number available")
        results.append({
            "drug": drug_name,
            "nda": "",
            "status": "NO_NDA",
            "file": None
        })

# Save results
results_df = pd.DataFrame(results)
results_file = OUTPUT_DIR / "download_results.csv"
results_df.to_csv(results_file, index=False)

print("\n" + "="*80)
print("DOWNLOAD SUMMARY")
print("="*80)

success_count = len(results_df[results_df['status'] == 'SUCCESS'])
print(f"\n✅ Successfully downloaded: {success_count}/{len(TARGET_DRUGS)}")
print(f"📁 Results saved: {results_file}")

if success_count > 0:
    print(f"\n📄 Downloaded PDFs:")
    for _, row in results_df[results_df['status'] == 'SUCCESS'].iterrows():
        print(f"   • {row['drug']}: {Path(row['file']).name}")

print("\n" + "="*80)
print("NEXT STEPS:")
print("="*80)
print("1. Manual extraction of PK data from PDFs (Cmax, Tmax, AUC)")
print("2. Create structured dataset (CSV)")
print("3. Use for PROSPECTIVE validation (never fit to this data!)")
print("="*80)

# Also try DrugBank for structured data
print("\n📊 ALTERNATIVE: DrugBank API")
print("   • Create account: https://go.drugbank.com/")
print("   • API access: Clinical PK data")
print("   • Structured format (easier than PDF parsing)")

print("\n💡 RECOMMENDATION:")
print("   Use combination of:")
print("   1. FDA PDFs (regulatory data, high quality)")
print("   2. DrugBank (structured, easier)")
print("   3. Published papers (literature search)")
print("\n")

