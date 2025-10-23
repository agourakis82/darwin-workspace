#!/usr/bin/env python3
"""
Import Manual Research to Darwin Knowledge Base

Importa suas buscas e conversas de TODAS as plataformas AI:
- ChatGPT Web (OpenAI)
- Claude Web (Anthropic)
- Grok (X.AI / xAI)
- Gemini (Google)
- Perplexity
- Qualquer outra (copy-paste genérico)

Métodos:
1. Export JSON (ChatGPT, Grok)
2. Export Markdown (Claude)
3. Copy-paste manual (Grok, Gemini, Perplexity, qualquer)
4. Browser history parsing (avançado)
"""

import os
import sys
import requests
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import argparse


DARWIN_API = os.getenv("DARWIN_API", "http://localhost:8090/api/v1")


def import_chatgpt_export(export_file: Path) -> List[Dict]:
    """
    Importa export JSON do ChatGPT.

    Como exportar do ChatGPT:
    1. ChatGPT web > Settings > Data Controls > Export data
    2. Baixar conversations.json
    3. Rodar este script

    Args:
        export_file: Path to conversations.json

    Returns:
        List of imported conversations
    """
    with open(export_file) as f:
        data = json.load(f)

    results = []

    for conversation in data:
        title = conversation.get("title", "Untitled")
        messages = conversation.get("mapping", {})

        # Extrair texto completo
        full_text = f"# {title}\n\n"
        for msg_id, msg_data in messages.items():
            message = msg_data.get("message", {})
            if message:
                role = message.get("author", {}).get("role", "")
                content = message.get("content", {}).get("parts", [""])[0]
                if content:
                    full_text += f"**{role.upper()}**: {content}\n\n"

        # Upload to Darwin
        result = upload_text_to_rag(
            text=full_text,
            domain="research_notes",
            metadata={
                "source": "chatgpt_export",
                "title": title,
                "conversation_id": conversation.get("id"),
                "created_at": conversation.get("create_time"),
            }
        )

        results.append(result)

    return results


def import_claude_conversation(markdown_file: Path) -> Dict:
    """
    Importa conversa do Claude (markdown).

    Como exportar do Claude:
    1. Conversa no claude.ai
    2. Botão "..." > Download as Markdown
    3. Rodar este script

    Args:
        markdown_file: Path to claude_conversation.md

    Returns:
        Import result
    """
    with open(markdown_file) as f:
        content = f.read()

    # Extrair título (primeira linha)
    lines = content.split("\n")
    title = lines[0].strip("# ") if lines else "Untitled"

    result = upload_text_to_rag(
        text=content,
        domain="research_notes",
        metadata={
            "source": "claude_export",
            "title": title,
            "filename": markdown_file.name,
        }
    )

    return result


def import_research_notes(notes_dir: Path) -> List[Dict]:
    """
    Importa suas anotações de pesquisa (markdown/txt).

    Estrutura esperada:
    notes_dir/
      2024-01-15_scaffold_experiment.md
      2024-01-20_neural_regeneration_ideas.txt
      ...

    Args:
        notes_dir: Directory with research notes

    Returns:
        List of import results
    """
    results = []

    for note_file in notes_dir.glob("*.{md,txt}"):
        with open(note_file) as f:
            content = f.read()

        # Parse metadata from filename
        filename = note_file.stem
        parts = filename.split("_", 1)
        date_str = parts[0] if len(parts) > 1 else ""
        topic = parts[1] if len(parts) > 1 else filename

        result = upload_text_to_rag(
            text=content,
            domain="research_notes",
            metadata={
                "source": "manual_notes",
                "filename": note_file.name,
                "date": date_str,
                "topic": topic,
            }
        )

        results.append(result)

    return results


def upload_text_to_rag(text: str, domain: str, metadata: Dict) -> Dict:
    """
    Upload text to Darwin RAG++.

    Args:
        text: Text content
        domain: Research domain
        metadata: Metadata dict

    Returns:
        API response
    """
    url = f"{DARWIN_API}/rag-plus/documents"

    payload = {
        "text": text,
        "domain": domain,
        "metadata": metadata
    }

    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"  ❌ Error uploading: {e}")
        return {}


