#!/usr/bin/env python3
"""
Script para popular o Qdrant com dados de exemplo para o DARWIN RAG++
"""

import os
import sys
import json
from typing import List, Dict
import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

# Configuração
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
COLLECTION_NAME = "darwin_semantic_memory_v2"
VECTOR_SIZE = 768

def create_sample_data() -> List[Dict]:
    """Cria dados de exemplo sobre biomateriais"""
    return [
        {
            "id": 1,
            "content": "Biomaterials are materials designed to interact with biological systems for medical purposes. They can be natural or synthetic and are used in implants, drug delivery, and tissue engineering.",
            "source": "Introduction to Biomaterials",
            "metadata": {"category": "definition", "topic": "biomaterials"}
        },
        {
            "id": 2,
            "content": "Scaffolds in tissue engineering provide a three-dimensional structure that supports cell attachment, proliferation, and differentiation. The ideal scaffold is biocompatible, biodegradable, and has appropriate mechanical properties.",
            "source": "Tissue Engineering Fundamentals",
            "metadata": {"category": "scaffolds", "topic": "tissue_engineering"}
        },
        {
            "id": 3,
            "content": "Hydroxyapatite (HA) is a calcium phosphate ceramic widely used in bone tissue engineering due to its similarity to the mineral component of natural bone. It promotes osteoconduction and osseointegration.",
            "source": "Bone Biomaterials Review",
            "metadata": {"category": "materials", "topic": "bone_engineering"}
        },
        {
            "id": 4,
            "content": "Electrospinning is a technique used to produce nano- and micro-scale fibers for scaffold fabrication. The process uses an electric field to draw charged threads of polymer solutions or melts.",
            "source": "Manufacturing Techniques",
            "metadata": {"category": "fabrication", "topic": "electrospinning"}
        },
        {
            "id": 5,
            "content": "Biocompatibility is the ability of a material to perform with an appropriate host response in a specific application. Testing includes cytotoxicity, genotoxicity, and immunological response assessments.",
            "source": "Biocompatibility Standards",
            "metadata": {"category": "testing", "topic": "biocompatibility"}
        },
        {
            "id": 6,
            "content": "DARWIN (Data-driven Adaptive Research With Intelligent Networks) is an AI-powered platform for biomaterials research, integrating RAG (Retrieval-Augmented Generation) with scientific knowledge graphs.",
            "source": "DARWIN Platform Documentation",
            "metadata": {"category": "platform", "topic": "darwin"}
        },
        {
            "id": 7,
            "content": "Qdrant is a vector database optimized for similarity search and AI applications. It uses HNSW (Hierarchical Navigable Small World) algorithm for efficient nearest neighbor search.",
            "source": "Qdrant Technical Overview",
            "metadata": {"category": "technology", "topic": "vector_database"}
        },
        {
            "id": 8,
            "content": "Agentic RAG enhances traditional RAG by using LLM agents to dynamically plan retrieval strategies, decide when to query the vector database, and synthesize information from multiple sources.",
            "source": "Advanced RAG Techniques 2025",
            "metadata": {"category": "rag", "topic": "agentic_rag"}
        },
        {
            "id": 9,
            "content": "Graph RAG combines knowledge graphs with vector retrieval to capture relationships between entities. It enables multi-hop reasoning and better understanding of complex scientific concepts.",
            "source": "Graph RAG Architecture",
            "metadata": {"category": "rag", "topic": "graph_rag"}
        },
        {
            "id": 10,
            "content": "Collagen is the most abundant protein in mammals and a key component of the extracellular matrix. Type I collagen is commonly used in biomaterial scaffolds for its biocompatibility and biodegradability.",
            "source": "Natural Biomaterials",
            "metadata": {"category": "materials", "topic": "collagen"}
        }
    ]

def generate_mock_embedding(text: str, size: int = 768) -> List[float]:
    """
    Gera um embedding mock baseado no hash do texto.
    Em produção, use um modelo de embedding real (e.g., nomic-embed-text-v1.5)
    """
    # Usa o hash do texto como seed para gerar vetores consistentes
    seed = hash(text) % (2**32)
    np.random.seed(seed)
    
    # Gera vetor normalizado
    vector = np.random.randn(size)
    vector = vector / np.linalg.norm(vector)
    
    return vector.tolist()

