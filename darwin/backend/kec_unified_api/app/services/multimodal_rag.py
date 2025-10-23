"""
Multimodal RAG - RAG para Texto + Imagens (2025)

Processa documentos com imagens, tabelas, gráficos:
1. CLIP para embeddings visuais
2. OCR para extrair texto de imagens
3. Multimodal LLM para geração
4. Unified retrieval (texto + imagem)

Casos de uso:
- Papers científicos com figuras
- Documentos técnicos com diagramas
- Tabelas e gráficos
- Screenshots

Referências:
- CLIP (OpenAI, 2021)
- LLaVA (Microsoft, 2023)
- GPT-4V (OpenAI, 2023)
"""

import logging
import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
from pathlib import Path
import base64

logger = logging.getLogger(__name__)

# Optional dependencies
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class ModalityType(Enum):
    """Tipos de modalidade"""
    TEXT = "text"
    IMAGE = "image"
    TABLE = "table"
    DIAGRAM = "diagram"
    CHART = "chart"
    MIXED = "mixed"


@dataclass
class MultimodalDocument:
    """Documento multimodal"""
    id: str
    text_content: str = ""
    image_paths: List[str] = field(default_factory=list)
    image_embeddings: List[List[float]] = field(default_factory=list)
    text_embedding: Optional[List[float]] = None
    modality: ModalityType = ModalityType.TEXT
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class MultimodalRAGConfig:
    """Configuração do Multimodal RAG"""
    clip_model: str = "clip-ViT-B-32"
    text_model: str = "BAAI/bge-base-en-v1.5"
    enable_ocr: bool = True
    image_resize: Tuple[int, int] = (224, 224)
    max_images_per_doc: int = 10


