#!/usr/bin/env python3
"""
Seed Script para Darwin Semantic Memory
Popula o ChromaDB com conversas de teste para validar o sistema
"""

import sys
import os
from datetime import datetime
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "kec_unified_api"
sys.path.insert(0, str(backend_path))

from app.services.chroma_client import get_chroma_client, CHROMA_AVAILABLE
from app.services.semantic_memory import (
    get_semantic_memory_service,
    ConversationMetadata,
    Platform,
    Domain
)


def seed_sample_conversations():
    """Seed ChromaDB with sample conversations"""

    if not CHROMA_AVAILABLE:
        print("❌ ChromaDB not available")
        return False

    print("🌱 Seeding Darwin Semantic Memory...")

    # Get semantic memory service
    memory_service = get_semantic_memory_service()

    if not memory_service._initialized:
        print("❌ Semantic memory service not initialized")
        return False

    # Sample conversations
    samples = [
        {
            "id": "sample_001",
            "title": "Biomaterial Scaffolds Research",
            "content": "Research on biomaterial scaffolds with controlled porosity for tissue engineering. Discussion of pore size optimization and biocompatibility.",
            "domain": Domain.BIOMATERIALS,
            "tags": ["scaffolds", "tissue-engineering", "porosity"],
            "platform": Platform.CLAUDE_CODE
        },
        {
            "id": "sample_002",
            "title": "Neural Network Topology Analysis",
            "content": "Analysis of neural network small-world properties and connectivity patterns. Exploring applications in brain research.",
            "domain": Domain.NEUROSCIENCE,
            "tags": ["neural-networks", "topology", "small-world"],
            "platform": Platform.CHATGPT
        },
        {
            "id": "sample_003",
            "title": "Quantum Entanglement Overview",
            "content": "Overview of quantum entanglement phenomena and applications in quantum computing and cryptography.",
            "domain": Domain.QUANTUM,
            "tags": ["quantum", "entanglement", "computing"],
            "platform": Platform.OTHER
        },
        {
            "id": "67b82a77-531f-4bec-af66-41bdbba4f703",
            "title": "Integração Neurociência-Farmacologia: Modulação GABAérgica e Plasticidade Sináptica",
            "content": "Análise integrativa sobre mecanismos de modulação GABAérgica em contextos de neuroplasticidade dependente de atividade. Discussão sobre receptores GABA-A e GABA-B, suas subunidades estruturais (α1-6, β1-3, γ1-3, δ, ε, θ, π, ρ1-3) e implicações farmacológicas no controle de excitabilidade neuronal. Abordagem interseccional entre psicofarmacologia clínica, eletrofisiologia in vitro, modelagem computacional de dinâmica sináptica e aplicações terapêuticas em transtornos de ansiedade, epilepsia refratária e distúrbios do neurodesenvolvimento. Referências cruzadas: teoria da homeostase sináptica (Turrigiano), potenciação de longo prazo (LTP) e depressão de longo prazo (LTD), papel de interneurônios parvalbumina-positivos em circuitos inibitórios corticais.",
            "domain": Domain.NEUROSCIENCE,
            "tags": ["GABA", "neuroplasticidade", "farmacologia", "sinapse", "psiquiatria", "modelagem-computacional"],
            "platform": Platform.CLAUDE
        },
        {
            "id": "c1c856d9-ca89-4cd5-8494-2fb92a87e66d",
            "title": "Topological Analysis of 3D-Printed PCL-TCP Scaffolds",
            "content": "Computational study applying Discrete Ricci Curvature (Forman-Ricci) and Hodge-Spectral Entropy to characterize geometric complexity in polycaprolactone-tricalcium phosphate composite scaffolds. Quantitative metrics: pore interconnectivity (σ=0.78), small-world propensity (SWP=0.92), spectral dimension (d_H=2.41). Applications in osteochondral tissue regeneration with controlled anisotropy. Cross-references: KEC metrics framework, graph-based biomaterial design, additive manufacturing process optimization.",
            "domain": Domain.BIOMATERIALS,
            "tags": ["discrete-geometry", "scaffolds", "topology", "KEC-metrics", "3D-printing", "bone-regeneration"],
            "platform": Platform.CLAUDE_CODE
        }
    ]

    print(f"\n📝 Adding {len(samples)} sample conversations to ChromaDB...")

    for sample in samples:
        metadata = ConversationMetadata(
            conversation_id=sample["id"],
            title=sample["title"],
            platform=sample["platform"],
            domain=sample["domain"],
            tags=sample["tags"],
            message_count=1,
            user_id="system"
        )

        success, message = memory_service.save_conversation(
            conversation_id=sample["id"],
            content=sample["content"],
            metadata=metadata
        )

        if success:
            print(f"  ✅ {sample['id']}: {sample['title'][:50]}...")
        else:
            print(f"  ❌ {sample['id']}: {message}")

    # Verify
    print("\n🔍 Verifying ChromaDB contents...")
    chroma_client = get_chroma_client(host='localhost', port=8000)
    count = chroma_client.count('darwin_semantic_memory')
    print(f"  Total documents in darwin_semantic_memory: {count}")

    if count > 0:
        peek = chroma_client.peek('darwin_semantic_memory', limit=3)
        print(f"  Sample IDs: {peek.get('ids', [])}")

    return count > 0


if __name__ == "__main__":
    success = seed_sample_conversations()

    if success:
        print("\n✅ Seeding completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Seeding failed!")
        sys.exit(1)
