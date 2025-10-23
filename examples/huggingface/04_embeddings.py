"""
Example 4: Embeddings and Similarity

Demonstrates:
- Generating embeddings
- Computing similarity
- Semantic search
- Clustering text
"""

import asyncio
import numpy as np


async def main():
    """Main example function"""
    print("=" * 70)
    print("Embeddings and Similarity Examples")
    print("=" * 70)
    
    try:
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings import EmbeddingsManager
        
        manager = EmbeddingsManager()
        
        # Example 1: Basic embedding
        print("\n1. Generate Embeddings:")
        print("-" * 70)
        texts = [
            "The cat sat on the mat",
            "A feline rested on the rug",
            "The dog played in the park"
        ]
        
        embeddings = await manager.embed(texts, normalize=True)
        print(f"Generated embeddings shape: {embeddings.shape}")
        print(f"Embedding dimension: {embeddings.shape[1]}")
        
        # Example 2: Compute similarities
        print("\n2. Semantic Similarity:")
        print("-" * 70)
        for i in range(len(texts)):
            for j in range(i+1, len(texts)):
                similarity = np.dot(embeddings[i], embeddings[j])
                print(f"'{texts[i][:30]}...' vs '{texts[j][:30]}...'")
                print(f"  Similarity: {similarity:.3f}")
        
        # Example 3: Direct similarity function
        print("\n3. Direct Similarity Computation:")
        print("-" * 70)
        text_a = "Machine learning is fascinating"
        text_b = "Artificial intelligence is interesting"
        
        similarity = await manager.similarity(text_a, text_b)
        print(f"Similarity: {similarity:.3f}")
        
        # Example 4: Find most similar
        print("\n4. Find Most Similar:")
        print("-" * 70)
        query = "Scientific research on AI"
        candidates = [
            "Artificial intelligence studies",
            "Cooking recipes for pasta",
            "Machine learning research papers"
        ]
        
        all_texts = [query] + candidates
        all_embeddings = await manager.embed(all_texts, normalize=True)
        
        query_emb = all_embeddings[0]
        candidate_embs = all_embeddings[1:]
        
        similarities = [np.dot(query_emb, cand_emb) for cand_emb in candidate_embs]
        best_idx = np.argmax(similarities)
        
        print(f"Query: {query}")
        print(f"Most similar: {candidates[best_idx]}")
        print(f"Similarity score: {similarities[best_idx]:.3f}")
        
        print("\n✓ Example completed!")
        
    except RuntimeError as e:
        print(f"Note: {e}")
        print("Install sentence-transformers: pip install sentence-transformers")


if __name__ == "__main__":
    asyncio.run(main())







