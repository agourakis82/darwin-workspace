"""
Data Acquisition Module - Phase 1.1 of Roadmap
===============================================

Tools for acquiring REAL clinical pharmacokinetic data from:
- FDA Clinical Pharmacology Reviews
- EMA Public Assessment Reports
- ClinicalTrials.gov
- Published literature
- Public PK databases

This data will be used for PROSPECTIVE validation (never for calibration).

Components:
-----------
- FDAScraper: Download FDA Clinical Pharmacology reviews
- PKDataExtractor: Extract PK parameters from PDFs
- DataValidator: Validate data quality
- DatasetBuilder: Build standardized datasets
- DataAcquisitionPipeline: Complete end-to-end pipeline

Usage:
------
>>> from data_acquisition import DataAcquisitionPipeline
>>> pipeline = DataAcquisitionPipeline(output_dir="./validation_data")
>>> pipeline.run(n_drugs=30)

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

from .fda_scraper import FDAScraper, FDADrug, FDAReview, get_common_drugs_list
from .pk_data_extractor import PKDataExtractor, PKParameters
from .data_validator import DataValidator, ValidationResult
from .dataset_builder import DatasetBuilder, StandardizedDrug
from .run_data_acquisition import DataAcquisitionPipeline

__all__ = [
    # Main classes
    'FDAScraper',
    'PKDataExtractor',
    'DataValidator',
    'DatasetBuilder',
    'DataAcquisitionPipeline',
    
    # Data classes
    'FDADrug',
    'FDAReview',
    'PKParameters',
    'ValidationResult',
    'StandardizedDrug',
    
    # Utilities
    'get_common_drugs_list',
]

__version__ = '1.0.0'
__author__ = 'Dr. Demetrios Chiuratto Agourakis'

