"""
ChEMBL API Client

Real integration with ChEMBL Web Services for bioactivity data,
drug-like compounds, and target information.

API Documentation: https://www.ebi.ac.uk/chembl/api/data/docs
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import httpx
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

@dataclass
class ChEMBLCompound:
    """ChEMBL compound data"""
    molecule_chembl_id: str
    pref_name: Optional[str]
    smiles: str
    molecular_formula: Optional[str]
    molecular_weight: float
    alogp: Optional[float] = None
    properties: Dict[str, Any] = None
    bioactivities: List[Dict[str, Any]] = None

@dataclass
class ChEMBLTarget:
    """ChEMBL target data"""
    target_chembl_id: str
    pref_name: str
    target_type: str
    organism: str
    protein_accession: Optional[str] = None

class ChEMBLClient:
    """
    Async client for ChEMBL REST API
    
    Features:
    - Async requests
    - Automatic retry
    - Rate limiting
    - Response caching
    - Pagination handling
    """
    
    def __init__(
        self,
        base_url: str = "https://www.ebi.ac.uk/chembl/api/data",
        timeout: float = 30.0,
        max_retries: int = 3,
        rate_limit: float = 0.1  # seconds between requests
    ):
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit = rate_limit
        
        # Rate limiting
        self._last_request_time = datetime.now()
        self._request_lock = asyncio.Lock()
        
        # Response cache
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = timedelta(hours=24)
        
        logger.info("ChEMBL client initialized")
    
    async def _request(
        self,
        endpoint: str,
        params: Dict[str, Any] = None,
        retry_count: int = 0
    ) -> Dict[str, Any]:
        """Make async HTTP request with retry logic"""
        async with self._request_lock:
            # Rate limiting
            now = datetime.now()
            time_since_last = (now - self._last_request_time).total_seconds()
            if time_since_last < self.rate_limit:
                await asyncio.sleep(self.rate_limit - time_since_last)
            
            self._last_request_time = datetime.now()
        
        # Check cache
        cache_key = f"{endpoint}:{params}"
        if cache_key in self._cache:
            cached_data, cached_time = self._cache[cache_key]
            if datetime.now() - cached_time < self._cache_ttl:
                logger.debug(f"Cache hit: {endpoint}")
                return cached_data
        
        url = f"{self.base_url}/{endpoint}.json"
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Cache response
                self._cache[cache_key] = (data, datetime.now())
                
                return data
                
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429 and retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.warning(f"Rate limited, retrying in {wait_time}s")
                await asyncio.sleep(wait_time)
                return await self._request(endpoint, params, retry_count + 1)
            raise
            
        except httpx.RequestError as e:
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.warning(f"Request error, retrying in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
                return await self._request(endpoint, params, retry_count + 1)
            raise
    
    async def get_molecule(self, chembl_id: str) -> ChEMBLCompound:
        """
        Get molecule data by ChEMBL ID
        
        Args:
            chembl_id: ChEMBL molecule ID (e.g., CHEMBL25)
            
        Returns:
            ChEMBLCompound object
        """
        endpoint = f"molecule/{chembl_id}"
        data = await self._request(endpoint)
        
        mol_data = data
        
        # Extract properties
        props = mol_data.get("molecule_properties", {})
        
        return ChEMBLCompound(
            molecule_chembl_id=mol_data.get("molecule_chembl_id", chembl_id),
            pref_name=mol_data.get("pref_name"),
            smiles=mol_data.get("molecule_structures", {}).get("canonical_smiles", ""),
            molecular_formula=props.get("full_molformula"),
            molecular_weight=float(props.get("full_mwt", 0.0)) if props.get("full_mwt") else 0.0,
            alogp=float(props.get("alogp")) if props.get("alogp") else None,
            properties=props
        )
    
    async def search_molecules(
        self,
        smiles: Optional[str] = None,
        molecule_name: Optional[str] = None,
        max_phase: Optional[int] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[ChEMBLCompound]:
        """
        Search molecules by various criteria
        
        Args:
            smiles: SMILES string for similarity search
            molecule_name: Molecule name
            max_phase: Maximum development phase
            limit: Maximum results
            offset: Result offset for pagination
            
        Returns:
            List of ChEMBLCompound objects
        """
        endpoint = "molecule"
        params = {"limit": limit, "offset": offset}
        
        if smiles:
            params["molecule_structures__canonical_smiles__flexmatch"] = smiles
        if molecule_name:
            params["molecule_synonyms__molecule_synonym__icontains"] = molecule_name
        if max_phase is not None:
            params["max_phase"] = max_phase
        
        try:
            data = await self._request(endpoint, params)
            molecules = data.get("molecules", [])
            
            return [
                ChEMBLCompound(
                    molecule_chembl_id=mol.get("molecule_chembl_id", ""),
                    pref_name=mol.get("pref_name"),
                    smiles=mol.get("molecule_structures", {}).get("canonical_smiles", ""),
                    molecular_formula=mol.get("molecule_properties", {}).get("full_molformula"),
                    molecular_weight=float(mol.get("molecule_properties", {}).get("full_mwt", 0.0)) if mol.get("molecule_properties", {}).get("full_mwt") else 0.0,
                    alogp=float(mol.get("molecule_properties", {}).get("alogp")) if mol.get("molecule_properties", {}).get("alogp") else None,
                    properties=mol.get("molecule_properties", {})
                )
                for mol in molecules
            ]
            
        except Exception as e:
            logger.error(f"Molecule search failed: {e}")
            return []
    
    async def get_bioactivities(
        self,
        chembl_id: str,
        activity_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get bioactivity data for a molecule
        
        Args:
            chembl_id: ChEMBL molecule ID
            activity_type: Filter by activity type (IC50, Ki, etc.)
            limit: Maximum results
            
        Returns:
            List of bioactivity records
        """
        endpoint = "activity"
        params = {
            "molecule_chembl_id": chembl_id,
            "limit": limit
        }
        
        if activity_type:
            params["standard_type"] = activity_type
        
        try:
            data = await self._request(endpoint, params)
            return data.get("activities", [])
        except Exception as e:
            logger.error(f"Failed to get bioactivities: {e}")
            return []
    
    async def get_target(self, target_chembl_id: str) -> ChEMBLTarget:
        """
        Get target information
        
        Args:
            target_chembl_id: ChEMBL target ID
            
        Returns:
            ChEMBLTarget object
        """
        endpoint = f"target/{target_chembl_id}"
        data = await self._request(endpoint)
        
        return ChEMBLTarget(
            target_chembl_id=data.get("target_chembl_id", target_chembl_id),
            pref_name=data.get("pref_name", ""),
            target_type=data.get("target_type", ""),
            organism=data.get("organism", ""),
            protein_accession=data.get("target_components", [{}])[0].get("accession") if data.get("target_components") else None
        )
    
    async def search_targets(
        self,
        target_name: Optional[str] = None,
        organism: Optional[str] = None,
        target_type: Optional[str] = None,
        limit: int = 100
    ) -> List[ChEMBLTarget]:
        """
        Search targets by criteria
        
        Args:
            target_name: Target name
            organism: Organism name
            target_type: Target type
            limit: Maximum results
            
        Returns:
            List of ChEMBLTarget objects
        """
        endpoint = "target"
        params = {"limit": limit}
        
        if target_name:
            params["pref_name__icontains"] = target_name
        if organism:
            params["organism"] = organism
        if target_type:
            params["target_type"] = target_type
        
        try:
            data = await self._request(endpoint, params)
            targets = data.get("targets", [])
            
            return [
                ChEMBLTarget(
                    target_chembl_id=t.get("target_chembl_id", ""),
                    pref_name=t.get("pref_name", ""),
                    target_type=t.get("target_type", ""),
                    organism=t.get("organism", ""),
                    protein_accession=t.get("target_components", [{}])[0].get("accession") if t.get("target_components") else None
                )
                for t in targets
            ]
            
        except Exception as e:
            logger.error(f"Target search failed: {e}")
            return []
    
    async def get_drug_mechanisms(
        self,
        chembl_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get drug mechanism of action
        
        Args:
            chembl_id: ChEMBL molecule ID
            
        Returns:
            List of mechanism records
        """
        endpoint = "mechanism"
        params = {"molecule_chembl_id": chembl_id}
        
        try:
            data = await self._request(endpoint, params)
            return data.get("mechanisms", [])
        except Exception as e:
            logger.error(f"Failed to get mechanisms: {e}")
            return []
    
    async def get_drug_indications(
        self,
        chembl_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get drug indications
        
        Args:
            chembl_id: ChEMBL molecule ID
            
        Returns:
            List of indication records
        """
        endpoint = "drug_indication"
        params = {"molecule_chembl_id": chembl_id}
        
        try:
            data = await self._request(endpoint, params)
            return data.get("drug_indications", [])
        except Exception as e:
            logger.error(f"Failed to get indications: {e}")
            return []
    
    async def health_check(self) -> bool:
        """Check if ChEMBL API is available"""
        try:
            # Try to get a known molecule (Aspirin)
            await self.get_molecule("CHEMBL25")
            return True
        except Exception as e:
            logger.error(f"ChEMBL health check failed: {e}")
            return False