def import_grok_conversation(text_file: Path) -> Dict:
    """
    Importa conversa do Grok (X.AI).

    Como capturar do Grok:
    1. Conversa em grok.x.com
    2. Selecionar tudo (Ctrl+A)
    3. Copiar (Ctrl+C)
    4. Colar em arquivo .txt
    5. Rodar este script

    Args:
        text_file: Path to grok_conversation.txt

    Returns:
        Import result
    """
    with open(text_file) as f:
        content = f.read()

    # Parse título (primeira linha geralmente é o prompt inicial)
    lines = content.split("\n")
    title = lines[0][:100] + "..." if len(lines[0]) > 100 else lines[0]

    result = upload_text_to_rag(
        text=content,
        domain="research_notes",
        metadata={
            "source": "grok_conversation",
            "title": title,
            "filename": text_file.name,
            "platform": "xAI Grok",
        }
    )

    return result


def import_gemini_conversation(text_file: Path) -> Dict:
    """
    Importa conversa do Gemini (Google).

    Como capturar do Gemini:
    1. Conversa em gemini.google.com
    2. Selecionar tudo e copiar
    3. Colar em arquivo .txt
    4. Rodar este script

    Args:
        text_file: Path to gemini_conversation.txt

    Returns:
        Import result
    """
    with open(text_file) as f:
        content = f.read()

    lines = content.split("\n")
    title = lines[0][:100] + "..." if len(lines[0]) > 100 else lines[0]

    result = upload_text_to_rag(
        text=content,
        domain="research_notes",
        metadata={
            "source": "gemini_conversation",
            "title": title,
            "filename": text_file.name,
            "platform": "Google Gemini",
        }
    )

    return result


def import_perplexity_conversation(text_file: Path) -> Dict:
    """
    Importa conversa do Perplexity.

    Como capturar:
    1. Conversa em perplexity.ai
    2. Selecionar tudo e copiar
    3. Colar em arquivo .txt
    4. Rodar este script

    Args:
        text_file: Path to perplexity_conversation.txt

    Returns:
        Import result
    """
    with open(text_file) as f:
        content = f.read()

    lines = content.split("\n")
    title = lines[0][:100] + "..." if len(lines[0]) > 100 else lines[0]

    result = upload_text_to_rag(
        text=content,
        domain="research_notes",
        metadata={
            "source": "perplexity_conversation",
            "title": title,
            "filename": text_file.name,
            "platform": "Perplexity AI",
        }
    )

    return result


def import_generic_ai_conversation(text_file: Path, platform_name: str) -> Dict:
    """
    Importa conversa de QUALQUER plataforma AI.

    Args:
        text_file: Path to conversation.txt
        platform_name: Nome da plataforma (ex: "Mistral", "Claude Code", etc)

    Returns:
        Import result
    """
    with open(text_file) as f:
        content = f.read()

    lines = content.split("\n")
    title = lines[0][:100] + "..." if len(lines[0]) > 100 else lines[0]

    result = upload_text_to_rag(
        text=content,
        domain="research_notes",
        metadata={
            "source": f"{platform_name.lower().replace(' ', '_')}_conversation",
            "title": title,
            "filename": text_file.name,
            "platform": platform_name,
        }
    )

    return result


def import_conversation_batch(directory: Path) -> List[Dict]:
    """
    Importa múltiplas conversas de uma pasta.

    Estrutura esperada:
    conversations/
      2024-01-15_chatgpt_scaffolds.txt
      2024-01-16_claude_neural.md
      2024-01-17_grok_philosophy.txt
      ...

    Detecta automaticamente a plataforma pelo nome do arquivo.

    Args:
        directory: Directory with conversation files

    Returns:
        List of import results
    """
    results = []
    platform_keywords = {
        "chatgpt": "ChatGPT",
        "claude": "Claude",
        "grok": "Grok",
        "gemini": "Gemini",
        "perplexity": "Perplexity",
    }

    for conv_file in directory.glob("*.{txt,md}"):
        filename_lower = conv_file.name.lower()

        # Detect platform from filename
        platform = "Generic AI"
        for keyword, platform_name in platform_keywords.items():
            if keyword in filename_lower:
                platform = platform_name
                break

        print(f"  Importing: {conv_file.name} (detected: {platform})")

        result = import_generic_ai_conversation(conv_file, platform)
        results.append(result)

    return results


