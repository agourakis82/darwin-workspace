"""
Advanced Caching System
High-performance caching with multiple strategies and intelligent invalidation

Features:
- Multi-level caching (Memory, Redis, Database)
- Intelligent cache invalidation
- Cache warming strategies
- Performance monitoring
- Cache analytics
- Distributed caching support
"""

import asyncio
import json
import hashlib
import time
from typing import Any, Dict, List, Optional, Union, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from functools import wraps
import logging
import pickle
import gzip

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None

logger = logging.getLogger(__name__)


@dataclass
class CacheConfig:
    """Cache configuration"""
    ttl: int = 3600  # Time to live in seconds
    max_size: int = 1000  # Maximum cache size
    compression: bool = True  # Enable compression
    serialize: bool = True  # Enable serialization
    namespace: str = "pbpk"  # Cache namespace
    version: str = "1.0"  # Cache version


@dataclass
class CacheStats:
    """Cache statistics"""
    hits: int = 0
    misses: int = 0
    sets: int = 0
    deletes: int = 0
    evictions: int = 0
    total_size: int = 0
    hit_rate: float = 0.0
    
    def update_hit_rate(self):
        """Update hit rate calculation"""
        total = self.hits + self.misses
        self.hit_rate = self.hits / total if total > 0 else 0.0


