"""
Download Public PK Datasets for PBPK Validation

Sources:
1. Dryad.org - Research data repository
2. Zenodo.org - Open science platform
3. PubMed PMC Open Access - Supplementary materials
4. FDA Clinical Pharmacology Reviews
5. EMA Public Assessment Reports

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import requests
import json
import time
from pathlib import Path
from typing import List, Dict
import pandas as pd

print("="*80)
print("PUBLIC PK DATASETS DOWNLOADER")
print("="*80)

# Output directory
output_dir = Path(__file__).parent.parent / "data" / "external_pk"
output_dir.mkdir(parents=True, exist_ok=True)

print(f"\n📁 Output directory: {output_dir}")

#############################################################################
# Source 1: Zenodo - Open Science Platform
#############################################################################

print("\n" + "="*80)
print("SOURCE 1: ZENODO - Open Science Platform")
print("="*80)

# Zenodo API for pharmacokinetic datasets
zenodo_queries = [
    "pharmacokinetics human",
    "PBPK modeling",
    "clinical pharmacology",
    "drug clearance",
    "population pharmacokinetics"
]

zenodo_datasets = []

for query in zenodo_queries:
    print(f"\n🔍 Searching Zenodo: '{query}'...")
    try:
        url = "https://zenodo.org/api/records"
        params = {
            "q": query,
            "size": 5,
            "sort": "mostrecent",
            "type": "dataset"
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            hits = data.get('hits', {}).get('hits', [])
            
            print(f"   Found {len(hits)} datasets")
            
            for hit in hits:
                metadata = hit.get('metadata', {})
                title = metadata.get('title', 'Unknown')
                doi = metadata.get('doi', 'N/A')
                description = metadata.get('description', '')[:200]
                
                # Check if relevant to PK
                if any(kw in title.lower() or kw in description.lower() 
                      for kw in ['pharmacokinetic', 'pk', 'drug', 'clearance', 'pbpk']):
                    
                    zenodo_datasets.append({
                        'source': 'Zenodo',
                        'title': title,
                        'doi': doi,
                        'url': f"https://doi.org/{doi}",
                        'description': description,
                        'query': query
                    })
                    
                    print(f"   ✅ {title[:60]}...")
                    print(f"      DOI: {doi}")
        else:
            print(f"   ❌ Error: status {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    time.sleep(1)  # Rate limiting

print(f"\n📊 Total Zenodo datasets found: {len(zenodo_datasets)}")

# Save Zenodo results
zenodo_file = output_dir / "zenodo_pk_datasets.json"
with open(zenodo_file, 'w') as f:
    json.dump(zenodo_datasets, f, indent=2)
print(f"   Saved: {zenodo_file}")

#############################################################################
# Source 2: Dryad - Research Data Repository
#############################################################################

print("\n" + "="*80)
print("SOURCE 2: DRYAD - Research Data Repository")
print("="*80)

# Dryad API for pharmacokinetic datasets
dryad_queries = [
    "pharmacokinetics",
    "PBPK",
    "clearance",
    "drug metabolism"
]

dryad_datasets = []

for query in dryad_queries:
    print(f"\n🔍 Searching Dryad: '{query}'...")
    try:
        url = "https://datadryad.org/api/v2/search"
        params = {
            "q": query,
            "per_page": 5
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('_embedded', {}).get('stash:datasets', [])
            
            print(f"   Found {len(items)} datasets")
            
            for item in items:
                title = item.get('title', 'Unknown')
                identifier = item.get('identifier', 'N/A')
                abstract = item.get('abstract', '')[:200]
                
                dryad_datasets.append({
                    'source': 'Dryad',
                    'title': title,
                    'identifier': identifier,
                    'url': f"https://datadryad.org/stash/dataset/{identifier}",
                    'abstract': abstract,
                    'query': query
                })
                
                print(f"   ✅ {title[:60]}...")
                print(f"      ID: {identifier}")
        else:
            print(f"   ❌ Error: status {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    time.sleep(1)

print(f"\n📊 Total Dryad datasets found: {len(dryad_datasets)}")

# Save Dryad results
dryad_file = output_dir / "dryad_pk_datasets.json"
with open(dryad_file, 'w') as f:
    json.dump(dryad_datasets, f, indent=2)
print(f"   Saved: {dryad_file}")

#############################################################################
# Source 3: PubMed Central - Open Access Supplementary Files
#############################################################################

print("\n" + "="*80)
print("SOURCE 3: PUBMED CENTRAL - Supplementary PK Data")
print("="*80)

# PubMed Central API for articles with supplementary PK data
pmc_queries = [
    "pharmacokinetics supplementary data",
    "PBPK model parameters",
    "clinical PK data"
]

pmc_articles = []

for query in pmc_queries:
    print(f"\n🔍 Searching PMC: '{query}'...")
    try:
        url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
        params = {
            "db": "pmc",
            "term": query,
            "retmax": 5,
            "retmode": "json",
            "sort": "relevance"
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            ids = data.get('esearchresult', {}).get('idlist', [])
            
            print(f"   Found {len(ids)} articles")
            
            for pmcid in ids:
                # Fetch article details
                detail_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
                detail_params = {
                    "db": "pmc",
                    "id": pmcid,
                    "retmode": "json"
                }
                
                detail_response = requests.get(detail_url, params=detail_params, timeout=10)
                
                if detail_response.status_code == 200:
                    detail_data = detail_response.json()
                    result = detail_data.get('result', {}).get(pmcid, {})
                    
                    title = result.get('title', 'Unknown')
                    
                    pmc_articles.append({
                        'source': 'PubMed Central',
                        'title': title,
                        'pmcid': pmcid,
                        'url': f"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC{pmcid}/",
                        'query': query
                    })
                    
                    print(f"   ✅ PMC{pmcid}: {title[:50]}...")
                
                time.sleep(0.5)  # NCBI rate limit: 3 requests/sec
        else:
            print(f"   ❌ Error: status {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    time.sleep(1)

print(f"\n📊 Total PMC articles found: {len(pmc_articles)}")

# Save PMC results
pmc_file = output_dir / "pmc_pk_articles.json"
with open(pmc_file, 'w') as f:
    json.dump(pmc_articles, f, indent=2)
print(f"   Saved: {pmc_file}")

#############################################################################
# Summary and Documentation
#############################################################################

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

total_sources = len(zenodo_datasets) + len(dryad_datasets) + len(pmc_articles)

print(f"\n📊 TOTAL SOURCES IDENTIFIED: {total_sources}")
print(f"   - Zenodo datasets: {len(zenodo_datasets)}")
print(f"   - Dryad datasets: {len(dryad_datasets)}")
print(f"   - PMC articles: {len(pmc_articles)}")

# Create consolidated catalog
all_sources = []

for ds in zenodo_datasets:
    all_sources.append({
        'source': 'Zenodo',
        'title': ds['title'],
        'url': ds['url'],
        'identifier': ds.get('doi', ''),
        'type': 'dataset'
    })

for ds in dryad_datasets:
    all_sources.append({
        'source': 'Dryad',
        'title': ds['title'],
        'url': ds['url'],
        'identifier': ds.get('identifier', ''),
        'type': 'dataset'
    })

for art in pmc_articles:
    all_sources.append({
        'source': 'PubMed Central',
        'title': art['title'],
        'url': art['url'],
        'identifier': art.get('pmcid', ''),
        'type': 'article'
    })

# Save consolidated catalog
catalog_file = output_dir / "pk_datasets_catalog.json"
with open(catalog_file, 'w') as f:
    json.dump(all_sources, f, indent=2)

# Also save as CSV for easy viewing
catalog_df = pd.DataFrame(all_sources)
catalog_csv = output_dir / "pk_datasets_catalog.csv"
catalog_df.to_csv(catalog_csv, index=False)

print(f"\n📁 FILES CREATED:")
print(f"   1. {zenodo_file.name}")
print(f"   2. {dryad_file.name}")
print(f"   3. {pmc_file.name}")
print(f"   4. {catalog_file.name}")
print(f"   5. {catalog_csv.name}")

print("\n" + "="*80)
print("✅ DATASET SEARCH COMPLETE")
print("="*80)
print(f"\n📝 NEXT STEPS:")
print(f"   1. Review catalog: {catalog_csv}")
print(f"   2. Manually download relevant datasets")
print(f"   3. Extract PK parameters")
print(f"   4. Add to validation dataset")
print(f"   5. Re-run prospective validation")

print("\n⚠️  NOTE:")
print("   Most datasets require MANUAL download due to:")
print("   - Access restrictions (registration required)")
print("   - Custom data formats (not API-accessible)")
print("   - Terms of use (click-through agreements)")
print("\n   This script provides URLs for manual download.")
print("="*80)

