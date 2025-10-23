#!/usr/bin/env python3
"""
Migration Script: Existing Conversations to Semantic Memory

Migrates conversations from various sources to the new Semantic Memory system:
- Supabase conversations
- Local JSON/CSV files
- In-memory conversation stores
"""

import sys
import os
import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend" / "kec_unified_api"
sys.path.insert(0, str(backend_path))

from app.services.semantic_memory import (
    get_semantic_memory_service,
    ConversationMetadata,
    Platform,
    Domain
)
from app.core.logging import get_logger

logger = get_logger("darwin.migration")


# ===== MIGRATION SOURCES =====

def load_sample_conversations() -> List[Dict[str, Any]]:
    """Load sample conversations for testing"""
    return [
        {
            "title": "Understanding Consciousness and Free Will",
            "content": """USER: How does consciousness relate to free will in neuroscience?
ASSISTANT: Consciousness and free will are deeply intertwined in neuroscience. Studies show that conscious awareness often lags behind neural decision-making processes by several hundred milliseconds. This has implications for our understanding of free will.
USER: So does that mean free will is an illusion?
ASSISTANT: Not necessarily. While neural processes precede conscious awareness, the complexity of those processes and their feedback loops suggest that the relationship is more nuanced than simple determinism would suggest.""",
            "platform": "chatgpt",
            "domain": "neuroscience",
            "tags": ["consciousness", "free will", "philosophy of mind"],
            "created_at": "2025-01-15T10:30:00Z"
        },
        {
            "title": "Biomaterial Scaffold Design Principles",
            "content": """USER: What are the key factors in designing biomaterial scaffolds for tissue engineering?
ASSISTANT: Key factors include: 1) Porosity (60-90% for optimal cell infiltration), 2) Pore size (100-500μm for bone, 20-125μm for cartilage), 3) Mechanical properties matching native tissue, 4) Biocompatibility, 5) Degradation rate matching tissue regeneration.
USER: How does porosity affect mechanical strength?
ASSISTANT: There's an inverse relationship. Higher porosity improves cell infiltration and nutrient transport but reduces mechanical strength. The challenge is optimizing this trade-off for specific applications.""",
            "platform": "claude",
            "domain": "biomaterials",
            "tags": ["scaffold", "tissue engineering", "porosity"],
            "created_at": "2025-01-20T14:15:00Z"
        },
        {
            "title": "Python Code Generation Best Practices",
            "content": """USER: What are best practices for generating clean Python code?
ASSISTANT: Key best practices: 1) Follow PEP 8 style guide, 2) Use type hints, 3) Write docstrings, 4) Keep functions small and focused, 5) Use meaningful variable names, 6) Handle errors gracefully, 7) Write tests.
USER: How should I structure a large Python project?
ASSISTANT: Use a modular structure: src/ for source code, tests/ for tests, docs/ for documentation. Within src/, organize by feature or layer. Use __init__.py to control exports. Consider using a build tool like Poetry.""",
            "platform": "claude-code",
            "domain": "code_generation",
            "tags": ["python", "best practices", "project structure"],
            "created_at": "2025-01-25T09:00:00Z"
        },
        {
            "title": "Quantum Entanglement Explained",
            "content": """USER: Can you explain quantum entanglement in simple terms?
ASSISTANT: Quantum entanglement is when two particles become connected such that the state of one instantly affects the other, regardless of distance. If you measure one particle's spin as "up", the other will instantly be "down", even if they're light-years apart.
USER: Doesn't this violate the speed of light limit?
ASSISTANT: No, because you can't use entanglement to transmit information faster than light. The correlation only becomes apparent after comparing measurements using classical communication.""",
            "platform": "gemini",
            "domain": "quantum",
            "tags": ["quantum mechanics", "entanglement", "physics"],
            "created_at": "2025-01-28T16:45:00Z"
        },
        {
            "title": "Research Methodology Discussion",
            "content": """USER: What's the difference between qualitative and quantitative research?
ASSISTANT: Quantitative research deals with numerical data and statistical analysis, focusing on measurable outcomes. Qualitative research explores concepts, meanings, and experiences through non-numerical data like interviews and observations. Both have strengths: quantitative for generalization, qualitative for deep understanding.
USER: When should I use mixed methods?
ASSISTANT: Use mixed methods when you need both breadth and depth - for example, surveys (quantitative) to identify patterns, followed by interviews (qualitative) to understand why those patterns exist.""",
            "platform": "chatgpt",
            "domain": "research",
            "tags": ["methodology", "research design", "mixed methods"],
            "created_at": "2025-01-30T11:20:00Z"
        }
    ]


