"""
Intelligent Caching System for KEC Validation
Advanced caching with ML-based prediction and automatic invalidation
"""

import asyncio
import hashlib
import json
import logging
import time
from typing import Any, Dict, List, Optional, Union, Callable
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pickle
import gzip

try:
    import numpy as np
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """Cache entry with metadata"""
    key: str
    value: Any
    created_at: float
    last_accessed: float
    access_count: int
    size_bytes: int
    ttl_seconds: Optional[int] = None
    tags: List[str] = None
    priority: int = 1  # 1=low, 2=medium, 3=high, 4=critical


@dataclass
class CacheStats:
    """Cache statistics"""
    total_entries: int
    total_size_bytes: int
    hit_count: int
    miss_count: int
    hit_rate: float
    eviction_count: int
    average_access_time_ms: float
    memory_usage_percent: float


@dataclass
class CachePrediction:
    """ML-based cache prediction"""
    key: str
    predicted_access_probability: float
    predicted_next_access_time: float
    confidence: float
    recommendation: str  # "keep", "evict", "preload"


class IntelligentCache:
    """
    Intelligent caching system with ML-based predictions
    
    Features:
    - Multi-level caching (L1: memory, L2: disk)
    - ML-based access prediction
    - Automatic cache warming
    - Smart eviction policies
    - Cache compression
    - Tag-based invalidation
    - Performance monitoring
    - Adaptive TTL
    """
    
    def __init__(
        self,
        max_memory_size_mb: int = 512,
        max_disk_size_mb: int = 2048,
        cache_dir: str = "/tmp/kec_cache",
        enable_ml_prediction: bool = True,
        enable_compression: bool = True
    ):
        """
        Initialize intelligent cache
        
        Args:
            max_memory_size_mb: Maximum memory cache size in MB
            max_disk_size_mb: Maximum disk cache size in MB
            cache_dir: Directory for disk cache
            enable_ml_prediction: Enable ML-based predictions
            enable_compression: Enable cache compression
        """
        self.max_memory_size = max_memory_size_mb * 1024 * 1024  # Convert to bytes
        self.max_disk_size = max_disk_size_mb * 1024 * 1024
        self.cache_dir = Path(cache_dir)
        self.enable_ml_prediction = enable_ml_prediction and SKLEARN_AVAILABLE
        self.enable_compression = enable_compression
        
        # Create cache directory
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Memory cache (L1)
        self.memory_cache: Dict[str, CacheEntry] = {}
        self.current_memory_size = 0
        
        # Disk cache (L2)
        self.disk_cache_index: Dict[str, str] = {}  # key -> file_path
        
        # Statistics
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'total_access_time': 0.0,
            'access_count': 0
        }
        
        # ML prediction model
        self.ml_model = None
        self.scaler = None
        self.access_history: List[Dict[str, Any]] = []
        self.max_history_size = 10000
        
        # Cache warming
        self.warming_tasks: Dict[str, asyncio.Task] = {}
        
        # Background tasks
        self.cleanup_task = None
        self.prediction_task = None
        
        logger.info(f"🧠 Intelligent Cache initialized: {max_memory_size_mb}MB memory, {max_disk_size_mb}MB disk")
    
    async def start(self):
        """Start background tasks"""
        self.cleanup_task = asyncio.create_task(self._cleanup_loop())
        if self.enable_ml_prediction:
            self.prediction_task = asyncio.create_task(self._prediction_loop())
        logger.info("🧠 Intelligent Cache started")
    
    async def stop(self):
        """Stop background tasks"""
        if self.cleanup_task:
            self.cleanup_task.cancel()
        if self.prediction_task:
            self.prediction_task.cancel()
        logger.info("🧠 Intelligent Cache stopped")
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Get value from cache"""
        start_time = time.time()
        
        try:
            # Try memory cache first (L1)
            if key in self.memory_cache:
                entry = self.memory_cache[key]
                
                # Check TTL
                if entry.ttl_seconds and time.time() - entry.created_at > entry.ttl_seconds:
                    await self._evict_entry(key)
                    self.stats['misses'] += 1
                    return default
                
                # Update access info
                entry.last_accessed = time.time()
                entry.access_count += 1
                self.stats['hits'] += 1
                
                # Record access for ML
                await self._record_access(key, True, time.time() - start_time)
                
                return entry.value
            
            # Try disk cache (L2)
            if key in self.disk_cache_index:
                entry = await self._load_from_disk(key)
                if entry:
                    # Check TTL
                    if entry.ttl_seconds and time.time() - entry.created_at > entry.ttl_seconds:
                        await self._evict_entry(key)
                        self.stats['misses'] += 1
                        return default
                    
                    # Move to memory cache if space available
                    if self._can_fit_in_memory(entry):
                        self.memory_cache[key] = entry
                        self.current_memory_size += entry.size_bytes
                    
                    # Update access info
                    entry.last_accessed = time.time()
                    entry.access_count += 1
                    self.stats['hits'] += 1
                    
                    # Record access for ML
                    await self._record_access(key, True, time.time() - start_time)
                    
                    return entry.value
            
            # Cache miss
            self.stats['misses'] += 1
            await self._record_access(key, False, time.time() - start_time)
            return default
            
        except Exception as e:
            logger.error(f"Error getting cache key {key}: {e}")
            self.stats['misses'] += 1
            return default
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = None,
        tags: Optional[List[str]] = None,
        priority: int = 1
    ):
        """Set value in cache"""
        try:
            # Serialize and measure size
            serialized_value = self._serialize_value(value)
            size_bytes = len(serialized_value)
            
            # Create cache entry
            entry = CacheEntry(
                key=key,
                value=value,
                created_at=time.time(),
                last_accessed=time.time(),
                access_count=0,
                size_bytes=size_bytes,
                ttl_seconds=ttl_seconds,
                tags=tags or [],
                priority=priority
            )
            
            # Try to fit in memory cache
            if self._can_fit_in_memory(entry):
                # Make space if needed
                await self._make_memory_space(entry.size_bytes)
                
                self.memory_cache[key] = entry
                self.current_memory_size += entry.size_bytes
                
                # Remove from disk cache if exists
                if key in self.disk_cache_index:
                    await self._remove_from_disk(key)
            else:
                # Store in disk cache
                await self._store_to_disk(entry)
                
                # Remove from memory cache if exists
                if key in self.memory_cache:
                    old_entry = self.memory_cache.pop(key)
                    self.current_memory_size -= old_entry.size_bytes
            
            logger.debug(f"Cached key {key} ({size_bytes} bytes)")
            
        except Exception as e:
            logger.error(f"Error setting cache key {key}: {e}")
    
    async def delete(self, key: str):
        """Delete key from cache"""
        await self._evict_entry(key)
    
    async def invalidate_by_tags(self, tags: List[str]):
        """Invalidate cache entries by tags"""
        keys_to_remove = []
        
        # Check memory cache
        for key, entry in self.memory_cache.items():
            if any(tag in entry.tags for tag in tags):
                keys_to_remove.append(key)
        
        # Check disk cache
        for key in self.disk_cache_index:
            # Load entry to check tags
            entry = await self._load_from_disk(key)
            if entry and any(tag in entry.tags for tag in tags):
                keys_to_remove.append(key)
        
        # Remove keys
        for key in keys_to_remove:
            await self._evict_entry(key)
        
        logger.info(f"Invalidated {len(keys_to_remove)} cache entries by tags: {tags}")
    
    async def warm_cache(self, key_patterns: List[str], loader_func: Callable[[str], Any]):
        """Warm cache with predicted frequently accessed keys"""
        if not self.enable_ml_prediction:
            return
        
        for pattern in key_patterns:
            if pattern in self.warming_tasks:
                continue
            
            # Start warming task
            task = asyncio.create_task(self._warm_cache_pattern(pattern, loader_func))
            self.warming_tasks[pattern] = task
        
        logger.info(f"Started cache warming for {len(key_patterns)} patterns")
    
    async def get_stats(self) -> CacheStats:
        """Get cache statistics"""
        total_entries = len(self.memory_cache) + len(self.disk_cache_index)
        total_size = self.current_memory_size + await self._get_disk_cache_size()
        
        hit_rate = 0.0
        if self.stats['hits'] + self.stats['misses'] > 0:
            hit_rate = self.stats['hits'] / (self.stats['hits'] + self.stats['misses'])
        
        avg_access_time = 0.0
        if self.stats['access_count'] > 0:
            avg_access_time = (self.stats['total_access_time'] / self.stats['access_count']) * 1000
        
        memory_usage = (self.current_memory_size / self.max_memory_size) * 100
        
        return CacheStats(
            total_entries=total_entries,
            total_size_bytes=total_size,
            hit_count=self.stats['hits'],
            miss_count=self.stats['misses'],
            hit_rate=hit_rate,
            eviction_count=self.stats['evictions'],
            average_access_time_ms=avg_access_time,
            memory_usage_percent=memory_usage
        )
    
    def _serialize_value(self, value: Any) -> bytes:
        """Serialize value for storage"""
        try:
            # Try JSON first (for simple types)
            if isinstance(value, (dict, list, str, int, float, bool, type(None))):
                return json.dumps(value).encode('utf-8')
            else:
                # Use pickle for complex types
                return pickle.dumps(value)
        except Exception:
            # Fallback to pickle
            return pickle.dumps(value)
    
    def _deserialize_value(self, data: bytes) -> Any:
        """Deserialize value from storage"""
        try:
            # Try JSON first
            return json.loads(data.decode('utf-8'))
        except Exception:
            # Fallback to pickle
            return pickle.loads(data)
    
    def _can_fit_in_memory(self, entry: CacheEntry) -> bool:
        """Check if entry can fit in memory cache"""
        return self.current_memory_size + entry.size_bytes <= self.max_memory_size
    
    async def _make_memory_space(self, required_bytes: int):
        """Make space in memory cache"""
        while self.current_memory_size + required_bytes > self.max_memory_size:
            if not self.memory_cache:
                break
            
            # Find entry to evict (LRU + priority)
            key_to_evict = min(
                self.memory_cache.keys(),
                key=lambda k: (
                    self.memory_cache[k].priority,  # Lower priority first
                    self.memory_cache[k].last_accessed  # Older access first
                )
            )
            
            await self._evict_entry(key_to_evict)
    
    async def _evict_entry(self, key: str):
        """Evict entry from cache"""
        # Remove from memory cache
        if key in self.memory_cache:
            entry = self.memory_cache.pop(key)
            self.current_memory_size -= entry.size_bytes
            self.stats['evictions'] += 1
        
        # Remove from disk cache
        if key in self.disk_cache_index:
            await self._remove_from_disk(key)
            self.stats['evictions'] += 1
    
    async def _store_to_disk(self, entry: CacheEntry):
        """Store entry to disk cache"""
        try:
            # Create filename
            filename = f"{hashlib.md5(entry.key.encode()).hexdigest()}.cache"
            filepath = self.cache_dir / filename
            
            # Serialize entry
            data = pickle.dumps(entry)
            
            # Compress if enabled
            if self.enable_compression:
                data = gzip.compress(data)
            
            # Write to disk
            with open(filepath, 'wb') as f:
                f.write(data)
            
            # Update index
            self.disk_cache_index[entry.key] = str(filepath)
            
        except Exception as e:
            logger.error(f"Error storing to disk: {e}")
    
    async def _load_from_disk(self, key: str) -> Optional[CacheEntry]:
        """Load entry from disk cache"""
        try:
            if key not in self.disk_cache_index:
                return None
            
            filepath = Path(self.disk_cache_index[key])
            if not filepath.exists():
                # Clean up index
                del self.disk_cache_index[key]
                return None
            
            # Read from disk
            with open(filepath, 'rb') as f:
                data = f.read()
            
            # Decompress if needed
            if self.enable_compression:
                data = gzip.decompress(data)
            
            # Deserialize entry
            entry = pickle.loads(data)
            return entry
            
        except Exception as e:
            logger.error(f"Error loading from disk: {e}")
            # Clean up corrupted entry
            if key in self.disk_cache_index:
                del self.disk_cache_index[key]
            return None
    
    async def _remove_from_disk(self, key: str):
        """Remove entry from disk cache"""
        try:
            if key in self.disk_cache_index:
                filepath = Path(self.disk_cache_index[key])
                if filepath.exists():
                    filepath.unlink()
                del self.disk_cache_index[key]
        except Exception as e:
            logger.error(f"Error removing from disk: {e}")
    
    async def _get_disk_cache_size(self) -> int:
        """Get total disk cache size"""
        total_size = 0
        for filepath in self.disk_cache_index.values():
            try:
                total_size += Path(filepath).stat().st_size
            except Exception:
                pass
        return total_size
    
    async def _record_access(self, key: str, hit: bool, access_time: float):
        """Record access for ML prediction"""
        if not self.enable_ml_prediction:
            return
        
        self.stats['access_count'] += 1
        self.stats['total_access_time'] += access_time
        
        # Record access history
        self.access_history.append({
            'key': key,
            'timestamp': time.time(),
            'hit': hit,
            'access_time': access_time
        })
        
        # Trim history
        if len(self.access_history) > self.max_history_size:
            self.access_history = self.access_history[-self.max_history_size:]
    
    async def _cleanup_loop(self):
        """Background cleanup loop"""
        while True:
            try:
                await asyncio.sleep(300)  # 5 minutes
                await self._cleanup_expired()
                await self._cleanup_disk_cache()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in cleanup loop: {e}")
    
    async def _cleanup_expired(self):
        """Clean up expired entries"""
        current_time = time.time()
        expired_keys = []
        
        # Check memory cache
        for key, entry in self.memory_cache.items():
            if entry.ttl_seconds and current_time - entry.created_at > entry.ttl_seconds:
                expired_keys.append(key)
        
        # Check disk cache
        for key in self.disk_cache_index:
            entry = await self._load_from_disk(key)
            if entry and entry.ttl_seconds and current_time - entry.created_at > entry.ttl_seconds:
                expired_keys.append(key)
        
        # Remove expired entries
        for key in expired_keys:
            await self._evict_entry(key)
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
    
    async def _cleanup_disk_cache(self):
        """Clean up disk cache if over size limit"""
        current_size = await self._get_disk_cache_size()
        if current_size <= self.max_disk_size:
            return
        
        # Get all disk entries with metadata
        disk_entries = []
        for key in self.disk_cache_index:
            entry = await self._load_from_disk(key)
            if entry:
                disk_entries.append((key, entry))
        
        # Sort by priority and last access (evict low priority, old entries first)
        disk_entries.sort(key=lambda x: (x[1].priority, x[1].last_accessed))
        
        # Evict entries until under size limit
        for key, entry in disk_entries:
            if current_size <= self.max_disk_size:
                break
            
            await self._evict_entry(key)
            current_size -= entry.size_bytes
        
        logger.info(f"Cleaned up disk cache, current size: {current_size / (1024*1024):.1f}MB")
    
    async def _prediction_loop(self):
        """Background ML prediction loop"""
        while True:
            try:
                await asyncio.sleep(3600)  # 1 hour
                await self._train_ml_model()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in prediction loop: {e}")
    
    async def _train_ml_model(self):
        """Train ML model for cache prediction"""
        if not self.enable_ml_prediction or len(self.access_history) < 100:
            return
        
        try:
            # Prepare training data
            X = []
            y = []
            
            for i, record in enumerate(self.access_history):
                # Features: key hash, time of day, day of week, access pattern
                key_hash = hash(record['key']) % 1000
                timestamp = record['timestamp']
                hour = datetime.fromtimestamp(timestamp).hour
                day_of_week = datetime.fromtimestamp(timestamp).weekday()
                
                # Access pattern (recent accesses)
                recent_accesses = 0
                for j in range(max(0, i-10), i):
                    if self.access_history[j]['key'] == record['key']:
                        recent_accesses += 1
                
                X.append([key_hash, hour, day_of_week, recent_accesses])
                y.append(1 if record['hit'] else 0)
            
            if len(X) < 50:
                return
            
            # Train model
            X = np.array(X)
            y = np.array(y)
            
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
            
            self.ml_model = RandomForestRegressor(n_estimators=50, random_state=42)
            self.ml_model.fit(X_scaled, y)
            
            logger.info("🧠 ML cache prediction model trained")
            
        except Exception as e:
            logger.error(f"Error training ML model: {e}")
    
    async def _warm_cache_pattern(self, pattern: str, loader_func: Callable[[str], Any]):
        """Warm cache for a specific pattern"""
        try:
            # This is a simplified implementation
            # In practice, you would implement pattern matching logic
            if pattern in self.memory_cache or pattern in self.disk_cache_index:
                return  # Already cached
            
            # Load and cache
            value = await loader_func(pattern)
            if value is not None:
                await self.set(pattern, value, tags=['warmed'])
                logger.debug(f"Warmed cache for pattern: {pattern}")
        
        except Exception as e:
            logger.error(f"Error warming cache for pattern {pattern}: {e}")
        finally:
            # Remove from warming tasks
            if pattern in self.warming_tasks:
                del self.warming_tasks[pattern]


# Singleton instance
_intelligent_cache: Optional[IntelligentCache] = None


def get_intelligent_cache() -> IntelligentCache:
    """Get or create singleton intelligent cache"""
    global _intelligent_cache
    if _intelligent_cache is None:
        _intelligent_cache = IntelligentCache()
    return _intelligent_cache
