"""GCS Fallback Memory Service
Fallback storage for DARWIN semantic memory when ChromaDB is unavailable

Uses Google Cloud Storage for simple keyword-based search
"""

import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from dataclasses import dataclass

from ..core.logging import get_logger

logger = get_logger("darwin.memory_gcs")

# Try to import GCS client
try:
    from google.cloud import storage
    GCS_AVAILABLE = True
    logger.info("✅ Google Cloud Storage library loaded")
except ImportError as e:
    logger.warning(f"GCS not available: {e}")
    GCS_AVAILABLE = False
    storage = None


@dataclass
class GCSConversation:
    """Conversation stored in GCS"""
    conversation_id: str
    title: str
    content: str
    platform: str
    domain: str
    tags: List[str]
    created_at: str
    metadata: Dict[str, Any]


class MemoryGCSFallback:
    """
    Fallback memory service using GCS

    Provides basic keyword search without embeddings
    Used when ChromaDB is not available (e.g., Cloud Run)
    """

    def __init__(self, bucket_name: str = "darwin-conversations"):
        """
        Initialize GCS fallback service

        Args:
            bucket_name: GCS bucket name for storing conversations
        """
        if not GCS_AVAILABLE:
            raise ImportError(
                "Google Cloud Storage not installed. "
                "Install with: pip install google-cloud-storage"
            )

        self.bucket_name = bucket_name
        self.client = storage.Client()

        try:
            self.bucket = self.client.bucket(bucket_name)

            # Test if bucket exists
            if not self.bucket.exists():
                logger.warning(f"Bucket {bucket_name} does not exist. Creating...")
                self.bucket = self.client.create_bucket(bucket_name)
                logger.info(f"✅ Created bucket: {bucket_name}")
            else:
                logger.info(f"✅ Connected to GCS bucket: {bucket_name}")

        except Exception as e:
            logger.error(f"Failed to connect to GCS bucket: {e}")
            raise

    def save_conversation(
        self,
        conversation_id: str,
        title: str,
        content: str,
        platform: str = "unknown",
        domain: str = "general",
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Save conversation to GCS

        Args:
            conversation_id: Unique conversation ID
            title: Conversation title
            content: Full conversation content
            platform: Source platform (chatgpt, claude, etc)
            domain: Knowledge domain
            tags: List of tags
            metadata: Additional metadata

        Returns:
            True if successful
        """
        try:
            # Create conversation object
            conversation = {
                "conversation_id": conversation_id,
                "title": title,
                "content": content,
                "platform": platform,
                "domain": domain,
                "tags": tags or [],
                "created_at": datetime.utcnow().isoformat(),
                "metadata": metadata or {}
            }

            # Save to GCS
            blob_name = f"conversations/{platform}/{conversation_id}.json"
            blob = self.bucket.blob(blob_name)

            blob.upload_from_string(
                json.dumps(conversation, indent=2),
                content_type="application/json"
            )

            logger.info(f"✅ Saved conversation {conversation_id} to GCS: {blob_name}")
            return True

        except Exception as e:
            logger.error(f"Failed to save conversation to GCS: {e}")
            return False

    def search_conversations(
        self,
        query: str,
        top_k: int = 5,
        domain: Optional[str] = None,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search conversations using simple keyword matching

        Args:
            query: Search query
            top_k: Number of results to return
            domain: Filter by domain
            platform: Filter by platform

        Returns:
            List of matching conversations
        """
        try:
            results = []
            query_lower = query.lower()

            # List all blobs in conversations/
            prefix = "conversations/"
            if platform:
                prefix = f"conversations/{platform}/"

            blobs = self.bucket.list_blobs(prefix=prefix)

            for blob in blobs:
                try:
                    # Download and parse JSON
                    content = blob.download_as_text()
                    conversation = json.loads(content)

                    # Filter by domain if specified
                    if domain and conversation.get("domain") != domain:
                        continue

                    # Simple keyword matching
                    score = 0.0

                    # Check in title (higher weight)
                    if query_lower in conversation.get("title", "").lower():
                        score += 0.5

                    # Check in content
                    if query_lower in conversation.get("content", "").lower():
                        score += 0.3

                    # Check in tags
                    for tag in conversation.get("tags", []):
                        if query_lower in tag.lower():
                            score += 0.2
                            break

                    # Only include if match found
                    if score > 0:
                        results.append({
                            "id": conversation.get("conversation_id"),
                            "title": conversation.get("title"),
                            "content": conversation.get("content", "")[:500],  # Truncate
                            "platform": conversation.get("platform"),
                            "domain": conversation.get("domain"),
                            "tags": conversation.get("tags", []),
                            "created_at": conversation.get("created_at"),
                            "score": score,
                            "metadata": conversation.get("metadata", {})
                        })

                except json.JSONDecodeError:
                    logger.warning(f"Skipping invalid JSON blob: {blob.name}")
                    continue
                except Exception as e:
                    logger.warning(f"Error processing blob {blob.name}: {e}")
                    continue

            # Sort by score (descending)
            results.sort(key=lambda x: x["score"], reverse=True)

            # Return top_k
            return results[:top_k]

        except Exception as e:
            logger.error(f"Failed to search conversations in GCS: {e}")
            return []

    def list_recent_conversations(
        self,
        limit: int = 10,
        domain: Optional[str] = None,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        List recent conversations

        Args:
            limit: Number of conversations to return
            domain: Filter by domain
            platform: Filter by platform

        Returns:
            List of recent conversations
        """
        try:
            conversations = []

            # List all blobs
            prefix = "conversations/"
            if platform:
                prefix = f"conversations/{platform}/"

            blobs = self.bucket.list_blobs(prefix=prefix)

            for blob in blobs:
                try:
                    content = blob.download_as_text()
                    conversation = json.loads(content)

                    # Filter by domain if specified
                    if domain and conversation.get("domain") != domain:
                        continue

                    conversations.append({
                        "id": conversation.get("conversation_id"),
                        "title": conversation.get("title"),
                        "platform": conversation.get("platform"),
                        "domain": conversation.get("domain"),
                        "tags": conversation.get("tags", []),
                        "created_at": conversation.get("created_at"),
                        "metadata": conversation.get("metadata", {})
                    })

                except Exception as e:
                    logger.warning(f"Error processing blob {blob.name}: {e}")
                    continue

            # Sort by created_at (descending)
            conversations.sort(
                key=lambda x: x.get("created_at", ""),
                reverse=True
            )

            return conversations[:limit]

        except Exception as e:
            logger.error(f"Failed to list conversations from GCS: {e}")
            return []

    def delete_conversation(self, conversation_id: str) -> bool:
        """
        Delete a conversation from GCS

        Args:
            conversation_id: Conversation ID to delete

        Returns:
            True if successful
        """
        try:
            # Search for blob with this conversation_id
            blobs = self.bucket.list_blobs(prefix="conversations/")

            for blob in blobs:
                if conversation_id in blob.name:
                    blob.delete()
                    logger.info(f"✅ Deleted conversation: {conversation_id}")
                    return True

            logger.warning(f"Conversation not found: {conversation_id}")
            return False

        except Exception as e:
            logger.error(f"Failed to delete conversation: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about stored conversations

        Returns:
            Dictionary with stats
        """
        try:
            blobs = list(self.bucket.list_blobs(prefix="conversations/"))

            platforms = {}
            domains = {}

            for blob in blobs:
                try:
                    content = blob.download_as_text()
                    conversation = json.loads(content)

                    platform = conversation.get("platform", "unknown")
                    domain = conversation.get("domain", "unknown")

                    platforms[platform] = platforms.get(platform, 0) + 1
                    domains[domain] = domains.get(domain, 0) + 1

                except Exception:
                    continue

            return {
                "total_conversations": len(blobs),
                "platforms": platforms,
                "domains": domains,
                "bucket_name": self.bucket_name
            }

        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {"error": str(e)}


# Singleton instance
_gcs_memory_service = None


def get_gcs_memory_service(bucket_name: str = "darwin-conversations") -> Optional[MemoryGCSFallback]:
    """
    Get or create GCS memory service singleton

    Args:
        bucket_name: GCS bucket name

    Returns:
        MemoryGCSFallback instance or None if unavailable
    """
    global _gcs_memory_service

    if not GCS_AVAILABLE:
        logger.warning("GCS not available")
        return None

    if _gcs_memory_service is None:
        try:
            _gcs_memory_service = MemoryGCSFallback(bucket_name=bucket_name)
        except Exception as e:
            logger.error(f"Failed to create GCS memory service: {e}")
            return None

    return _gcs_memory_service


def reset_gcs_memory_service():
    """Reset the singleton (useful for testing)"""
    global _gcs_memory_service
    _gcs_memory_service = None
