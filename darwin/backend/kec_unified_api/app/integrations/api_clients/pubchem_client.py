"""
PubChem API Client

Real integration with PubChem PUG REST API for chemical compound data,
bioassays, and molecular properties.

API Documentation: https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import httpx
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

@dataclass
class PubChemCompound:
    """PubChem compound data"""
    cid: int
    name: str
    smiles: str
    molecular_formula: str
    molecular_weight: float
    inchi: Optional[str] = None
    inchi_key: Optional[str] = None
    iupac_name: Optional[str] = None
    properties: Dict[str, Any] = None

class PubChemClient:
    """
    Async client for PubChem PUG REST API
    
    Features:
    - Async requests with httpx
    - Automatic retry with exponential backoff
    - Rate limiting (5 requests/second for non-registered)
    - Response caching
    - Error handling
    - Pagination support
    """
    
    def __init__(
        self,
        base_url: str = "https://pubchem.ncbi.nlm.nih.gov/rest/pug",
        api_key: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        rate_limit: float = 0.2  # seconds between requests
    ):
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit = rate_limit
        
        # Rate limiting
        self._last_request_time = datetime.now()
        self._request_lock = asyncio.Lock()
        
        # Response cache
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = timedelta(hours=24)
        
        logger.info("PubChem client initialized")
    
    async def _request(
        self,
        method: str,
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
        cache_key = f"{method}:{endpoint}:{params}"
        if cache_key in self._cache:
            cached_data, cached_time = self._cache[cache_key]
            if datetime.now() - cached_time < self._cache_ttl:
                logger.debug(f"Cache hit: {endpoint}")
                return cached_data
        
        url = f"{self.base_url}/{endpoint}"
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                if method == "GET":
                    response = await client.get(url, params=params)
                elif method == "POST":
                    response = await client.post(url, json=params)
                else:
                    raise ValueError(f"Unsupported method: {method}")
                
                response.raise_for_status()
                data = response.json()
                
                # Cache response
                self._cache[cache_key] = (data, datetime.now())
                
                return data
                
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:  # Too Many Requests
                if retry_count < self.max_retries:
                    wait_time = 2 ** retry_count  # Exponential backoff
                    logger.warning(f"Rate limited, retrying in {wait_time}s")
                    await asyncio.sleep(wait_time)
                    return await self._request(method, endpoint, params, retry_count + 1)
                raise
            
            logger.error(f"HTTP error: {e}")
            raise
            
        except httpx.RequestError as e:
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.warning(f"Request error, retrying in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
                return await self._request(method, endpoint, params, retry_count + 1)
            raise
    
    async def get_compound_by_cid(self, cid: int) -> PubChemCompound:
        """
        Get compound data by CID
        
        Args:
            cid: PubChem Compound ID
            
        Returns:
            PubChemCompound object
        """
        endpoint = f"compound/cid/{cid}/JSON"
        data = await self._request("GET", endpoint)
        
        # Parse response
        compound_data = data["PC_Compounds"][0]
        
        # Extract properties
        props = {}
        if "props" in compound_data:
            for prop in compound_data["props"]:
                if "urn" in prop and "value" in prop:
                    label = prop["urn"]["label"]
                    value_key = list(prop["value"].keys())[0]
                    props[label] = prop["value"][value_key]
        
        return PubChemCompound(
            cid=cid,
            name=props.get("IUPAC Name", f"CID_{cid}"),
            smiles=props.get("SMILES", ""),
            molecular_formula=props.get("Molecular Formula", ""),
            molecular_weight=float(props.get("Molecular Weight", 0.0)),
            inchi=props.get("InChI", None),
            inchi_key=props.get("InChIKey", None),
            iupac_name=props.get("IUPAC Name", None),
            properties=props
        )
    
    async def search_compounds(
        self,
        query: str,
        max_results: int = 100
    ) -> List[PubChemCompound]:
        """
        Search compounds by name or SMILES
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of PubChemCompound objects
        """
        # First, get CIDs
        endpoint = f"compound/name/{query}/cids/JSON"
        
        try:
            data = await self._request("GET", endpoint)
            cids = data.get("IdentifierList", {}).get("CID", [])
            cids = cids[:max_results]
            
            # Get full data for each CID
            compounds = []
            for cid in cids:
                try:
                    compound = await self.get_compound_by_cid(cid)
                    compounds.append(compound)
                except Exception as e:
                    logger.warning(f"Failed to get compound {cid}: {e}")
                    continue
            
            return compounds
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    async def get_properties(
        self,
        cid: int,
        properties: List[str] = None
    ) -> Dict[str, Any]:
        """
        Get specific properties for a compound
        
        Args:
            cid: Compound ID
            properties: List of property names (default: common properties)
            
        Returns:
            Dictionary of properties
        """
        if properties is None:
            properties = [
                "MolecularWeight",
                "XLogP",
                "TPSA",
                "Complexity",
                "HBondDonorCount",
                "HBondAcceptorCount",
                "RotatableBondCount"
            ]
        
        prop_str = ",".join(properties)
        endpoint = f"compound/cid/{cid}/property/{prop_str}/JSON"
        
        data = await self._request("GET", endpoint)
        
        if "PropertyTable" in data and "Properties" in data["PropertyTable"]:
            return data["PropertyTable"]["Properties"][0]
        
        return {}
    
    async def get_bioassays(
        self,
        cid: int,
        activity_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get bioassay data for a compound
        
        Args:
            cid: Compound ID
            activity_type: Filter by activity type (active, inactive, etc.)
            
        Returns:
            List of bioassay data
        """
        endpoint = f"compound/cid/{cid}/assaysummary/JSON"
        
        try:
            data = await self._request("GET", endpoint)
            
            assays = data.get("Table", {}).get("Row", [])
            
            if activity_type:
                assays = [
                    a for a in assays
                    if a.get("activity") == activity_type
                ]
            
            return assays
            
        except Exception as e:
            logger.error(f"Failed to get bioassays: {e}")
            return []
    
    async def get_similar_compounds(
        self,
        cid: int,
        threshold: float = 90.0,
        max_results: int = 100
    ) -> List[int]:
        """
        Get similar compounds by Tanimoto similarity
        
        Args:
            cid: Reference compound ID
            threshold: Similarity threshold (0-100)
            max_results: Maximum results
            
        Returns:
            List of similar compound CIDs
        """
        endpoint = f"compound/fastsimilarity_2d/cid/{cid}/cids/JSON"
        params = {"Threshold": threshold, "MaxRecords": max_results}
        
        try:
            data = await self._request("GET", endpoint, params)
            return data.get("IdentifierList", {}).get("CID", [])
        except Exception as e:
            logger.error(f"Failed to get similar compounds: {e}")
            return []
    
    async def batch_get_properties(
        self,
        cids: List[int],
        properties: List[str] = None,
        batch_size: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get properties for multiple compounds in batches
        
        Args:
            cids: List of compound IDs
            properties: Properties to retrieve
            batch_size: Batch size for requests
            
        Returns:
            List of property dictionaries
        """
        all_results = []
        
        for i in range(0, len(cids), batch_size):
            batch_cids = cids[i:i + batch_size]
            cid_list = ",".join(str(cid) for cid in batch_cids)
            
            if properties is None:
                properties = ["MolecularWeight", "XLogP", "TPSA"]
            
            prop_str = ",".join(properties)
            endpoint = f"compound/cid/{cid_list}/property/{prop_str}/JSON"
            
            try:
                data = await self._request("GET", endpoint)
                if "PropertyTable" in data:
                    all_results.extend(data["PropertyTable"].get("Properties", []))
            except Exception as e:
                logger.error(f"Batch request failed: {e}")
        
        return all_results
    
    async def health_check(self) -> bool:
        """Check if PubChem API is available"""
        try:
            # Try to get a simple compound
            await self.get_compound_by_cid(2244)  # Aspirin
            return True
        except Exception as e:
            logger.error(f"PubChem health check failed: {e}")
            return False
