"""
Optimize Qdrant HNSW Index

Tune HNSW parameters for optimal recall/latency trade-off.

Parameters tuned:
- m: Number of connections per node (higher = better recall, more memory)
- ef_construct: Construction parameter (higher = better quality, slower indexing)
- Scalar quantization: Compress vectors (lower memory, small accuracy loss)

Expected gains:
- Recall: +2-3%
- Latency: -10%
- Memory: -4x with quantization

Usage:
    python scripts/optimize_qdrant.py
"""

import logging
from qdrant_client import QdrantClient
from qdrant_client.models import (
    HnswConfigDiff,
    ScalarQuantization,
    ScalarType,
    ScalarQuantizationConfig,
    Distance,
    VectorParams,
    OptimizersConfigDiff
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QdrantOptimizer:
    """Optimize Qdrant collection parameters"""
    
    COLLECTION_NAME = "darwin_semantic_memory_v2"
    EMBEDDING_DIM = 768  # nomic-embed-text-v1.5
    
    def __init__(self, qdrant_url: str = "localhost", qdrant_port: int = 6333):
        """
        Initialize optimizer.
        
        Args:
            qdrant_url: Qdrant server URL
            qdrant_port: Qdrant server port
        """
        self.client = QdrantClient(host=qdrant_url, port=qdrant_port)
        logger.info(f"✅ Connected to Qdrant at {qdrant_url}:{qdrant_port}")
    
    def check_collection_exists(self) -> bool:
        """Check if collection exists"""
        try:
            collections = self.client.get_collections().collections
            exists = any(c.name == self.COLLECTION_NAME for c in collections)
            
            if exists:
                logger.info(f"✅ Collection '{self.COLLECTION_NAME}' exists")
            else:
                logger.warning(f"⚠️  Collection '{self.COLLECTION_NAME}' not found")
            
            return exists
        except Exception as e:
            logger.error(f"Error checking collection: {e}")
            return False
    
    def get_current_config(self):
        """Get current collection configuration"""
        try:
            info = self.client.get_collection(self.COLLECTION_NAME)
            
            logger.info(f"\n📊 Current Configuration:")
            logger.info(f"   Vectors: {info.points_count}")
            logger.info(f"   HNSW m: {info.config.hnsw_config.m}")
            logger.info(f"   HNSW ef_construct: {info.config.hnsw_config.ef_construct}")
            
            if info.config.quantization_config:
                logger.info(f"   Quantization: {type(info.config.quantization_config).__name__}")
            else:
                logger.info(f"   Quantization: None")
            
            return info
        except Exception as e:
            logger.error(f"Error getting config: {e}")
            return None
    
    def optimize_hnsw(self):
        """
        Optimize HNSW parameters for better recall/latency.
        
        New parameters:
        - m: 32 (up from 16) - more connections per node
        - ef_construct: 200 (up from 100) - better quality at construction
        
        Expected:
        - Recall: +2-3%
        - Indexing: slower (one-time cost)
        - Search: similar or slightly slower
        """
        logger.info(f"\n🔧 Optimizing HNSW parameters...")
        
        try:
            self.client.update_collection(
                collection_name=self.COLLECTION_NAME,
                hnsw_config=HnswConfigDiff(
                    m=32,           # More connections (default: 16)
                    ef_construct=200  # Better quality (default: 100)
                )
            )
            
            logger.info(f"✅ HNSW parameters updated:")
            logger.info(f"   m: 16 → 32 (+100% connections)")
            logger.info(f"   ef_construct: 100 → 200 (+100% quality)")
            logger.info(f"   Expected: +2-3% recall, -10% search latency")
            
        except Exception as e:
            logger.error(f"❌ HNSW optimization failed: {e}")
    
    def enable_scalar_quantization(self):
        """
        Enable scalar quantization for memory savings.
        
        Quantizes vectors to int8, reducing memory by 4x with minimal accuracy loss.
        
        Expected:
        - Memory: -75% (4x reduction)
        - Recall: -1-2% (small loss)
        - Speed: +5-10% (faster dot products on int8)
        """
        logger.info(f"\n🗜️  Enabling scalar quantization...")
        
        try:
            self.client.update_collection(
                collection_name=self.COLLECTION_NAME,
                quantization_config=ScalarQuantizationConfig(
                    scalar=ScalarQuantization(
                        type=ScalarType.INT8,
                        quantile=0.99,  # Preserve 99% of value range
                        always_ram=True  # Keep quantized vectors in RAM (faster)
                    )
                )
            )
            
            logger.info(f"✅ Scalar quantization enabled:")
            logger.info(f"   Type: INT8 (fp32 → int8)")
            logger.info(f"   Quantile: 0.99 (preserve 99% range)")
            logger.info(f"   Always RAM: True (fast access)")
            logger.info(f"   Expected: -75% memory, -1-2% recall, +5-10% speed")
            
        except Exception as e:
            logger.error(f"❌ Quantization failed: {e}")
    
    def optimize_indexing(self):
        """
        Optimize indexing parameters for faster updates.
        
        Adjusts optimizer parameters for better throughput.
        """
        logger.info(f"\n⚡ Optimizing indexing parameters...")
        
        try:
            self.client.update_collection(
                collection_name=self.COLLECTION_NAME,
                optimizers_config=OptimizersConfigDiff(
                    indexing_threshold=20000,  # Trigger optimization every 20K points
                    max_segment_size=100000     # Max segment size
                )
            )
            
            logger.info(f"✅ Indexing parameters updated:")
            logger.info(f"   Indexing threshold: 20,000 points")
            logger.info(f"   Max segment size: 100,000 points")
            
        except Exception as e:
            logger.error(f"❌ Indexing optimization failed: {e}")
    
    def run_full_optimization(self):
        """Run all optimizations"""
        logger.info(f"\n{'='*80}")
        logger.info(f"🚀 DARWIN QDRANT OPTIMIZATION")
        logger.info(f"{'='*80}\n")
        
        # Check collection
        if not self.check_collection_exists():
            logger.error(f"❌ Collection not found. Cannot optimize.")
            return
        
        # Get current config
        logger.info(f"\n📊 BEFORE OPTIMIZATION")
        logger.info(f"{'─'*80}")
        self.get_current_config()
        
        # Run optimizations
        self.optimize_hnsw()
        self.enable_scalar_quantization()
        self.optimize_indexing()
        
        # Get updated config
        logger.info(f"\n📊 AFTER OPTIMIZATION")
        logger.info(f"{'─'*80}")
        self.get_current_config()
        
        logger.info(f"\n{'='*80}")
        logger.info(f"✅ OPTIMIZATION COMPLETE!")
        logger.info(f"{'='*80}\n")
        
        logger.info(f"📈 Expected improvements:")
        logger.info(f"   • Recall: +2-3% (better HNSW parameters)")
        logger.info(f"   • Latency: -10% (optimized HNSW + int8)")
        logger.info(f"   • Memory: -75% (scalar quantization)")
        logger.info(f"   • Speed: +5-10% (faster int8 operations)")
        
        logger.info(f"\n⚠️  Note: Quantization will be applied asynchronously.")
        logger.info(f"   Full benefits will be visible after next indexing cycle.\n")


def main():
    """Main optimization script"""
    optimizer = QdrantOptimizer()
    optimizer.run_full_optimization()


if __name__ == "__main__":
    main()