def create_research_note_template(output_path: Path):
    """Create template for manual research notes."""
    template = """# Research Note: [TOPIC]

**Date**: {date}
**Domain**: [biomaterials/neuroscience/philosophy/medicine]
**Keywords**: [keyword1, keyword2, keyword3]

## Context
[What prompted this research? What question are you trying to answer?]

## Key Findings
- Finding 1
- Finding 2
- Finding 3

## AI Conversations (ChatGPT/Claude/Grok/Gemini)
[Copy-paste relevant parts of your conversations here]

### ChatGPT Insights
[Paste ChatGPT conversation highlights]

### Claude Analysis
[Paste Claude deep analysis]

### Grok Perspectives
[Paste Grok alternative viewpoints]

### Gemini Connections
[Paste Gemini cross-domain insights]

## Connections
- Related to: [other concepts/papers]
- Analogies: [cross-domain connections]
- Cross-platform synthesis: [how different AIs viewed this]

## Next Steps
- [ ] Action item 1
- [ ] Action item 2

## Sources
1. [Paper/URL]
2. [Book/Resource]
"""

    template = template.format(date=datetime.now().strftime("%Y-%m-%d"))

    with open(output_path, 'w') as f:
        f.write(template)

    print(f"✅ Template created: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Import Manual Research to Darwin")
    subparsers = parser.add_subparsers(dest="command", help="Import method")

    # ChatGPT export
    chatgpt_parser = subparsers.add_parser("chatgpt", help="Import ChatGPT export")
    chatgpt_parser.add_argument("file", type=Path, help="conversations.json")

    # Claude conversation
    claude_parser = subparsers.add_parser("claude", help="Import Claude markdown")
    claude_parser.add_argument("file", type=Path, help="conversation.md")

    # Research notes directory
    notes_parser = subparsers.add_parser("notes", help="Import research notes")
    notes_parser.add_argument("directory", type=Path, help="Notes directory")

    # Grok conversation
    grok_parser = subparsers.add_parser("grok", help="Import Grok (X.AI) conversation")
    grok_parser.add_argument("file", type=Path, help="conversation.txt")

    # Gemini conversation
    gemini_parser = subparsers.add_parser("gemini", help="Import Gemini conversation")
    gemini_parser.add_argument("file", type=Path, help="conversation.txt")

    # Perplexity conversation
    perplexity_parser = subparsers.add_parser("perplexity", help="Import Perplexity conversation")
    perplexity_parser.add_argument("file", type=Path, help="conversation.txt")

    # Generic AI conversation
    generic_parser = subparsers.add_parser("generic", help="Import any AI conversation")
    generic_parser.add_argument("file", type=Path, help="conversation.txt")
    generic_parser.add_argument("--platform", required=True, help="Platform name (e.g., 'Mistral', 'LLaMA')")

    # Batch import
    batch_parser = subparsers.add_parser("batch", help="Import multiple conversations")
    batch_parser.add_argument("directory", type=Path, help="Directory with conversation files")

    # Create template
    template_parser = subparsers.add_parser("template", help="Create note template")
    template_parser.add_argument("output", type=Path, help="Output file")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Execute command
    if args.command == "chatgpt":
        print(f"📥 Importing ChatGPT export: {args.file}")
        results = import_chatgpt_export(args.file)
        print(f"✅ Imported {len(results)} conversations")

    elif args.command == "claude":
        print(f"📥 Importing Claude conversation: {args.file}")
        result = import_claude_conversation(args.file)
        print(f"✅ Imported: {result.get('document_id', 'unknown')}")

    elif args.command == "grok":
        print(f"📥 Importing Grok conversation: {args.file}")
        result = import_grok_conversation(args.file)
        print(f"✅ Imported: {result.get('document_id', 'unknown')}")

    elif args.command == "gemini":
        print(f"📥 Importing Gemini conversation: {args.file}")
        result = import_gemini_conversation(args.file)
        print(f"✅ Imported: {result.get('document_id', 'unknown')}")

    elif args.command == "perplexity":
        print(f"📥 Importing Perplexity conversation: {args.file}")
        result = import_perplexity_conversation(args.file)
        print(f"✅ Imported: {result.get('document_id', 'unknown')}")

    elif args.command == "generic":
        print(f"📥 Importing {args.platform} conversation: {args.file}")
        result = import_generic_ai_conversation(args.file, args.platform)
        print(f"✅ Imported: {result.get('document_id', 'unknown')}")

    elif args.command == "batch":
        print(f"📥 Batch importing from: {args.directory}")
        results = import_conversation_batch(args.directory)
        print(f"✅ Imported {len(results)} conversations")

    elif args.command == "notes":
        print(f"📥 Importing research notes from: {args.directory}")
        results = import_research_notes(args.directory)
        print(f"✅ Imported {len(results)} notes")

    elif args.command == "template":
        create_research_note_template(args.output)


if __name__ == "__main__":
    main()