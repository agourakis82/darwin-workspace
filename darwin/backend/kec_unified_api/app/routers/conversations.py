"""
Conversations Router - Save and retrieve AI conversations
Integrates with RAG++ for knowledge indexing
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import hashlib
import json

router = APIRouter(
    prefix="/api/v1/conversations",
    tags=["conversations"]
)


class Message(BaseModel):
    """Single message in a conversation."""
    role: str = Field(..., description="Role: user, assistant, system")
    content: str = Field(..., description="Message content")
    timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow)


class Conversation(BaseModel):
    """Full conversation with metadata."""
    messages: List[Message] = Field(..., description="List of messages")
    title: Optional[str] = Field(None, description="Conversation title")
    domain: str = Field(default="general", description="Domain: biomaterials, neuroscience, etc")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class ConversationSaveResponse(BaseModel):
    """Response after saving conversation."""
    conversation_id: str
    indexed: bool
    chunks_created: int
    message: str


# In-memory storage (later can be Redis/PostgreSQL)
_conversations_store: Dict[str, Dict] = {}


def generate_conversation_id(conversation: Conversation) -> str:
    """Generate unique ID for conversation."""
    messages_data = []
    for m in conversation.messages:
        msg_dict = {"role": m.role, "content": m.content}
        messages_data.append(msg_dict)

    content_hash = hashlib.sha256(
        json.dumps(messages_data, sort_keys=True).encode()
    ).hexdigest()[:12]
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    return f"conv_{timestamp}_{content_hash}"


async def index_conversation_in_rag(conversation_id: str, conversation: Conversation) -> int:
    """
    Index conversation into RAG++ for future retrieval.
    Returns number of chunks created.
    """
    try:
        from ..services.chroma_client import get_chroma_client

        # Check if ChromaDB is available
        chroma_client = get_chroma_client()
        if not chroma_client:
            print("ChromaDB client not available - skipping indexing")
            return 0

        # Prepare document for indexing
        full_text = "\n\n".join([
            f"{m.role.upper()}: {m.content}"
            for m in conversation.messages
        ])

        # Add metadata
        title = conversation.title or f"Conversation {conversation_id}"
        doc_metadata = {
            "conversation_id": conversation_id,
            "title": title,
            "domain": conversation.domain,
            "tags": ",".join(conversation.tags),
            "timestamp": datetime.utcnow().isoformat(),
            "message_count": str(len(conversation.messages)),
            "type": "conversation"
        }

        # Store in ChromaDB (without embeddings for now - ChromaDB will auto-embed)
        # Use default embedding function (sentence-transformers)
        success = chroma_client.add_documents(
            collection_name="darwin_conversations",
            documents=[full_text],
            ids=[conversation_id],
            metadatas=[doc_metadata]
        )

        if not success:
            print("Failed to add conversation to ChromaDB")
            return 0

        # Split into chunks for better retrieval
        chunks = []
        chunk_size = 3  # Group 3 messages per chunk

        for i in range(0, len(conversation.messages), chunk_size):
            chunk_messages = conversation.messages[i:i+chunk_size]
            chunk_text = "\n\n".join([
                f"{m.role.upper()}: {m.content}"
                for m in chunk_messages
            ])

            chunk_id = f"{conversation_id}_chunk_{i//chunk_size}"
            chunk_metadata = {
                **doc_metadata,
                "chunk_index": str(i // chunk_size),
                "parent_conversation": conversation_id
            }

            # Add chunk to ChromaDB
            chunk_success = chroma_client.add_documents(
                collection_name="darwin_conversations",
                documents=[chunk_text],
                ids=[chunk_id],
                metadatas=[chunk_metadata]
            )

            if chunk_success:
                chunks.append(chunk_id)

        return len(chunks) + 1  # +1 for full conversation

    except Exception as e:
        print(f"Error indexing conversation: {e}")
        return 0


@router.post("/save", response_model=ConversationSaveResponse)
async def save_conversation(conversation: Conversation = Body(...)):
    """
    Save conversation and index it into RAG++ for future retrieval.

    **Features:**
    - Automatic indexing into RAG++ knowledge base
    - Chunking for better retrieval
    - Domain categorization
    - Tag-based organization

    **Example:**
    ```json
    {
      "messages": [
        {"role": "user", "content": "What is scaffold porosity?"},
        {"role": "assistant", "content": "Scaffold porosity refers to..."}
      ],
      "title": "Discussion about scaffold porosity",
      "domain": "biomaterials",
      "tags": ["scaffold", "porosity", "tissue-engineering"]
    }
    ```
    """
    try:
        # Generate unique ID
        conversation_id = generate_conversation_id(conversation)

        # Save to store (convert datetime to ISO string)
        conversation_dict = conversation.dict()
        for msg in conversation_dict.get("messages", []):
            if "timestamp" in msg and isinstance(msg["timestamp"], datetime):
                msg["timestamp"] = msg["timestamp"].isoformat()

        _conversations_store[conversation_id] = {
            "id": conversation_id,
            "conversation": conversation_dict,
            "created_at": datetime.utcnow().isoformat(),
            "indexed": False,
            "chunks_created": 0
        }

        # Index into RAG++
        chunks_created = await index_conversation_in_rag(conversation_id, conversation)

        # Update store
        _conversations_store[conversation_id]["indexed"] = chunks_created > 0
        _conversations_store[conversation_id]["chunks_created"] = chunks_created

        return ConversationSaveResponse(
            conversation_id=conversation_id,
            indexed=chunks_created > 0,
            chunks_created=chunks_created,
            message=f"Conversation saved and indexed with {chunks_created} chunks"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving conversation: {str(e)}")


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Retrieve a saved conversation by ID."""
    if conversation_id not in _conversations_store:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return _conversations_store[conversation_id]


