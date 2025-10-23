"""
PBPK Public Datasets Integration

Integrates public pharmacokinetic databases for:
- Model validation
- Parameter estimation
- Training data for ML models
- Literature reference values

Supported datasets:
- DrugBank: ~13,000 drugs with PK parameters
- HTTK (High-Throughput ToxicoKinetics): EPA's TK database
- OASIS TK: Toxicokinetic database
- PK-DB: Clinical pharmacokinetic database
- Literature-curated datasets

Data sources:
- DrugBank XML/API: https://go.drugbank.com/
- HTTK R package: https://cran.r-project.org/package=httk
- PubChem: Chemical properties
- ChEMBL: Bioactivity data
"""

import logging
import json
import os
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import numpy as np

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logger.warning("requests not available - API fetching disabled")

logger = logging.getLogger(__name__)


@dataclass
class PKDataPoint:
    """
    Pharmacokinetic data point from literature/database

    Attributes:
        drug_name: Drug name
        smiles: SMILES structure
        molecular_weight: MW (g/mol)
        logp: LogP value
        clearance: Total clearance (L/h)
        clearance_hepatic: Hepatic clearance (L/h)
        clearance_renal: Renal clearance (L/h)
        vd: Volume of distribution (L)
        fu_plasma: Fraction unbound in plasma
        half_life: Elimination half-life (h)
        bioavailability: Oral bioavailability (0-1)
        cmax: Maximum concentration (mg/L)
        tmax: Time to Cmax (h)
        auc: Area under curve (mg*h/L)
        dose: Dose (mg)
        route: Route of administration
        species: Species (human, rat, etc.)
        reference: Literature reference
        confidence: Data quality score (0-1)
    """
    drug_name: str
    smiles: Optional[str] = None
    molecular_weight: Optional[float] = None
    logp: Optional[float] = None
    clearance: Optional[float] = None
    clearance_hepatic: Optional[float] = None
    clearance_renal: Optional[float] = None
    vd: Optional[float] = None
    fu_plasma: Optional[float] = None
    half_life: Optional[float] = None
    bioavailability: Optional[float] = None
    cmax: Optional[float] = None
    tmax: Optional[float] = None
    auc: Optional[float] = None
    dose: Optional[float] = None
    route: Optional[str] = None
    species: str = "human"
    reference: Optional[str] = None
    confidence: float = 1.0


