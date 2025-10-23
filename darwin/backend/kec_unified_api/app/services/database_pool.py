"""
Database Connection Pooling
High-performance database connection management with pooling and optimization

Features:
- Connection pooling with configurable pool size
- Connection health monitoring
- Query optimization and caching
- Transaction management
- Performance monitoring
- Automatic reconnection
"""

import asyncio
import sqlite3
import threading
import time
import queue
import logging
from typing import Any, Dict, List, Optional, Tuple, Union
from dataclasses import dataclass
from contextlib import asynccontextmanager, contextmanager
from functools import wraps
import json

logger = logging.getLogger(__name__)


@dataclass
class PoolConfig:
    """Database pool configuration"""
    min_connections: int = 5
    max_connections: int = 20
    connection_timeout: int = 30
    idle_timeout: int = 300
    health_check_interval: int = 60
    max_query_time: int = 30
    enable_query_cache: bool = True
    cache_size: int = 1000
    cache_ttl: int = 300


@dataclass
class QueryStats:
    """Query performance statistics"""
    total_queries: int = 0
    total_time: float = 0.0
    cache_hits: int = 0
    cache_misses: int = 0
    slow_queries: int = 0
    failed_queries: int = 0
    
    @property
    def average_time(self) -> float:
        return self.total_time / self.total_queries if self.total_queries > 0 else 0.0
    
    @property
    def cache_hit_rate(self) -> float:
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total if total > 0 else 0.0


class DatabaseConnection:
    """Enhanced database connection with monitoring"""
    
    def __init__(self, db_path: str, connection_id: int):
        self.connection_id = connection_id
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        self.created_at = time.time()
        self.last_used = time.time()
        self.query_count = 0
        self.is_healthy = True
        self._lock = threading.Lock()
    
    def connect(self) -> bool:
        """Establish database connection"""
        try:
            with self._lock:
                self.connection = sqlite3.connect(
                    self.db_path,
                    timeout=30,
                    check_same_thread=False
                )
                self.connection.row_factory = sqlite3.Row
                self.connection.execute("PRAGMA journal_mode=WAL")
                self.connection.execute("PRAGMA synchronous=NORMAL")
                self.connection.execute("PRAGMA cache_size=10000")
                self.connection.execute("PRAGMA temp_store=MEMORY")
                self.is_healthy = True
                logger.debug(f"Connection {self.connection_id} established")
                return True
        except Exception as e:
            logger.error(f"Failed to establish connection {self.connection_id}: {e}")
            self.is_healthy = False
            return False
    
    def disconnect(self):
        """Close database connection"""
        try:
            with self._lock:
                if self.connection:
                    self.connection.close()
                    self.connection = None
                self.is_healthy = False
                logger.debug(f"Connection {self.connection_id} closed")
        except Exception as e:
            logger.error(f"Error closing connection {self.connection_id}: {e}")
    
    def health_check(self) -> bool:
        """Check connection health"""
        try:
            with self._lock:
                if not self.connection:
                    return False
                
                cursor = self.connection.cursor()
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                self.is_healthy = result is not None
                return self.is_healthy
        except Exception as e:
            logger.error(f"Health check failed for connection {self.connection_id}: {e}")
            self.is_healthy = False
            return False
    
    def execute_query(self, query: str, params: Tuple = ()) -> List[sqlite3.Row]:
        """Execute query with monitoring"""
        start_time = time.time()
        
        try:
            with self._lock:
                if not self.connection or not self.is_healthy:
                    raise Exception("Connection not available")
                
                cursor = self.connection.cursor()
                cursor.execute(query, params)
                result = cursor.fetchall()
                
                self.query_count += 1
                self.last_used = time.time()
                
                query_time = time.time() - start_time
                if query_time > 1.0:  # Slow query threshold
                    logger.warning(f"Slow query detected ({query_time:.2f}s): {query[:100]}...")
                
                return result
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            self.is_healthy = False
            raise
    
    def execute_many(self, query: str, params_list: List[Tuple]) -> int:
        """Execute many queries with monitoring"""
        start_time = time.time()
        
        try:
            with self._lock:
                if not self.connection or not self.is_healthy:
                    raise Exception("Connection not available")
                
                cursor = self.connection.cursor()
                cursor.executemany(query, params_list)
                self.connection.commit()
                
                self.query_count += 1
                self.last_used = time.time()
                
                query_time = time.time() - start_time
                if query_time > 2.0:  # Slow batch query threshold
                    logger.warning(f"Slow batch query detected ({query_time:.2f}s): {len(params_list)} queries")
                
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Batch query execution failed: {e}")
            self.is_healthy = False
            raise


