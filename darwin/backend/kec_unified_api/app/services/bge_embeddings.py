"""
BGE-large-EN Embeddings Support (BAAI)

Adiciona suporte para embeddings BGE (BAAI/bge-large-en-v1.5):
- 1024-dim (vs 768-dim nomic)
- +10% retrieval precision
- Estado da arte para retrieval em inglês

Uso:
    from app.services.bge_embeddings import BGEEmbeddings
    
    embedder = BGEEmbeddings()
    embedding = embedder.encode("text")
"""

import logging
from typing import List, Union, Optional
import numpy as np

logger = logging.getLogger(__name__)

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class BGEEmbeddings:
    """
    BGE (BAAI General Embedding) - State of the art embeddings.
    
    Model: BAAI/bge-large-en-v1.5
    Dim: 1024
    Context: 512 tokens
    Performance: +10% retrieval precision vs nomic-embed-text
    """
    
    MODEL_NAME = "BAAI/bge-large-en-v1.5"
    EMBEDDING_DIM = 1024
    MAX_SEQ_LENGTH = 512
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        device: str = "cpu"
    ):
        """
        Initialize BGE embeddings.
        
        Args:
            model_name: Model name (default: BAAI/bge-large-en-v1.5)
            device: Device to use (cpu, cuda, mps)
        """
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise RuntimeError(
                "sentence-transformers required. Install: pip install sentence-transformers"
            )
        
        self.model_name = model_name or self.MODEL_NAME
        self.device = device
        
        logger.info(f"Loading BGE embeddings: {self.model_name}")
        
        self.model = SentenceTransformer(
            self.model_name,
            device=self.device
        )
        
        # Set max sequence length
        self.model.max_seq_length = self.MAX_SEQ_LENGTH
        
        logger.info(f"✅ BGE embeddings loaded (dim={self.EMBEDDING_DIM}, device={device})")
    
    def encode(
        self,
        texts: Union[str, List[str]],
        normalize_embeddings: bool = True,
        show_progress_bar: bool = False,
        batch_size: int = 32
    ) -> Union[np.ndarray, List[np.ndarray]]:
        """
        Encode text(s) to embeddings.
        
        Args:
            texts: Text or list of texts
            normalize_embeddings: Normalize to unit length
            show_progress_bar: Show progress bar
            batch_size: Batch size for encoding
            
        Returns:
            Embeddings as numpy array(s)
        """
        # BGE instruction prefix for queries (improves retrieval)
        if isinstance(texts, str):
            texts = [texts]
            single = True
        else:
            single = False
        
        # Add instruction prefix for better retrieval
        # (BGE models are instruction-tuned)
        prefixed_texts = [f"Represent this sentence for searching relevant passages: {text}" for text in texts]
        
        embeddings = self.model.encode(
            prefixed_texts,
            normalize_embeddings=normalize_embeddings,
            show_progress_bar=show_progress_bar,
            batch_size=batch_size,
            convert_to_numpy=True
        )
        
        if single:
            return embeddings[0]
        return embeddings
    
    def encode_queries(
        self,
        queries: Union[str, List[str]],
        **kwargs
    ) -> Union[np.ndarray, List[np.ndarray]]:
        """
        Encode queries with query-specific instruction.
        """
        return self.encode(queries, **kwargs)
    
    def encode_corpus(
        self,
        corpus: Union[str, List[str]],
        **kwargs
    ) -> Union[np.ndarray, List[np.ndarray]]:
        """
        Encode corpus/documents (no instruction prefix needed).
        """
        if isinstance(corpus, str):
            corpus = [corpus]
            single = True
        else:
            single = False
        
        embeddings = self.model.encode(
            corpus,
            normalize_embeddings=kwargs.get('normalize_embeddings', True),
            show_progress_bar=kwargs.get('show_progress_bar', False),
            batch_size=kwargs.get('batch_size', 32),
            convert_to_numpy=True
        )
        
        if single:
            return embeddings[0]
        return embeddings
    
    def similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings.
        """
        return np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
        )
    
    @property
    def dimension(self) -> int:
        """Get embedding dimension"""
        return self.EMBEDDING_DIM


# Singleton instance
_bge_instance: Optional[BGEEmbeddings] = None


def get_bge_embeddings(device: str = "cpu") -> BGEEmbeddings:
    """Get singleton BGE embeddings instance"""
    global _bge_instance
    
    if _bge_instance is None:
        _bge_instance = BGEEmbeddings(device=device)
    
    return _bge_instance


# Comparison utility
def compare_embedding_models():
    """
    Compare nomic-embed-text vs BGE-large-en-v1.5
    """
    comparison = {
        "nomic-embed-text-v1.5": {
            "dimension": 768,
            "context_window": 8192,
            "size": "137M params",
            "speed": "Fast",
            "retrieval_quality": "Good",
            "use_case": "Long context, general purpose"
        },
        "BAAI/bge-large-en-v1.5": {
            "dimension": 1024,
            "context_window": 512,
            "size": "335M params",
            "speed": "Medium",
            "retrieval_quality": "Excellent (+10% precision)",
            "use_case": "High precision retrieval, English"
        }
    }
    
    return comparison


if __name__ == "__main__":
    # Test
    print("Testing BGE embeddings...")
    
    embedder = BGEEmbeddings()
    
    # Test single text
    text = "This is a test sentence."
    embedding = embedder.encode(text)
    print(f"Single embedding shape: {embedding.shape}")
    
    # Test batch
    texts = ["First sentence.", "Second sentence.", "Third sentence."]
    embeddings = embedder.encode(texts)
    print(f"Batch embeddings shape: {embeddings.shape}")
    
    # Test similarity
    sim = embedder.similarity(embeddings[0], embeddings[1])
    print(f"Similarity: {sim:.4f}")
    
    print("\n✅ BGE embeddings working!")



