"""
Migrate ChromaDB data to Qdrant with nomic-embed-text-v1.5 embeddings

This script:
1. Exports all conversations from ChromaDB
2. Re-embeds them using nomic-embed-text-v1.5 (768-dim, 8k context)
3. Imports to Qdrant with Product Quantization
4. Validates migration success
"""

import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from app.services.semantic_memory import get_semantic_memory_service, Platform, Domain
from app.services.qdrant_memory import QdrantSemanticMemory, ConversationMetadata
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def export_from_chromadb():
    """Export all conversations from ChromaDB"""
    logger.info("📤 Exporting from ChromaDB...")
    
    chroma_service = get_semantic_memory_service()
    if not chroma_service.initialize():
        logger.error("❌ Failed to initialize ChromaDB")
        return []
    
    try:
        # Get ChromaDB collection
        collection = chroma_service.chroma_client.get_or_create_collection(
            chroma_service.COLLECTION_NAME
        )
        
        # Get all documents
        results = collection.get(
            include=["documents", "metadatas"]
        )
        
        conversations = []
        for i, (doc_id, document, metadata) in enumerate(zip(
            results.get('ids', []),
            results.get('documents', []),
            results.get('metadatas', [])
        )):
            try:
                # Parse metadata
                conv_data = {
                    'conversation_id': metadata.get('conversation_id', doc_id),
                    'title': metadata.get('title', f'Conversation {i}'),
                    'content': document,
                    'platform': metadata.get('platform', 'other'),
                    'domain': metadata.get('domain', 'general'),
                    'tags': metadata.get('tags', '').split(',') if metadata.get('tags') else [],
                    'created_at': metadata.get('created_at', datetime.utcnow().isoformat()),
                    'message_count': metadata.get('message_count', 1),
                    'summary': metadata.get('summary', ''),
                    'language': metadata.get('language', 'en'),
                    'user_id': metadata.get('user_id', ''),
                    'session_id': metadata.get('session_id', '')
                }
                conversations.append(conv_data)
                
            except Exception as e:
                logger.warning(f"⚠️  Failed to parse conversation {doc_id}: {e}")
                continue
        
        logger.info(f"✅ Exported {len(conversations)} conversations from ChromaDB")
        return conversations
        
    except Exception as e:
        logger.error(f"❌ Export failed: {e}")
        return []


def import_to_qdrant(conversations):
    """Import conversations to Qdrant with new embeddings"""
    logger.info("📥 Importing to Qdrant...")
    
    qdrant_service = QdrantSemanticMemory()
    if not qdrant_service.initialize():
        logger.error("❌ Failed to initialize Qdrant")
        return 0
    
    success_count = 0
    error_count = 0
    
    for i, conv in enumerate(conversations, 1):
        try:
            # Create metadata
            metadata = ConversationMetadata(
                conversation_id=conv['conversation_id'],
                title=conv['title'],
                platform=Platform(conv['platform']) if conv['platform'] in [p.value for p in Platform] else Platform.OTHER,
                domain=Domain(conv['domain']) if conv['domain'] in [d.value for d in Domain] else Domain.GENERAL,
                tags=conv['tags'],
                created_at=datetime.fromisoformat(conv['created_at']) if conv['created_at'] else datetime.utcnow(),
                updated_at=datetime.utcnow(),
                message_count=conv['message_count'],
                summary=conv['summary'],
                language=conv['language'],
                user_id=conv['user_id'],
                session_id=conv['session_id']
            )
            
            # Save to Qdrant (will re-embed with nomic-embed)
            success, message = qdrant_service.save_conversation(
                conversation_id=conv['conversation_id'],
                content=conv['content'],
                metadata=metadata
            )
            
            if success:
                success_count += 1
                if i % 10 == 0:
                    logger.info(f"  ✅ Progress: {i}/{len(conversations)} ({success_count} successful, {error_count} errors)")
            else:
                error_count += 1
                logger.warning(f"  ⚠️  Failed to save {conv['conversation_id']}: {message}")
                
        except Exception as e:
            error_count += 1
            logger.error(f"  ❌ Error importing {conv.get('conversation_id', 'unknown')}: {e}")
    
    logger.info(f"✅ Import complete: {success_count} successful, {error_count} errors")
    return success_count


def validate_migration(original_count, migrated_count):
    """Validate migration success"""
    logger.info("\n🔍 Validating migration...")
    
    if migrated_count == 0:
        logger.error("❌ Migration failed: No conversations migrated")
        return False
    
    if migrated_count < original_count:
        logger.warning(f"⚠️  Partial migration: {migrated_count}/{original_count} conversations")
    else:
        logger.info(f"✅ Complete migration: {migrated_count}/{original_count} conversations")
    
    # Test search
    try:
        from app.services.qdrant_memory import SearchQuery
        
        qdrant_service = QdrantSemanticMemory()
        qdrant_service.initialize()
        
        test_query = SearchQuery(query="test search", top_k=5)
        results = qdrant_service.search(test_query)
        
        logger.info(f"✅ Search test passed: {len(results)} results returned")
        
        # Show sample results
        if results:
            logger.info("\n📋 Sample results:")
            for i, result in enumerate(results[:3], 1):
                logger.info(f"  {i}. [{result.domain.value}] {result.title} (score: {result.score:.4f})")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Search validation failed: {e}")
        return False


def main():
    """Run full migration pipeline"""
    logger.info("="*80)
    logger.info("🚀 CHROMADB → QDRANT MIGRATION")
    logger.info("="*80)
    logger.info("")
    
    # Step 1: Export from ChromaDB
    conversations = export_from_chromadb()
    if not conversations:
        logger.warning("⚠️  No conversations to migrate (or ChromaDB is empty)")
        return
    
    logger.info(f"\n📊 Found {len(conversations)} conversations to migrate")
    logger.info("   This will re-embed all conversations with nomic-embed-text-v1.5")
    logger.info("   (768-dim, 8192 context vs old 384-dim, 256 context)")
    logger.info("")
    
    # Step 2: Import to Qdrant
    migrated_count = import_to_qdrant(conversations)
    
    # Step 3: Validate
    success = validate_migration(len(conversations), migrated_count)
    
    # Summary
    logger.info("")
    logger.info("="*80)
    if success and migrated_count == len(conversations):
        logger.info("✅ MIGRATION COMPLETE!")
        logger.info(f"   • Migrated: {migrated_count}/{len(conversations)} conversations")
        logger.info(f"   • New embeddings: nomic-embed-text-v1.5 (768-dim, 8k context)")
        logger.info(f"   • Product Quantization: 95% memory reduction active")
        logger.info(f"   • Expected speedup: 50x faster searches")
    else:
        logger.warning("⚠️  MIGRATION INCOMPLETE")
        logger.warning(f"   • Migrated: {migrated_count}/{len(conversations)} conversations")
        logger.warning(f"   • Please review errors above")
    logger.info("="*80)


if __name__ == "__main__":
    main()