class QueryCache:
    """Query result cache with TTL"""
    
    def __init__(self, max_size: int = 1000, ttl: int = 300):
        self.max_size = max_size
        self.ttl = ttl
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.access_order: List[str] = []
        self._lock = threading.Lock()
    
    def _generate_key(self, query: str, params: Tuple) -> str:
        """Generate cache key from query and parameters"""
        key_data = f"{query}:{str(params)}"
        return str(hash(key_data))
    
    def get(self, query: str, params: Tuple) -> Optional[List[Dict]]:
        """Get cached query result"""
        key = self._generate_key(query, params)
        current_time = time.time()
        
        with self._lock:
            if key in self.cache:
                item = self.cache[key]
                if current_time - item['timestamp'] < self.ttl:
                    # Update access order
                    if key in self.access_order:
                        self.access_order.remove(key)
                    self.access_order.append(key)
                    return item['result']
                else:
                    # Expired, remove from cache
                    del self.cache[key]
                    if key in self.access_order:
                        self.access_order.remove(key)
        
        return None
    
    def set(self, query: str, params: Tuple, result: List[Dict]):
        """Cache query result"""
        key = self._generate_key(query, params)
        current_time = time.time()
        
        with self._lock:
            # Evict old entries if cache is full
            while len(self.cache) >= self.max_size and self.access_order:
                old_key = self.access_order.pop(0)
                if old_key in self.cache:
                    del self.cache[old_key]
            
            # Add new entry
            self.cache[key] = {
                'result': result,
                'timestamp': current_time
            }
            
            # Update access order
            if key in self.access_order:
                self.access_order.remove(key)
            self.access_order.append(key)
    
    def clear(self):
        """Clear all cached results"""
        with self._lock:
            self.cache.clear()
            self.access_order.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            return {
                'size': len(self.cache),
                'max_size': self.max_size,
                'ttl': self.ttl
            }


