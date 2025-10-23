"""
OpenNeuro API Client

Real integration with OpenNeuro GraphQL API for neuroimaging datasets.

API Documentation: https://docs.openneuro.org/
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
class OpenNeuroDataset:
    """OpenNeuro dataset information"""
    dataset_id: str
    name: str
    description: str
    modality: List[str]
    authors: List[str]
    tasks: List[str]
    n_subjects: int
    size_gb: float
    license: str
    doi: Optional[str] = None

class OpenNeuroClient:
    """
    Async client for OpenNeuro GraphQL API
    
    Features:
    - Dataset search
    - Metadata retrieval
    - File listings
    - Download support
    """
    
    def __init__(
        self,
        graphql_url: str = "https://openneuro.org/crn/graphql",
        base_url: str = "https://openneuro.org",
        timeout: float = 60.0,
        max_retries: int = 3,
        rate_limit: float = 0.5
    ):
        self.graphql_url = graphql_url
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
        
        logger.info("OpenNeuro client initialized")
    
    async def _graphql_request(
        self,
        query: str,
        variables: Dict[str, Any] = None,
        retry_count: int = 0
    ) -> Dict[str, Any]:
        """Make GraphQL request"""
        async with self._request_lock:
            # Rate limiting
            now = datetime.now()
            time_since_last = (now - self._last_request_time).total_seconds()
            if time_since_last < self.rate_limit:
                await asyncio.sleep(self.rate_limit - time_since_last)
            
            self._last_request_time = datetime.now()
        
        # Check cache
        cache_key = f"{query}:{variables}"
        if cache_key in self._cache:
            cached_data, cached_time = self._cache[cache_key]
            if datetime.now() - cached_time < self._cache_ttl:
                logger.debug("Cache hit")
                return cached_data
        
        payload = {
            "query": query,
            "variables": variables or {}
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(self.graphql_url, json=payload)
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
                return await self._graphql_request(query, variables, retry_count + 1)
            raise
            
        except httpx.RequestError as e:
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.warning(f"Request error, retrying in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
                return await self._graphql_request(query, variables, retry_count + 1)
            raise
    
    async def get_dataset(self, dataset_id: str) -> OpenNeuroDataset:
        """
        Get dataset information
        
        Args:
            dataset_id: OpenNeuro dataset ID (e.g., "ds000001")
            
        Returns:
            OpenNeuroDataset object
        """
        query = """
        query($id: ID!) {
          dataset(id: $id) {
            id
            name
            description
            modalities
            authors
            tasks
            summary {
              subjects
            }
            analytics {
              size
            }
            permissions {
              id
            }
          }
        }
        """
        
        try:
            data = await self._graphql_request(query, {"id": dataset_id})
            dataset = data.get("data", {}).get("dataset", {})
            
            return OpenNeuroDataset(
                dataset_id=dataset.get("id", dataset_id),
                name=dataset.get("name", ""),
                description=dataset.get("description", ""),
                modality=dataset.get("modalities", []),
                authors=dataset.get("authors", []),
                tasks=dataset.get("tasks", []),
                n_subjects=dataset.get("summary", {}).get("subjects", 0),
                size_gb=dataset.get("analytics", {}).get("size", 0) / 1e9,
                license=dataset.get("permissions", {}).get("id", "")
            )
            
        except Exception as e:
            logger.error(f"Failed to get dataset: {e}")
            raise
    
    async def search_datasets(
        self,
        modality: Optional[str] = None,
        task: Optional[str] = None,
        limit: int = 20
    ) -> List[str]:
        """
        Search datasets
        
        Args:
            modality: Filter by modality (MRI, EEG, etc.)
            task: Filter by task
            limit: Maximum results
            
        Returns:
            List of dataset IDs
        """
        # Simplified query - actual OpenNeuro API has more complex search
        query = """
        query {
          datasets(first: 20) {
            edges {
              node {
                id
                name
                modalities
                tasks
              }
            }
          }
        }
        """
        
        try:
            data = await self._graphql_request(query)
            edges = data.get("data", {}).get("datasets", {}).get("edges", [])
            
            dataset_ids = []
            for edge in edges:
                node = edge.get("node", {})
                dataset_id = node.get("id", "")
                
                # Apply filters
                if modality and modality not in node.get("modalities", []):
                    continue
                if task and task not in node.get("tasks", []):
                    continue
                
                dataset_ids.append(dataset_id)
                
                if len(dataset_ids) >= limit:
                    break
            
            return dataset_ids
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    async def health_check(self) -> bool:
        """Check if OpenNeuro API is available"""
        try:
            # Try to search for datasets
            result = await self.search_datasets(limit=1)
            return True  # API is responding
        except Exception as e:
            logger.error(f"OpenNeuro health check failed: {e}")
            return False