class PBPKDatasetManager:
    """
    Manager for public PBPK datasets

    Provides:
    - Dataset loading and caching
    - Drug lookup by name/SMILES
    - Parameter retrieval
    - Dataset statistics
    """

    def __init__(self, cache_dir: str = "/tmp/pbpk_datasets"):
        """
        Initialize dataset manager

        Args:
            cache_dir: Directory for caching downloaded datasets
        """
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

        # In-memory dataset cache
        self.drugbank_data: Dict[str, PKDataPoint] = {}
        self.httk_data: Dict[str, PKDataPoint] = {}
        self.literature_data: Dict[str, PKDataPoint] = {}
        self.scaffold_profiles: Dict[str, Dict[str, Any]] = {}
        self._scaffold_registry_path = os.path.join(self.cache_dir, "scaffold_profiles.json")
        self._load_scaffold_registry()

        # Load built-in datasets
        self._load_builtin_datasets()

        logger.info(f"PBPK Dataset Manager initialized (cache: {cache_dir})")

    def _load_scaffold_registry(self) -> None:
        if os.path.exists(self._scaffold_registry_path):
            try:
                with open(self._scaffold_registry_path, "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                if isinstance(data, dict):
                    self.scaffold_profiles = data
            except (OSError, json.JSONDecodeError):
                logger.warning("Failed to load scaffold profile registry", exc_info=True)

    def register_scaffold_profile(self, scaffold_id: str, recommendations: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> None:
        entry = {
            "recommendations": recommendations,
            "metadata": metadata or {},
        }
        self.scaffold_profiles[scaffold_id] = entry
        try:
            with open(self._scaffold_registry_path, "w", encoding="utf-8") as fp:
                json.dump(self.scaffold_profiles, fp, indent=2)
        except OSError:
            logger.warning("Failed to persist scaffold profile registry", exc_info=True)

    def get_scaffold_profile(self, scaffold_id: str) -> Optional[Dict[str, Any]]:
        return self.scaffold_profiles.get(scaffold_id)

    def list_scaffold_profiles(self) -> Dict[str, Dict[str, Any]]:
        return self.scaffold_profiles.copy()

    def _load_builtin_datasets(self):
        """
        Load built-in curated PK datasets

        These are literature-curated values for common drugs
        """
        # Curated literature data for common drugs
        # Format: drug_name -> PK parameters
        curated_data = {
            "aspirin": PKDataPoint(
                drug_name="Aspirin",
                smiles="CC(=O)Oc1ccccc1C(=O)O",
                molecular_weight=180.16,
                logp=1.19,
                clearance=38.0,  # L/h
                clearance_hepatic=35.0,
                clearance_renal=3.0,
                vd=11.0,  # L
                fu_plasma=0.1,  # 10% unbound
                half_life=0.25,  # 15 minutes for aspirin
                bioavailability=0.7,
                cmax=15.0,  # mg/L (500 mg dose)
                tmax=0.5,  # hours
                auc=12.0,  # mg*h/L
                dose=500,
                route="oral",
                species="human",
                reference="Rowland & Tozer (2010)",
                confidence=0.95
            ),
            "caffeine": PKDataPoint(
                drug_name="Caffeine",
                smiles="CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
                molecular_weight=194.19,
                logp=-0.07,
                clearance=1.8,  # L/h
                clearance_hepatic=1.6,
                clearance_renal=0.2,
                vd=55.0,  # L (0.7 L/kg)
                fu_plasma=0.64,  # 64% unbound
                half_life=5.0,  # hours
                bioavailability=0.99,
                cmax=10.0,  # mg/L (200 mg dose)
                tmax=0.75,
                auc=55.0,
                dose=200,
                route="oral",
                species="human",
                reference="Blanchard & Sawers (1983)",
                confidence=0.9
            ),
            "ibuprofen": PKDataPoint(
                drug_name="Ibuprofen",
                smiles="CC(C)Cc1ccc(cc1)C(C)C(=O)O",
                molecular_weight=206.28,
                logp=3.97,
                clearance=3.3,  # L/h
                clearance_hepatic=3.0,
                clearance_renal=0.3,
                vd=9.2,  # L
                fu_plasma=0.01,  # 1% unbound (99% bound)
                half_life=2.0,  # hours
                bioavailability=0.8,
                cmax=30.0,  # mg/L (400 mg dose)
                tmax=1.5,
                auc=100.0,
                dose=400,
                route="oral",
                species="human",
                reference="Davies (1998)",
                confidence=0.95
            ),
            "acetaminophen": PKDataPoint(
                drug_name="Acetaminophen",
                smiles="CC(=O)Nc1ccc(O)cc1",
                molecular_weight=151.16,
                logp=0.46,
                clearance=18.0,  # L/h
                clearance_hepatic=16.0,
                clearance_renal=2.0,
                vd=67.0,  # L
                fu_plasma=0.8,  # 80% unbound
                half_life=2.5,  # hours
                bioavailability=0.88,
                cmax=20.0,  # mg/L (1000 mg dose)
                tmax=0.5,
                auc=50.0,
                dose=1000,
                route="oral",
                species="human",
                reference="Forrest et al. (1982)",
                confidence=0.95
            ),
            "metoprolol": PKDataPoint(
                drug_name="Metoprolol",
                smiles="COCCc1ccc(OCC(O)CNC(C)C)cc1",
                molecular_weight=267.36,
                logp=1.88,
                clearance=63.0,  # L/h (high first-pass)
                clearance_hepatic=60.0,
                clearance_renal=3.0,
                vd=290.0,  # L (high Vd)
                fu_plasma=0.88,  # 88% unbound
                half_life=3.5,  # hours
                bioavailability=0.5,  # 50% (high first-pass)
                cmax=50.0,  # ng/mL = 0.05 mg/L (100 mg dose)
                tmax=1.5,
                auc=0.7,  # mg*h/L
                dose=100,
                route="oral",
                species="human",
                reference="Regardh & Johnsson (1980)",
                confidence=0.9
            ),
            "propranolol": PKDataPoint(
                drug_name="Propranolol",
                smiles="CC(C)NCC(O)COc1cccc2ccccc12",
                molecular_weight=259.34,
                logp=3.48,
                clearance=56.0,  # L/h
                clearance_hepatic=53.0,
                clearance_renal=3.0,
                vd=270.0,  # L
                fu_plasma=0.93,  # 93% unbound
                half_life=3.5,  # hours
                bioavailability=0.26,  # 26% (extensive first-pass)
                cmax=50.0,  # ng/mL (80 mg dose)
                tmax=1.0,
                auc=0.35,
                dose=80,
                route="oral",
                species="human",
                reference="Shand et al. (1970)",
                confidence=0.9
            ),
            "digoxin": PKDataPoint(
                drug_name="Digoxin",
                smiles="CC1OC(O)C(C)C(O)C1OC2CC3(C)C(C4C(O)CC5(C)C(CCC5C4(C)CC3)C6=CC(=O)OC6)C2O",
                molecular_weight=780.94,
                logp=1.26,
                clearance=11.6,  # L/h
                clearance_hepatic=2.0,
                clearance_renal=9.6,  # Primarily renal
                vd=500.0,  # L (large Vd)
                fu_plasma=0.75,  # 75% unbound
                half_life=40.0,  # hours (long half-life)
                bioavailability=0.7,
                cmax=2.0,  # ng/mL (0.25 mg dose)
                tmax=1.0,
                auc=20.0,  # ng*h/mL
                dose=0.25,
                route="oral",
                species="human",
                reference="Koup et al. (1975)",
                confidence=0.95
            ),
            "warfarin": PKDataPoint(
                drug_name="Warfarin",
                smiles="CC(=O)CC(c1ccccc1)c2c(O)c3ccccc3oc2=O",
                molecular_weight=308.33,
                logp=2.7,
                clearance=0.2,  # L/h (very low clearance)
                clearance_hepatic=0.19,
                clearance_renal=0.01,
                vd=8.0,  # L (low Vd)
                fu_plasma=0.01,  # 1% unbound (99% albumin bound)
                half_life=40.0,  # hours (long half-life)
                bioavailability=0.93,
                cmax=3.0,  # mg/L (5 mg dose)
                tmax=4.0,
                auc=650.0,  # mg*h/L (high due to low CL)
                dose=5,
                route="oral",
                species="human",
                reference="O'Reilly et al. (1971)",
                confidence=0.95
            ),
            "theophylline": PKDataPoint(
                drug_name="Theophylline",
                smiles="CN1C2=C(C(=O)N(C1=O)C)NC=N2",
                molecular_weight=180.16,
                logp=-0.02,
                clearance=2.8,  # L/h
                clearance_hepatic=2.5,
                clearance_renal=0.3,
                vd=35.0,  # L (0.5 L/kg)
                fu_plasma=0.6,  # 60% unbound
                half_life=8.0,  # hours
                bioavailability=0.96,
                cmax=12.0,  # mg/L (300 mg dose)
                tmax=1.0,
                auc=100.0,
                dose=300,
                route="oral",
                species="human",
                reference="Hendeles et al. (1978)",
                confidence=0.95
            ),
            "phenytoin": PKDataPoint(
                drug_name="Phenytoin",
                smiles="C1C(=O)NC(=O)C1(c2ccccc2)c3ccccc3",
                molecular_weight=252.27,
                logp=2.47,
                clearance=1.8,  # L/h (saturable - Michaelis-Menten)
                clearance_hepatic=1.7,
                clearance_renal=0.1,
                vd=45.0,  # L (0.6 L/kg)
                fu_plasma=0.1,  # 10% unbound (90% bound)
                half_life=22.0,  # hours (dose-dependent)
                bioavailability=0.9,
                cmax=15.0,  # mg/L (300 mg dose)
                tmax=4.0,
                auc=350.0,
                dose=300,
                route="oral",
                species="human",
                reference="Richens & Dunlop (1975)",
                confidence=0.9
            )
        }

        # Load into literature_data
        for drug_name, data in curated_data.items():
            self.literature_data[drug_name.lower()] = data

        logger.info(f"Loaded {len(self.literature_data)} curated drug entries")

    def lookup_drug(self, query: str) -> Optional[PKDataPoint]:
        """
        Look up drug by name or SMILES

        Args:
            query: Drug name or SMILES

        Returns:
            PKDataPoint if found, None otherwise
        """
        query_lower = query.lower()

        # Search in literature data (name-based)
        if query_lower in self.literature_data:
            return self.literature_data[query_lower]

        # Search by SMILES
        for drug_name, data in self.literature_data.items():
            if data.smiles and data.smiles.lower() == query_lower:
                return data

        # Search in DrugBank (if loaded)
        if query_lower in self.drugbank_data:
            return self.drugbank_data[query_lower]

        # Search in HTTK (if loaded)
        if query_lower in self.httk_data:
            return self.httk_data[query_lower]

        logger.warning(f"Drug not found: {query}")
        return None

    def get_available_drugs(self) -> List[str]:
        """Get list of available drugs in datasets"""
        drugs = []
        drugs.extend(self.literature_data.keys())
        drugs.extend(self.drugbank_data.keys())
        drugs.extend(self.httk_data.keys())
        return sorted(set(drugs))

    def get_dataset_statistics(self) -> Dict:
        """Get statistics about loaded datasets"""
        total_drugs = len(self.get_available_drugs())

        # Count drugs with specific parameters
        drugs_with_clearance = 0
        drugs_with_vd = 0
        drugs_with_fu = 0

        all_drugs = list(self.literature_data.values()) + \
                    list(self.drugbank_data.values()) + \
                    list(self.httk_data.values())

        for drug in all_drugs:
            if drug.clearance is not None:
                drugs_with_clearance += 1
            if drug.vd is not None:
                drugs_with_vd += 1
            if drug.fu_plasma is not None:
                drugs_with_fu += 1

        return {
            "total_drugs": total_drugs,
            "literature_curated": len(self.literature_data),
            "drugbank_entries": len(self.drugbank_data),
            "httk_entries": len(self.httk_data),
            "drugs_with_clearance": drugs_with_clearance,
            "drugs_with_vd": drugs_with_vd,
            "drugs_with_fu": drugs_with_fu,
            "completeness": {
                "clearance": f"{drugs_with_clearance/total_drugs*100:.1f}%" if total_drugs > 0 else "0%",
                "vd": f"{drugs_with_vd/total_drugs*100:.1f}%" if total_drugs > 0 else "0%",
                "fu": f"{drugs_with_fu/total_drugs*100:.1f}%" if total_drugs > 0 else "0%"
            }
        }

    def export_to_json(self, filepath: str):
        """Export all datasets to JSON file"""
        data = {
            "literature": {k: asdict(v) for k, v in self.literature_data.items()},
            "drugbank": {k: asdict(v) for k, v in self.drugbank_data.items()},
            "httk": {k: asdict(v) for k, v in self.httk_data.items()}
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

        logger.info(f"Exported datasets to {filepath}")

    def import_from_json(self, filepath: str):
        """Import datasets from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)

        # Load literature data
        for drug_name, drug_dict in data.get("literature", {}).items():
            self.literature_data[drug_name] = PKDataPoint(**drug_dict)

        # Load DrugBank data
        for drug_name, drug_dict in data.get("drugbank", {}).items():
            self.drugbank_data[drug_name] = PKDataPoint(**drug_dict)

        # Load HTTK data
        for drug_name, drug_dict in data.get("httk", {}).items():
            self.httk_data[drug_name] = PKDataPoint(**drug_dict)

        logger.info(f"Imported datasets from {filepath}")

    # =========================================================================
    # DRUGBANK INTEGRATION
    # =========================================================================

    def load_drugbank_subset(self, drugs: List[str]):
        """
        Load DrugBank data for specific drugs

        Note: Full DrugBank requires license and XML parsing
        This is a placeholder for demonstration

        Args:
            drugs: List of drug names to load
        """
        logger.info(f"DrugBank integration: {len(drugs)} drugs requested")
        logger.warning("Full DrugBank integration requires license - using curated data")

        # In production, would parse DrugBank XML or use API
        # For now, use curated data
        pass

    # =========================================================================
    # HTTK INTEGRATION
    # =========================================================================

    def load_httk_data(self):
        """
        Load HTTK (High-Throughput ToxicoKinetics) data

        HTTK is an R package from EPA with TK parameters for ~1000 chemicals
        https://cran.r-project.org/package=httk

        This would require:
        1. Installing HTTK R package
        2. Using rpy2 to call R from Python
        3. Extracting TK parameters

        For now, placeholder
        """
        logger.info("HTTK integration requested")
        logger.warning("HTTK integration requires R package - not yet implemented")

        # In production:
        # import rpy2.robjects as ro
        # ro.r('library(httk)')
        # chem_list = ro.r('get_cheminfo()')
        # ... extract parameters

        pass


# Singleton instance
_pbpk_dataset_manager = None

def get_pbpk_dataset_manager() -> PBPKDatasetManager:
    """Get singleton PBPK dataset manager"""
    global _pbpk_dataset_manager
    if _pbpk_dataset_manager is None:
        _pbpk_dataset_manager = PBPKDatasetManager()
    return _pbpk_dataset_manager
