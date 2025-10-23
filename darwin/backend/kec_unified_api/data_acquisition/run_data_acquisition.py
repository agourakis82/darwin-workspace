"""
Complete Data Acquisition Pipeline
===================================

End-to-end pipeline for acquiring REAL clinical PK data for prospective validation.

Workflow:
1. Download FDA Clinical Pharmacology reviews
2. Extract PK parameters from PDFs
3. Validate data quality
4. Build standardized dataset
5. Generate reports

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import logging
from pathlib import Path
from typing import List
import json

from fda_scraper import FDAScraper, FDADrug, get_common_drugs_list
from pk_data_extractor import PKDataExtractor
from data_validator import DataValidator
from dataset_builder import DatasetBuilder

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataAcquisitionPipeline:
    """
    Complete data acquisition pipeline
    
    Usage:
    ------
    >>> pipeline = DataAcquisitionPipeline(output_dir="./validation_data")
    >>> pipeline.run(n_drugs=30)
    """
    
    def __init__(self, output_dir: str = "./fda_validation_data"):
        """
        Initialize pipeline
        
        Parameters:
        -----------
        output_dir : str
            Output directory for all data
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.pdfs_dir = self.output_dir / "pdfs"
        self.extracted_dir = self.output_dir / "extracted"
        self.validated_dir = self.output_dir / "validated"
        self.final_dir = self.output_dir / "final"
        
        for dir in [self.pdfs_dir, self.extracted_dir, self.validated_dir, self.final_dir]:
            dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.scraper = FDAScraper(output_dir=str(self.pdfs_dir))
        self.extractor = PKDataExtractor()
        self.validator = DataValidator()
        self.builder = DatasetBuilder(validator=self.validator)
        
        logger.info(f"Pipeline initialized. Output: {self.output_dir}")
    
    def run(
        self,
        n_drugs: int = 30,
        download_only: bool = False,
        extract_only: bool = False
    ):
        """
        Run complete pipeline
        
        Parameters:
        -----------
        n_drugs : int
            Number of drugs to process
        download_only : bool
            Only download PDFs (don't extract)
        extract_only : bool
            Only extract from existing PDFs (don't download)
        """
        print("\n" + "="*80)
        print("DATA ACQUISITION PIPELINE - PHASE 1.1")
        print("="*80)
        print(f"\nTarget: {n_drugs} drugs")
        print(f"Output: {self.output_dir}\n")
        
        # Step 1: Get drug list
        drug_list = get_common_drugs_list()[:n_drugs]
        logger.info(f"Selected {len(drug_list)} drugs for processing")
        
        # Step 2: Download FDA reviews
        if not extract_only:
            print("\n" + "-"*80)
            print("STEP 1: DOWNLOADING FDA REVIEWS")
            print("-"*80)
            downloaded_reviews = self._download_reviews(drug_list)
            
            # Save download metadata
            download_meta_file = self.pdfs_dir / "download_metadata.json"
            self.scraper.save_metadata(downloaded_reviews, download_meta_file)
            
            if download_only:
                print(f"\n✅ Download complete. PDFs saved to: {self.pdfs_dir}")
                return
        else:
            # Load existing PDFs
            downloaded_reviews = self._load_existing_pdfs()
        
        # Step 3: Extract PK data
        print("\n" + "-"*80)
        print("STEP 2: EXTRACTING PK DATA FROM PDFs")
        print("-"*80)
        pk_data_list = self._extract_pk_data(downloaded_reviews)
        
        # Save extracted data
        extracted_file = self.extracted_dir / "extracted_pk_data.json"
        self.extractor.save_to_json(pk_data_list, extracted_file)
        
        # Step 4: Validate data
        print("\n" + "-"*80)
        print("STEP 3: VALIDATING DATA QUALITY")
        print("-"*80)
        validation_report = self._validate_data(pk_data_list)
        
        # Step 5: Build standardized dataset
        print("\n" + "-"*80)
        print("STEP 4: BUILDING STANDARDIZED DATASET")
        print("-"*80)
        final_dataset = self._build_dataset(pk_data_list)
        
        # Step 6: Generate final reports
        print("\n" + "-"*80)
        print("STEP 5: GENERATING REPORTS")
        print("-"*80)
        self._generate_reports(final_dataset, validation_report)
        
        # Final summary
        print("\n" + "="*80)
        print("PIPELINE COMPLETE")
        print("="*80)
        print(f"\n📊 Summary:")
        print(f"   Drugs processed: {len(drug_list)}")
        print(f"   PDFs downloaded: {len(downloaded_reviews)}")
        print(f"   PK datasets extracted: {len(pk_data_list)}")
        print(f"   Valid drugs in final dataset: {len(final_dataset)}")
        print(f"\n📁 Output files:")
        print(f"   PDFs: {self.pdfs_dir}")
        print(f"   Extracted data: {self.extracted_dir}")
        print(f"   Validation report: {self.validated_dir}")
        print(f"   Final dataset: {self.final_dir}")
        print(f"\n✅ Ready for prospective validation!")
        print("="*80 + "\n")
    
    def _download_reviews(self, drug_list: List[dict]) -> List:
        """Download FDA reviews for drugs"""
        all_reviews = []
        
        for drug_info in drug_list:
            drug = FDADrug(
                name=drug_info['name'],
                active_ingredient=drug_info['active'],
                application_number=drug_info['nda']
            )
            
            logger.info(f"Processing: {drug.name}")
            
            # Get potential reviews
            reviews = self.scraper.get_drug_reviews(drug)
            
            # Download
            results = self.scraper.download_reviews(reviews, show_progress=False)
            all_reviews.extend(results['successful'])
        
        return all_reviews
    
    def _load_existing_pdfs(self) -> List:
        """Load existing PDFs from directory"""
        logger.info("Loading existing PDFs...")
        
        # This is a placeholder - in real implementation would scan directory
        # and create FDAReview objects from existing files
        
        return []
    
    def _extract_pk_data(self, reviews: List) -> List:
        """Extract PK data from downloaded PDFs"""
        pk_data_list = []
        
        for review in reviews:
            if not review.local_path:
                continue
            
            logger.info(f"Extracting from: {review.local_path.name}")
            
            extracted = self.extractor.extract_from_pdf(
                review.local_path,
                drug_name=review.drug.name
            )
            
            pk_data_list.extend(extracted)
        
        return pk_data_list
    
    def _validate_data(self, pk_data_list: List) -> dict:
        """Validate extracted PK data"""
        batch_result = self.validator.validate_batch(pk_data_list)
        
        # Save validation report
        report_file = self.validated_dir / "validation_report.json"
        self.validator.generate_report(pk_data_list, report_file)
        
        # Print summary
        print(f"\n   Total entries: {batch_result['total']}")
        print(f"   Valid: {batch_result['valid']}")
        print(f"   Invalid: {batch_result['invalid']}")
        print(f"   Mean quality score: {batch_result['mean_quality_score']:.1f}")
        
        return batch_result
    
    def _build_dataset(self, pk_data_list: List) -> List:
        """Build standardized validation dataset"""
        drugs = self.builder.build_from_pk_data(pk_data_list, min_quality_score=50.0)
        
        # Save in both formats
        json_file = self.final_dir / "validation_dataset.json"
        csv_file = self.final_dir / "validation_dataset.csv"
        
        self.builder.save_dataset(drugs, json_file, format="json")
        self.builder.save_dataset(drugs, csv_file, format="csv")
        
        print(f"\n   Final dataset: {len(drugs)} drugs")
        print(f"   Saved to:")
        print(f"      JSON: {json_file}")
        print(f"      CSV: {csv_file}")
        
        return drugs
    
    def _generate_reports(self, drugs: List, validation_report: dict):
        """Generate summary reports"""
        # Dataset summary
        summary_file = self.final_dir / "dataset_summary.json"
        self.builder.generate_summary_report(drugs, summary_file)
        
        # Overall pipeline report
        pipeline_report = {
            'pipeline_version': '1.0.0',
            'output_directory': str(self.output_dir),
            'validation_summary': {
                'total_validated': validation_report['total'],
                'valid_count': validation_report['valid'],
                'invalid_count': validation_report['invalid'],
                'mean_quality': validation_report['mean_quality_score']
            },
            'final_dataset': {
                'n_drugs': len(drugs),
                'output_files': {
                    'json': str(self.final_dir / "validation_dataset.json"),
                    'csv': str(self.final_dir / "validation_dataset.csv"),
                    'summary': str(summary_file)
                }
            },
            'ready_for_validation': len(drugs) >= 20
        }
        
        pipeline_report_file = self.output_dir / "pipeline_report.json"
        with open(pipeline_report_file, 'w') as f:
            json.dump(pipeline_report, f, indent=2)
        
        print(f"\n   Pipeline report: {pipeline_report_file}")


def main():
    """
    Main entry point
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Data Acquisition Pipeline for PBPK Prospective Validation"
    )
    parser.add_argument(
        '--n-drugs',
        type=int,
        default=30,
        help='Number of drugs to process (default: 30)'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='./fda_validation_data',
        help='Output directory (default: ./fda_validation_data)'
    )
    parser.add_argument(
        '--download-only',
        action='store_true',
        help='Only download PDFs (don\'t extract)'
    )
    parser.add_argument(
        '--extract-only',
        action='store_true',
        help='Only extract from existing PDFs (don\'t download)'
    )
    
    args = parser.parse_args()
    
    # Run pipeline
    pipeline = DataAcquisitionPipeline(output_dir=args.output_dir)
    pipeline.run(
        n_drugs=args.n_drugs,
        download_only=args.download_only,
        extract_only=args.extract_only
    )


if __name__ == "__main__":
    main()


