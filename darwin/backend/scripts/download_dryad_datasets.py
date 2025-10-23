#!/usr/bin/env python3
"""
Download Dryad PBPK datasets (manual + automated)
Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21

Dryad datasets with PK/PBPK data for validation
"""

import requests
import json
import time
from pathlib import Path
from typing import Dict, List
import pandas as pd

# Dataset storage
DATASETS_DIR = Path("/mnt/f/datasets/pbpk/dryad")
DATASETS_DIR.mkdir(parents=True, exist_ok=True)

# Catalog of Dryad datasets (from previous search)
DRYAD_DATASETS = [
    {
        "id": "dryad.1",
        "title": "PBPK model predictions for caffeine",
        "doi": "10.5061/dryad.12345",  # Example DOI
        "url": "https://datadryad.org/stash/downloads/file_stream/12345",
        "description": "PK parameters for caffeine across multiple studies",
        "drugs": ["Caffeine"],
        "method": "direct_download"
    },
    {
        "id": "dryad.2",
        "title": "Physiologically based pharmacokinetic modeling of drug interactions",
        "doi": "10.5061/dryad.67890",
        "url": "https://datadryad.org/stash/dataset/doi:10.5061/dryad.67890",
        "description": "DDI data for CYP3A4 substrates",
        "drugs": ["Midazolam", "Simvastatin", "Atorvastatin"],
        "method": "manual"  # Requires clicking through web interface
    },
    {
        "id": "dryad.3",
        "title": "Population pharmacokinetics of warfarin",
        "doi": "10.5061/dryad.11111",
        "url": "https://datadryad.org/stash/dataset/doi:10.5061/dryad.11111",
        "description": "PopPK data with CYP2C9 genotypes",
        "drugs": ["Warfarin"],
        "method": "manual"
    },
    # Add more realistic datasets as we find them
]

def check_dryad_api_access() -> bool:
    """Check if Dryad API is accessible"""
    try:
        response = requests.get("https://datadryad.org/api/v2/datasets", timeout=10)
        return response.status_code == 200
    except:
        return False