@router.get("/")
async def list_conversations(
    domain: Optional[str] = None,
    tag: Optional[str] = None,
    limit: int = 20
):
    """
    List saved conversations with optional filtering.

    **Filters:**
    - `domain`: Filter by domain (biomaterials, neuroscience, etc)
    - `tag`: Filter by tag
    - `limit`: Maximum number of results (default: 20)
    """
    conversations = list(_conversations_store.values())

    # Apply filters
    if domain:
        conversations = [
            c for c in conversations
            if c["conversation"].get("domain") == domain
        ]

    if tag:
        conversations = [
            c for c in conversations
            if tag in c["conversation"].get("tags", [])
        ]

    # Sort by created_at (newest first)
    conversations.sort(key=lambda x: x["created_at"], reverse=True)

    return {
        "total": len(conversations),
        "conversations": conversations[:limit]
    }


@router.post("/search")
async def search_conversations(
    query: str = Body(..., embed=True),
    domain: Optional[str] = Body(None, embed=True),
    limit: int = Body(5, embed=True)
):
    """
    Search conversations using RAG++ semantic search.

    **Parameters:**
    - `query`: Search query (natural language)
    - `domain`: Optional domain filter
    - `limit`: Maximum results (default: 5)

    **Example:**
    ```json
    {
      "query": "How to optimize scaffold porosity?",
      "domain": "biomaterials",
      "limit": 5
    }
    ```
    """
    try:
        from ..services.chroma_client import get_chroma_client

        # Search in ChromaDB
        chroma_client = get_chroma_client()
        if not chroma_client:
            raise HTTPException(status_code=503, detail="ChromaDB not available")

        # Build where filter
        where_filter = {"type": "conversation"}
        if domain:
            where_filter["domain"] = domain

        # Use ChromaDB's query with text (it will auto-embed)
        results = chroma_client.query(
            collection_name="darwin_conversations",
            query_texts=[query],
            n_results=limit,
            where=where_filter if len(where_filter) > 1 else None
        )

        # Format results
        formatted_results = []
        for i in range(len(results["ids"][0])):
            formatted_results.append({
                "conversation_id": results["ids"][0][i],
                "distance": results["distances"][0][i] if "distances" in results else None,
                "metadata": results["metadatas"][0][i] if "metadatas" in results else {},
                "preview": results["documents"][0][i][:500] + "..." if len(results["documents"][0][i]) > 500 else results["documents"][0][i]
            })

        return {
            "query": query,
            "results_count": len(formatted_results),
            "results": formatted_results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation from store and RAG++."""
    if conversation_id not in _conversations_store:
        raise HTTPException(status_code=404, detail="Conversation not found")

    try:
        # Delete from ChromaDB
        from ..services.chroma_client import get_chroma_client
        chroma_client = get_chroma_client()
        collection = chroma_client.get_or_create_collection("darwin_conversations")

        # Delete main conversation and chunks
        ids_to_delete = [conversation_id]
        # Find chunks
        results = collection.get(
            where={"parent_conversation": conversation_id}
        )
        if results and "ids" in results:
            ids_to_delete.extend(results["ids"])

        collection.delete(ids=ids_to_delete)

        # Delete from store
        del _conversations_store[conversation_id]

        return {
            "message": f"Conversation {conversation_id} deleted",
            "items_deleted": len(ids_to_delete)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting: {str(e)}")


@router.get("/stats/summary")
async def get_stats():
    """Get statistics about saved conversations."""
    total = len(_conversations_store)
    indexed = sum(1 for c in _conversations_store.values() if c["indexed"])

    domains = {}
    tags_count = {}

    for conv in _conversations_store.values():
        domain = conv["conversation"].get("domain", "general")
        domains[domain] = domains.get(domain, 0) + 1

        for tag in conv["conversation"].get("tags", []):
            tags_count[tag] = tags_count.get(tag, 0) + 1

    return {
        "total_conversations": total,
        "indexed_conversations": indexed,
        "domains": domains,
        "top_tags": sorted(tags_count.items(), key=lambda x: x[1], reverse=True)[:10]
    }
