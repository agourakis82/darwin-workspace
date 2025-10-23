#!/usr/bin/env python3
"""
Save Claude Code conversation to DARWIN knowledge base
Integrates with RAG++ for semantic search
"""

import asyncio
import httpx
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


DARWIN_API_URL = "http://localhost:8091"


async def save_conversation(
    messages: List[Dict[str, str]],
    title: Optional[str] = None,
    domain: str = "general",
    tags: List[str] = None
) -> Dict:
    """
    Save conversation to DARWIN.

    Args:
        messages: List of {"role": "user/assistant", "content": "text"}
        title: Optional conversation title
        domain: Domain (biomaterials, neuroscience, etc)
        tags: List of tags for categorization

    Returns:
        Response with conversation_id and indexing status
    """
    if tags is None:
        tags = []

    payload = {
        "messages": messages,
        "domain": domain,
        "tags": tags
    }

    if title:
        payload["title"] = title

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/conversations/save",
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}


async def search_conversations(
    query: str,
    domain: Optional[str] = None,
    limit: int = 5
) -> Dict:
    """
    Search saved conversations using RAG++ semantic search.

    Args:
        query: Search query
        domain: Optional domain filter
        limit: Max results

    Returns:
        Search results with conversation previews
    """
    payload = {
        "query": query,
        "limit": limit
    }

    if domain:
        payload["domain"] = domain

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/conversations/search",
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}


async def list_conversations(
    domain: Optional[str] = None,
    tag: Optional[str] = None,
    limit: int = 20
) -> Dict:
    """List saved conversations with optional filters."""
    params = {"limit": limit}
    if domain:
        params["domain"] = domain
    if tag:
        params["tag"] = tag

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/conversations/",
                params=params,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}


async def get_stats() -> Dict:
    """Get conversation statistics."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/conversations/stats/summary",
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}


def parse_markdown_conversation(file_path: str) -> List[Dict[str, str]]:
    """
    Parse a markdown file containing a conversation.
    Expected format:

    # User
    Message text

    # Assistant
    Response text
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    messages = []
    current_role = None
    current_content = []

    for line in content.split('\n'):
        if line.strip().lower() in ['# user', '## user', '**user:**', 'user:']:
            if current_role and current_content:
                messages.append({
                    "role": current_role,
                    "content": '\n'.join(current_content).strip()
                })
            current_role = "user"
            current_content = []
        elif line.strip().lower() in ['# assistant', '## assistant', '**assistant:**', 'assistant:']:
            if current_role and current_content:
                messages.append({
                    "role": current_role,
                    "content": '\n'.join(current_content).strip()
                })
            current_role = "assistant"
            current_content = []
        else:
            if current_role:
                current_content.append(line)

    # Add last message
    if current_role and current_content:
        messages.append({
            "role": current_role,
            "content": '\n'.join(current_content).strip()
        })

    return messages


async def import_from_file(file_path: str, domain: str = "general", tags: List[str] = None):
    """Import conversation from markdown file."""
    print(f"📂 Reading file: {file_path}")

    messages = parse_markdown_conversation(file_path)

    if not messages:
        print("❌ No messages found in file")
        return

    print(f"✅ Parsed {len(messages)} messages")

    # Generate title from filename
    title = Path(file_path).stem.replace('_', ' ').title()

    print(f"💾 Saving to DARWIN...")
    result = await save_conversation(messages, title=title, domain=domain, tags=tags or [])

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Saved!")
        print(f"   ID: {result['conversation_id']}")
        print(f"   Indexed: {result['indexed']}")
        print(f"   Chunks: {result['chunks_created']}")


async def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Save conversation:")
        print("    python save_conversation.py save 'title' 'domain' 'tag1,tag2'")
        print("    (Then paste JSON messages)")
        print()
        print("  Import from file:")
        print("    python save_conversation.py import file.md [domain] [tag1,tag2]")
        print()
        print("  Search:")
        print("    python save_conversation.py search 'query' [domain]")
        print()
        print("  List:")
        print("    python save_conversation.py list [domain] [tag]")
        print()
        print("  Stats:")
        print("    python save_conversation.py stats")
        return

    command = sys.argv[1].lower()

    if command == "save":
        title = sys.argv[2] if len(sys.argv) > 2 else None
        domain = sys.argv[3] if len(sys.argv) > 3 else "general"
        tags = sys.argv[4].split(',') if len(sys.argv) > 4 else []

        print("Paste JSON messages (list of {role, content}):")
        messages_json = sys.stdin.read()
        messages = json.loads(messages_json)

        result = await save_conversation(messages, title=title, domain=domain, tags=tags)
        print(json.dumps(result, indent=2))

    elif command == "import":
        if len(sys.argv) < 3:
            print("Error: file path required")
            return

        file_path = sys.argv[2]
        domain = sys.argv[3] if len(sys.argv) > 3 else "general"
        tags = sys.argv[4].split(',') if len(sys.argv) > 4 else []

        await import_from_file(file_path, domain=domain, tags=tags)

    elif command == "search":
        if len(sys.argv) < 3:
            print("Error: query required")
            return

        query = sys.argv[2]
        domain = sys.argv[3] if len(sys.argv) > 3 else None

        result = await search_conversations(query, domain=domain)
        print(json.dumps(result, indent=2))

    elif command == "list":
        domain = sys.argv[2] if len(sys.argv) > 2 else None
        tag = sys.argv[3] if len(sys.argv) > 3 else None

        result = await list_conversations(domain=domain, tag=tag)
        print(json.dumps(result, indent=2))

    elif command == "stats":
        result = await get_stats()
        print(json.dumps(result, indent=2))

    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    asyncio.run(main())
