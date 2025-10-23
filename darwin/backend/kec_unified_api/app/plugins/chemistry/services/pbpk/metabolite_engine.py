"""
Metabolite Kinetics Engine
Advanced metabolite modeling for PBPK simulations

Features:
- Parent drug metabolism modeling
- Metabolite formation and elimination
- Multi-compartment metabolite distribution
- Enzyme-specific metabolism pathways
- Metabolite-drug interactions
- Active metabolite modeling
- Metabolite toxicity prediction
- Population-specific metabolism

References:
- PBPK modeling for metabolites
- Enzyme kinetics and metabolism
- Metabolite formation and elimination
- Active metabolite pharmacology
"""

import logging
import json
import sqlite3
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import numpy as np

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False

logger = logging.getLogger(__name__)


class MetaboliteType(Enum):
    """Types of metabolites"""
    PRIMARY = "primary"  # Direct metabolite of parent
    SECONDARY = "secondary"  # Metabolite of metabolite
    ACTIVE = "active"  # Pharmacologically active
    INACTIVE = "inactive"  # Pharmacologically inactive
    TOXIC = "toxic"  # Toxic metabolite
    REACTIVE = "reactive"  # Reactive metabolite


class MetabolismPathway(Enum):
    """Metabolism pathways"""
    CYP450 = "CYP450"
    UGT = "UGT"  # UDP-glucuronosyltransferase
    SULT = "SULT"  # Sulfotransferase
    NAT = "NAT"  # N-acetyltransferase
    MAO = "MAO"  # Monoamine oxidase
    COMT = "COMT"  # Catechol-O-methyltransferase
    ALDH = "ALDH"  # Aldehyde dehydrogenase
    ADH = "ADH"  # Alcohol dehydrogenase
    EPOXIDE_HYDROLASE = "epoxide_hydrolase"
    ESTERASE = "esterase"


@dataclass
class Metabolite:
    """Metabolite information"""
    metabolite_id: str
    parent_drug_id: str
    name: str
    smiles: str
    metabolite_type: MetaboliteType
    formation_pathway: MetabolismPathway
    formation_enzyme: str
    formation_rate: float  # Rate constant (1/h)
    elimination_rate: float  # Rate constant (1/h)
    volume_distribution: float  # L/kg
    protein_binding: float  # Fraction bound
    clearance: float  # L/h/kg
    half_life: float  # hours
    molecular_weight: float
    logp: float
    is_active: bool = False
    activity_ratio: float = 1.0  # Relative to parent
    toxicity_score: float = 0.0  # 0-1 scale


@dataclass
class MetabolismProfile:
    """Metabolism profile for a drug"""
    drug_id: str
    drug_name: str
    metabolites: List[Metabolite]
    primary_pathways: Dict[MetabolismPathway, float]  # Pathway -> contribution
    formation_rates: Dict[str, float]  # Metabolite -> formation rate
    elimination_rates: Dict[str, float]  # Metabolite -> elimination rate
    total_metabolism_rate: float
    active_metabolites: List[str]
    toxic_metabolites: List[str]


@dataclass
class MetaboliteKinetics:
    """Metabolite kinetics parameters"""
    metabolite_id: str
    parent_drug_id: str
    compartment_concentrations: Dict[str, float]  # Compartment -> concentration
    formation_rate: float
    elimination_rate: float
    distribution_clearance: float
    metabolic_clearance: float
    renal_clearance: float
    biliary_clearance: float
    time_course: List[Tuple[float, float]]  # (time, concentration)


@dataclass
class MetaboliteSimulation:
    """Metabolite simulation result"""
    parent_drug_id: str
    simulation_time: float
    parent_concentrations: Dict[str, float]  # Compartment -> concentration
    metabolite_concentrations: Dict[str, Dict[str, float]]  # Metabolite -> Compartment -> concentration
    total_metabolite_formation: Dict[str, float]  # Metabolite -> total formed
    total_metabolite_elimination: Dict[str, float]  # Metabolite -> total eliminated
    active_metabolite_exposure: Dict[str, float]  # Active metabolite -> AUC
    toxicity_risk: float  # Overall toxicity risk


