"""
HuggingFace Datasets Client

Real integration with HuggingFace Datasets Hub for loading and streaming
scientific datasets.

API Documentation: https://huggingface.co/docs/datasets/
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, AsyncIterator
from dataclasses import dataclass
import httpx
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class DatasetInfo:
    """HuggingFace dataset information"""
    id: str
    name: str
    description: str
    citation: Optional[str]
    homepage: Optional[str]
    license: Optional[str]
    features: Dict[str, str]
    splits: List[str]
    num_rows: Dict[str, int]
    size_bytes: int

class HuggingFaceDatasetClient:
    """
    Async client for HuggingFace Datasets Hub
    
    Features:
    - Dataset streaming for large datasets
    - Async data loading
    - Automatic caching
    - Multi-split support
    - Metadata extraction
    """
    
    def __init__(
        self,
        token: Optional[str] = None,
        cache_dir: str = "./data/hf_cache",
        streaming: bool = True
    ):
        self.token = token
        self.cache_dir = Path(cache_dir)
        self.streaming = streaming
        
        # Create cache directory
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Dataset cache
        self._loaded_datasets: Dict[str, Any] = {}
        
        logger.info("HuggingFace Datasets client initialized")
    
    async def load_dataset(
        self,
        dataset_id: str,
        split: Optional[str] = None,
        streaming: Optional[bool] = None,
        trust_remote_code: bool = False
    ) -> Any:
        """
        Load a dataset from HuggingFace Hub
        
        Args:
            dataset_id: Dataset identifier (e.g., "biomaterials/scaffold-data")
            split: Specific split to load (train/validation/test)
            streaming: Enable streaming mode for large datasets
            trust_remote_code: Trust remote code execution
            
        Returns:
            Dataset object
        """
        cache_key = f"{dataset_id}_{split}_{streaming}"
        
        # Check cache
        if cache_key in self._loaded_datasets:
            logger.info(f"Using cached dataset: {dataset_id}")
            return self._loaded_datasets[cache_key]
        
        try:
            # Import datasets library
            from datasets import load_dataset as hf_load_dataset
            
            # Load dataset
            use_streaming = streaming if streaming is not None else self.streaming
            
            logger.info(f"Loading dataset: {dataset_id} (streaming={use_streaming})")
            
            dataset = await asyncio.to_thread(
                hf_load_dataset,
                dataset_id,
                split=split,
                streaming=use_streaming,
                cache_dir=str(self.cache_dir),
                token=self.token,
                trust_remote_code=trust_remote_code
            )
            
            # Cache dataset
            self._loaded_datasets[cache_key] = dataset
            
            logger.info(f"Dataset loaded: {dataset_id}")
            return dataset
            
        except ImportError:
            logger.error("datasets library not installed. Install with: pip install datasets")
            raise
        except Exception as e:
            logger.error(f"Failed to load dataset {dataset_id}: {e}")
            raise
    
    async def get_dataset_info(self, dataset_id: str) -> DatasetInfo:
        """
        Get dataset information
        
        Args:
            dataset_id: Dataset identifier
            
        Returns:
            DatasetInfo object
        """
        try:
            from datasets import load_dataset_builder
            
            builder = await asyncio.to_thread(
                load_dataset_builder,
                dataset_id,
                cache_dir=str(self.cache_dir),
                token=self.token
            )
            
            info = builder.info
            
            return DatasetInfo(
                id=dataset_id,
                name=info.dataset_name or dataset_id,
                description=info.description or "",
                citation=info.citation,
                homepage=info.homepage,
                license=info.license,
                features={k: str(v) for k, v in (info.features or {}).items()},
                splits=list(info.splits.keys()) if info.splits else [],
                num_rows={k: v.num_examples for k, v in (info.splits or {}).items()},
                size_bytes=info.dataset_size or 0
            )
            
        except Exception as e:
            logger.error(f"Failed to get dataset info: {e}")
            raise
    
    async def stream_dataset(
        self,
        dataset_id: str,
        split: str = "train",
        batch_size: int = 1000
    ) -> AsyncIterator[List[Dict[str, Any]]]:
        """
        Stream dataset in batches
        
        Args:
            dataset_id: Dataset identifier
            split: Split to stream
            batch_size: Number of examples per batch
            
        Yields:
            Batches of dataset examples
        """
        dataset = await self.load_dataset(dataset_id, split=split, streaming=True)
        
        batch = []
        for example in dataset:
            batch.append(example)
            
            if len(batch) >= batch_size:
                yield batch
                batch = []
                await asyncio.sleep(0)  # Allow other tasks to run
        
        # Yield remaining
        if batch:
            yield batch
    
    async def download_dataset(
        self,
        dataset_id: str,
        download_dir: Optional[Path] = None
    ) -> Path:
        """
        Download entire dataset to local storage
        
        Args:
            dataset_id: Dataset identifier
            download_dir: Download directory
            
        Returns:
            Path to downloaded dataset
        """
        if download_dir is None:
            download_dir = self.cache_dir / dataset_id.replace("/", "_")
        
        download_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Downloading dataset: {dataset_id}")
        
        # Load dataset (non-streaming)
        dataset = await self.load_dataset(dataset_id, streaming=False)
        
        # Save to disk
        await asyncio.to_thread(
            dataset.save_to_disk,
            str(download_dir)
        )
        
        logger.info(f"Dataset downloaded to: {download_dir}")
        return download_dir
    
    async def search_datasets(
        self,
        query: str,
        filter_tag: Optional[str] = None,
        max_results: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Search for datasets on HuggingFace Hub
        
        Args:
            query: Search query
            filter_tag: Filter by tag (e.g., "biology", "chemistry")
            max_results: Maximum number of results
            
        Returns:
            List of dataset information
        """
        try:
            from huggingface_hub import HfApi
            
            api = HfApi(token=self.token)
            
            # Search datasets
            datasets = await asyncio.to_thread(
                api.list_datasets,
                search=query,
                limit=max_results,
                filter=filter_tag
            )
            
            return [
                {
                    "id": ds.id,
                    "author": ds.author,
                    "downloads": getattr(ds, 'downloads', 0),
                    "likes": getattr(ds, 'likes', 0),
                    "tags": getattr(ds, 'tags', [])
                }
                for ds in datasets
            ]
            
        except ImportError:
            logger.error("huggingface_hub not installed. Install with: pip install huggingface_hub")
            return []
        except Exception as e:
            logger.error(f"Dataset search failed: {e}")
            return []
    
    async def health_check(self) -> bool:
        """Check if HuggingFace API is available"""
        try:
            # Try to search for a common dataset
            results = await self.search_datasets("test", max_results=1)
            return len(results) > 0
        except Exception as e:
            logger.error(f"HuggingFace health check failed: {e}")
            return False