def load_from_json_file(filepath: Path) -> List[Dict[str, Any]]:
    """Load conversations from JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and 'conversations' in data:
                return data['conversations']
            else:
                logger.warning(f"Unexpected JSON structure in {filepath}")
                return []
    except Exception as e:
        logger.error(f"Failed to load {filepath}: {e}")
        return []


def load_from_supabase() -> List[Dict[str, Any]]:
    """Load conversations from Supabase (placeholder)"""
    logger.info("Supabase migration not yet implemented")
    # TODO: Implement Supabase connection
    return []


# ===== MIGRATION LOGIC =====

async def migrate_conversation(
    memory_service,
    conversation: Dict[str, Any],
    dry_run: bool = False
) -> bool:
    """
    Migrate a single conversation.

    Returns True if successful.
    """
    try:
        # Extract data
        title = conversation.get("title", "Untitled Conversation")
        content = conversation.get("content", "")

        # Parse platform
        platform_str = conversation.get("platform", "other")
        try:
            platform = Platform(platform_str)
        except ValueError:
            platform = Platform.OTHER
            logger.warning(f"Unknown platform '{platform_str}', using OTHER")

        # Parse domain
        domain_str = conversation.get("domain", "general")
        try:
            domain = Domain(domain_str)
        except ValueError:
            domain = Domain.GENERAL
            logger.warning(f"Unknown domain '{domain_str}', using GENERAL")

        # Parse tags
        tags = conversation.get("tags", [])
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",")]

        # Parse date
        created_at_str = conversation.get("created_at")
        if created_at_str:
            try:
                created_at = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
            except:
                created_at = datetime.utcnow()
        else:
            created_at = datetime.utcnow()

        # Generate ID
        import hashlib
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:12]
        conv_id = f"migrated_{platform_str}_{created_at.strftime('%Y%m%d')}_{content_hash}"

        # Create metadata
        metadata = ConversationMetadata(
            conversation_id=conv_id,
            title=title,
            platform=platform,
            domain=domain,
            tags=tags,
            created_at=created_at,
            message_count=content.count("\n") + 1
        )

        # Save (or simulate)
        if dry_run:
            logger.info(f"[DRY RUN] Would migrate: {title} ({platform_str}, {domain_str})")
            return True
        else:
            success, message = memory_service.save_conversation(
                conversation_id=conv_id,
                content=content,
                metadata=metadata
            )

            if success:
                logger.info(f"✅ Migrated: {title}")
                return True
            else:
                logger.error(f"❌ Failed to migrate '{title}': {message}")
                return False

    except Exception as e:
        logger.error(f"Error migrating conversation: {e}")
        return False


async def migrate_all(
    sources: List[str],
    dry_run: bool = False,
    limit: int = None
):
    """
    Migrate conversations from all sources.

    Args:
        sources: List of source names ('sample', 'supabase', or file paths)
        dry_run: If True, simulate migration without saving
        limit: Optional limit on number of conversations to migrate
    """
    # Initialize semantic memory
    logger.info("🧠 Initializing Semantic Memory Service...")
    memory_service = get_semantic_memory_service()

    if not memory_service._initialized:
        logger.error("❌ Semantic Memory Service failed to initialize!")
        logger.error("Make sure ChromaDB is running: docker-compose up chromadb")
        return

    # Collect conversations from all sources
    all_conversations = []

    for source in sources:
        logger.info(f"📥 Loading from source: {source}")

        if source == "sample":
            conversations = load_sample_conversations()
        elif source == "supabase":
            conversations = load_from_supabase()
        elif Path(source).exists():
            conversations = load_from_json_file(Path(source))
        else:
            logger.warning(f"Unknown source: {source}")
            continue

        logger.info(f"  Found {len(conversations)} conversations")
        all_conversations.extend(conversations)

    # Apply limit if specified
    if limit:
        all_conversations = all_conversations[:limit]

    logger.info(f"\n📊 Total conversations to migrate: {len(all_conversations)}")

    if dry_run:
        logger.info("🔍 DRY RUN MODE - No changes will be made\n")

    # Migrate each conversation
    success_count = 0
    fail_count = 0

    for i, conversation in enumerate(all_conversations, 1):
        logger.info(f"\n[{i}/{len(all_conversations)}] Processing...")
        success = await migrate_conversation(memory_service, conversation, dry_run)

        if success:
            success_count += 1
        else:
            fail_count += 1

    # Summary
    logger.info("\n" + "="*60)
    logger.info("📊 MIGRATION SUMMARY")
    logger.info("="*60)
    logger.info(f"Total conversations: {len(all_conversations)}")
    logger.info(f"✅ Successful: {success_count}")
    logger.info(f"❌ Failed: {fail_count}")

    if dry_run:
        logger.info("\n⚠️  This was a DRY RUN - no changes were made")
        logger.info("Run without --dry-run to perform actual migration")

    # Get stats
    if not dry_run:
        stats = memory_service.get_stats()
        logger.info(f"\n📈 Semantic Memory Stats:")
        logger.info(f"  Total conversations: {stats.get('total_conversations', 0)}")


# ===== CLI =====

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Migrate conversations to DARWIN Semantic Memory"
    )
    parser.add_argument(
        "sources",
        nargs="+",
        help="Sources to migrate: 'sample', 'supabase', or file paths"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate migration without saving"
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Limit number of conversations to migrate"
    )

    args = parser.parse_args()

    # Run migration
    asyncio.run(migrate_all(
        sources=args.sources,
        dry_run=args.dry_run,
        limit=args.limit
    ))


if __name__ == "__main__":
    main()