def populate_qdrant():
    """Popula o Qdrant com dados de exemplo"""
    
    print(f"🔌 Conectando ao Qdrant em {QDRANT_HOST}:{QDRANT_PORT}...")
    
    try:
        client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        
        # Testa conexão
        collections = client.get_collections()
        print(f"✅ Conectado! Collections existentes: {len(collections.collections)}")
        
    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
        print("\n💡 Dica: Use port-forward se não conseguir conectar:")
        print("   kubectl port-forward -n darwin-rag svc/qdrant-service 6333:6333")
        return False
    
    # Verifica se collection existe
    print(f"\n📦 Verificando collection '{COLLECTION_NAME}'...")
    
    if client.collection_exists(COLLECTION_NAME):
        collection_info = client.get_collection(COLLECTION_NAME)
        vectors_count = collection_info.vectors_count if collection_info.vectors_count is not None else 0
        print(f"✅ Collection existe com {vectors_count} vetores")
        
        # Auto-recreate if empty
        if vectors_count == 0:
            print("🗑️  Collection vazia, recriando automaticamente...")
            client.recreate_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
            )
            print("✅ Collection recriada")
        else:
            # Ask user only if collection has data
            print(f"\n⚠️  A collection já existe com {vectors_count} vetores. Recriar?")
            response = input("Digite 'sim' para recriar ou Enter para adicionar aos dados existentes: ")
            
            if response.lower() in ['sim', 's', 'yes', 'y']:
                print("🗑️  Recriando collection...")
                client.recreate_collection(
                    collection_name=COLLECTION_NAME,
                    vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
                )
                print("✅ Collection recriada")
            else:
                print("➕ Adicionando aos dados existentes")
    else:
        print(f"📝 Criando collection '{COLLECTION_NAME}'...")
        client.recreate_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
        )
        print("✅ Collection criada")
    
    # Prepara dados
    print("\n📝 Preparando dados...")
    sample_data = create_sample_data()
    print(f"✅ {len(sample_data)} documentos preparados")
    
    # Gera embeddings
    print("\n🧮 Gerando embeddings...")
    points = []
    for item in sample_data:
        embedding = generate_mock_embedding(item["content"], VECTOR_SIZE)
        points.append(PointStruct(
            id=item["id"],
            vector=embedding,
            payload={
                "content": item["content"],
                "source": item["source"],
                "metadata": item["metadata"]
            }
        ))
    print(f"✅ {len(points)} embeddings gerados")
    
    # Upload para Qdrant
    print(f"\n📤 Uploading para Qdrant...")
    try:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"✅ {len(points)} vetores inseridos com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro no upload: {e}")
        return False
    
    # Verifica resultado
    print("\n🔍 Verificando resultado...")
    collection_info = client.get_collection(COLLECTION_NAME)
    print(f"✅ Collection agora tem {collection_info.vectors_count} vetores")
    
    # Teste de busca
    print("\n🧪 Testando busca...")
    try:
        # Busca por "biomaterials"
        test_query = "What are biomaterials?"
        test_embedding = generate_mock_embedding(test_query, VECTOR_SIZE)
        
        results = client.search(
            collection_name=COLLECTION_NAME,
            query_vector=test_embedding,
            limit=3
        )
        
        print(f"\n🔎 Resultados para '{test_query}':")
        for i, result in enumerate(results, 1):
            print(f"\n{i}. Score: {result.score:.4f}")
            print(f"   Content: {result.payload['content'][:100]}...")
            print(f"   Source: {result.payload['source']}")
        
    except Exception as e:
        print(f"⚠️  Erro no teste de busca: {e}")
    
    print("\n" + "="*70)
    print("✅ QDRANT POPULADO COM SUCESSO!")
    print("="*70)
    print(f"\n📊 Resumo:")
    print(f"  • Collection: {COLLECTION_NAME}")
    print(f"  • Vetores: {collection_info.vectors_count}")
    print(f"  • Dimensão: {VECTOR_SIZE}")
    print(f"  • Distance: COSINE")
    print(f"\n🌐 Teste via API:")
    print(f"  curl https://gpt.agourakis.med.br/rag-local/status")
    print(f"\n💡 Use o Custom GPT para testar queries!")
    
    return True

if __name__ == "__main__":
    success = populate_qdrant()
    sys.exit(0 if success else 1)

