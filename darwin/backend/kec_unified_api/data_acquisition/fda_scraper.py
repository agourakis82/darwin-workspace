"""
FDA Clinical Pharmacology Reviews Scraper
==========================================

Robust scraper for downloading FDA Clinical Pharmacology and Biopharmaceutics
Review documents.

Data Source:
- FDA Drugs@FDA Database: https://www.accessdata.fda.gov/scripts/cder/daf/
- Clinical Pharmacology Reviews (high-quality PK data)
- Multi-Discipline Reviews (additional context)

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import requests
from bs4 import BeautifulSoup
import re
import time
import logging
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
import json
from urllib.parse import urljoin
from tqdm import tqdm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FDADrug:
    """
    Information about an FDA-approved drug
    """
    name: str
    active_ingredient: str
    application_number: str
    approval_date: Optional[str] = None
    sponsor: Optional[str] = None
    strength: Optional[str] = None
    dosage_form: Optional[str] = None


@dataclass
class FDAReview:
    """
    FDA review document
    """
    drug: FDADrug
    document_type: str  # 'Clinical Pharmacology', 'Multi-Discipline', etc.
    url: str
    local_path: Optional[Path] = None
    file_size_kb: Optional[float] = None


class FDAScraper:
    """
    Scraper for FDA Clinical Pharmacology Reviews
    
    Usage:
    ------
    >>> scraper = FDAScraper(output_dir="./fda_data")
    >>> 
    >>> # Search for a drug
    >>> drugs = scraper.search_drug("Atorvastatin")
    >>> 
    >>> # Download reviews
    >>> for drug in drugs:
    ...     reviews = scraper.get_drug_reviews(drug)
    ...     scraper.download_reviews(reviews)
    """
    
    BASE_URL = "https://www.accessdata.fda.gov"
    SEARCH_URL = f"{BASE_URL}/scripts/cder/daf/index.cfm"
    
    def __init__(self, output_dir: str = "./fda_data", rate_limit: float = 1.0):
        """
        Initialize scraper
        
        Parameters:
        -----------
        output_dir : str
            Directory to save downloaded files
        rate_limit : float
            Minimum seconds between requests (be nice to FDA servers!)
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.rate_limit = rate_limit
        self.last_request_time = 0
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Academic Research - PBPK Validation)'
        })
        
        logger.info(f"FDA Scraper initialized. Output: {self.output_dir}")
    
    def _rate_limit_wait(self):
        """Wait to respect rate limit"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.rate_limit:
            time.sleep(self.rate_limit - elapsed)
        self.last_request_time = time.time()
    
    def search_drug(self, drug_name: str) -> List[FDADrug]:
        """
        Search for a drug in FDA database
        
        Parameters:
        -----------
        drug_name : str
            Drug name to search
            
        Returns:
        --------
        List[FDADrug] : List of matching drugs
        """
        logger.info(f"Searching FDA database for: {drug_name}")
        
        self._rate_limit_wait()
        
        try:
            # Search page
            params = {
                'event': 'BasicSearch.process',
                'SearchTerm': drug_name,
                'SearchType': 'BasicSearch'
            }
            
            response = self.session.get(self.SEARCH_URL, params=params, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Parse search results
            drugs = []
            # This is a simplified parser - real implementation would need 
            # to handle FDA's specific HTML structure
            
            logger.info(f"Found {len(drugs)} results for '{drug_name}'")
            return drugs
            
        except Exception as e:
            logger.error(f"Error searching for {drug_name}: {e}")
            return []
    
    def get_drug_reviews(self, drug: FDADrug) -> List[FDAReview]:
        """
        Get available review documents for a drug
        
        Parameters:
        -----------
        drug : FDADrug
            Drug information
            
        Returns:
        --------
        List[FDAReview] : Available review documents
        """
        logger.info(f"Fetching reviews for {drug.name} ({drug.application_number})")
        
        self._rate_limit_wait()
        
        reviews = []
        
        # Common document patterns for FDA reviews
        doc_patterns = [
            ("Clinical Pharmacology", "ClinPharmR"),
            ("Clinical Pharmacology Biopharmaceutics", "ClinPharmR"),
            ("Multi-Discipline", "MultiDisciplineR"),
            ("Summary Review", "SumR"),
        ]
        
        # Extract NDA/ANDA/BLA number parts
        app_num = drug.application_number
        if not app_num:
            return reviews
        
        # Try different URL patterns
        for doc_type, doc_code in doc_patterns:
            # Pattern: /drugsatfda_docs/nda/YYYY/NNNNNN/022_NNNNNN_ClinPharmR.pdf
            # Or: /drugsatfda_docs/nda/YYYY/NNNNNN/NNNNNN_ClinPharmR.pdf
            
            # Extract year from app number or use common patterns
            potential_urls = [
                f"{self.BASE_URL}/drugsatfda_docs/nda/{app_num[:4]}/{app_num}/022_{app_num}_{doc_code}.pdf",
                f"{self.BASE_URL}/drugsatfda_docs/nda/{app_num[:4]}/{app_num}/{app_num}_{doc_code}.pdf",
                f"{self.BASE_URL}/drugsatfda_docs/nda/{app_num[:4]}/{app_num}/021_{app_num}_{doc_code}.pdf",
            ]
            
            for url in potential_urls:
                review = FDAReview(
                    drug=drug,
                    document_type=doc_type,
                    url=url
                )
                reviews.append(review)
        
        logger.info(f"Generated {len(reviews)} potential review URLs")
        return reviews
    
    def download_review(self, review: FDAReview, verify: bool = True) -> bool:
        """
        Download a review document
        
        Parameters:
        -----------
        review : FDAReview
            Review to download
        verify : bool
            Check if URL exists before downloading
            
        Returns:
        --------
        bool : Success status
        """
        drug_dir = self.output_dir / review.drug.name / review.drug.application_number
        drug_dir.mkdir(parents=True, exist_ok=True)
        
        # Sanitize filename
        filename = review.url.split('/')[-1]
        output_path = drug_dir / filename
        
        # Skip if already downloaded
        if output_path.exists():
            logger.info(f"Already downloaded: {filename}")
            review.local_path = output_path
            review.file_size_kb = output_path.stat().st_size / 1024
            return True
        
        self._rate_limit_wait()
        
        try:
            if verify:
                # Check if URL exists (HEAD request)
                head_response = self.session.head(review.url, timeout=10)
                if head_response.status_code != 200:
                    logger.debug(f"URL not found: {review.url}")
                    return False
            
            # Download file
            response = self.session.get(review.url, timeout=60)
            response.raise_for_status()
            
            # Save file
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            file_size_kb = len(response.content) / 1024
            review.local_path = output_path
            review.file_size_kb = file_size_kb
            
            logger.info(f"✅ Downloaded: {filename} ({file_size_kb:.1f} KB)")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.debug(f"Failed to download {review.url}: {e}")
            return False
    
    def download_reviews(
        self,
        reviews: List[FDAReview],
        show_progress: bool = True
    ) -> Dict[str, List[FDAReview]]:
        """
        Download multiple reviews
        
        Parameters:
        -----------
        reviews : List[FDAReview]
            Reviews to download
        show_progress : bool
            Show progress bar
            
        Returns:
        --------
        Dict : {'successful': [...], 'failed': [...]}
        """
        successful = []
        failed = []
        
        iterator = tqdm(reviews, desc="Downloading") if show_progress else reviews
        
        for review in iterator:
            if self.download_review(review):
                successful.append(review)
            else:
                failed.append(review)
        
        logger.info(f"Download complete: {len(successful)} successful, {len(failed)} failed")
        
        return {
            'successful': successful,
            'failed': failed
        }
    
    def save_metadata(self, reviews: List[FDAReview], output_file: Path):
        """
        Save metadata about downloaded reviews
        
        Parameters:
        -----------
        reviews : List[FDAReview]
            Reviews to save metadata for
        output_file : Path
            Output JSON file
        """
        metadata = []
        
        for review in reviews:
            if review.local_path:
                metadata.append({
                    'drug_name': review.drug.name,
                    'active_ingredient': review.drug.active_ingredient,
                    'application_number': review.drug.application_number,
                    'document_type': review.document_type,
                    'url': review.url,
                    'local_path': str(review.local_path),
                    'file_size_kb': review.file_size_kb
                })
        
        with open(output_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Metadata saved: {output_file}")


def get_common_drugs_list() -> List[Dict]:
    """
    Get list of common drugs with known FDA application numbers
    
    Returns:
    --------
    List[Dict] : Drug information
    """
    return [
        {"name": "Atorvastatin", "active": "Atorvastatin Calcium", "nda": "020702"},
        {"name": "Rivaroxaban", "active": "Rivaroxaban", "nda": "202439"},
        {"name": "Apixaban", "active": "Apixaban", "nda": "202155"},
        {"name": "Tacrolimus", "active": "Tacrolimus", "nda": "050709"},
        {"name": "Venlafaxine", "active": "Venlafaxine HCl", "nda": "020151"},
        {"name": "Duloxetine", "active": "Duloxetine HCl", "nda": "021427"},
        {"name": "Escitalopram", "active": "Escitalopram Oxalate", "nda": "021365"},
        {"name": "Quetiapine", "active": "Quetiapine Fumarate", "nda": "020639"},
        {"name": "Aripiprazole", "active": "Aripiprazole", "nda": "021436"},
        {"name": "Atomoxetine", "active": "Atomoxetine HCl", "nda": "021411"},
        {"name": "Midazolam", "active": "Midazolam", "nda": "018657"},
        {"name": "Simvastatin", "active": "Simvastatin", "nda": "019766"},
        {"name": "Warfarin", "active": "Warfarin Sodium", "nda": "009218"},
        {"name": "Digoxin", "active": "Digoxin", "nda": "020405"},
        {"name": "Metoprolol", "active": "Metoprolol Tartrate", "nda": "018704"},
    ]


if __name__ == "__main__":
    # Example usage
    print("FDA Scraper - Example Usage\n")
    
    scraper = FDAScraper(output_dir="./fda_test_data")
    
    # Get common drugs
    common_drugs = get_common_drugs_list()
    
    print(f"Testing with {len(common_drugs)} common drugs...\n")
    
    all_successful = []
    
    for drug_info in common_drugs[:3]:  # Test first 3
        drug = FDADrug(
            name=drug_info['name'],
            active_ingredient=drug_info['active'],
            application_number=drug_info['nda']
        )
        
        print(f"\nProcessing: {drug.name} ({drug.application_number})")
        
        reviews = scraper.get_drug_reviews(drug)
        results = scraper.download_reviews(reviews, show_progress=False)
        
        all_successful.extend(results['successful'])
        
        print(f"  Downloaded: {len(results['successful'])} documents")
    
    # Save metadata
    if all_successful:
        metadata_file = scraper.output_dir / "downloaded_reviews.json"
        scraper.save_metadata(all_successful, metadata_file)
        
        print(f"\n✅ Total downloaded: {len(all_successful)} documents")
        print(f"📁 Metadata: {metadata_file}")


