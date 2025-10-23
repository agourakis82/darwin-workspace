"""
Compound Registry System
Manages chemical compound database with PK, toxicity, and quantum parameters

Features:
- SQLite database for compounds and parameters
- SMILES validation and normalization
- InChI/InChIKey generation
- Duplicate detection
- Structure similarity search
- Batch upload (CSV, SDF)
- Version control (audit trail)

Schema:
- compounds: Basic compound information
- pk_parameters: Pharmacokinetic data
- toxicity_data: Toxicity endpoints
- quantum_parameters: Quantum chemistry results
"""

import logging
import os
import sqlite3
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import json
import hashlib

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, AllChem
    from rdkit.Chem import inchi as rdinchi
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("RDKit not available - compound registry functionality limited")

logger = logging.getLogger(__name__)


@dataclass
class Compound:
    """Chemical compound"""
    id: Optional[int] = None
    name: str = ""
    smiles: str = ""
    inchi: Optional[str] = None
    inchikey: Optional[str] = None
    molecular_formula: Optional[str] = None
    molecular_weight: Optional[float] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    source: str = "User"  # 'DrugBank', 'User', 'ChEMBL', etc.
    drugbank_id: Optional[str] = None
    chembl_id: Optional[str] = None


@dataclass
class PKParameters:
    """Pharmacokinetic parameters"""
    compound_id: int
    parameter_type: str  # 'experimental', 'predicted', 'literature'
    clearance_hepatic: Optional[float] = None  # L/h
    clearance_renal: Optional[float] = None  # L/h
    vd: Optional[float] = None  # L
    fu_plasma: Optional[float] = None  # fraction (0-1)
    cmax: Optional[float] = None  # mg/L
    tmax: Optional[float] = None  # hours
    half_life: Optional[float] = None  # hours
    auc: Optional[float] = None  # mg*h/L
    source_reference: Optional[str] = None
    confidence_score: float = 0.5


@dataclass
class ToxicityRecord:
    """Toxicity data record"""
    compound_id: int
    endpoint: str  # 'hepatotoxicity', 'cardiotoxicity', etc.
    value: Optional[float] = None
    unit: Optional[str] = None
    assay_type: Optional[str] = None
    source: str = "unknown"
    confidence_score: float = 0.5


@dataclass
class QuantumParameters:
    """Quantum chemistry parameters"""
    compound_id: int
    homo_energy: Optional[float] = None  # eV
    lumo_energy: Optional[float] = None  # eV
    dipole_moment: Optional[float] = None  # Debye
    ionization_potential: Optional[float] = None  # eV
    electron_affinity: Optional[float] = None  # eV
    computed_at: Optional[str] = None
    method: str = "unknown"  # 'DFT-B3LYP', 'PM7', etc.