class DatabasePool:
    """High-performance database connection pool"""
    
    def __init__(self, db_path: str, config: PoolConfig = None):
        self.db_path = db_path
        self.config = config or PoolConfig()
        self.connections: Dict[int, DatabaseConnection] = {}
        self.available_connections: queue.Queue = queue.Queue()
        self.connection_counter = 0
        self.stats = QueryStats()
        self.query_cache = QueryCache(self.config.cache_size, self.config.cache_ttl) if self.config.enable_query_cache else None
        self._lock = threading.Lock()
        self._shutdown = False
        
        # Start health monitoring
        self._health_monitor_thread = threading.Thread(target=self._health_monitor, daemon=True)
        self._health_monitor_thread.start()
    
    def _create_connection(self) -> Optional[DatabaseConnection]:
        """Create new database connection"""
        with self._lock:
            self.connection_counter += 1
            connection = DatabaseConnection(self.db_path, self.connection_counter)
            
            if connection.connect():
                self.connections[connection.connection_id] = connection
                return connection
            else:
                return None
    
    def _health_monitor(self):
        """Monitor connection health in background"""
        while not self._shutdown:
            try:
                time.sleep(self.config.health_check_interval)
                
                with self._lock:
                    current_time = time.time()
                    connections_to_remove = []
                    
                    for conn_id, connection in self.connections.items():
                        # Check if connection is idle too long
                        if current_time - connection.last_used > self.config.idle_timeout:
                            connections_to_remove.append(conn_id)
                            continue
                        
                        # Health check
                        if not connection.health_check():
                            connections_to_remove.append(conn_id)
                    
                    # Remove unhealthy connections
                    for conn_id in connections_to_remove:
                        connection = self.connections.pop(conn_id, None)
                        if connection:
                            connection.disconnect()
                            logger.info(f"Removed unhealthy connection {conn_id}")
                    
                    # Ensure minimum connections
                    while len(self.connections) < self.config.min_connections:
                        new_conn = self._create_connection()
                        if new_conn:
                            self.available_connections.put(new_conn)
                        else:
                            break
                            
            except Exception as e:
                logger.error(f"Health monitor error: {e}")
    
    @contextmanager
    def get_connection(self):
        """Get database connection from pool"""
        connection = None
        try:
            # Try to get available connection
            try:
                connection = self.available_connections.get(timeout=self.config.connection_timeout)
            except queue.Empty:
                # Create new connection if under limit
                with self._lock:
                    if len(self.connections) < self.config.max_connections:
                        connection = self._create_connection()
                        if not connection:
                            raise Exception("Failed to create new connection")
                    else:
                        raise Exception("Connection pool exhausted")
            
            # Health check
            if not connection.health_check():
                connection.disconnect()
                connection = self._create_connection()
                if not connection:
                    raise Exception("Failed to create healthy connection")
            
            yield connection
            
        finally:
            if connection and connection.is_healthy:
                self.available_connections.put(connection)
    
    def execute_query(self, query: str, params: Tuple = (), use_cache: bool = True) -> List[Dict]:
        """Execute query with caching and monitoring"""
        start_time = time.time()
        
        # Check cache first
        if use_cache and self.query_cache:
            cached_result = self.query_cache.get(query, params)
            if cached_result is not None:
                self.stats.cache_hits += 1
                return cached_result
            else:
                self.stats.cache_misses += 1
        
        try:
            with self.get_connection() as connection:
                result = connection.execute_query(query, params)
                
                # Convert Row objects to dictionaries
                result_dicts = [dict(row) for row in result]
                
                # Cache result if enabled
                if use_cache and self.query_cache:
                    self.query_cache.set(query, params, result_dicts)
                
                # Update statistics
                query_time = time.time() - start_time
                self.stats.total_queries += 1
                self.stats.total_time += query_time
                
                if query_time > 1.0:
                    self.stats.slow_queries += 1
                
                return result_dicts
                
        except Exception as e:
            self.stats.failed_queries += 1
            logger.error(f"Query execution failed: {e}")
            raise
    
    def execute_many(self, query: str, params_list: List[Tuple]) -> int:
        """Execute many queries with monitoring"""
        start_time = time.time()
        
        try:
            with self.get_connection() as connection:
                result = connection.execute_many(query, params_list)
                
                # Update statistics
                query_time = time.time() - start_time
                self.stats.total_queries += 1
                self.stats.total_time += query_time
                
                if query_time > 2.0:
                    self.stats.slow_queries += 1
                
                return result
                
        except Exception as e:
            self.stats.failed_queries += 1
            logger.error(f"Batch query execution failed: {e}")
            raise
    
    @asynccontextmanager
    async def transaction(self):
        """Database transaction context manager"""
        with self.get_connection() as connection:
            try:
                connection.connection.execute("BEGIN TRANSACTION")
                yield connection
                connection.connection.commit()
            except Exception as e:
                connection.connection.rollback()
                raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pool statistics"""
        with self._lock:
            return {
                'pool_size': len(self.connections),
                'available_connections': self.available_connections.qsize(),
                'min_connections': self.config.min_connections,
                'max_connections': self.config.max_connections,
                'query_stats': {
                    'total_queries': self.stats.total_queries,
                    'average_time': self.stats.average_time,
                    'cache_hit_rate': self.stats.cache_hit_rate,
                    'slow_queries': self.stats.slow_queries,
                    'failed_queries': self.stats.failed_queries
                },
                'cache_stats': self.query_cache.get_stats() if self.query_cache else None,
                'connections': [
                    {
                        'id': conn.connection_id,
                        'created_at': conn.created_at,
                        'last_used': conn.last_used,
                        'query_count': conn.query_count,
                        'is_healthy': conn.is_healthy
                    }
                    for conn in self.connections.values()
                ]
            }
    
    def clear_cache(self):
        """Clear query cache"""
        if self.query_cache:
            self.query_cache.clear()
    
    def shutdown(self):
        """Shutdown connection pool"""
        self._shutdown = True
        
        # Close all connections
        with self._lock:
            for connection in self.connections.values():
                connection.disconnect()
            self.connections.clear()
        
        # Clear available connections queue
        while not self.available_connections.empty():
            try:
                self.available_connections.get_nowait()
            except queue.Empty:
                break
        
        logger.info("Database pool shutdown complete")


# Global database pool instance
_db_pool: Optional[DatabasePool] = None


def get_db_pool() -> DatabasePool:
    """Get global database pool instance"""
    global _db_pool
    if _db_pool is None:
        _db_pool = DatabasePool("data/pbpk.db")
    return _db_pool


def with_db_connection(func):
    """Decorator for functions that need database connection"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        db_pool = get_db_pool()
        with db_pool.get_connection() as connection:
            return func(connection, *args, **kwargs)
    return wrapper


