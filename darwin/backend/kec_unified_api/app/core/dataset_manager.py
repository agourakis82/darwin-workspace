"""
Dataset Manager

Central manager for scientific datasets with real integrations to
HuggingFace, PubChem, ChEMBL, PDB, NIST, and other public sources.
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, AsyncIterator
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json

from ..integrations.api_clients.pubchem_client import PubChemClient, PubChemCompound
from ..integrations.api_clients.chembl_client import ChEMBLClient, ChEMBLCompound
from ..integrations.api_clients.pdb_client import PDBClient, PDBStructure
from ..integrations.api_clients.nist_client import NISTClient, PhysicalConstant
from ..integrations.api_clients.huggingface_datasets_client import HuggingFaceDatasetClient, DatasetInfo
from .storage_backend import StorageBackend, get_storage_backend

logger = logging.getLogger(__name__)

@dataclass
class DatasetRegistration:
    """Registration of a scientific dataset"""
    id: str
    name: str
    source: str  # huggingface, pubchem, chembl, pdb, nist, zenodo
    domain: str
    description: str
    dataset_path: Optional[str] = None  # For HF datasets
    query_params: Optional[Dict[str, Any]] = None  # For API queries
    cached: bool = False
    cache_key: Optional[str] = None
    last_updated: Optional[datetime] = None
    size_mb: float = 0.0
    num_samples: int = 0
    features: List[str] = field(default_factory=list)
    validation_metrics: Dict[str, float] = field(default_factory=dict)

class DatasetManager:
    """
    Central manager for scientific datasets
    
    Features:
    - Unified interface for multiple data sources
    - Automatic caching with storage backend
    - Streaming for large datasets
    - Health monitoring of APIs
    - Metadata tracking
    """
    
    def __init__(
        self,
        huggingface_token: Optional[str] = None,
        zenodo_token: Optional[str] = None,
        storage_backend: Optional[StorageBackend] = None
    ):
        # Initialize API clients
        self.pubchem = PubChemClient()
        self.chembl = ChEMBLClient()
        self.pdb = PDBClient()
        self.nist = NISTClient()
        self.huggingface = HuggingFaceDatasetClient(token=huggingface_token)
        
        # Storage backend
        self.storage = storage_backend or get_storage_backend()
        
        # Dataset registry
        self.datasets: Dict[str, DatasetRegistration] = {}
        
        # API health status
        self.api_health: Dict[str, bool] = {}
        
        logger.info("Dataset Manager initialized")
    
    async def initialize(self):
        """Initialize dataset manager"""
        # Initialize storage buckets
        await self.storage.initialize_buckets()
        
        # Initialize NIST constants cache
        await self.nist._init_constants_cache()
        
        # Check API health
        await self.check_api_health()
        
        # Register default datasets
        await self._register_default_datasets()
        
        logger.info("Dataset Manager initialized successfully")
    
    async def check_api_health(self) -> Dict[str, bool]:
        """Check health of all external APIs"""
        logger.info("Checking API health...")
        
        health_checks = {
            "pubchem": self.pubchem.health_check(),
            "chembl": self.chembl.health_check(),
            "pdb": self.pdb.health_check(),
            "nist": self.nist.health_check(),
            "huggingface": self.huggingface.health_check()
        }
        
        results = await asyncio.gather(
            *health_checks.values(),
            return_exceptions=True
        )
        
        self.api_health = {
            name: result if isinstance(result, bool) else False
            for name, result in zip(health_checks.keys(), results)
        }
        
        healthy = sum(1 for v in self.api_health.values() if v)
        total = len(self.api_health)
        
        logger.info(f"API Health: {healthy}/{total} APIs healthy")
        for name, status in self.api_health.items():
            logger.info(f"  {name}: {'✓ healthy' if status else '✗ unavailable'}")
        
        return self.api_health
    
    async def _register_default_datasets(self):
        """Register default scientific datasets"""
        
        # Biomaterials datasets
        self.register_dataset(DatasetRegistration(
            id="chembl_admet_data",
            name="ChEMBL ADMET Properties",
            source="chembl",
            domain="chemistry",
            description="Drug-like compounds with ADMET properties from ChEMBL",
            query_params={"max_phase__gte": 1, "limit": 10000},
            features=["smiles", "molecular_weight", "alogp", "hbd", "hba", "psa", "rtb"]
        ))
        
        # Chemistry datasets
        self.register_dataset(DatasetRegistration(
            id="pubchem_druglike",
            name="PubChem Drug-like Compounds",
            source="pubchem",
            domain="chemistry",
            description="Drug-like compounds from PubChem with calculated properties",
            query_params={"drug_like": True, "limit": 5000},
            features=["cid", "smiles", "molecular_weight", "xlogp", "tpsa", "complexity"]
        ))
        
        # Protein structures
        self.register_dataset(DatasetRegistration(
            id="pdb_human_proteins",
            name="Human Protein Structures",
            source="pdb",
            domain="biology",
            description="High-resolution protein structures from human organism",
            query_params={"organism": "Homo sapiens", "resolution_max": 2.5, "limit": 1000},
            features=["pdb_id", "title", "resolution", "experimental_method", "sequence"]
        ))
        
        # Physical constants
        self.register_dataset(DatasetRegistration(
            id="nist_fundamental_constants",
            name="NIST Fundamental Physical Constants",
            source="nist",
            domain="physics",
            description="CODATA recommended values of fundamental physical constants",
            features=["name", "symbol", "value", "uncertainty", "unit"],
            num_samples=10,
            validation_metrics={"precision": 1e-10}
        ))
        
        # HuggingFace datasets (examples - would need to find real datasets)
        self.register_dataset(DatasetRegistration(
            id="hf_molecular_properties",
            name="Molecular Properties Dataset",
            source="huggingface",
            domain="chemistry",
            description="Molecular properties for drug discovery",
            dataset_path="chembl/molecular-properties",  # Example path
            features=["smiles", "logp", "mw", "tpsa", "activity"]
        ))
        
        logger.info(f"Registered {len(self.datasets)} default datasets")
    
    def register_dataset(self, dataset: DatasetRegistration):
        """Register a dataset"""
        self.datasets[dataset.id] = dataset
        logger.info(f"Dataset registered: {dataset.name} ({dataset.id})")
    
    async def load_dataset(
        self,
        dataset_id: str,
        use_cache: bool = True,
        stream: bool = False
    ) -> Any:
        """
        Load a dataset from appropriate source
        
        Args:
            dataset_id: Dataset ID
            use_cache: Use cached version if available
            stream: Enable streaming mode
            
        Returns:
            Dataset data
        """
        if dataset_id not in self.datasets:
            raise ValueError(f"Dataset not registered: {dataset_id}")
        
        dataset_reg = self.datasets[dataset_id]
        
        # Check cache first
        if use_cache and dataset_reg.cached and dataset_reg.cache_key:
            try:
                cached_data = await self.storage.download(
                    dataset_reg.cache_key,
                    bucket="datasets"
                )
                logger.info(f"Loaded from cache: {dataset_id}")
                return json.loads(cached_data.decode('utf-8'))
            except Exception as e:
                logger.warning(f"Cache load failed, fetching fresh: {e}")
        
        # Load from source
        logger.info(f"Loading dataset from {dataset_reg.source}: {dataset_id}")
        
        if dataset_reg.source == "huggingface":
            data = await self._load_from_huggingface(dataset_reg, stream)
        elif dataset_reg.source == "pubchem":
            data = await self._load_from_pubchem(dataset_reg)
        elif dataset_reg.source == "chembl":
            data = await self._load_from_chembl(dataset_reg)
        elif dataset_reg.source == "pdb":
            data = await self._load_from_pdb(dataset_reg)
        elif dataset_reg.source == "nist":
            data = await self._load_from_nist(dataset_reg)
        else:
            raise ValueError(f"Unsupported source: {dataset_reg.source}")
        
        # Cache the data
        if use_cache and not stream:
            await self._cache_dataset(dataset_id, data)
        
        return data
    
    async def _load_from_huggingface(
        self,
        dataset_reg: DatasetRegistration,
        stream: bool
    ) -> Any:
        """Load dataset from HuggingFace"""
        if not dataset_reg.dataset_path:
            raise ValueError("HuggingFace dataset path not specified")
        
        dataset = await self.huggingface.load_dataset(
            dataset_reg.dataset_path,
            streaming=stream
        )
        
        return dataset
    
    async def _load_from_pubchem(self, dataset_reg: DatasetRegistration) -> Dict[str, Any]:
        """Load data from PubChem"""
        query_params = dataset_reg.query_params or {}
        limit = query_params.get("limit", 100)
        
        # Example: search for compounds
        # This would be customized based on specific needs
        compounds = await self.pubchem.search_compounds(
            query=query_params.get("query", "drug"),
            max_results=limit
        )
        
        return {
            "source": "pubchem",
            "num_compounds": len(compounds),
            "compounds": [
                {
                    "cid": c.cid,
                    "name": c.name,
                    "smiles": c.smiles,
                    "molecular_weight": c.molecular_weight,
                    "properties": c.properties
                }
                for c in compounds
            ]
        }
    
    async def _load_from_chembl(self, dataset_reg: DatasetRegistration) -> Dict[str, Any]:
        """Load data from ChEMBL"""
        query_params = dataset_reg.query_params or {}
        limit = query_params.get("limit", 100)
        
        # Search molecules
        molecules = await self.chembl.search_molecules(
            max_phase=query_params.get("max_phase__gte"),
            limit=limit
        )
        
        return {
            "source": "chembl",
            "num_molecules": len(molecules),
            "molecules": [
                {
                    "chembl_id": m.molecule_chembl_id,
                    "name": m.pref_name,
                    "smiles": m.smiles,
                    "molecular_weight": m.molecular_weight,
                    "alogp": m.alogp,
                    "properties": m.properties
                }
                for m in molecules
            ]
        }
    
    async def _load_from_pdb(self, dataset_reg: DatasetRegistration) -> Dict[str, Any]:
        """Load data from PDB"""
        query_params = dataset_reg.query_params or {}
        
        # Search structures by organism
        if "organism" in query_params:
            pdb_ids = await self.pdb.search_by_organism(
                organism=query_params["organism"],
                max_results=query_params.get("limit", 100)
            )
        else:
            # General search
            pdb_ids = []
        
        # Get structure details
        structures = []
        for pdb_id in pdb_ids[:50]:  # Limit to avoid too many requests
            try:
                structure = await self.pdb.get_structure(pdb_id)
                structures.append({
                    "pdb_id": structure.pdb_id,
                    "title": structure.title,
                    "resolution": structure.resolution,
                    "experimental_method": structure.experimental_method,
                    "organism": structure.organism
                })
            except Exception as e:
                logger.warning(f"Failed to get structure {pdb_id}: {e}")
        
        return {
            "source": "pdb",
            "num_structures": len(structures),
            "structures": structures
        }
    
    async def _load_from_nist(self, dataset_reg: DatasetRegistration) -> Dict[str, Any]:
        """Load data from NIST"""
        # Get all physical constants
        constants = await self.nist.get_all_constants()
        
        return {
            "source": "nist",
            "num_constants": len(constants),
            "constants": [
                {
                    "name": c.name,
                    "symbol": c.symbol,
                    "value": c.value,
                    "uncertainty": c.uncertainty,
                    "unit": c.unit,
                    "category": c.category
                }
                for c in constants
            ]
        }
    
    async def _cache_dataset(self, dataset_id: str, data: Any):
        """Cache dataset to storage backend"""
        try:
            # Serialize data
            json_data = json.dumps(data, default=str).encode('utf-8')
            
            # Generate cache key
            cache_key = f"dataset_{dataset_id}_{datetime.now().timestamp()}"
            
            # Upload to storage
            metadata = await self.storage.upload(
                key=cache_key,
                data=json_data,
                bucket="datasets",
                content_type="application/json",
                compress=True
            )
            
            # Update dataset registration
            if dataset_id in self.datasets:
                self.datasets[dataset_id].cached = True
                self.datasets[dataset_id].cache_key = cache_key
                self.datasets[dataset_id].last_updated = datetime.now()
                self.datasets[dataset_id].size_mb = metadata.size / (1024 * 1024)
            
            logger.info(f"Dataset cached: {dataset_id}")
            
        except Exception as e:
            logger.error(f"Failed to cache dataset: {e}")
    
    async def download_compound_data(
        self,
        compound_ids: List[str],
        source: str = "chembl",
        include_bioactivities: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Download compound data in batch
        
        Args:
            compound_ids: List of compound IDs
            source: Data source (chembl or pubchem)
            include_bioactivities: Include bioactivity data
            
        Returns:
            List of compound data
        """
        compounds_data = []
        
        if source == "chembl":
            for chembl_id in compound_ids:
                try:
                    compound = await self.chembl.get_molecule(chembl_id)
                    
                    compound_dict = {
                        "id": compound.molecule_chembl_id,
                        "name": compound.pref_name,
                        "smiles": compound.smiles,
                        "molecular_weight": compound.molecular_weight,
                        "alogp": compound.alogp,
                        "properties": compound.properties
                    }
                    
                    if include_bioactivities:
                        bioactivities = await self.chembl.get_bioactivities(chembl_id)
                        compound_dict["bioactivities"] = bioactivities
                    
                    compounds_data.append(compound_dict)
                    
                except Exception as e:
                    logger.warning(f"Failed to get compound {chembl_id}: {e}")
        
        elif source == "pubchem":
            for cid in compound_ids:
                try:
                    compound = await self.pubchem.get_compound_by_cid(int(cid))
                    
                    compound_dict = {
                        "id": compound.cid,
                        "name": compound.name,
                        "smiles": compound.smiles,
                        "molecular_weight": compound.molecular_weight,
                        "properties": compound.properties
                    }
                    
                    if include_bioactivities:
                        bioactivities = await self.pubchem.get_bioassays(int(cid))
                        compound_dict["bioactivities"] = bioactivities
                    
                    compounds_data.append(compound_dict)
                    
                except Exception as e:
                    logger.warning(f"Failed to get compound {cid}: {e}")
        
        return compounds_data
    
    async def download_protein_structures(
        self,
        pdb_ids: List[str],
        file_format: str = "pdb",
        output_dir: Optional[Path] = None
    ) -> List[Path]:
        """
        Download protein structure files
        
        Args:
            pdb_ids: List of PDB IDs
            file_format: File format (pdb, cif, fasta)
            output_dir: Output directory
            
        Returns:
            List of downloaded file paths
        """
        if output_dir is None:
            output_dir = Path("./data/pdb_structures")
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        downloaded_files = []
        
        for pdb_id in pdb_ids:
            try:
                output_path = output_dir / f"{pdb_id}.{file_format}"
                file_path = await self.pdb.download_structure_file(
                    pdb_id,
                    file_format,
                    output_path
                )
                downloaded_files.append(file_path)
            except Exception as e:
                logger.warning(f"Failed to download {pdb_id}: {e}")
        
        return downloaded_files
    
    async def get_physical_constants(
        self,
        constant_names: Optional[List[str]] = None,
        category: Optional[str] = None
    ) -> List[PhysicalConstant]:
        """
        Get physical constants from NIST
        
        Args:
            constant_names: Specific constants to retrieve
            category: Filter by category
            
        Returns:
            List of PhysicalConstant objects
        """
        if constant_names:
            constants = []
            for name in constant_names:
                try:
                    constant = await self.nist.get_physical_constant(name)
                    constants.append(constant)
                except Exception as e:
                    logger.warning(f"Failed to get constant {name}: {e}")
            return constants
        else:
            return await self.nist.get_all_constants(category=category)
    
    def list_datasets(
        self,
        domain: Optional[str] = None,
        source: Optional[str] = None
    ) -> List[DatasetRegistration]:
        """
        List registered datasets
        
        Args:
            domain: Filter by domain
            source: Filter by source
            
        Returns:
            List of dataset registrations
        """
        datasets = list(self.datasets.values())
        
        if domain:
            datasets = [d for d in datasets if d.domain == domain]
        if source:
            datasets = [d for d in datasets if d.source == source]
        
        return datasets
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get dataset manager statistics"""
        return {
            "total_datasets": len(self.datasets),
            "datasets_by_source": self._count_by_attribute("source"),
            "datasets_by_domain": self._count_by_attribute("domain"),
            "cached_datasets": sum(1 for d in self.datasets.values() if d.cached),
            "total_cache_size_mb": sum(d.size_mb for d in self.datasets.values() if d.cached),
            "api_health": self.api_health,
            "storage_stats": self.storage.get_statistics()
        }
    
    def _count_by_attribute(self, attribute: str) -> Dict[str, int]:
        """Count datasets by attribute"""
        counts = {}
        for dataset in self.datasets.values():
            value = getattr(dataset, attribute)
            counts[value] = counts.get(value, 0) + 1
        return counts


# Global dataset manager instance
_global_manager: Optional[DatasetManager] = None

async def get_dataset_manager() -> DatasetManager:
    """Get global dataset manager instance"""
    global _global_manager
    if _global_manager is None:
        _global_manager = DatasetManager()
        await _global_manager.initialize()
    return _global_manager