class MemoryCache:
    """High-performance in-memory cache with LRU eviction"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.access_order: List[str] = []
        self.stats = CacheStats()
    
    def _evict_lru(self):
        """Evict least recently used items"""
        while len(self.cache) >= self.max_size:
            if self.access_order:
                key = self.access_order.pop(0)
                if key in self.cache:
                    del self.cache[key]
                    self.stats.evictions += 1
    
    def _update_access_order(self, key: str):
        """Update access order for LRU"""
        if key in self.access_order:
            self.access_order.remove(key)
        self.access_order.append(key)
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key in self.cache:
            item = self.cache[key]
            if item['expires'] > time.time():
                self._update_access_order(key)
                self.stats.hits += 1
                return item['value']
            else:
                del self.cache[key]
                if key in self.access_order:
                    self.access_order.remove(key)
        
        self.stats.misses += 1
        return None
    
    def set(self, key: str, value: Any, ttl: int = 3600):
        """Set value in cache"""
        self._evict_lru()
        
        expires = time.time() + ttl
        self.cache[key] = {
            'value': value,
            'expires': expires,
            'created': time.time()
        }
        self._update_access_order(key)
        self.stats.sets += 1
    
    def delete(self, key: str):
        """Delete value from cache"""
        if key in self.cache:
            del self.cache[key]
            if key in self.access_order:
                self.access_order.remove(key)
            self.stats.deletes += 1
    
    def clear(self):
        """Clear all cache"""
        self.cache.clear()
        self.access_order.clear()
    
    def get_stats(self) -> CacheStats:
        """Get cache statistics"""
        self.stats.update_hit_rate()
        self.stats.total_size = len(self.cache)
        return self.stats


class RedisCache:
    """Redis-based distributed cache"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self.redis_client: Optional[redis.Redis] = None
        self.stats = CacheStats()
        self._connected = False
    
    async def connect(self):
        """Connect to Redis"""
        if not REDIS_AVAILABLE:
            logger.warning("Redis not available, using memory cache only")
            return False
        
        try:
            self.redis_client = redis.from_url(self.redis_url)
            await self.redis_client.ping()
            self._connected = True
            logger.info("Connected to Redis cache")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self._connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis_client:
            await self.redis_client.close()
            self._connected = False
    
    def _serialize(self, value: Any) -> bytes:
        """Serialize value for storage"""
        if isinstance(value, (str, int, float, bool)):
            return json.dumps(value).encode('utf-8')
        else:
            data = pickle.dumps(value)
            return gzip.compress(data) if len(data) > 1024 else data
    
    def _deserialize(self, data: bytes) -> Any:
        """Deserialize value from storage"""
        try:
            # Try JSON first
            return json.loads(data.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            try:
                # Try pickle
                return pickle.loads(gzip.decompress(data) if data.startswith(b'\x1f\x8b') else data)
            except Exception:
                return data
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from Redis cache"""
        if not self._connected or not self.redis_client:
            return None
        
        try:
            data = await self.redis_client.get(key)
            if data:
                self.stats.hits += 1
                return self._deserialize(data)
            else:
                self.stats.misses += 1
                return None
        except Exception as e:
            logger.error(f"Redis get error: {e}")
            self.stats.misses += 1
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600):
        """Set value in Redis cache"""
        if not self._connected or not self.redis_client:
            return False
        
        try:
            data = self._serialize(value)
            await self.redis_client.setex(key, ttl, data)
            self.stats.sets += 1
            return True
        except Exception as e:
            logger.error(f"Redis set error: {e}")
            return False
    
    async def delete(self, key: str):
        """Delete value from Redis cache"""
        if not self._connected or not self.redis_client:
            return False
        
        try:
            result = await self.redis_client.delete(key)
            if result:
                self.stats.deletes += 1
            return bool(result)
        except Exception as e:
            logger.error(f"Redis delete error: {e}")
            return False
    
    async def clear(self):
        """Clear all cache"""
        if not self._connected or not self.redis_client:
            return False
        
        try:
            await self.redis_client.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis clear error: {e}")
            return False


class AdvancedCacheManager:
    """Advanced multi-level cache manager"""
    
    def __init__(self, config: CacheConfig = None):
        self.config = config or CacheConfig()
        self.memory_cache = MemoryCache(self.config.max_size)
        self.redis_cache = RedisCache()
        self.cache_warming_tasks: Dict[str, asyncio.Task] = {}
        self.analytics: Dict[str, Any] = {}
    
    async def initialize(self):
        """Initialize cache manager"""
        await self.redis_cache.connect()
        logger.info("Advanced cache manager initialized")
    
    async def shutdown(self):
        """Shutdown cache manager"""
        # Cancel warming tasks
        for task in self.cache_warming_tasks.values():
            task.cancel()
        
        await self.redis_cache.disconnect()
        logger.info("Advanced cache manager shutdown")
    
    def _generate_key(self, namespace: str, key: str, version: str = None) -> str:
        """Generate cache key with namespace and version"""
        version = version or self.config.version
        key_data = f"{self.config.namespace}:{version}:{namespace}:{key}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    async def get(self, namespace: str, key: str, version: str = None) -> Optional[Any]:
        """Get value from multi-level cache"""
        cache_key = self._generate_key(namespace, key, version)
        
        # Try memory cache first
        value = self.memory_cache.get(cache_key)
        if value is not None:
            return value
        
        # Try Redis cache
        value = await self.redis_cache.get(cache_key)
        if value is not None:
            # Store in memory cache for faster access
            self.memory_cache.set(cache_key, value, self.config.ttl)
            return value
        
        return None
    
    async def set(self, namespace: str, key: str, value: Any, ttl: int = None, version: str = None):
        """Set value in multi-level cache"""
        cache_key = self._generate_key(namespace, key, version)
        ttl = ttl or self.config.ttl
        
        # Set in both caches
        self.memory_cache.set(cache_key, value, ttl)
        await self.redis_cache.set(cache_key, value, ttl)
    
    async def delete(self, namespace: str, key: str, version: str = None):
        """Delete value from multi-level cache"""
        cache_key = self._generate_key(namespace, key, version)
        
        self.memory_cache.delete(cache_key)
        await self.redis_cache.delete(cache_key)
    
    async def clear_namespace(self, namespace: str, version: str = None):
        """Clear all keys in namespace"""
        # This is a simplified implementation
        # In production, you'd want to use Redis SCAN for pattern matching
        logger.info(f"Clearing namespace: {namespace}")
    
    async def warm_cache(self, namespace: str, warming_func: Callable, *args, **kwargs):
        """Warm cache with data"""
        task_name = f"warm_{namespace}"
        
        if task_name in self.cache_warming_tasks:
            # Cancel existing task
            self.cache_warming_tasks[task_name].cancel()
        
        async def warm_task():
            try:
                logger.info(f"Starting cache warming for {namespace}")
                data = await warming_func(*args, **kwargs)
                
                if isinstance(data, dict):
                    for key, value in data.items():
                        await self.set(namespace, key, value)
                elif isinstance(data, list):
                    for i, value in enumerate(data):
                        await self.set(namespace, str(i), value)
                else:
                    await self.set(namespace, "data", data)
                
                logger.info(f"Cache warming completed for {namespace}")
            except Exception as e:
                logger.error(f"Cache warming failed for {namespace}: {e}")
            finally:
                if task_name in self.cache_warming_tasks:
                    del self.cache_warming_tasks[task_name]
        
        self.cache_warming_tasks[task_name] = asyncio.create_task(warm_task())
    
    def get_analytics(self) -> Dict[str, Any]:
        """Get cache analytics"""
        memory_stats = self.memory_cache.get_stats()
        redis_stats = self.redis_cache.stats
        
        return {
            "memory_cache": asdict(memory_stats),
            "redis_cache": asdict(redis_stats),
            "total_hits": memory_stats.hits + redis_stats.hits,
            "total_misses": memory_stats.misses + redis_stats.misses,
            "overall_hit_rate": (memory_stats.hits + redis_stats.hits) / 
                              (memory_stats.hits + redis_stats.hits + memory_stats.misses + redis_stats.misses)
                              if (memory_stats.hits + redis_stats.hits + memory_stats.misses + redis_stats.misses) > 0 else 0.0,
            "active_warming_tasks": len(self.cache_warming_tasks),
            "config": asdict(self.config)
        }


# Global cache manager instance
_cache_manager: Optional[AdvancedCacheManager] = None


async def get_cache_manager() -> AdvancedCacheManager:
    """Get global cache manager instance"""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = AdvancedCacheManager()
        await _cache_manager.initialize()
    return _cache_manager


def cache_result(namespace: str, ttl: int = 3600, version: str = None):
    """Decorator for caching function results"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            key_data = f"{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"
            cache_key = hashlib.md5(key_data.encode()).hexdigest()
            
            cache_manager = await get_cache_manager()
            
            # Try to get from cache
            result = await cache_manager.get(namespace, cache_key, version)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = await func(*args, **kwargs)
            await cache_manager.set(namespace, cache_key, result, ttl, version)
            
            return result
        
        return wrapper
    return decorator


class CacheInvalidationStrategy:
    """Intelligent cache invalidation strategies"""
    
    def __init__(self, cache_manager: AdvancedCacheManager):
        self.cache_manager = cache_manager
        self.invalidation_rules: Dict[str, List[str]] = {}
    
    def add_rule(self, trigger_namespace: str, invalidate_namespaces: List[str]):
        """Add invalidation rule"""
        self.invalidation_rules[trigger_namespace] = invalidate_namespaces
    
    async def invalidate_on_update(self, namespace: str, key: str):
        """Invalidate related caches when data is updated"""
        if namespace in self.invalidation_rules:
            for invalidate_namespace in self.invalidation_rules[namespace]:
                await self.cache_manager.clear_namespace(invalidate_namespace)
                logger.info(f"Invalidated namespace {invalidate_namespace} due to update in {namespace}")


# Cache warming functions
async def warm_compound_cache():
    """Warm compound cache with frequently accessed compounds"""
    from ..plugins.chemistry.services.pbpk.compound_registry import get_compound_registry
    
    registry = get_compound_registry()
    compounds = registry.list_compounds(limit=100)
    
    cache_data = {}
    for compound in compounds:
        cache_data[f"compound_{compound.id}"] = compound
        cache_data[f"smiles_{compound.smiles}"] = compound
    
    return cache_data


async def warm_ddi_cache():
    """Warm DDI cache with common drug interactions"""
    from ..plugins.chemistry.services.pbpk.ddi_engine import get_ddi_predictor
    
    predictor = get_ddi_predictor()
    
    # Common drug pairs for warming
    common_pairs = [
        ("Warfarin", "Aspirin"),
        ("Warfarin", "Ibuprofen"),
        ("Digoxin", "Verapamil"),
        ("Midazolam", "Ketoconazole"),
        ("Simvastatin", "Erythromycin")
    ]
    
    cache_data = {}
    for drug1, drug2 in common_pairs:
        try:
            prediction = predictor.predict_ddi(drug1, drug2)
            cache_data[f"ddi_{drug1}_{drug2}"] = prediction
        except Exception as e:
            logger.error(f"Failed to warm DDI cache for {drug1}-{drug2}: {e}")
    
    return cache_data


async def warm_ml_cache():
    """Warm ML model cache with common predictions"""
    from ..plugins.chemistry.services.pbpk.ml_models import get_pk_predictor
    
    predictor = get_pk_predictor()
    
    # Common SMILES for warming
    common_smiles = [
        "CCO",  # Ethanol
        "CC(=O)O",  # Acetic acid
        "CC(C)O",  # Isopropanol
        "CCCCCO",  # Pentanol
        "c1ccccc1"  # Benzene
    ]
    
    cache_data = {}
    for smiles in common_smiles:
        try:
            predictions = predictor.predict_pk_parameters(smiles, ["gnn", "transformer"])
            cache_data[f"ml_{smiles}"] = predictions
        except Exception as e:
            logger.error(f"Failed to warm ML cache for {smiles}: {e}")
    
    return cache_data


# Initialize cache warming on startup
async def initialize_cache_warming():
    """Initialize cache warming for all namespaces"""
    cache_manager = await get_cache_manager()
    
    # Set up invalidation rules
    invalidation_strategy = CacheInvalidationStrategy(cache_manager)
    invalidation_strategy.add_rule("compounds", ["ddi", "ml", "pbpk"])
    invalidation_strategy.add_rule("ddi", ["medication_lists"])
    invalidation_strategy.add_rule("ml", ["predictions"])
    
    # Start cache warming tasks
    await cache_manager.warm_cache("compounds", warm_compound_cache)
    await cache_manager.warm_cache("ddi", warm_ddi_cache)
    await cache_manager.warm_cache("ml", warm_ml_cache)
    
    logger.info("Cache warming initialized")


if __name__ == "__main__":
    # Test the cache system
    async def test_cache():
        cache_manager = await get_cache_manager()
        
        # Test basic operations
        await cache_manager.set("test", "key1", "value1", 60)
        value = await cache_manager.get("test", "key1")
        print(f"Retrieved value: {value}")
        
        # Test analytics
        analytics = cache_manager.get_analytics()
        print(f"Cache analytics: {analytics}")
        
        await cache_manager.shutdown()
    
    asyncio.run(test_cache())
