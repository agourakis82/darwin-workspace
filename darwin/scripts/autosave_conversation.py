#!/usr/bin/env python3
"""
Auto-save Claude Code conversations to DARWIN
Monitors conversation history and saves to DARWIN knowledge base
"""

import os
import json
import requests
from datetime import datetime
from pathlib import Path
import argparse


def get_conversation_from_history(history_file: str = None) -> dict:
    """
    Extract conversation from Claude Code history.
    This can be extended to parse actual Claude Code logs/history.
    """
    # For now, this is a template - Claude Code doesn't expose history directly
    # This would need to integrate with Claude Desktop/Code logs
    return {
        "messages": [],
        "title": "Auto-saved conversation",
        "domain": "general",
        "tags": ["auto-save"]
    }


def save_conversation(
    messages: list,
    title: str,
    domain: str = "general",
    tags: list = None,
    api_url: str = "http://127.0.0.1:8091"
) -> dict:
    """
    Save conversation to DARWIN API.

    Args:
        messages: List of message dicts with role and content
        title: Conversation title
        domain: Domain category
        tags: List of tags
        api_url: DARWIN API base URL

    Returns:
        Response dict with conversation_id and indexing status
    """
    if tags is None:
        tags = []

    payload = {
        "messages": messages,
        "title": title,
        "domain": domain,
        "tags": tags
    }

    try:
        response = requests.post(
            f"{api_url}/api/v1/conversations/save",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"❌ Error saving conversation: {e}")
        return None


def interactive_save(api_url: str = "http://127.0.0.1:8091"):
    """
    Interactive mode to manually save a conversation.
    """
    print("🧠 DARWIN Conversation Auto-Save")
    print("=" * 50)

    # Get conversation details
    title = input("\n📝 Conversation title: ").strip()
    if not title:
        title = f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}"

    domain = input("🏷️  Domain (biomaterials/neuroscience/infrastructure/general): ").strip() or "general"

    tags_input = input("🏷️  Tags (comma-separated): ").strip()
    tags = [tag.strip() for tag in tags_input.split(",")] if tags_input else ["manual-save"]

    print("\n💬 Enter conversation messages (user/assistant pairs)")
    print("   Type 'done' when finished")
    print("-" * 50)

    messages = []
    while True:
        role = input("\nRole (user/assistant/done): ").strip().lower()
        if role == "done":
            break

        if role not in ["user", "assistant", "system"]:
            print("⚠️  Invalid role. Use: user, assistant, or system")
            continue

        print(f"Content for {role} (multi-line, end with empty line):")
        content_lines = []
        while True:
            line = input()
            if not line:
                break
            content_lines.append(line)

        content = "\n".join(content_lines)
        if content:
            messages.append({"role": role, "content": content})

    if not messages:
        print("❌ No messages to save")
        return

    print(f"\n📊 Summary:")
    print(f"   Title: {title}")
    print(f"   Domain: {domain}")
    print(f"   Tags: {', '.join(tags)}")
    print(f"   Messages: {len(messages)}")

    confirm = input("\n💾 Save to DARWIN? (y/n): ").strip().lower()
    if confirm != 'y':
        print("❌ Cancelled")
        return

    result = save_conversation(messages, title, domain, tags, api_url)

    if result:
        print(f"\n✅ Conversation saved!")
        print(f"   ID: {result.get('conversation_id')}")
        print(f"   Indexed: {result.get('indexed')}")
        print(f"   Chunks: {result.get('chunks_created')}")
    else:
        print("\n❌ Failed to save conversation")


def quick_save(text: str, title: str, domain: str = "general", tags: list = None, api_url: str = "http://127.0.0.1:8091"):
    """
    Quick save a single text as conversation.
    """
    messages = [
        {"role": "user", "content": "Quick save"},
        {"role": "assistant", "content": text}
    ]

    result = save_conversation(messages, title, domain, tags or ["quick-save"], api_url)

    if result:
        print(f"✅ Quick-saved: {result.get('conversation_id')}")
        return result
    else:
        print("❌ Failed to quick-save")
        return None


def save_from_file(file_path: str, title: str = None, domain: str = "general", tags: list = None, api_url: str = "http://127.0.0.1:8091"):
    """
    Save conversation from JSON file.

    Expected format:
    {
      "messages": [
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
      ],
      "title": "Optional title",
      "domain": "Optional domain",
      "tags": ["optional", "tags"]
    }
    """
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        messages = data.get("messages", [])
        if not messages:
            print(f"❌ No messages found in {file_path}")
            return None

        # Use provided values or fallback to file values or defaults
        conv_title = title or data.get("title") or f"Imported from {Path(file_path).name}"
        conv_domain = data.get("domain", domain)
        conv_tags = tags or data.get("tags", ["imported"])

        result = save_conversation(messages, conv_title, conv_domain, conv_tags, api_url)

        if result:
            print(f"✅ Saved from file: {result.get('conversation_id')}")
            return result
        else:
            print(f"❌ Failed to save from {file_path}")
            return None

    except Exception as e:
        print(f"❌ Error reading file {file_path}: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Auto-save conversations to DARWIN knowledge base"
    )

    parser.add_argument(
        "-m", "--mode",
        choices=["interactive", "file", "quick"],
        default="interactive",
        help="Save mode (default: interactive)"
    )

    parser.add_argument(
        "-f", "--file",
        help="Path to conversation JSON file (for file mode)"
    )

    parser.add_argument(
        "-t", "--title",
        help="Conversation title"
    )

    parser.add_argument(
        "-d", "--domain",
        default="general",
        help="Domain category (default: general)"
    )

    parser.add_argument(
        "--tags",
        help="Comma-separated tags"
    )

    parser.add_argument(
        "--text",
        help="Text content for quick save"
    )

    parser.add_argument(
        "--api-url",
        default="http://127.0.0.1:8091",
        help="DARWIN API URL (default: http://127.0.0.1:8091)"
    )

    args = parser.parse_args()

    tags = [tag.strip() for tag in args.tags.split(",")] if args.tags else None

    if args.mode == "interactive":
        interactive_save(args.api_url)

    elif args.mode == "file":
        if not args.file:
            print("❌ File mode requires --file argument")
            return
        save_from_file(args.file, args.title, args.domain, tags, args.api_url)

    elif args.mode == "quick":
        if not args.text or not args.title:
            print("❌ Quick mode requires --text and --title arguments")
            return
        quick_save(args.text, args.title, args.domain, tags, args.api_url)


if __name__ == "__main__":
    main()
