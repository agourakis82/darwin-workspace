#!/usr/bin/env python3
"""
Darwin 2025 - Migration Guide: ChromaDB → Qdrant

Guia e script para migrar dados do ChromaDB para Qdrant Hybrid.

Este script facilita a migração de dados existentes no ChromaDB
para o novo Qdrant Hybrid Client com suporte a dense+sparse vectors.

Usage:
    python scripts/migrate_to_qdrant.py --collection darwin_semantic_memory
"""

import sys
import argparse
from pathlib import Path
from typing import List, Dict, Any
import asyncio
from datetime import datetime

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from darwin_core.app.services.chroma_client import get_chroma_client
from darwin_core.app.services.qdrant_hybrid_client import get_qdrant_client
from darwin_core.app.services.embedding_manager import get_embedding_manager


class ChromaToQdrantMigration:
    """Migra dados do ChromaDB para Qdrant"""
    
    def __init__(
        self,
        chroma_host: str = "localhost",
        chroma_port: int = 8000,
        qdrant_host: str = "localhost",
        qdrant_port: int = 6333,
        batch_size: int = 100
    ):
        self.chroma_host = chroma_host
        self.chroma_port = chroma_port
        self.qdrant_host = qdrant_host
        self.qdrant_port = qdrant_port
        self.batch_size = batch_size
        
        # Clients
        self.chroma_client = None
        self.qdrant_client = None
        self.embedding_manager = None
    
    def initialize(self) -> bool:
        """Initialize clients"""
        print("Initializing clients...")
        
        # ChromaDB
        try:
            self.chroma_client = get_chroma_client(
                host=self.chroma_host,
                port=self.chroma_port
            )
            if not self.chroma_client:
                print("❌ Failed to connect to ChromaDB")
                return False
            print("✅ ChromaDB connected")
        except Exception as e:
            print(f"❌ ChromaDB connection failed: {e}")
            return False
        
        # Qdrant
        try:
            self.qdrant_client = get_qdrant_client(
                host=self.qdrant_host,
                port=self.qdrant_port
            )
            if not self.qdrant_client or not self.qdrant_client.initialize():
                print("❌ Failed to connect to Qdrant")
                return False
            print("✅ Qdrant connected")
        except Exception as e:
            print(f"❌ Qdrant connection failed: {e}")
            return False
        
        # Embedding Manager
        try:
            self.embedding_manager = get_embedding_manager()
            print("✅ Embedding Manager initialized")
        except Exception as e:
            print(f"❌ Embedding Manager failed: {e}")
            return False
        
        return True
    
    def migrate_collection(
        self,
        collection_name: str,
        target_collection: str = None,
        enable_quantization: bool = True,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """
        Migrate collection from ChromaDB to Qdrant
        
        Args:
            collection_name: Source collection in ChromaDB
            target_collection: Target collection in Qdrant (default: same name)
            enable_quantization: Enable binary quantization
            dry_run: Don't actually migrate, just analyze
        
        Returns:
            Migration stats
        """
        if target_collection is None:
            target_collection = collection_name
        
        print(f"\n{'='*60}")
        print(f"Migration: {collection_name} → {target_collection}")
        print(f"{'='*60}\n")
        
        stats = {
            "source_collection": collection_name,
            "target_collection": target_collection,
            "total_documents": 0,
            "migrated_documents": 0,
            "failed_documents": 0,
            "start_time": datetime.now(),
            "dry_run": dry_run
        }
        
        try:
            # 1. Get documents from ChromaDB
            print("1. Fetching documents from ChromaDB...")
            chroma_collection = self.chroma_client.get_or_create_collection(collection_name)
            
            # Get all documents (in batches if large)
            total_count = chroma_collection.count()
            stats["total_documents"] = total_count
            
            print(f"   Found {total_count} documents")
            
            if total_count == 0:
                print("   ⚠️  No documents to migrate")
                return stats
            
            # Fetch all data
            results = chroma_collection.get(
                include=["documents", "metadatas", "embeddings"]
            )
            
            # 2. Get embedding dimension from first embedding
            if results["embeddings"] and len(results["embeddings"]) > 0:
                vector_size = len(results["embeddings"][0])
                print(f"   Vector dimension: {vector_size}")
            else:
                print("   ⚠️  No embeddings found, using default 1024")
                vector_size = 1024
            
            if dry_run:
                print("\n🔍 DRY RUN - No changes will be made")
                print(f"   Would migrate {total_count} documents")
                print(f"   Vector size: {vector_size}")
                print(f"   Quantization: {'ON' if enable_quantization else 'OFF'}")
                return stats
            
            # 3. Create Qdrant collection
            print("\n2. Creating Qdrant collection...")
            success = self.qdrant_client.create_collection(
                collection_name=target_collection,
                vector_size=vector_size,
                enable_sparse=False,  # Dense only for now
                enable_quantization=enable_quantization,
                quantization_type="binary" if enable_quantization else None
            )
            
            if not success:
                print("   ⚠️  Collection might already exist, continuing...")
            else:
                print("   ✅ Collection created")
            
            # 4. Migrate documents in batches
            print("\n3. Migrating documents...")
            
            ids = results["ids"]
            documents = results["documents"]
            metadatas = results["metadatas"]
            embeddings = results["embeddings"]
            
            for i in range(0, len(ids), self.batch_size):
                batch_end = min(i + self.batch_size, len(ids))
                batch_ids = ids[i:batch_end]
                batch_docs = documents[i:batch_end]
                batch_meta = metadatas[i:batch_end]
                batch_emb = embeddings[i:batch_end]
                
                # Prepare points for Qdrant
                points = []
                for j in range(len(batch_ids)):
                    point = {
                        "id": batch_ids[j],
                        "vector": batch_emb[j],
                        "payload": {
                            "document": batch_docs[j],
                            **(batch_meta[j] if batch_meta[j] else {})
                        }
                    }
                    points.append(point)
                
                # Upsert to Qdrant
                try:
                    self.qdrant_client.upsert_points(
                        target_collection,
                        points,
                        batch_size=self.batch_size
                    )
                    stats["migrated_documents"] += len(points)
                    print(f"   Migrated batch {i//self.batch_size + 1}: {stats['migrated_documents']}/{total_count}")
                except Exception as e:
                    print(f"   ❌ Batch failed: {e}")
                    stats["failed_documents"] += len(points)
            
            # 5. Verify
            print("\n4. Verifying migration...")
            info = self.qdrant_client.get_collection_info(target_collection)
            qdrant_count = info.get("points_count", 0)
            
            print(f"   ChromaDB: {total_count} documents")
            print(f"   Qdrant:   {qdrant_count} documents")
            
            if qdrant_count == total_count:
                print("   ✅ Counts match!")
            else:
                print(f"   ⚠️  Count mismatch: {abs(qdrant_count - total_count)} difference")
            
            stats["end_time"] = datetime.now()
            stats["duration_seconds"] = (stats["end_time"] - stats["start_time"]).total_seconds()
            
            print(f"\n{'='*60}")
            print("Migration Summary")
            print(f"{'='*60}")
            print(f"Total:    {stats['total_documents']}")
            print(f"Migrated: {stats['migrated_documents']}")
            print(f"Failed:   {stats['failed_documents']}")
            print(f"Duration: {stats['duration_seconds']:.1f}s")
            print(f"{'='*60}\n")
            
            return stats
            
        except Exception as e:
            print(f"\n❌ Migration failed: {e}")
            import traceback
            traceback.print_exc()
            stats["error"] = str(e)
            return stats
    
    def list_chroma_collections(self) -> List[str]:
        """List all ChromaDB collections"""
        try:
            collections = self.chroma_client.list_collections()
            return collections
        except Exception as e:
            print(f"Failed to list collections: {e}")
            return []


def main():
    """Main migration script"""
    parser = argparse.ArgumentParser(
        description="Migrate ChromaDB data to Qdrant Hybrid"
    )
    
    parser.add_argument(
        "--collection",
        type=str,
        help="Collection name to migrate (or 'all' for all collections)"
    )
    parser.add_argument(
        "--chroma-host",
        type=str,
        default="localhost",
        help="ChromaDB host"
    )
    parser.add_argument(
        "--chroma-port",
        type=int,
        default=8000,
        help="ChromaDB port"
    )
    parser.add_argument(
        "--qdrant-host",
        type=str,
        default="localhost",
        help="Qdrant host"
    )
    parser.add_argument(
        "--qdrant-port",
        type=int,
        default=6333,
        help="Qdrant port"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Batch size for migration"
    )
    parser.add_argument(
        "--no-quantization",
        action="store_true",
        help="Disable binary quantization"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Dry run - don't actually migrate"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List ChromaDB collections and exit"
    )
    
    args = parser.parse_args()
    
    # Initialize migration
    migration = ChromaToQdrantMigration(
        chroma_host=args.chroma_host,
        chroma_port=args.chroma_port,
        qdrant_host=args.qdrant_host,
        qdrant_port=args.qdrant_port,
        batch_size=args.batch_size
    )
    
    if not migration.initialize():
        print("\n❌ Failed to initialize clients")
        return 1
    
    # List collections
    if args.list:
        print("\nChromaDB Collections:")
        collections = migration.list_chroma_collections()
        for i, coll in enumerate(collections, 1):
            print(f"  {i}. {coll}")
        return 0
    
    # Migrate
    if not args.collection:
        print("\n❌ Please specify --collection or use --list to see available collections")
        return 1
    
    if args.collection == "all":
        # Migrate all collections
        collections = migration.list_chroma_collections()
        print(f"\nMigrating {len(collections)} collections...")
        
        all_stats = []
        for coll in collections:
            stats = migration.migrate_collection(
                collection_name=coll,
                enable_quantization=not args.no_quantization,
                dry_run=args.dry_run
            )
            all_stats.append(stats)
        
        # Summary
        print("\n" + "="*60)
        print("Overall Summary")
        print("="*60)
        total_docs = sum(s["total_documents"] for s in all_stats)
        migrated_docs = sum(s["migrated_documents"] for s in all_stats)
        failed_docs = sum(s["failed_documents"] for s in all_stats)
        
        print(f"Collections: {len(collections)}")
        print(f"Total docs:  {total_docs}")
        print(f"Migrated:    {migrated_docs}")
        print(f"Failed:      {failed_docs}")
        print("="*60)
    else:
        # Migrate single collection
        migration.migrate_collection(
            collection_name=args.collection,
            enable_quantization=not args.no_quantization,
            dry_run=args.dry_run
        )
    
    print("\n✅ Migration complete!")
    return 0


if __name__ == "__main__":
    sys.exit(main())


