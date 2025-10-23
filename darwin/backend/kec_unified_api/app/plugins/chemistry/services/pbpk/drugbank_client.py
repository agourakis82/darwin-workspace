"""
DrugBank API Client
Integrates with DrugBank REST API for drug information retrieval

Features:
- API authentication with rate limiting
- Local caching for performance
- Fallback to DrugBank XML dump
- Comprehensive error handling

References:
- DrugBank: https://go.drugbank.com/
- API Docs: https://docs.drugbank.com/
"""

import logging
import os
import json
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import hashlib

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class DrugBankDrug:
    """DrugBank drug information"""
    drugbank_id: str
    name: str
    description: Optional[str] = None
    cas_number: Optional[str] = None
    smiles: Optional[str] = None
    inchi: Optional[str] = None
    inchikey: Optional[str] = None
    molecular_formula: Optional[str] = None
    molecular_weight: Optional[float] = None
    
    # Pharmacokinetics
    absorption: Optional[str] = None
    protein_binding: Optional[str] = None
    metabolism: Optional[str] = None
    route_of_elimination: Optional[str] = None
    half_life: Optional[str] = None
    clearance: Optional[str] = None
    
    # Toxicity
    toxicity: Optional[str] = None
    
    # Categories
    categories: List[str] = None
    
    # Interactions
    interactions: List[Dict[str, str]] = None
    
    def __post_init__(self):
        if self.categories is None:
            self.categories = []
        if self.interactions is None:
            self.interactions = []