class CompoundRegistry:
    """
    Chemical compound registry with SQLite backend
    
    Features:
    - CRUD operations for compounds
    - PK/toxicity/quantum data storage
    - SMILES validation and normalization
    - Duplicate detection
    - Batch operations
    """
    
    def __init__(self, db_path: str = "/tmp/compound_registry.db"):
        """
        Initialize compound registry
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Initialize database
        self._init_database()
        
        logger.info(f"Compound registry initialized (DB: {db_path})")
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.Connection(self.db_path)
        conn.row_factory = sqlite3.Row  # Access columns by name
        return conn
    
    def _init_database(self):
        """Create database tables if not exist"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Compounds table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS compounds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                smiles TEXT UNIQUE NOT NULL,
                inchi TEXT,
                inchikey TEXT UNIQUE,
                molecular_formula TEXT,
                molecular_weight REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                source TEXT,
                drugbank_id TEXT,
                chembl_id TEXT
            )
        """)
        
        # PK parameters table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pk_parameters (
                compound_id INTEGER,
                parameter_type TEXT,
                clearance_hepatic REAL,
                clearance_renal REAL,
                vd REAL,
                fu_plasma REAL,
                cmax REAL,
                tmax REAL,
                half_life REAL,
                auc REAL,
                source_reference TEXT,
                confidence_score REAL,
                PRIMARY KEY (compound_id, parameter_type),
                FOREIGN KEY (compound_id) REFERENCES compounds(id)
            )
        """)
        
        # Toxicity data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS toxicity_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                compound_id INTEGER,
                endpoint TEXT,
                value REAL,
                unit TEXT,
                assay_type TEXT,
                source TEXT,
                confidence_score REAL,
                FOREIGN KEY (compound_id) REFERENCES compounds(id)
            )
        """)
        
        # Quantum parameters table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quantum_parameters (
                compound_id INTEGER PRIMARY KEY,
                homo_energy REAL,
                lumo_energy REAL,
                dipole_moment REAL,
                ionization_potential REAL,
                electron_affinity REAL,
                computed_at TIMESTAMP,
                method TEXT,
                FOREIGN KEY (compound_id) REFERENCES compounds(id)
            )
        """)
        
        # Create indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_smiles ON compounds(smiles)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_inchikey ON compounds(inchikey)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_drugbank_id ON compounds(drugbank_id)")
        
        conn.commit()
        conn.close()
        
        logger.debug("Database tables initialized")
    
    def register_compound(
        self,
        name: str,
        smiles: str,
        source: str = "User",
        drugbank_id: Optional[str] = None,
        chembl_id: Optional[str] = None
    ) -> Optional[Compound]:
        """
        Register a new compound
        
        Args:
            name: Compound name
            smiles: SMILES string
            source: Data source
            drugbank_id: DrugBank ID (if applicable)
            chembl_id: ChEMBL ID (if applicable)
        
        Returns:
            Compound object with assigned ID, or None if invalid
        """
        if not RDKIT_AVAILABLE:
            logger.error("RDKit not available - cannot validate SMILES")
            return None
        
        # Validate and normalize SMILES
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            logger.error(f"Invalid SMILES: {smiles}")
            return None
        
        canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
        
        # Generate InChI and InChIKey
        inchi = rdinchi.MolToInchi(mol)
        inchikey = rdinchi.MolToInchiKey(mol)
        
        # Calculate properties
        molecular_formula = Chem.rdMolDescriptors.CalcMolFormula(mol)
        molecular_weight = Descriptors.MolWt(mol)
        
        # Check for duplicates
        existing = self.find_compound_by_smiles(canonical_smiles)
        if existing:
            logger.warning(f"Compound already exists: {existing.name} (ID: {existing.id})")
            return existing
        
        # Insert into database
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO compounds (
                    name, smiles, inchi, inchikey, molecular_formula,
                    molecular_weight, source, drugbank_id, chembl_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name, canonical_smiles, inchi, inchikey, molecular_formula,
                molecular_weight, source, drugbank_id, chembl_id
            ))
            
            compound_id = cursor.lastrowid
            conn.commit()
            
            logger.info(f"Registered compound: {name} (ID: {compound_id})")
            
            return self.get_compound_by_id(compound_id)
        
        except sqlite3.IntegrityError as e:
            logger.error(f"Database integrity error: {e}")
            return None
        
        finally:
            conn.close()
    
    def get_compound_by_id(self, compound_id: int) -> Optional[Compound]:
        """Get compound by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM compounds WHERE id = ?", (compound_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Compound(**dict(row))
        return None
    
    def find_compound_by_smiles(self, smiles: str) -> Optional[Compound]:
        """Find compound by SMILES (canonical match)"""
        if not RDKIT_AVAILABLE:
            return None
        
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        
        canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM compounds WHERE smiles = ?", (canonical_smiles,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Compound(**dict(row))
        return None
    
    def find_compound_by_name(self, name: str) -> List[Compound]:
        """Find compounds by name (partial match)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM compounds WHERE name LIKE ? ORDER BY name",
            (f"%{name}%",)
        )
        rows = cursor.fetchall()
        conn.close()
        
        return [Compound(**dict(row)) for row in rows]
    
    def search_compounds(self, query: str, limit: int = 10) -> List[Compound]:
        """Search compounds by name, SMILES, or ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM compounds
            WHERE name LIKE ? OR smiles LIKE ? OR drugbank_id LIKE ?
            ORDER BY name
            LIMIT ?
        """, (f"%{query}%", f"%{query}%", f"%{query}%", limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [Compound(**dict(row)) for row in rows]
    
    def add_pk_parameters(
        self,
        compound_id: int,
        pk_params: PKParameters
    ) -> bool:
        """Add PK parameters for a compound"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO pk_parameters (
                    compound_id, parameter_type, clearance_hepatic, clearance_renal,
                    vd, fu_plasma, cmax, tmax, half_life, auc,
                    source_reference, confidence_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                compound_id, pk_params.parameter_type,
                pk_params.clearance_hepatic, pk_params.clearance_renal,
                pk_params.vd, pk_params.fu_plasma,
                pk_params.cmax, pk_params.tmax,
                pk_params.half_life, pk_params.auc,
                pk_params.source_reference, pk_params.confidence_score
            ))
            
            conn.commit()
            logger.info(f"Added PK parameters for compound {compound_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error adding PK parameters: {e}")
            return False
        
        finally:
            conn.close()
    
    def get_pk_parameters(
        self,
        compound_id: int,
        parameter_type: Optional[str] = None
    ) -> List[PKParameters]:
        """Get PK parameters for a compound"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if parameter_type:
            cursor.execute("""
                SELECT * FROM pk_parameters
                WHERE compound_id = ? AND parameter_type = ?
            """, (compound_id, parameter_type))
        else:
            cursor.execute("""
                SELECT * FROM pk_parameters WHERE compound_id = ?
            """, (compound_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [PKParameters(**dict(row)) for row in rows]
    
    def add_toxicity_data(
        self,
        compound_id: int,
        tox_data: ToxicityRecord
    ) -> bool:
        """Add toxicity data for a compound"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO toxicity_data (
                    compound_id, endpoint, value, unit, assay_type,
                    source, confidence_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                compound_id, tox_data.endpoint, tox_data.value,
                tox_data.unit, tox_data.assay_type,
                tox_data.source, tox_data.confidence_score
            ))
            
            conn.commit()
            logger.info(f"Added toxicity data for compound {compound_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error adding toxicity data: {e}")
            return False
        
        finally:
            conn.close()
    
    def get_toxicity_data(self, compound_id: int) -> List[ToxicityRecord]:
        """Get toxicity data for a compound"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM toxicity_data WHERE compound_id = ?
        """, (compound_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [ToxicityRecord(**dict(row)) for row in rows]
    
    def list_all_compounds(self, limit: int = 100) -> List[Compound]:
        """List all registered compounds"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM compounds ORDER BY created_at DESC LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [Compound(**dict(row)) for row in rows]
    
    def delete_compound(self, compound_id: int) -> bool:
        """Delete a compound and all associated data"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Delete in order (FK constraints)
            cursor.execute("DELETE FROM quantum_parameters WHERE compound_id = ?", (compound_id,))
            cursor.execute("DELETE FROM toxicity_data WHERE compound_id = ?", (compound_id,))
            cursor.execute("DELETE FROM pk_parameters WHERE compound_id = ?", (compound_id,))
            cursor.execute("DELETE FROM compounds WHERE id = ?", (compound_id,))
            
            conn.commit()
            logger.info(f"Deleted compound {compound_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting compound: {e}")
            return False
        
        finally:
            conn.close()


# Singleton instance
_compound_registry: Optional[CompoundRegistry] = None


def get_compound_registry(db_path: Optional[str] = None) -> CompoundRegistry:
    """Get or create singleton compound registry"""
    global _compound_registry
    if _compound_registry is None:
        if db_path is None:
            db_path = "/tmp/compound_registry.db"
        _compound_registry = CompoundRegistry(db_path)
    return _compound_registry