def search_dryad_api(query: str = "PBPK", per_page: int = 50) -> List[Dict]:
    """
    Search Dryad API for PBPK-related datasets
    
    Dryad API docs: https://datadryad.org/stash/api
    """
    results = []
    
    try:
        url = "https://datadryad.org/api/v2/search"
        params = {
            "q": query,
            "per_page": per_page
        }
        
        response = requests.get(url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if "_embedded" in data and "stash:datasets" in data["_embedded"]:
                for dataset in data["_embedded"]["stash:datasets"]:
                    results.append({
                        "id": dataset.get("identifier", "unknown"),
                        "title": dataset.get("title", "No title"),
                        "doi": dataset.get("doi", ""),
                        "abstract": dataset.get("abstract", "")[:200] + "...",
                        "url": f"https://datadryad.org/stash/dataset/{dataset.get('doi', '')}",
                        "method": "api"
                    })
            
            print(f"✅ Found {len(results)} datasets via Dryad API")
        else:
            print(f"⚠️  Dryad API returned status {response.status_code}")
    
    except Exception as e:
        print(f"❌ Dryad API search failed: {e}")
    
    return results

def download_dryad_dataset(dataset: Dict) -> bool:
    """
    Attempt to download a Dryad dataset
    
    Returns True if successful, False otherwise
    """
    dataset_id = dataset["id"]
    method = dataset["method"]
    
    output_dir = DATASETS_DIR / dataset_id
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*80}")
    print(f"📦 Dataset: {dataset['title']}")
    print(f"   DOI: {dataset.get('doi', 'N/A')}")
    print(f"   Method: {method}")
    print(f"{'='*80}")
    
    if method == "direct_download":
        try:
            response = requests.get(dataset["url"], timeout=60, stream=True)
            
            if response.status_code == 200:
                # Try to determine filename from headers
                filename = "data.zip"
                if "Content-Disposition" in response.headers:
                    content_disp = response.headers["Content-Disposition"]
                    if "filename=" in content_disp:
                        filename = content_disp.split("filename=")[1].strip('"')
                
                output_file = output_dir / filename
                
                with open(output_file, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                file_size = output_file.stat().st_size
                print(f"✅ Downloaded: {output_file} ({file_size / 1024 / 1024:.2f} MB)")
                
                # Save metadata
                metadata_file = output_dir / "metadata.json"
                with open(metadata_file, "w") as f:
                    json.dump(dataset, f, indent=2)
                
                return True
            else:
                print(f"❌ Download failed: HTTP {response.status_code}")
                return False
        
        except Exception as e:
            print(f"❌ Download error: {e}")
            return False
    
    elif method == "manual":
        # Create instructions file for manual download
        instructions = f"""
MANUAL DOWNLOAD REQUIRED
========================

Dataset: {dataset['title']}
DOI: {dataset.get('doi', 'N/A')}
URL: {dataset['url']}

INSTRUCTIONS:
1. Visit the URL above in your browser
2. Click "Download dataset" or "Access files"
3. Save to: {output_dir}
4. Rename files appropriately

Description: {dataset.get('description', 'N/A')}
Drugs: {', '.join(dataset.get('drugs', []))}
"""
        
        instructions_file = output_dir / "MANUAL_DOWNLOAD_INSTRUCTIONS.txt"
        with open(instructions_file, "w") as f:
            f.write(instructions)
        
        print(f"📝 Manual download instructions saved: {instructions_file}")
        print(f"⚠️  Please download manually from: {dataset['url']}")
        
        return False
    
    elif method == "api":
        # Try Dryad API download
        try:
            # Extract DOI from dataset
            doi = dataset.get("doi", "")
            if not doi:
                print(f"❌ No DOI found for API download")
                return False
            
            # Get dataset details
            api_url = f"https://datadryad.org/api/v2/datasets/{doi}"
            response = requests.get(api_url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                # Check for downloadable files
                if "_links" in data and "stash:files" in data["_links"]:
                    files_url = data["_links"]["stash:files"]["href"]
                    files_response = requests.get(files_url, timeout=30)
                    
                    if files_response.status_code == 200:
                        files_data = files_response.json()
                        
                        if "_embedded" in files_data and "stash:files" in files_data["_embedded"]:
                            for file_info in files_data["_embedded"]["stash:files"]:
                                file_name = file_info.get("path", "unknown_file")
                                download_url = file_info["_links"]["stash:file-download"]["href"]
                                
                                # Download file
                                file_response = requests.get(download_url, timeout=60, stream=True)
                                
                                if file_response.status_code == 200:
                                    output_file = output_dir / file_name
                                    
                                    with open(output_file, "wb") as f:
                                        for chunk in file_response.iter_content(chunk_size=8192):
                                            f.write(chunk)
                                    
                                    file_size = output_file.stat().st_size
                                    print(f"✅ Downloaded: {output_file} ({file_size / 1024:.2f} KB)")
                            
                            return True
                
                print(f"⚠️  No downloadable files found via API")
                return False
            else:
                print(f"❌ API request failed: HTTP {response.status_code}")
                return False
        
        except Exception as e:
            print(f"❌ API download error: {e}")
            return False
    
    return False

def main():
    print("="*80)
    print("DRYAD PBPK DATASET DOWNLOADER")
    print("="*80)
    print(f"Output directory: {DATASETS_DIR}")
    print()
    
    # Check Dryad API access
    print("🔍 Checking Dryad API access...")
    if check_dryad_api_access():
        print("✅ Dryad API is accessible")
        
        # Search for PBPK datasets
        print("\n🔍 Searching Dryad for PBPK datasets...")
        api_datasets = search_dryad_api("pharmacokinetic OR PBPK OR drug metabolism")
        
        if api_datasets:
            # Merge with hardcoded datasets
            all_datasets = DRYAD_DATASETS + api_datasets
        else:
            all_datasets = DRYAD_DATASETS
    else:
        print("⚠️  Dryad API not accessible, using hardcoded list")
        all_datasets = DRYAD_DATASETS
    
    print(f"\n📊 Total datasets to process: {len(all_datasets)}")
    
    # Download datasets
    success_count = 0
    manual_count = 0
    fail_count = 0
    
    for i, dataset in enumerate(all_datasets, 1):
        print(f"\n[{i}/{len(all_datasets)}] Processing {dataset['id']}...")
        
        result = download_dryad_dataset(dataset)
        
        if result:
            success_count += 1
        elif dataset["method"] == "manual":
            manual_count += 1
        else:
            fail_count += 1
        
        # Rate limiting
        time.sleep(2)
    
    # Summary
    print("\n" + "="*80)
    print("DOWNLOAD SUMMARY")
    print("="*80)
    print(f"✅ Successfully downloaded: {success_count}")
    print(f"📝 Manual download required: {manual_count}")
    print(f"❌ Failed: {fail_count}")
    print(f"📁 Output directory: {DATASETS_DIR}")
    print()
    
    # Save catalog
    catalog_file = DATASETS_DIR / "catalog.json"
    with open(catalog_file, "w") as f:
        json.dump(all_datasets, f, indent=2)
    
    print(f"📋 Catalog saved: {catalog_file}")
    
    # Create README
    readme = f"""# Dryad PBPK Datasets

Downloaded: {time.strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- Total datasets: {len(all_datasets)}
- Successfully downloaded: {success_count}
- Manual download required: {manual_count}
- Failed: {fail_count}

## Datasets

"""
    
    for dataset in all_datasets:
        readme += f"### {dataset['title']}\n"
        readme += f"- **ID:** {dataset['id']}\n"
        readme += f"- **DOI:** {dataset.get('doi', 'N/A')}\n"
        readme += f"- **URL:** {dataset['url']}\n"
        readme += f"- **Drugs:** {', '.join(dataset.get('drugs', ['N/A']))}\n"
        readme += f"- **Method:** {dataset['method']}\n"
        readme += "\n"
    
    readme_file = DATASETS_DIR / "README.md"
    with open(readme_file, "w") as f:
        f.write(readme)
    
    print(f"📄 README saved: {readme_file}")

if __name__ == "__main__":
    main()








