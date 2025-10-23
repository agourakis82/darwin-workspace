#!/usr/bin/env python3
"""
ChatGPT Conversations Bulk Import Script

Importa todas as conversas do export do ChatGPT para o Darwin Semantic Memory.

Usage:
    python import_chatgpt_conversations.py /path/to/conversations.json
    python import_chatgpt_conversations.py /path/to/export.zip  # auto-extrai
"""

import sys
import json
import hashlib
import zipfile
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import asyncio

# Add app to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.semantic_memory import (
    get_semantic_memory_service,
    ConversationMetadata,
    Platform,
    Domain
)
from core.logging import get_logger

logger = get_logger("darwin.chatgpt_import")


class ChatGPTImporter:
    """Importador de conversas do ChatGPT para Darwin"""

    def __init__(self):
        self.memory_service = None
        self.stats = {
            "total": 0,
            "success": 0,
            "skipped": 0,
            "errors": 0
        }

    def initialize(self):
        """Inicializa semantic memory service"""
        logger.info("Initializing Darwin Semantic Memory...")
        self.memory_service = get_semantic_memory_service()
        logger.info("✅ Semantic Memory initialized")

    def extract_zip(self, zip_path: str) -> str:
        """Extrai conversations.json do ZIP"""
        logger.info(f"Extracting {zip_path}...")

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Procura conversations.json
            for file_name in zip_ref.namelist():
                if 'conversations.json' in file_name.lower():
                    extract_path = "/tmp/chatgpt_conversations.json"
                    with zip_ref.open(file_name) as source:
                        with open(extract_path, 'wb') as target:
                            target.write(source.read())
                    logger.info(f"✅ Extracted to {extract_path}")
                    return extract_path

        raise ValueError("conversations.json not found in ZIP")

    def parse_message_content(self, message_data: Dict) -> str:
        """Extrai conteúdo de uma mensagem"""
        if not message_data or "content" not in message_data:
            return ""

        content = message_data["content"]

        # Formato: {"content_type": "text", "parts": ["texto"]}
        if isinstance(content, dict):
            parts = content.get("parts", [])
            if isinstance(parts, list):
                return "\n".join(str(part) for part in parts if part)

        # Fallback: conteúdo direto
        return str(content) if content else ""

    def parse_conversation(self, conv_data: Dict) -> Optional[Dict[str, Any]]:
        """Parse uma conversa do formato ChatGPT"""
        try:
            # Metadados básicos
            title = conv_data.get("title", "Untitled")
            create_time = conv_data.get("create_time", 0)
            update_time = conv_data.get("update_time", 0)

            # Extrai mensagens do mapping
            mapping = conv_data.get("mapping", {})
            messages = []

            for msg_id, msg_data in mapping.items():
                message = msg_data.get("message")
                if not message:
                    continue

                author = message.get("author", {})
                role = author.get("role", "unknown")
                content = self.parse_message_content(message)

                if content:
                    messages.append({
                        "role": role,
                        "content": content
                    })

            if not messages:
                logger.warning(f"⚠️  No messages in conversation: {title}")
                return None

            # Formata conversa completa
            conversation_text = f"# {title}\n\n"
            for msg in messages:
                emoji = "👤" if msg["role"] == "user" else "🤖"
                conversation_text += f"{emoji} **{msg['role'].upper()}:**\n{msg['content']}\n\n---\n\n"

            # Gera ID único
            content_hash = hashlib.sha256(conversation_text.encode()).hexdigest()[:12]
            timestamp = datetime.fromtimestamp(create_time).strftime('%Y%m%d_%H%M%S') if create_time else "unknown"
            conversation_id = f"conv_chatgpt_{timestamp}_{content_hash}"

            # Detecta domínio baseado no título/conteúdo
            domain = self.detect_domain(title, conversation_text)

            # Tags automáticas
            tags = ["chatgpt", "imported"]
            if "biomaterial" in title.lower() or "scaffold" in title.lower():
                tags.append("biomaterials")
            if "code" in title.lower() or "python" in title.lower():
                tags.append("code")
            if "research" in title.lower() or "paper" in title.lower():
                tags.append("research")

            return {
                "conversation_id": conversation_id,
                "title": title,
                "content": conversation_text,
                "domain": domain,
                "tags": tags,
                "platform": Platform.CHATGPT,
                "created_at": datetime.fromtimestamp(create_time) if create_time else datetime.utcnow(),
                "message_count": len(messages)
            }

        except Exception as e:
            logger.error(f"❌ Error parsing conversation: {e}")
            return None

    def detect_domain(self, title: str, content: str) -> Domain:
        """Detecta domínio baseado no conteúdo"""
        text = (title + " " + content[:1000]).lower()

        if any(kw in text for kw in ["biomaterial", "scaffold", "tissue", "bone", "cell"]):
            return Domain.BIOMATERIALS
        elif any(kw in text for kw in ["neuroscience", "brain", "neuron", "neural"]):
            return Domain.NEUROSCIENCE
        elif any(kw in text for kw in ["code", "python", "programming", "function", "class"]):
            return Domain.CODE_GENERATION
        elif any(kw in text for kw in ["philosophy", "consciousness", "ethics", "meaning"]):
            return Domain.PHILOSOPHY
        elif any(kw in text for kw in ["quantum", "physics", "mechanics"]):
            return Domain.QUANTUM
        elif any(kw in text for kw in ["research", "paper", "study", "analysis"]):
            return Domain.RESEARCH
        else:
            return Domain.GENERAL

    def import_conversations(self, json_path: str):
        """Importa todas as conversas do JSON"""
        logger.info(f"📖 Reading {json_path}...")

        with open(json_path, 'r', encoding='utf-8') as f:
            conversations = json.load(f)

        self.stats["total"] = len(conversations)
        logger.info(f"📊 Found {self.stats['total']} conversations")

        # Processa cada conversa
        for idx, conv_data in enumerate(conversations, 1):
            try:
                logger.info(f"[{idx}/{self.stats['total']}] Processing...")

                # Parse conversa
                parsed = self.parse_conversation(conv_data)
                if not parsed:
                    self.stats["skipped"] += 1
                    continue

                logger.info(f"  📝 {parsed['title'][:60]}...")

                # Cria metadata
                metadata = ConversationMetadata(
                    conversation_id=parsed["conversation_id"],
                    title=parsed["title"],
                    platform=parsed["platform"],
                    domain=parsed["domain"],
                    tags=parsed["tags"],
                    created_at=parsed["created_at"],
                    message_count=parsed["message_count"]
                )

                # Salva no semantic memory
                success, message = self.memory_service.save_conversation(
                    conversation_id=parsed["conversation_id"],
                    content=parsed["content"],
                    metadata=metadata
                )

                if success:
                    self.stats["success"] += 1
                    logger.info(f"  ✅ Saved: {parsed['conversation_id']}")
                else:
                    self.stats["errors"] += 1
                    logger.error(f"  ❌ Failed: {message}")

                # Progress
                if idx % 10 == 0:
                    logger.info(f"Progress: {idx}/{self.stats['total']} ({idx*100//self.stats['total']}%)")

            except Exception as e:
                self.stats["errors"] += 1
                logger.error(f"❌ Error processing conversation {idx}: {e}")
                continue

    def print_summary(self):
        """Imprime resumo da importação"""
        print("\n" + "="*60)
        print("📊 IMPORTAÇÃO CONCLUÍDA")
        print("="*60)
        print(f"Total:    {self.stats['total']}")
        print(f"✅ Success: {self.stats['success']}")
        print(f"⚠️  Skipped: {self.stats['skipped']}")
        print(f"❌ Errors:  {self.stats['errors']}")
        print("="*60)

        if self.stats['success'] > 0:
            print(f"\n🎉 {self.stats['success']} conversas importadas com sucesso!")
            print("\n🔍 Teste a busca:")
            print(f'   curl "http://localhost:8091/api/v1/mcp/search?query=biomaterials&top_k=5" \\')
            print(f'     -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"')


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python import_chatgpt_conversations.py <conversations.json|export.zip>")
        print("\nExamples:")
        print("  python import_chatgpt_conversations.py ~/Downloads/conversations.json")
        print("  python import_chatgpt_conversations.py ~/Downloads/chatgpt-export.zip")
        sys.exit(1)

    input_path = sys.argv[1]

    if not os.path.exists(input_path):
        logger.error(f"❌ File not found: {input_path}")
        sys.exit(1)

    # Cria importer
    importer = ChatGPTImporter()
    importer.initialize()

    try:
        # Se for ZIP, extrai primeiro
        if input_path.endswith('.zip'):
            json_path = importer.extract_zip(input_path)
        else:
            json_path = input_path

        # Importa conversas
        importer.import_conversations(json_path)

        # Resumo
        importer.print_summary()

    except KeyboardInterrupt:
        logger.warning("\n⚠️  Import cancelled by user")
        importer.print_summary()
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
