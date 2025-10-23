"""
Protein Data Bank (PDB) API Client

Real integration with RCSB PDB REST API for protein structure data.

API Documentation: https://data.rcsb.org/
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import httpx
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class PDBStructure:
    """PDB structure data"""
    pdb_id: str
    title: str
    experimental_method: str
    resolution: Optional[float]
    organism: str
    sequence: Optional[str] = None
    keywords: List[str] = None
    deposition_date: Optional[str] = None
    release_date: Optional[str] = None

class PDBClient:
    """
    Async client for RCSB PDB REST API
    
    Features:
    - Structure search and retrieval
    - Sequence data
    - Metadata extraction
    - File downloads (PDB, CIF, FASTA)
    """
    
    def __init__(
        self,
        base_url: str = "https://data.rcsb.org/rest/v1/core",
        search_url: str = "https://search.rcsb.org/rcsbsearch/v2/query",
        files_url: str = "https://files.rcsb.org/download",
        timeout: float = 30.0,
        max_retries: int = 3,
        rate_limit: float = 0.1
    ):
        self.base_url = base_url
        self.search_url = search_url
        self.files_url = files_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit = rate_limit
        
        # Rate limiting
        self._last_request_time = datetime.now()
        self._request_lock = asyncio.Lock()
        
        # Response cache
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = timedelta(hours=24)
        
        logger.info("PDB client initialized")
    
    async def _request(
        self,
        url: str,
        params: Dict[str, Any] = None,
        json_body: Dict[str, Any] = None,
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
        cache_key = f"{url}:{params}:{json_body}"
        if cache_key in self._cache:
            cached_data, cached_time = self._cache[cache_key]
            if datetime.now() - cached_time < self._cache_ttl:
                logger.debug(f"Cache hit: {url}")
                return cached_data
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                if json_body:
                    response = await client.post(url, json=json_body)
                else:
                    response = await client.get(url, params=params)
                
                response.raise_for_status()
                data = response.json()
                
                # Cache response
                self._cache[cache_key] = (data, datetime.now())
                
                return data
                
        except httpx.HTTPStatusError as e:
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.warning(f"HTTP error, retrying in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
                return await self._request(url, params, json_body, retry_count + 1)
            raise
            
        except httpx.RequestError as e:
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.warning(f"Request error, retrying in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
                return await self._request(url, params, json_body, retry_count + 1)
            raise
    
    async def get_structure(self, pdb_id: str) -> PDBStructure:
        """
        Get structure information
        
        Args:
            pdb_id: PDB ID (e.g., "1ABC")
            
        Returns:
            PDBStructure object
        """
        url = f"{self.base_url}/entry/{pdb_id.upper()}"
        data = await self._request(url)
        
        # Extract relevant information safely
        struct_info = data.get("struct", {}) if isinstance(data, dict) else {}
        exptl = data.get("exptl", [{}])[0] if isinstance(data, dict) and data.get("exptl") else {}
        refine = data.get("refine", [{}])[0] if isinstance(data, dict) and data.get("refine") else {}
        
        # Extract organism safely
        organism = ""
        if isinstance(data, dict) and data.get("rcsb_entity_source_organism"):
            source_org = data.get("rcsb_entity_source_organism", [{}])
            if isinstance(source_org, list) and len(source_org) > 0:
                organism = source_org[0].get("ncbi_scientific_name", "")
        
        # Extract keywords safely
        keywords = []
        if isinstance(data, dict) and data.get("struct_keywords"):
            kw_str = data.get("struct_keywords", {}).get("pdbx_keywords", "")
            if kw_str:
                keywords = kw_str.split(",")
        
        return PDBStructure(
            pdb_id=pdb_id.upper(),
            title=struct_info.get("title", "") if isinstance(struct_info, dict) else "",
            experimental_method=exptl.get("method", "") if isinstance(exptl, dict) else "",
            resolution=float(refine.get("ls_d_res_high")) if isinstance(refine, dict) and refine.get("ls_d_res_high") else None,
            organism=organism,
            keywords=keywords,
            deposition_date=data.get("rcsb_accession_info", {}).get("deposit_date") if isinstance(data, dict) else None,
            release_date=data.get("rcsb_accession_info", {}).get("initial_release_date") if isinstance(data, dict) else None
        )
    
    async def search_structures(
        self,
        query: Dict[str, Any],
        return_type: str = "entry",
        rows: int = 100
    ) -> List[str]:
        """
        Search PDB structures
        
        Args:
            query: Search query in RCSB search API format
            return_type: Type of result (entry, polymer_entity, etc.)
            rows: Number of results
            
        Returns:
            List of PDB IDs
        """
        search_query = {
            "query": query,
            "return_type": return_type,
            "request_options": {
                "return_all_hits": False,
                "results_content_type": ["experimental"],
                "sort": [{"sort_by": "score", "direction": "desc"}],
                "scoring_strategy": "combined"
            }
        }
        
        try:
            data = await self._request(self.search_url, json_body=search_query)
            
            result_set = data.get("result_set", [])
            return [item.get("identifier") for item in result_set[:rows]]
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    async def search_by_sequence(
        self,
        sequence: str,
        identity_cutoff: float = 0.9,
        max_results: int = 10
    ) -> List[str]:
        """
        Search structures by sequence similarity
        
        Args:
            sequence: Protein sequence
            identity_cutoff: Sequence identity threshold (0-1)
            max_results: Maximum results
            
        Returns:
            List of PDB IDs
        """
        query = {
            "type": "terminal",
            "service": "sequence",
            "parameters": {
                "evalue_cutoff": 1,
                "identity_cutoff": identity_cutoff,
                "sequence_type": "protein",
                "value": sequence
            }
        }
        
        return await self.search_structures(query, rows=max_results)
    
    async def search_by_organism(
        self,
        organism: str,
        max_results: int = 100
    ) -> List[str]:
        """
        Search structures by organism
        
        Args:
            organism: Organism name (e.g., "Homo sapiens")
            max_results: Maximum results
            
        Returns:
            List of PDB IDs
        """
        query = {
            "type": "terminal",
            "service": "text",
            "parameters": {
                "attribute": "rcsb_entity_source_organism.ncbi_scientific_name",
                "operator": "exact_match",
                "value": organism
            }
        }
        
        return await self.search_structures(query, rows=max_results)
    
    async def download_structure_file(
        self,
        pdb_id: str,
        file_format: str = "pdb",
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Download structure file
        
        Args:
            pdb_id: PDB ID
            file_format: File format (pdb, cif, fasta, xml)
            output_path: Output path
            
        Returns:
            Path to downloaded file
        """
        if output_path is None:
            output_path = Path(f"./data/pdb/{pdb_id}.{file_format}")
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        url = f"{self.files_url}/{pdb_id.upper()}.{file_format}"
        
        logger.info(f"Downloading structure: {pdb_id}.{file_format}")
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                f.write(response.content)
        
        logger.info(f"Downloaded: {output_path}")
        return output_path
    
    async def get_ligands(self, pdb_id: str) -> List[Dict[str, Any]]:
        """
        Get ligand information for a structure
        
        Args:
            pdb_id: PDB ID
            
        Returns:
            List of ligand data
        """
        url = f"{self.base_url}/nonpolymer_entity/{pdb_id.upper()}"
        
        try:
            data = await self._request(url)
            
            # Extract ligand information
            ligands = []
            if "nonpolymer_entities" in data:
                for entity in data["nonpolymer_entities"]:
                    ligands.append({
                        "chem_comp_id": entity.get("rcsb_nonpolymer_entity_container_identifiers", {}).get("chem_comp_id"),
                        "name": entity.get("pdbx_entity_nonpoly", {}).get("name"),
                        "formula": entity.get("formula_weight")
                    })
            
            return ligands
            
        except Exception as e:
            logger.error(f"Failed to get ligands: {e}")
            return []
    
    async def health_check(self) -> bool:
        """Check if PDB API is available"""
        try:
            # Try to get a known structure (Insulin)
            await self.get_structure("1MSO")
            return True
        except Exception as e:
            logger.error(f"PDB health check failed: {e}")
            return False
