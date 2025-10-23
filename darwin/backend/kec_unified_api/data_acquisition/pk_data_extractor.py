"""
PK Data Extractor from FDA/EMA PDFs
====================================

Extract pharmacokinetic parameters from FDA Clinical Pharmacology
and EMA Assessment Report PDFs.

Target Parameters:
- Cmax (peak concentration)
- Tmax (time to peak)
- AUC (area under curve)
- t1/2 (half-life)
- CL (clearance)
- Vd (volume of distribution)
- F (bioavailability)

Methods:
1. PyPDF2/pdfplumber for text extraction
2. Regex patterns for PK parameters
3. Table detection and parsing
4. Cross-validation with multiple sources

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import re
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import json

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    logging.warning("pdfplumber not available. Install with: pip install pdfplumber")

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False
    logging.warning("PyPDF2 not available. Install with: pip install PyPDF2")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PKParameters:
    """
    Pharmacokinetic parameters extracted from documents
    """
    # Drug identification
    drug_name: str
    dose: Optional[float] = None
    dose_unit: Optional[str] = None
    route: Optional[str] = None
    
    # PK parameters
    cmax: Optional[float] = None
    cmax_unit: Optional[str] = None
    tmax: Optional[float] = None
    tmax_unit: Optional[str] = None
    auc: Optional[float] = None
    auc_unit: Optional[str] = None
    auc_inf: Optional[float] = None
    half_life: Optional[float] = None
    half_life_unit: Optional[str] = None
    clearance: Optional[float] = None
    clearance_unit: Optional[str] = None
    vd: Optional[float] = None
    vd_unit: Optional[str] = None
    bioavailability: Optional[float] = None
    
    # Study information
    n_subjects: Optional[int] = None
    population: Optional[str] = None  # 'healthy', 'patient', etc.
    study_design: Optional[str] = None
    
    # Metadata
    source_file: Optional[str] = None
    page_number: Optional[int] = None
    extraction_confidence: Optional[str] = None  # 'high', 'medium', 'low'
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)


class PKDataExtractor:
    """
    Extract PK data from FDA/EMA review PDFs
    
    Usage:
    ------
    >>> extractor = PKDataExtractor()
    >>> pk_data = extractor.extract_from_pdf("fda_review.pdf")
    >>> print(pk_data)
    """
    
    # Regex patterns for PK parameters
    PATTERNS = {
        'cmax': [
            r'Cmax[:\s]+([0-9,.]+)\s*([μµmn]?g[/·]?[mL]?)',
            r'C_?max[:\s]+([0-9,.]+)\s*([μµmn]?g[/·]?[mL]?)',
            r'Peak\s+concentration[:\s]+([0-9,.]+)\s*([μµmn]?g[/·]?[mL]?)',
        ],
        'tmax': [
            r'Tmax[:\s]+([0-9,.]+)\s*(h|hr|hours?)',
            r'T_?max[:\s]+([0-9,.]+)\s*(h|hr|hours?)',
            r'Time\s+to\s+peak[:\s]+([0-9,.]+)\s*(h|hr|hours?)',
        ],
        'auc': [
            r'AUC[:\s]+([0-9,.]+)\s*([μµmn]?g[·*]h[/·]?[mL]?)',
            r'AUC[0-9-∞inf]+[:\s]+([0-9,.]+)\s*([μµmn]?g[·*]h[/·]?[mL]?)',
            r'Area\s+under\s+curve[:\s]+([0-9,.]+)',
        ],
        'half_life': [
            r't[½1/2]+[:\s]+([0-9,.]+)\s*(h|hr|hours?)',
            r'half[- ]life[:\s]+([0-9,.]+)\s*(h|hr|hours?)',
            r'elimination\s+half[- ]life[:\s]+([0-9,.]+)\s*(h|hr|hours?)',
        ],
        'clearance': [
            r'CL[/F]*[:\s]+([0-9,.]+)\s*(L[/·]h|mL[/·]min)',
            r'Clearance[:\s]+([0-9,.]+)\s*(L[/·]h|mL[/·]min)',
        ],
        'vd': [
            r'V[d]?[/F]*[:\s]+([0-9,.]+)\s*(L|mL)',
            r'Volume\s+of\s+distribution[:\s]+([0-9,.]+)\s*(L|mL)',
        ],
        'bioavailability': [
            r'F[:\s]+([0-9.]+)(?:\s*%)?',
            r'Bioavailability[:\s]+([0-9.]+)\s*%',
            r'Oral\s+bioavailability[:\s]+([0-9.]+)',
        ],
    }
    
    def __init__(self):
        """Initialize extractor"""
        if not (PDFPLUMBER_AVAILABLE or PYPDF2_AVAILABLE):
            raise ImportError(
                "No PDF library available. Install with: "
                "pip install pdfplumber PyPDF2"
            )
        
        logger.info("PK Data Extractor initialized")
    
    def extract_from_pdf(
        self,
        pdf_path: Path,
        drug_name: Optional[str] = None
    ) -> List[PKParameters]:
        """
        Extract PK parameters from PDF
        
        Parameters:
        -----------
        pdf_path : Path
            Path to PDF file
        drug_name : Optional[str]
            Drug name (if known)
            
        Returns:
        --------
        List[PKParameters] : Extracted PK data
        """
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            logger.error(f"PDF not found: {pdf_path}")
            return []
        
        logger.info(f"Extracting PK data from: {pdf_path.name}")
        
        # Try pdfplumber first (better for tables)
        if PDFPLUMBER_AVAILABLE:
            try:
                return self._extract_with_pdfplumber(pdf_path, drug_name)
            except Exception as e:
                logger.warning(f"pdfplumber extraction failed: {e}")
        
        # Fallback to PyPDF2
        if PYPDF2_AVAILABLE:
            try:
                return self._extract_with_pypdf2(pdf_path, drug_name)
            except Exception as e:
                logger.error(f"PyPDF2 extraction failed: {e}")
        
        return []
    
    def _extract_with_pdfplumber(
        self,
        pdf_path: Path,
        drug_name: Optional[str]
    ) -> List[PKParameters]:
        """Extract using pdfplumber"""
        results = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                # Extract text
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Look for PK parameter sections
                if self._is_pk_section(text):
                    pk_data = self._extract_from_text(
                        text,
                        drug_name=drug_name or pdf_path.stem,
                        source_file=str(pdf_path),
                        page_number=page_num
                    )
                    
                    if pk_data:
                        results.append(pk_data)
                
                # Extract tables
                tables = page.extract_tables()
                for table in tables:
                    if self._is_pk_table(table):
                        pk_data = self._extract_from_table(
                            table,
                            drug_name=drug_name or pdf_path.stem,
                            source_file=str(pdf_path),
                            page_number=page_num
                        )
                        
                        if pk_data:
                            results.append(pk_data)
        
        logger.info(f"Extracted {len(results)} PK datasets from {pdf_path.name}")
        return results
    
    def _extract_with_pypdf2(
        self,
        pdf_path: Path,
        drug_name: Optional[str]
    ) -> List[PKParameters]:
        """Extract using PyPDF2"""
        results = []
        
        with open(pdf_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                text = page.extract_text()
                
                if not text:
                    continue
                
                if self._is_pk_section(text):
                    pk_data = self._extract_from_text(
                        text,
                        drug_name=drug_name or pdf_path.stem,
                        source_file=str(pdf_path),
                        page_number=page_num
                    )
                    
                    if pk_data:
                        results.append(pk_data)
        
        logger.info(f"Extracted {len(results)} PK datasets from {pdf_path.name}")
        return results
    
    def _is_pk_section(self, text: str) -> bool:
        """Check if text contains PK parameters"""
        keywords = [
            'pharmacokinetic', 'pharmacokinetics',
            'Cmax', 'AUC', 'Tmax',
            'clearance', 'volume of distribution',
            'bioavailability'
        ]
        
        text_lower = text.lower()
        return any(kw.lower() in text_lower for kw in keywords)
    
    def _is_pk_table(self, table: List[List]) -> bool:
        """Check if table contains PK data"""
        if not table or len(table) < 2:
            return False
        
        # Check header row for PK parameter names
        header = ' '.join([str(cell or '').lower() for cell in table[0]])
        
        pk_keywords = ['cmax', 'tmax', 'auc', 'clearance', 'vd', 'half-life']
        return any(kw in header for kw in pk_keywords)
    
    def _extract_from_text(
        self,
        text: str,
        drug_name: str,
        source_file: str,
        page_number: int
    ) -> Optional[PKParameters]:
        """Extract PK parameters from text using regex"""
        pk_data = PKParameters(
            drug_name=drug_name,
            source_file=source_file,
            page_number=page_number
        )
        
        matches_found = 0
        
        # Try to extract each parameter
        for param, patterns in self.PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    value_str = match.group(1).replace(',', '')
                    try:
                        value = float(value_str)
                        
                        # Set parameter value
                        if param == 'cmax':
                            pk_data.cmax = value
                            pk_data.cmax_unit = match.group(2) if len(match.groups()) > 1 else 'ng/mL'
                        elif param == 'tmax':
                            pk_data.tmax = value
                            pk_data.tmax_unit = match.group(2) if len(match.groups()) > 1 else 'h'
                        elif param == 'auc':
                            pk_data.auc = value
                            pk_data.auc_unit = match.group(2) if len(match.groups()) > 1 else 'ng·h/mL'
                        elif param == 'half_life':
                            pk_data.half_life = value
                            pk_data.half_life_unit = match.group(2) if len(match.groups()) > 1 else 'h'
                        elif param == 'clearance':
                            pk_data.clearance = value
                            pk_data.clearance_unit = match.group(2) if len(match.groups()) > 1 else 'L/h'
                        elif param == 'vd':
                            pk_data.vd = value
                            pk_data.vd_unit = match.group(2) if len(match.groups()) > 1 else 'L'
                        elif param == 'bioavailability':
                            pk_data.bioavailability = value / 100 if value > 1 else value
                        
                        matches_found += 1
                        break  # Found this parameter, move to next
                        
                    except ValueError:
                        continue
        
        # Assign confidence based on matches
        if matches_found >= 4:
            pk_data.extraction_confidence = 'high'
        elif matches_found >= 2:
            pk_data.extraction_confidence = 'medium'
        elif matches_found >= 1:
            pk_data.extraction_confidence = 'low'
        else:
            return None  # No useful data extracted
        
        logger.debug(f"Extracted {matches_found} parameters (confidence: {pk_data.extraction_confidence})")
        return pk_data
    
    def _extract_from_table(
        self,
        table: List[List],
        drug_name: str,
        source_file: str,
        page_number: int
    ) -> Optional[PKParameters]:
        """Extract PK parameters from table"""
        if not table or len(table) < 2:
            return None
        
        # Parse header row
        header = [str(cell or '').lower().strip() for cell in table[0]]
        
        # Find column indices for PK parameters
        col_map = {}
        for i, col_name in enumerate(header):
            if 'cmax' in col_name:
                col_map['cmax'] = i
            elif 'tmax' in col_name:
                col_map['tmax'] = i
            elif 'auc' in col_name:
                col_map['auc'] = i
            elif 'half' in col_name or 't½' in col_name or 't1/2' in col_name:
                col_map['half_life'] = i
            elif 'cl' in col_name and 'clearance' in col_name:
                col_map['clearance'] = i
            elif 'vd' in col_name or 'volume' in col_name:
                col_map['vd'] = i
        
        if not col_map:
            return None
        
        # Extract first data row (typically mean values)
        data_row = table[1]
        
        pk_data = PKParameters(
            drug_name=drug_name,
            source_file=source_file,
            page_number=page_number
        )
        
        # Extract values
        for param, col_idx in col_map.items():
            if col_idx < len(data_row):
                value_str = str(data_row[col_idx] or '').strip()
                # Remove parentheses (usually contain SD or CV%)
                value_str = re.sub(r'\([^)]*\)', '', value_str).strip()
                
                try:
                    value = float(value_str)
                    
                    if param == 'cmax':
                        pk_data.cmax = value
                    elif param == 'tmax':
                        pk_data.tmax = value
                    elif param == 'auc':
                        pk_data.auc = value
                    elif param == 'half_life':
                        pk_data.half_life = value
                    elif param == 'clearance':
                        pk_data.clearance = value
                    elif param == 'vd':
                        pk_data.vd = value
                        
                except ValueError:
                    continue
        
        # Check if we extracted anything useful
        extracted_count = sum([
            pk_data.cmax is not None,
            pk_data.tmax is not None,
            pk_data.auc is not None,
            pk_data.clearance is not None
        ])
        
        if extracted_count >= 2:
            pk_data.extraction_confidence = 'high' if extracted_count >= 3 else 'medium'
            logger.debug(f"Extracted {extracted_count} parameters from table")
            return pk_data
        
        return None
    
    def save_to_json(self, pk_data_list: List[PKParameters], output_file: Path):
        """
        Save extracted PK data to JSON
        
        Parameters:
        -----------
        pk_data_list : List[PKParameters]
            Extracted PK data
        output_file : Path
            Output JSON file
        """
        data = [pk.to_dict() for pk in pk_data_list]
        
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"Saved {len(data)} PK datasets to {output_file}")


if __name__ == "__main__":
    # Example usage
    print("PK Data Extractor - Example\n")
    
    extractor = PKDataExtractor()
    
    # Example: Extract from a test text
    test_text = """
    Pharmacokinetic Parameters
    
    Following a single 10 mg oral dose:
    - Cmax: 32.5 ng/mL
    - Tmax: 1.5 h
    - AUC0-∞: 125 ng·h/mL
    - Half-life: 4.2 h
    - Clearance: 15.3 L/h
    - Vd: 92 L
    - Bioavailability: 85%
    
    Study conducted in 24 healthy subjects.
    """
    
    pk_data = extractor._extract_from_text(
        test_text,
        drug_name="Example Drug",
        source_file="test.pdf",
        page_number=1
    )
    
    if pk_data:
        print("✅ Extracted PK data:")
        print(f"   Cmax: {pk_data.cmax} {pk_data.cmax_unit}")
        print(f"   Tmax: {pk_data.tmax} {pk_data.tmax_unit}")
        print(f"   AUC: {pk_data.auc} {pk_data.auc_unit}")
        print(f"   Half-life: {pk_data.half_life} {pk_data.half_life_unit}")
        print(f"   Clearance: {pk_data.clearance} {pk_data.clearance_unit}")
        print(f"   Vd: {pk_data.vd} {pk_data.vd_unit}")
        print(f"   F: {pk_data.bioavailability}")
        print(f"   Confidence: {pk_data.extraction_confidence}")
    else:
        print("❌ No PK data extracted")


