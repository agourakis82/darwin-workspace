"""
Zenodo API Client

Real integration with Zenodo API for scientific datasets and publications.

API Documentation: https://developers.zenodo.org/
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
class ZenodoRecord:
    """Zenodo record data"""
    id: int
    doi: str
    title: str
    description: str
    creators: List[Dict[str, str]]
    publication_date: str
    resource_type: str
    license: str
    files: List[Dict[str, Any]]
    metadata: Dict[str, Any]

class ZenodoClient:
    """
    Async client for Zenodo REST API
    
    Features:
    - Record search and retrieval
    - File downloads with streaming
    - DOI resolution
    - Metadata extraction
    - Checksum validation
    """
    
    def __init__(
        self,
        base_url: str = "https://zenodo.org/api",
        token: Optional[str] = None,
        timeout: float = 60.0,
        max_retries: int = 3,
        rate_limit: float = 0.2
    ):
        self.base_url = base_url
        self.token = token
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit = rate_limit
        
        # Rate limiting
        self._last_request_time = datetime.now()
        self._request_lock = asyncio.Lock()
        
        # Response cache
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = timedelta(hours=24)
        
        logger.info("Zenodo client initialized")
    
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
        
        url = f"{self.base_url}/{endpoint}"
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, params=params, headers=headers)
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
    
    async def get_record(self, record_id: int) -> ZenodoRecord:
        """
        Get record by ID
        
        Args:
            record_id: Zenodo record ID
            
        Returns:
            ZenodoRecord object
        """
        endpoint = f"records/{record_id}"
        data = await self._request(endpoint)
        
        metadata = data.get("metadata", {})
        
        return ZenodoRecord(
            id=data.get("id", record_id),
            doi=data.get("doi", ""),
            title=metadata.get("title", ""),
            description=metadata.get("description", ""),
            creators=metadata.get("creators", []),
            publication_date=metadata.get("publication_date", ""),
            resource_type=metadata.get("resource_type", {}).get("type", ""),
            license=metadata.get("license", {}).get("id", ""),
            files=data.get("files", []),
            metadata=metadata
        )
    
    async def get_record_by_doi(self, doi: str) -> ZenodoRecord:
        """
        Get record by DOI
        
        Args:
            doi: DOI string (e.g., "10.5281/zenodo.1234567")
            
        Returns:
            ZenodoRecord object
        """
        # Extract record ID from DOI
        record_id = int(doi.split(".")[-1])
        return await self.get_record(record_id)
    
    async def search_records(
        self,
        query: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        resource_type: Optional[str] = None,
        communities: Optional[List[str]] = None,
        size: int = 20,
        page: int = 1
    ) -> List[ZenodoRecord]:
        """
        Search Zenodo records
        
        Args:
            query: Search query
            keywords: Keywords to search
            resource_type: Filter by resource type (dataset, publication, etc.)
            communities: Filter by communities
            size: Results per page
            page: Page number
            
        Returns:
            List of ZenodoRecord objects
        """
        endpoint = "records"
        params = {"size": size, "page": page}
        
        # Build query string
        q_parts = []
        if query:
            q_parts.append(query)
        if keywords:
            q_parts.extend([f'keywords:"{kw}"' for kw in keywords])
        if resource_type:
            q_parts.append(f'resource_type.type:"{resource_type}"')
        if communities:
            q_parts.extend([f'communities:"{c}"' for c in communities])
        
        if q_parts:
            params["q"] = " AND ".join(q_parts)
        
        try:
            data = await self._request(endpoint, params)
            hits = data.get("hits", {}).get("hits", [])
            
            return [
                ZenodoRecord(
                    id=hit.get("id", 0),
                    doi=hit.get("doi", ""),
                    title=hit.get("metadata", {}).get("title", ""),
                    description=hit.get("metadata", {}).get("description", ""),
                    creators=hit.get("metadata", {}).get("creators", []),
                    publication_date=hit.get("metadata", {}).get("publication_date", ""),
                    resource_type=hit.get("metadata", {}).get("resource_type", {}).get("type", ""),
                    license=hit.get("metadata", {}).get("license", {}).get("id", ""),
                    files=hit.get("files", []),
                    metadata=hit.get("metadata", {})
                )
                for hit in hits
            ]
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    async def download_file(
        self,
        record_id: int,
        filename: str,
        output_path: Path,
        verify_checksum: bool = True
    ) -> Path:
        """
        Download a file from a Zenodo record
        
        Args:
            record_id: Zenodo record ID
            filename: File name to download
            output_path: Output file path
            verify_checksum: Verify checksum after download
            
        Returns:
            Path to downloaded file
        """
        # Get record to find file URL
        record = await self.get_record(record_id)
        
        file_info = next(
            (f for f in record.files if f.get("key") == filename),
            None
        )
        
        if not file_info:
            raise ValueError(f"File not found: {filename}")
        
        file_url = file_info.get("links", {}).get("self")
        if not file_url:
            raise ValueError(f"Download URL not found for: {filename}")
        
        # Download file
        logger.info(f"Downloading: {filename} ({file_info.get('size', 0) / (1024**2):.2f} MB)")
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream("GET", file_url) as response:
                response.raise_for_status()
                
                with open(output_path, 'wb') as f:
                    async for chunk in response.aiter_bytes(chunk_size=8192):
                        f.write(chunk)
        
        # Verify checksum
        if verify_checksum and "checksum" in file_info:
            expected_checksum = file_info["checksum"].split(":")[-1]
            actual_checksum = await self._calculate_checksum(output_path)
            
            if actual_checksum != expected_checksum:
                raise ValueError(f"Checksum mismatch for {filename}")
        
        logger.info(f"Downloaded successfully: {output_path}")
        return output_path
    
    async def _calculate_checksum(self, file_path: Path) -> str:
        """Calculate MD5 checksum of a file"""
        import hashlib
        
        md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b""):
                md5.update(chunk)
        
        return md5.hexdigest()
    
    async def health_check(self) -> bool:
        """Check if Zenodo API is available"""
        try:
            # Try to search for a record
            await self.search_records(query="test", size=1)
            return True
        except Exception as e:
            logger.error(f"Zenodo health check failed: {e}")
            return False