class MetaboliteDatabase:
    """
    Metabolite database management
    
    Features:
    - Metabolite information storage
    - Metabolism pathway database
    - Enzyme-metabolite relationships
    - Metabolite properties database
    - Toxicity data storage
    """
    
    def __init__(self, db_path: str = "/tmp/metabolite_database.db"):
        """
        Initialize metabolite database
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        
        # Initialize database
        self._init_database()
        
        # Load metabolite data
        self._load_metabolite_data()
        
        logger.info(f"Metabolite database initialized at {self.db_path}")
    
    def _init_database(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Metabolites table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metabolites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metabolite_id TEXT UNIQUE NOT NULL,
                parent_drug_id TEXT NOT NULL,
                name TEXT NOT NULL,
                smiles TEXT,
                metabolite_type TEXT NOT NULL,
                formation_pathway TEXT NOT NULL,
                formation_enzyme TEXT NOT NULL,
                formation_rate REAL NOT NULL,
                elimination_rate REAL NOT NULL,
                volume_distribution REAL,
                protein_binding REAL,
                clearance REAL,
                half_life REAL,
                molecular_weight REAL,
                logp REAL,
                is_active BOOLEAN DEFAULT FALSE,
                activity_ratio REAL DEFAULT 1.0,
                toxicity_score REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Metabolism profiles table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metabolism_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                drug_id TEXT UNIQUE NOT NULL,
                drug_name TEXT NOT NULL,
                metabolites_data TEXT,  -- JSON
                primary_pathways TEXT,  -- JSON
                formation_rates TEXT,   -- JSON
                elimination_rates TEXT, -- JSON
                total_metabolism_rate REAL,
                active_metabolites TEXT, -- JSON
                toxic_metabolites TEXT,  -- JSON
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Metabolism pathways table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metabolism_pathways (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pathway_name TEXT NOT NULL,
                enzyme_family TEXT NOT NULL,
                substrate_specificity TEXT,
                tissue_distribution TEXT,  -- JSON
                activity_levels TEXT,      -- JSON
                inhibition_data TEXT,      -- JSON
                induction_data TEXT,       -- JSON
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Metabolite kinetics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metabolite_kinetics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metabolite_id TEXT NOT NULL,
                parent_drug_id TEXT NOT NULL,
                compartment_data TEXT,     -- JSON
                formation_rate REAL,
                elimination_rate REAL,
                distribution_clearance REAL,
                metabolic_clearance REAL,
                renal_clearance REAL,
                biliary_clearance REAL,
                time_course_data TEXT,     -- JSON
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _load_metabolite_data(self):
        """Load known metabolite data"""
        # Known metabolites (simplified dataset)
        known_metabolites = [
            # Warfarin metabolites
            ("WARF_OH_1", "Warfarin", "7-Hydroxywarfarin", "C19H16O5", "primary", "CYP450", "CYP2C9", 0.5, 0.3, 0.2, 0.95, 0.1, 8.0, 324.3, 2.1, False, 1.0, 0.1),
            ("WARF_OH_2", "Warfarin", "6-Hydroxywarfarin", "C19H16O5", "primary", "CYP450", "CYP1A2", 0.3, 0.4, 0.15, 0.90, 0.08, 6.0, 324.3, 2.0, False, 1.0, 0.05),
            
            # Midazolam metabolites
            ("MID_OH", "Midazolam", "1-Hydroxymidazolam", "C18H13ClFN3O2", "primary", "CYP450", "CYP3A4", 2.0, 1.5, 0.8, 0.85, 0.6, 2.0, 341.8, 1.8, True, 0.3, 0.0),
            ("MID_GLUC", "Midazolam", "1-Hydroxymidazolam-glucuronide", "C24H21ClFN3O8", "secondary", "UGT", "UGT2B7", 1.5, 0.8, 0.1, 0.95, 0.4, 1.5, 517.9, -0.5, False, 0.0, 0.0),
            
            # Simvastatin metabolites
            ("SIM_ACID", "Simvastatin", "Simvastatin acid", "C25H38O5", "primary", "CYP450", "CYP3A4", 1.8, 0.5, 0.3, 0.98, 0.4, 3.0, 418.6, 4.2, True, 2.0, 0.0),
            ("SIM_LACTONE", "Simvastatin", "Simvastatin lactone", "C25H38O5", "primary", "CYP450", "CYP3A4", 0.8, 0.3, 0.2, 0.95, 0.2, 4.0, 418.6, 4.5, False, 0.0, 0.1),
            
            # Acetaminophen metabolites
            ("APAP_GLUC", "Acetaminophen", "Acetaminophen-glucuronide", "C14H17NO8", "primary", "UGT", "UGT1A1", 3.0, 0.2, 0.1, 0.99, 0.1, 0.5, 327.3, -0.8, False, 0.0, 0.0),
            ("APAP_SULF", "Acetaminophen", "Acetaminophen-sulfate", "C8H9NO5S", "primary", "SULT", "SULT1A1", 2.5, 0.3, 0.1, 0.98, 0.15, 0.8, 231.2, -1.2, False, 0.0, 0.0),
            ("APAP_NQ", "Acetaminophen", "N-acetyl-p-benzoquinone imine", "C8H7NO2", "primary", "CYP450", "CYP2E1", 0.1, 0.05, 0.05, 0.50, 0.02, 0.1, 149.1, 0.5, False, 0.0, 0.9),
            
            # Codeine metabolites
            ("COD_MOR", "Codeine", "Morphine", "C17H19NO3", "primary", "CYP450", "CYP2D6", 0.1, 0.8, 3.0, 0.35, 0.4, 3.0, 285.3, 0.9, True, 10.0, 0.0),
            ("COD_NOR", "Codeine", "Norcodeine", "C17H19NO3", "primary", "CYP450", "CYP3A4", 0.2, 0.6, 2.0, 0.40, 0.3, 4.0, 285.3, 1.1, False, 0.0, 0.0),
        ]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for metabolite in known_metabolites:
            cursor.execute("""
                INSERT OR IGNORE INTO metabolites 
                (metabolite_id, parent_drug_id, name, smiles, metabolite_type, 
                 formation_pathway, formation_enzyme, formation_rate, elimination_rate,
                 volume_distribution, protein_binding, clearance, half_life,
                 molecular_weight, logp, is_active, activity_ratio, toxicity_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, metabolite)
        
        conn.commit()
        conn.close()
    
    def add_metabolite(self, metabolite: Metabolite):
        """Add metabolite to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO metabolites 
            (metabolite_id, parent_drug_id, name, smiles, metabolite_type,
             formation_pathway, formation_enzyme, formation_rate, elimination_rate,
             volume_distribution, protein_binding, clearance, half_life,
             molecular_weight, logp, is_active, activity_ratio, toxicity_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metabolite.metabolite_id,
            metabolite.parent_drug_id,
            metabolite.name,
            metabolite.smiles,
            metabolite.metabolite_type.value,
            metabolite.formation_pathway.value,
            metabolite.formation_enzyme,
            metabolite.formation_rate,
            metabolite.elimination_rate,
            metabolite.volume_distribution,
            metabolite.protein_binding,
            metabolite.clearance,
            metabolite.half_life,
            metabolite.molecular_weight,
            metabolite.logp,
            metabolite.is_active,
            metabolite.activity_ratio,
            metabolite.toxicity_score
        ))
        
        conn.commit()
        conn.close()
    
    def add_metabolism_profile(self, profile: MetabolismProfile):
        """Add metabolism profile to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO metabolism_profiles 
            (drug_id, drug_name, metabolites_data, primary_pathways,
             formation_rates, elimination_rates, total_metabolism_rate,
             active_metabolites, toxic_metabolites)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            profile.drug_id,
            profile.drug_name,
            json.dumps([asdict(m) for m in profile.metabolites]),
            json.dumps({k.value: v for k, v in profile.primary_pathways.items()}),
            json.dumps(profile.formation_rates),
            json.dumps(profile.elimination_rates),
            profile.total_metabolism_rate,
            json.dumps(profile.active_metabolites),
            json.dumps(profile.toxic_metabolites)
        ))
        
        conn.commit()
        conn.close()
    
    def get_metabolites(self, parent_drug_id: str) -> List[Metabolite]:
        """Get metabolites for a parent drug"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM metabolites WHERE parent_drug_id = ?
        """, (parent_drug_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        metabolites = []
        for row in rows:
            metabolite = Metabolite(
                metabolite_id=row[1],
                parent_drug_id=row[2],
                name=row[3],
                smiles=row[4],
                metabolite_type=MetaboliteType(row[5]),
                formation_pathway=MetabolismPathway(row[6]),
                formation_enzyme=row[7],
                formation_rate=row[8],
                elimination_rate=row[9],
                volume_distribution=row[10],
                protein_binding=row[11],
                clearance=row[12],
                half_life=row[13],
                molecular_weight=row[14],
                logp=row[15],
                is_active=bool(row[16]),
                activity_ratio=row[17],
                toxicity_score=row[18]
            )
            metabolites.append(metabolite)
        
        return metabolites
    
    def get_metabolism_profile(self, drug_id: str) -> Optional[MetabolismProfile]:
        """Get metabolism profile for a drug"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM metabolism_profiles WHERE drug_id = ?
        """, (drug_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            # Reconstruct metabolites from JSON
            metabolites_data = json.loads(row[3])
            metabolites = []
            for m_data in metabolites_data:
                metabolite = Metabolite(
                    metabolite_id=m_data['metabolite_id'],
                    parent_drug_id=m_data['parent_drug_id'],
                    name=m_data['name'],
                    smiles=m_data['smiles'],
                    metabolite_type=MetaboliteType(m_data['metabolite_type']),
                    formation_pathway=MetabolismPathway(m_data['formation_pathway']),
                    formation_enzyme=m_data['formation_enzyme'],
                    formation_rate=m_data['formation_rate'],
                    elimination_rate=m_data['elimination_rate'],
                    volume_distribution=m_data['volume_distribution'],
                    protein_binding=m_data['protein_binding'],
                    clearance=m_data['clearance'],
                    half_life=m_data['half_life'],
                    molecular_weight=m_data['molecular_weight'],
                    logp=m_data['logp'],
                    is_active=m_data['is_active'],
                    activity_ratio=m_data['activity_ratio'],
                    toxicity_score=m_data['toxicity_score']
                )
                metabolites.append(metabolite)
            
            return MetabolismProfile(
                drug_id=row[1],
                drug_name=row[2],
                metabolites=metabolites,
                primary_pathways={MetabolismPathway(k): v for k, v in json.loads(row[4]).items()},
                formation_rates=json.loads(row[5]),
                elimination_rates=json.loads(row[6]),
                total_metabolism_rate=row[7],
                active_metabolites=json.loads(row[8]),
                toxic_metabolites=json.loads(row[9])
            )
        
        return None


class MetaboliteEngine:
    """
    Metabolite kinetics engine
    
    Features:
    - Metabolite formation modeling
    - Metabolite elimination modeling
    - Multi-compartment metabolite distribution
    - Active metabolite effects
    - Toxicity assessment
    - Population-specific metabolism
    """
    
    def __init__(self, db_path: str = "/tmp/metabolite_database.db"):
        """
        Initialize metabolite engine
        
        Args:
            db_path: Path to metabolite database
        """
        self.database = MetaboliteDatabase(db_path)
        
        # PBPK compartments for metabolite modeling
        self.compartments = [
            "plasma", "liver", "kidney", "brain", "muscle", "adipose",
            "lung", "heart", "spleen", "intestine", "bone", "skin",
            "bile", "urine"
        ]
        
        # Default compartment volumes (L/kg)
        self.compartment_volumes = {
            "plasma": 0.05,
            "liver": 0.026,
            "kidney": 0.004,
            "brain": 0.02,
            "muscle": 0.4,
            "adipose": 0.19,
            "lung": 0.005,
            "heart": 0.004,
            "spleen": 0.002,
            "intestine": 0.04,
            "bone": 0.14,
            "skin": 0.11,
            "bile": 0.001,
            "urine": 0.001
        }
        
        # Default blood flow rates (L/h/kg)
        self.blood_flow_rates = {
            "liver": 1.8,
            "kidney": 0.6,
            "brain": 0.5,
            "muscle": 0.3,
            "adipose": 0.05,
            "lung": 0.1,
            "heart": 0.2,
            "spleen": 0.1,
            "intestine": 0.2,
            "bone": 0.05,
            "skin": 0.1
        }
        
        logger.info("Metabolite engine initialized")
    
    def simulate_metabolite_kinetics(
        self,
        parent_drug_id: str,
        parent_concentrations: Dict[str, float],
        simulation_time: float = 24.0,
        time_step: float = 0.1
    ) -> MetaboliteSimulation:
        """
        Simulate metabolite kinetics for a parent drug
        
        Args:
            parent_drug_id: Parent drug ID
            parent_concentrations: Parent drug concentrations by compartment
            simulation_time: Total simulation time (hours)
            time_step: Time step for simulation (hours)
        
        Returns:
            Metabolite simulation result
        """
        # Get metabolites for parent drug
        metabolites = self.database.get_metabolites(parent_drug_id)
        
        if not metabolites:
            logger.warning(f"No metabolites found for drug {parent_drug_id}")
            return self._empty_simulation(parent_drug_id, simulation_time)
        
        # Initialize metabolite concentrations
        metabolite_concentrations = {}
        total_formation = {}
        total_elimination = {}
        
        for metabolite in metabolites:
            metabolite_concentrations[metabolite.metabolite_id] = {
                comp: 0.0 for comp in self.compartments
            }
            total_formation[metabolite.metabolite_id] = 0.0
            total_elimination[metabolite.metabolite_id] = 0.0
        
        # Simulate over time
        time_points = np.arange(0, simulation_time + time_step, time_step)
        
        for t in time_points:
            # Update metabolite concentrations
            for metabolite in metabolites:
                self._update_metabolite_concentrations(
                    metabolite,
                    parent_concentrations,
                    metabolite_concentrations[metabolite.metabolite_id],
                    time_step
                )
                
                # Track formation and elimination
                formation_rate = self._calculate_formation_rate(
                    metabolite,
                    parent_concentrations
                )
                elimination_rate = self._calculate_elimination_rate(
                    metabolite,
                    metabolite_concentrations[metabolite.metabolite_id]
                )
                
                total_formation[metabolite.metabolite_id] += formation_rate * time_step
                total_elimination[metabolite.metabolite_id] += elimination_rate * time_step
        
        # Calculate active metabolite exposure
        active_metabolite_exposure = {}
        for metabolite in metabolites:
            if metabolite.is_active:
                # Calculate AUC for active metabolites
                auc = self._calculate_auc(
                    metabolite_concentrations[metabolite.metabolite_id],
                    time_points
                )
                active_metabolite_exposure[metabolite.metabolite_id] = auc
        
        # Calculate toxicity risk
        toxicity_risk = self._calculate_toxicity_risk(metabolites, metabolite_concentrations)
        
        return MetaboliteSimulation(
            parent_drug_id=parent_drug_id,
            simulation_time=simulation_time,
            parent_concentrations=parent_concentrations,
            metabolite_concentrations=metabolite_concentrations,
            total_metabolite_formation=total_formation,
            total_metabolite_elimination=total_elimination,
            active_metabolite_exposure=active_metabolite_exposure,
            toxicity_risk=toxicity_risk
        )
    
    def _update_metabolite_concentrations(
        self,
        metabolite: Metabolite,
        parent_concentrations: Dict[str, float],
        metabolite_concentrations: Dict[str, float],
        time_step: float
    ):
        """Update metabolite concentrations in all compartments"""
        for compartment in self.compartments:
            if compartment == "plasma":
                continue  # Plasma concentration calculated from other compartments
            
            # Formation from parent drug (mainly in liver)
            if compartment == "liver":
                formation_rate = self._calculate_formation_rate(
                    metabolite,
                    parent_concentrations
                )
            else:
                formation_rate = 0.0
            
            # Elimination (metabolism, renal, biliary)
            elimination_rate = self._calculate_elimination_rate(
                metabolite,
                metabolite_concentrations
            )
            
            # Distribution between compartments
            distribution_rate = self._calculate_distribution_rate(
                metabolite,
                metabolite_concentrations,
                compartment
            )
            
            # Update concentration
            dC_dt = formation_rate - elimination_rate + distribution_rate
            metabolite_concentrations[compartment] += dC_dt * time_step
            
            # Ensure non-negative concentrations
            metabolite_concentrations[compartment] = max(0.0, metabolite_concentrations[compartment])
    
    def _calculate_formation_rate(
        self,
        metabolite: Metabolite,
        parent_concentrations: Dict[str, float]
    ) -> float:
        """Calculate metabolite formation rate"""
        # Formation mainly occurs in liver
        liver_concentration = parent_concentrations.get("liver", 0.0)
        
        # Michaelis-Menten kinetics
        km = 10.0  # μM (typical value)
        vmax = metabolite.formation_rate * liver_concentration
        
        formation_rate = vmax * liver_concentration / (km + liver_concentration)
        
        return formation_rate
    
    def _calculate_elimination_rate(
        self,
        metabolite: Metabolite,
        metabolite_concentrations: Dict[str, float]
    ) -> float:
        """Calculate metabolite elimination rate"""
        total_concentration = sum(metabolite_concentrations.values())
        
        # First-order elimination
        elimination_rate = metabolite.elimination_rate * total_concentration
        
        return elimination_rate
    
    def _calculate_distribution_rate(
        self,
        metabolite: Metabolite,
        metabolite_concentrations: Dict[str, float],
        compartment: str
    ) -> float:
        """Calculate distribution rate between compartments"""
        # Simplified distribution model
        plasma_concentration = metabolite_concentrations.get("plasma", 0.0)
        compartment_concentration = metabolite_concentrations.get(compartment, 0.0)
        
        # Distribution clearance
        distribution_clearance = 0.1  # L/h/kg (typical value)
        
        # Distribution rate
        distribution_rate = distribution_clearance * (plasma_concentration - compartment_concentration)
        
        return distribution_rate
    
    def _calculate_auc(
        self,
        concentrations: Dict[str, float],
        time_points: np.ndarray
    ) -> float:
        """Calculate area under the curve"""
        # Use plasma concentration for AUC calculation
        plasma_concentrations = [concentrations.get("plasma", 0.0)] * len(time_points)
        
        # Trapezoidal rule
        auc = np.trapz(plasma_concentrations, time_points)
        
        return float(auc)
    
    def _calculate_toxicity_risk(
        self,
        metabolites: List[Metabolite],
        metabolite_concentrations: Dict[str, Dict[str, float]]
    ) -> float:
        """Calculate overall toxicity risk"""
        total_toxicity = 0.0
        total_concentration = 0.0
        
        for metabolite in metabolites:
            if metabolite.toxicity_score > 0:
                # Calculate total metabolite concentration
                metabolite_total = sum(metabolite_concentrations[metabolite.metabolite_id].values())
                
                # Weight by toxicity score
                total_toxicity += metabolite_total * metabolite.toxicity_score
                total_concentration += metabolite_total
        
        if total_concentration > 0:
            return min(1.0, total_toxicity / total_concentration)
        
        return 0.0
    
    def _empty_simulation(
        self,
        parent_drug_id: str,
        simulation_time: float
    ) -> MetaboliteSimulation:
        """Return empty simulation result"""
        return MetaboliteSimulation(
            parent_drug_id=parent_drug_id,
            simulation_time=simulation_time,
            parent_concentrations={},
            metabolite_concentrations={},
            total_metabolite_formation={},
            total_metabolite_elimination={},
            active_metabolite_exposure={},
            toxicity_risk=0.0
        )
    
    def predict_metabolite_formation(
        self,
        parent_drug_id: str,
        parent_concentration: float
    ) -> Dict[str, float]:
        """
        Predict metabolite formation rates
        
        Args:
            parent_drug_id: Parent drug ID
            parent_concentration: Parent drug concentration
        
        Returns:
            Dictionary of metabolite formation rates
        """
        metabolites = self.database.get_metabolites(parent_drug_id)
        
        formation_rates = {}
        for metabolite in metabolites:
            # Simplified formation rate calculation
            formation_rate = metabolite.formation_rate * parent_concentration
            formation_rates[metabolite.metabolite_id] = formation_rate
        
        return formation_rates
    
    def predict_active_metabolite_effects(
        self,
        parent_drug_id: str,
        metabolite_concentrations: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Predict active metabolite effects
        
        Args:
            parent_drug_id: Parent drug ID
            metabolite_concentrations: Metabolite concentrations
        
        Returns:
            Dictionary of active metabolite effects
        """
        metabolites = self.database.get_metabolites(parent_drug_id)
        
        active_effects = {}
        for metabolite in metabolites:
            if metabolite.is_active:
                concentration = metabolite_concentrations.get(metabolite.metabolite_id, 0.0)
                effect = concentration * metabolite.activity_ratio
                active_effects[metabolite.metabolite_id] = effect
        
        return active_effects


# Singleton instance
_metabolite_engine: Optional[MetaboliteEngine] = None


def get_metabolite_engine() -> MetaboliteEngine:
    """Get or create singleton metabolite engine"""
    global _metabolite_engine
    if _metabolite_engine is None:
        _metabolite_engine = MetaboliteEngine()
    return _metabolite_engine