class MultimodalRAG:
    """
    Multimodal RAG - RAG para texto + imagens.
    
    Features:
    - CLIP embeddings para imagens
    - Text embeddings para texto
    - OCR para extrair texto de imagens
    - Unified retrieval
    - Multimodal LLM support
    """
    
    def __init__(
        self,
        ollama_client: Any,
        text_embedding_function: Any,
        config: Optional[MultimodalRAGConfig] = None
    ):
        if not PIL_AVAILABLE:
            logger.warning("PIL not available. Install: pip install pillow")
        
        if not TESSERACT_AVAILABLE:
            logger.warning("pytesseract not available. Install: pip install pytesseract")
        
        self.ollama_client = ollama_client
        self.text_embedding_function = text_embedding_function
        self.config = config or MultimodalRAGConfig()
        
        # CLIP model for images
        self.clip_model = None
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                logger.info(f"Loading CLIP model: {self.config.clip_model}")
                self.clip_model = SentenceTransformer(self.config.clip_model)
                logger.info("✅ CLIP model loaded")
            except Exception as e:
                logger.error(f"Failed to load CLIP: {e}")
        
        # Document store
        self.documents: Dict[str, MultimodalDocument] = {}
        
        # Stats
        self.stats = {
            "total_documents": 0,
            "total_images": 0,
            "total_ocr_extractions": 0,
            "modality_distribution": {
                "text": 0,
                "image": 0,
                "mixed": 0
            }
        }
        
        logger.info("🎨 Multimodal RAG initialized")
    
    def _make_doc_id(self, content: str) -> str:
        """Generate document ID"""
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def _extract_text_from_image(self, image_path: str) -> str:
        """
        Extract text from image using OCR.
        """
        if not TESSERACT_AVAILABLE or not PIL_AVAILABLE:
            return ""
        
        if not self.config.enable_ocr:
            return ""
        
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image)
            
            logger.debug(f"OCR extracted {len(text)} chars from {image_path}")
            return text.strip()
            
        except Exception as e:
            logger.error(f"OCR failed for {image_path}: {e}")
            return ""
    
    def _embed_image(self, image_path: str) -> Optional[List[float]]:
        """
        Create CLIP embedding for image.
        """
        if not self.clip_model or not PIL_AVAILABLE:
            return None
        
        try:
            image = Image.open(image_path)
            
            # Resize if needed
            if image.size != self.config.image_resize:
                image = image.resize(self.config.image_resize)
            
            # Encode with CLIP
            embedding = self.clip_model.encode(image, convert_to_numpy=True)
            
            return embedding.tolist()
            
        except Exception as e:
            logger.error(f"Failed to embed image {image_path}: {e}")
            return None
    
    async def index_document(
        self,
        text_content: str,
        image_paths: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Index multimodal document.
        
        Args:
            text_content: Text content
            image_paths: List of image file paths
            metadata: Additional metadata
            
        Returns:
            Document ID
        """
        doc_id = self._make_doc_id(text_content + str(image_paths or []))
        
        if doc_id in self.documents:
            logger.debug(f"Document {doc_id} already indexed")
            return doc_id
        
        # Determine modality
        has_text = len(text_content.strip()) > 0
        has_images = image_paths and len(image_paths) > 0
        
        if has_text and has_images:
            modality = ModalityType.MIXED
        elif has_images:
            modality = ModalityType.IMAGE
        else:
            modality = ModalityType.TEXT
        
        # Process images
        image_embeddings = []
        ocr_texts = []
        
        if image_paths:
            for img_path in image_paths[:self.config.max_images_per_doc]:
                # Extract text from image (OCR)
                ocr_text = self._extract_text_from_image(img_path)
                if ocr_text:
                    ocr_texts.append(ocr_text)
                    self.stats["total_ocr_extractions"] += 1
                
                # Create image embedding (CLIP)
                img_emb = self._embed_image(img_path)
                if img_emb:
                    image_embeddings.append(img_emb)
        
        # Combine text: original + OCR
        combined_text = text_content
        if ocr_texts:
            combined_text += "\n\n[Extracted from images]\n" + "\n".join(ocr_texts)
        
        # Create text embedding
        text_embedding = None
        if combined_text.strip():
            text_embedding = self.text_embedding_function(combined_text)
        
        # Create document
        doc = MultimodalDocument(
            id=doc_id,
            text_content=combined_text,
            image_paths=image_paths or [],
            image_embeddings=image_embeddings,
            text_embedding=text_embedding,
            modality=modality,
            metadata=metadata or {}
        )
        
        self.documents[doc_id] = doc
        
        # Update stats
        self.stats["total_documents"] += 1
        self.stats["total_images"] += len(image_paths or [])
        self.stats["modality_distribution"][modality.value] += 1
        
        logger.info(f"Indexed multimodal doc {doc_id} ({modality.value}, {len(image_paths or [])} images)")
        
        return doc_id
    
    async def search(
        self,
        query: str,
        query_image: Optional[str] = None,
        top_k: int = 5,
        modality_filter: Optional[ModalityType] = None
    ) -> List[Dict[str, Any]]:
        """
        Search multimodal documents.
        
        Args:
            query: Text query
            query_image: Optional image path for visual search
            top_k: Number of results
            modality_filter: Filter by modality
            
        Returns:
            List of search results
        """
        if not self.documents:
            return []
        
        # Create query embeddings
        query_text_emb = self.text_embedding_function(query) if query else None
        query_img_emb = self._embed_image(query_image) if query_image else None
        
        # Score documents
        scores = []
        
        for doc_id, doc in self.documents.items():
            # Apply modality filter
            if modality_filter and doc.modality != modality_filter:
                continue
            
            score = 0.0
            
            # Text similarity
            if query_text_emb is not None and doc.text_embedding is not None:
                import numpy as np
                text_sim = np.dot(query_text_emb, doc.text_embedding) / (
                    np.linalg.norm(query_text_emb) * np.linalg.norm(doc.text_embedding)
                )
                score += text_sim * 0.7  # 70% weight for text
            
            # Image similarity
            if query_img_emb is not None and doc.image_embeddings:
                import numpy as np
                # Max similarity across all images in doc
                img_sims = [
                    np.dot(query_img_emb, img_emb) / (
                        np.linalg.norm(query_img_emb) * np.linalg.norm(img_emb)
                    )
                    for img_emb in doc.image_embeddings
                ]
                max_img_sim = max(img_sims) if img_sims else 0.0
                score += max_img_sim * 0.3  # 30% weight for images
            
            if score > 0:
                scores.append((doc_id, score))
        
        # Sort by score
        scores.sort(key=lambda x: x[1], reverse=True)
        
        # Return top-k
        results = []
        for doc_id, score in scores[:top_k]:
            doc = self.documents[doc_id]
            results.append({
                "id": doc_id,
                "content": doc.text_content,
                "images": doc.image_paths,
                "modality": doc.modality.value,
                "score": float(score),
                "metadata": doc.metadata
            })
        
        return results
    
    async def generate_with_multimodal(
        self,
        query: str,
        context_docs: List[Dict[str, Any]],
        max_tokens: int = 500
    ) -> str:
        """
        Generate answer using multimodal context.
        
        For docs with images, describes them in context.
        """
        # Build context
        context_parts = []
        
        for i, doc in enumerate(context_docs, 1):
            context_parts.append(f"[Document {i}]")
            context_parts.append(doc["content"])
            
            if doc.get("images"):
                context_parts.append(f"[Contains {len(doc['images'])} image(s)]")
        
        context = "\n\n".join(context_parts)
        
        # Generate answer
        prompt = f"""Answer the query using the following multimodal context.
Some documents contain images - their content has been extracted via OCR.

Query: {query}

Context:
{context}

Answer:"""
        
        try:
            answer = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=0.3
            )
            return answer.strip()
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return "Failed to generate answer."
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class MultimodalRAGLocal:
    """Wrapper for local usage"""
    
    def __init__(
        self,
        ollama_client: Any,
        embedding_function: Any,
        config: Optional[MultimodalRAGConfig] = None
    ):
        self.rag = MultimodalRAG(
            ollama_client=ollama_client,
            text_embedding_function=embedding_function,
            config=config
        )
    
    async def index(
        self,
        text: str,
        images: Optional[List[str]] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """Index document"""
        return await self.rag.index_document(text, images, metadata)
    
    async def query(
        self,
        query: str,
        query_image: Optional[str] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """Query with generation"""
        # Search
        results = await self.rag.search(query, query_image, top_k)
        
        # Generate
        answer = await self.rag.generate_with_multimodal(query, results)
        
        return {
            "answer": answer,
            "sources": results,
            "mode": "multimodal"
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get stats"""
        return self.rag.get_stats()