# Optimized query functions
class OptimizedQueries:
    """Optimized database queries with caching"""
    
    def __init__(self, db_pool: DatabasePool):
        self.db_pool = db_pool
    
    def get_compounds_with_pk_params(self, limit: int = 100) -> List[Dict]:
        """Optimized query with JOIN for compounds and PK parameters"""
        query = """
        SELECT 
            c.id, c.name, c.smiles, c.molecular_weight, c.logp,
            p.parameter_name, p.parameter_value, p.parameter_unit
        FROM compounds c
        LEFT JOIN pk_parameters p ON c.id = p.compound_id
        ORDER BY c.created_at DESC
        LIMIT ?
        """
        return self.db_pool.execute_query(query, (limit,))
    
    def get_compound_by_smiles(self, smiles: str) -> Optional[Dict]:
        """Get compound by SMILES with caching"""
        query = "SELECT * FROM compounds WHERE smiles = ?"
        results = self.db_pool.execute_query(query, (smiles,))
        return results[0] if results else None
    
    def search_compounds(self, search_term: str, limit: int = 50) -> List[Dict]:
        """Search compounds by name or SMILES"""
        query = """
        SELECT * FROM compounds 
        WHERE name LIKE ? OR smiles LIKE ?
        ORDER BY name
        LIMIT ?
        """
        search_pattern = f"%{search_term}%"
        return self.db_pool.execute_query(query, (search_pattern, search_pattern, limit))
    
    def get_compound_toxicity_data(self, compound_id: int) -> List[Dict]:
        """Get toxicity data for compound"""
        query = """
        SELECT * FROM toxicity_data 
        WHERE compound_id = ?
        ORDER BY endpoint, value
        """
        return self.db_pool.execute_query(query, (compound_id,))
    
    def get_compound_quantum_params(self, compound_id: int) -> Optional[Dict]:
        """Get quantum parameters for compound"""
        query = "SELECT * FROM quantum_parameters WHERE compound_id = ?"
        results = self.db_pool.execute_query(query, (compound_id,))
        return results[0] if results else None
    
    def batch_insert_compounds(self, compounds: List[Dict]) -> int:
        """Batch insert compounds for better performance"""
        query = """
        INSERT INTO compounds 
        (name, smiles, molecular_weight, logp, tpsa, hbd, hba, rotatable_bonds, aromatic_rings, formal_charge)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params_list = [
            (
                compound['name'],
                compound['smiles'],
                compound['molecular_weight'],
                compound['logp'],
                compound['tpsa'],
                compound['hbd'],
                compound['hba'],
                compound['rotatable_bonds'],
                compound['aromatic_rings'],
                compound['formal_charge']
            )
            for compound in compounds
        ]
        
        return self.db_pool.execute_many(query, params_list)
    
    def get_compound_statistics(self) -> Dict[str, Any]:
        """Get compound database statistics"""
        queries = {
            'total_compounds': "SELECT COUNT(*) as count FROM compounds",
            'compounds_with_pk': "SELECT COUNT(DISTINCT compound_id) as count FROM pk_parameters",
            'compounds_with_toxicity': "SELECT COUNT(DISTINCT compound_id) as count FROM toxicity_data",
            'compounds_with_quantum': "SELECT COUNT(DISTINCT compound_id) as count FROM quantum_parameters",
            'avg_molecular_weight': "SELECT AVG(molecular_weight) as avg FROM compounds",
            'avg_logp': "SELECT AVG(logp) as avg FROM compounds"
        }
        
        stats = {}
        for key, query in queries.items():
            result = self.db_pool.execute_query(query)
            stats[key] = result[0]['count'] if 'count' in result[0] else result[0]['avg']
        
        return stats


if __name__ == "__main__":
    # Test the database pool
    def test_db_pool():
        db_pool = DatabasePool("test.db")
        
        # Test basic query
        result = db_pool.execute_query("SELECT 1 as test")
        print(f"Test query result: {result}")
        
        # Test statistics
        stats = db_pool.get_stats()
        print(f"Pool statistics: {json.dumps(stats, indent=2, default=str)}")
        
        db_pool.shutdown()
    
    test_db_pool()