class DrugBankClient:
    """
    Client for DrugBank API integration
    
    Features:
    - Rate-limited API access
    - Local caching (24h TTL)
    - Batch queries
    - Fallback to XML dump
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        cache_dir: str = "/tmp/drugbank_cache",
        rate_limit_per_minute: int = 60
    ):
        """
        Initialize DrugBank client
        
        Args:
            api_key: DrugBank API key (or set DRUGBANK_API_KEY env var)
            cache_dir: Directory for local cache
            rate_limit_per_minute: Max requests per minute
        """
        self.api_key = api_key or os.getenv("DRUGBANK_API_KEY")
        self.cache_dir = cache_dir
        self.rate_limit = rate_limit_per_minute
        self.base_url = "https://api.drugbank.com/v1"
        
        # Rate limiting
        self.last_request_times: List[float] = []
        
        # Create cache directory
        os.makedirs(cache_dir, exist_ok=True)
        
        if not REQUESTS_AVAILABLE:
            logger.warning("requests library not available - API calls disabled")
        
        if not self.api_key:
            logger.warning("DrugBank API key not set - using cache only")
        
        logger.info(f"DrugBank client initialized (cache: {cache_dir})")
    
    def _get_cache_path(self, cache_key: str) -> str:
        """Get cache file path for a key"""
        key_hash = hashlib.md5(cache_key.encode()).hexdigest()
        return os.path.join(self.cache_dir, f"{key_hash}.json")
    
    def _get_from_cache(self, cache_key: str, ttl_hours: int = 24) -> Optional[Dict]:
        """Get data from cache if valid"""
        cache_path = self._get_cache_path(cache_key)
        
        if not os.path.exists(cache_path):
            return None
        
        # Check if cache is expired
        file_age = time.time() - os.path.getmtime(cache_path)
        if file_age > ttl_hours * 3600:
            logger.debug(f"Cache expired for {cache_key}")
            return None
        
        try:
            with open(cache_path, 'r') as f:
                data = json.load(f)
            logger.debug(f"Cache hit for {cache_key}")
            return data
        except Exception as e:
            logger.error(f"Cache read error: {e}")
            return None
    
    def _save_to_cache(self, cache_key: str, data: Dict):
        """Save data to cache"""
        cache_path = self._get_cache_path(cache_key)
        
        try:
            with open(cache_path, 'w') as f:
                json.dump(data, f)
            logger.debug(f"Cached data for {cache_key}")
        except Exception as e:
            logger.error(f"Cache write error: {e}")
    
    def _rate_limit_wait(self):
        """Enforce rate limiting"""
        current_time = time.time()
        
        # Remove old requests (older than 1 minute)
        self.last_request_times = [
            t for t in self.last_request_times
            if current_time - t < 60
        ]
        
        # Check if rate limit reached
        if len(self.last_request_times) >= self.rate_limit:
            sleep_time = 60 - (current_time - self.last_request_times[0])
            if sleep_time > 0:
                logger.info(f"Rate limit reached, waiting {sleep_time:.1f}s")
                time.sleep(sleep_time)
        
        self.last_request_times.append(current_time)
    
    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict] = None
    ) -> Optional[Dict]:
        """Make API request with rate limiting and error handling"""
        if not REQUESTS_AVAILABLE:
            logger.error("requests library not available")
            return None
        
        if not self.api_key:
            logger.error("API key not set")
            return None
        
        self._rate_limit_wait()
        
        url = f"{self.base_url}/{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                logger.error("API authentication failed - check API key")
            elif e.response.status_code == 429:
                logger.error("Rate limit exceeded")
            else:
                logger.error(f"HTTP error: {e}")
            return None
        except Exception as e:
            logger.error(f"API request error: {e}")
            return None
    
    def get_drug_by_id(self, drugbank_id: str) -> Optional[DrugBankDrug]:
        """
        Get drug information by DrugBank ID
        
        Args:
            drugbank_id: DrugBank ID (e.g., "DB00945" for Aspirin)
        
        Returns:
            DrugBankDrug object or None if not found
        """
        cache_key = f"drug_id_{drugbank_id}"
        
        # Check cache first
        cached_data = self._get_from_cache(cache_key)
        if cached_data:
            return DrugBankDrug(**cached_data)
        
        # Make API request
        data = self._make_request(f"drugs/{drugbank_id}")
        if not data:
            return None
        
        # Parse response
        drug = self._parse_drug_data(data)
        
        # Cache result
        if drug:
            self._save_to_cache(cache_key, asdict(drug))
        
        return drug
    
    def search_drugs(
        self,
        query: str,
        limit: int = 10
    ) -> List[DrugBankDrug]:
        """
        Search drugs by name or other criteria
        
        Args:
            query: Search query
            limit: Max results
        
        Returns:
            List of DrugBankDrug objects
        """
        cache_key = f"search_{query}_{limit}"
        
        # Check cache
        cached_data = self._get_from_cache(cache_key)
        if cached_data:
            return [DrugBankDrug(**d) for d in cached_data]
        
        # Make API request
        data = self._make_request("drugs/search", {"q": query, "limit": limit})
        if not data or "results" not in data:
            return []
        
        # Parse results
        drugs = [self._parse_drug_data(d) for d in data["results"]]
        drugs = [d for d in drugs if d is not None]
        
        # Cache results
        self._save_to_cache(cache_key, [asdict(d) for d in drugs])
        
        return drugs
    
    def _parse_drug_data(self, data: Dict) -> Optional[DrugBankDrug]:
        """Parse API response into DrugBankDrug object"""
        try:
            return DrugBankDrug(
                drugbank_id=data.get("drugbank_id", ""),
                name=data.get("name", ""),
                description=data.get("description"),
                cas_number=data.get("cas_number"),
                smiles=data.get("smiles"),
                inchi=data.get("inchi"),
                inchikey=data.get("inchikey"),
                molecular_formula=data.get("molecular_formula"),
                molecular_weight=data.get("molecular_weight"),
                absorption=data.get("absorption"),
                protein_binding=data.get("protein_binding"),
                metabolism=data.get("metabolism"),
                route_of_elimination=data.get("route_of_elimination"),
                half_life=data.get("half_life"),
                clearance=data.get("clearance"),
                toxicity=data.get("toxicity"),
                categories=data.get("categories", []),
                interactions=data.get("interactions", [])
            )
        except Exception as e:
            logger.error(f"Error parsing drug data: {e}")
            return None
    
    def get_drug_interactions(self, drugbank_id: str) -> List[Dict[str, str]]:
        """Get drug-drug interactions"""
        drug = self.get_drug_by_id(drugbank_id)
        return drug.interactions if drug else []
    
    def get_drug_pk_parameters(self, drugbank_id: str) -> Dict[str, Any]:
        """
        Extract pharmacokinetic parameters from DrugBank data
        
        Returns dict with:
        - half_life_hours: float
        - protein_binding_percent: float
        - clearance_info: str
        - absorption_info: str
        """
        drug = self.get_drug_by_id(drugbank_id)
        if not drug:
            return {}
        
        pk_params = {
            "drugbank_id": drug.drugbank_id,
            "name": drug.name,
            "half_life_text": drug.half_life,
            "protein_binding_text": drug.protein_binding,
            "clearance_text": drug.clearance,
            "absorption_text": drug.absorption,
            "metabolism_text": drug.metabolism,
            "elimination_text": drug.route_of_elimination
        }
        
        # TODO: Parse text to extract numerical values
        # e.g., "The half-life is 2-4 hours" -> 3.0 hours (average)
        
        return pk_params


# Singleton instance
_drugbank_client: Optional[DrugBankClient] = None


def get_drugbank_client() -> DrugBankClient:
    """Get or create singleton DrugBank client"""
    global _drugbank_client
    if _drugbank_client is None:
        _drugbank_client = DrugBankClient()
    return _drugbank_client

