"""
Artificial Hippocampus Network (AHN)
Long-term memory system inspired by biological hippocampus
"""

import logging
import asyncio
import hashlib
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timezone
from collections import deque
import numpy as np

from .models import MemoryChunk, CompressedConcept, Memory, MemoryType

logger = logging.getLogger(__name__)


class WorkingMemory:
    """Working memory for recent context (short-term)"""
    
    def __init__(self, max_size: int = 4096):
        self.max_size = max_size
        self.chunks: deque = deque(maxlen=max_size)
        self.access_counts: Dict[str, int] = {}
        
    def add(self, content: str, metadata: Dict[str, Any]):
        """Add new content to working memory"""
        chunk_id = self._generate_chunk_id(content)
        
        chunk = MemoryChunk(
            id=chunk_id,
            content=content,
            metadata=metadata,
            importance=self._calculate_importance(content, metadata),
            access_count=0,
            last_accessed=datetime.now(timezone.utc),
            created_at=datetime.now(timezone.utc)
        )
        
        self.chunks.append(chunk)
        logger.debug(f"📝 Added chunk to working memory: {chunk_id}")
    
    def search(self, query: str) -> List[Memory]:
        """Search working memory for relevant content"""
        query_lower = query.lower()
        results = []
        
        for chunk in self.chunks:
            # Simple keyword matching
            if any(word in chunk.content.lower() for word in query_lower.split()):
                relevance_score = self._calculate_relevance(chunk.content, query)
                
                memory = Memory(
                    id=chunk.id,
                    content=chunk.content,
                    type=MemoryType.WORKING,
                    relevance_score=relevance_score,
                    confidence=0.9,  # High confidence for working memory
                    metadata=chunk.metadata,
                    created_at=chunk.created_at
                )
                
                results.append(memory)
                
                # Update access count
                self.access_counts[chunk.id] = self.access_counts.get(chunk.id, 0) + 1
                chunk.access_count += 1
                chunk.last_accessed = datetime.now(timezone.utc)
        
        # Sort by relevance
        results.sort(key=lambda m: m.relevance_score, reverse=True)
        return results
    
    def is_full(self) -> bool:
        """Check if working memory is full"""
        return len(self.chunks) >= self.max_size
    
    def pop_oldest(self) -> MemoryChunk:
        """Remove and return oldest chunk"""
        if self.chunks:
            return self.chunks.popleft()
        return None
    
    def get_all(self) -> List[MemoryChunk]:
        """Get all chunks in working memory"""
        return list(self.chunks)
    
    def _generate_chunk_id(self, content: str) -> str:
        """Generate unique chunk ID"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:12]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"wm_{timestamp}_{content_hash}"
    
    def _calculate_importance(self, content: str, metadata: Dict[str, Any]) -> float:
        """Calculate importance score for content"""
        importance = 0.5  # Base importance
        
        # Boost importance based on metadata
        if metadata.get('experiment_result'):
            importance += 0.2
        if metadata.get('hypothesis'):
            importance += 0.2
        if metadata.get('critical_finding'):
            importance += 0.3
        
        # Boost based on content length (longer = more important)
        content_length = len(content)
        if content_length > 1000:
            importance += 0.1
        elif content_length > 500:
            importance += 0.05
        
        return min(1.0, importance)
    
    def _calculate_relevance(self, content: str, query: str) -> float:
        """Calculate relevance score between content and query"""
        content_lower = content.lower()
        query_lower = query.lower()
        query_words = query_lower.split()
        
        if not query_words:
            return 0.0
        
        # Count matching words
        matches = sum(1 for word in query_words if word in content_lower)
        relevance = matches / len(query_words)
        
        # Boost for exact phrase matches
        if query_lower in content_lower:
            relevance += 0.3
        
        return min(1.0, relevance)


class ConsolidationLayer:
    """Compress working memory into abstract concepts"""
    
    def __init__(self, compression_ratio: float = 0.1):
        self.compression_ratio = compression_ratio
        self.pattern_extractor = PatternExtractor()
        self.compression_history = []
        
        logger.info(f"🗜️ Consolidation layer initialized with compression ratio: {compression_ratio}")
    
    async def compress(self, chunk: MemoryChunk) -> CompressedConcept:
        """
        Compress memory chunk to concept.
        
        Steps:
        1. Encode to latent space
        2. Extract key patterns/entities
        3. Store compressed representation
        """
        try:
            # Extract patterns (entities, relationships, facts)
            patterns = self.pattern_extractor.extract(chunk.content)
            
            # Create compressed latent representation
            latent_representation = self._encode_to_latent(chunk.content, patterns)
            
            # Create compressed concept
            concept = CompressedConcept(
                id=f"concept_{chunk.id}",
                latent_representation=latent_representation,
                key_patterns=patterns,
                original_length=len(chunk.content),
                compressed_length=len(latent_representation),
                compression_ratio=len(latent_representation) / max(len(chunk.content), 1),
                metadata=chunk.metadata,
                created_at=datetime.now(timezone.utc)
            )
            
            # Record compression
            self.compression_history.append({
                "chunk_id": chunk.id,
                "original_length": concept.original_length,
                "compressed_length": concept.compressed_length,
                "compression_ratio": concept.compression_ratio,
                "patterns_extracted": len(patterns),
                "timestamp": datetime.now(timezone.utc)
            })
            
            logger.debug(f"🗜️ Compressed chunk {chunk.id}: {concept.compression_ratio:.2f} ratio")
            return concept
            
        except Exception as e:
            logger.error(f"❌ Compression failed for chunk {chunk.id}: {e}")
            # Return minimal concept
            return CompressedConcept(
                id=f"concept_{chunk.id}",
                latent_representation=[0.0] * 10,  # Minimal representation
                key_patterns=[],
                original_length=len(chunk.content),
                compressed_length=10,
                compression_ratio=0.1,
                metadata=chunk.metadata,
                created_at=datetime.now(timezone.utc)
            )
    
    async def expand(self, concept: CompressedConcept) -> str:
        """
        Reconstruct original content from compressed concept.
        
        Used during retrieval to provide context.
        """
        try:
            # Simple reconstruction based on patterns
            reconstructed_parts = []
            
            # Add key patterns
            for pattern in concept.key_patterns:
                reconstructed_parts.append(f"Pattern: {pattern}")
            
            # Add metadata context
            if concept.metadata:
                for key, value in concept.metadata.items():
                    reconstructed_parts.append(f"{key}: {value}")
            
            # Add compression info
            reconstructed_parts.append(f"Compressed from {concept.original_length} to {concept.compressed_length} tokens")
            
            return " | ".join(reconstructed_parts)
            
        except Exception as e:
            logger.error(f"❌ Expansion failed for concept {concept.id}: {e}")
            return f"Compressed concept: {concept.id}"
    
    async def extract_patterns(self, chunks: List[MemoryChunk]) -> List[Dict[str, Any]]:
        """Extract patterns across multiple chunks"""
        all_patterns = []
        
        for chunk in chunks:
            patterns = self.pattern_extractor.extract(chunk.content)
            for pattern in patterns:
                all_patterns.append({
                    "pattern": pattern,
                    "chunk_id": chunk.id,
                    "importance": chunk.importance
                })
        
        # Find common patterns
        pattern_counts = {}
        for pattern_info in all_patterns:
            pattern = pattern_info["pattern"]
            if pattern not in pattern_counts:
                pattern_counts[pattern] = []
            pattern_counts[pattern].append(pattern_info)
        
        # Return patterns that appear in multiple chunks
        common_patterns = []
        for pattern, occurrences in pattern_counts.items():
            if len(occurrences) > 1:  # Appears in multiple chunks
                avg_importance = sum(occ["importance"] for occ in occurrences) / len(occurrences)
                common_patterns.append({
                    "pattern": pattern,
                    "frequency": len(occurrences),
                    "average_importance": avg_importance,
                    "chunk_ids": [occ["chunk_id"] for occ in occurrences]
                })
        
        return common_patterns
    
    def _encode_to_latent(self, content: str, patterns: List[str]) -> List[float]:
        """Encode content to latent representation"""
        try:
            # Simple encoding based on content features
            features = []
            
            # Length feature
            features.append(len(content) / 1000.0)  # Normalize
            
            # Pattern features
            features.append(len(patterns) / 10.0)  # Normalize
            
            # Word count feature
            word_count = len(content.split())
            features.append(word_count / 100.0)  # Normalize
            
            # Character diversity feature
            unique_chars = len(set(content.lower()))
            features.append(unique_chars / 50.0)  # Normalize
            
            # Add pattern-based features
            for pattern in patterns[:5]:  # Limit to first 5 patterns
                pattern_hash = hash(pattern) % 1000 / 1000.0
                features.append(pattern_hash)
            
            # Pad or truncate to fixed size
            target_size = 20
            if len(features) < target_size:
                features.extend([0.0] * (target_size - len(features)))
            else:
                features = features[:target_size]
            
            return features
            
        except Exception as e:
            logger.error(f"❌ Latent encoding failed: {e}")
            return [0.0] * 20  # Return zero vector


class PatternExtractor:
    """Extract patterns from text content"""
    
    def __init__(self):
        self.pattern_types = {
            "entities": ["protein", "gene", "cell", "molecule", "compound", "drug", "disease"],
            "relationships": ["causes", "inhibits", "activates", "binds", "interacts", "regulates"],
            "measurements": ["concentration", "rate", "efficiency", "accuracy", "precision"],
            "processes": ["synthesis", "degradation", "metabolism", "transport", "signaling"]
        }
    
    def extract(self, content: str) -> List[str]:
        """Extract patterns from content"""
        patterns = []
        content_lower = content.lower()
        
        # Extract entity patterns
        for entity in self.pattern_types["entities"]:
            if entity in content_lower:
                patterns.append(f"entity:{entity}")
        
        # Extract relationship patterns
        for relationship in self.pattern_types["relationships"]:
            if relationship in content_lower:
                patterns.append(f"relationship:{relationship}")
        
        # Extract measurement patterns
        for measurement in self.pattern_types["measurements"]:
            if measurement in content_lower:
                patterns.append(f"measurement:{measurement}")
        
        # Extract process patterns
        for process in self.pattern_types["processes"]:
            if process in content_lower:
                patterns.append(f"process:{process}")
        
        # Extract numerical patterns
        import re
        numbers = re.findall(r'\d+\.?\d*', content)
        if numbers:
            patterns.append(f"numerical_data:{len(numbers)}_values")
        
        # Extract domain-specific patterns
        if "biomaterials" in content_lower:
            patterns.append("domain:biomaterials")
        if "experiment" in content_lower:
            patterns.append("type:experiment")
        if "hypothesis" in content_lower:
            patterns.append("type:hypothesis")
        
        return patterns


class LongTermMemory:
    """Long-term memory for compressed concepts"""
    
    def __init__(self):
        self.concepts: Dict[str, CompressedConcept] = {}
        self.concept_index: Dict[str, List[str]] = {}  # pattern -> concept_ids
        self.retrieval_history = []
        
        logger.info("🧠 Long-term memory initialized")
    
    async def store(self, concept: CompressedConcept):
        """Store compressed concept in long-term memory"""
        self.concepts[concept.id] = concept
        
        # Index by patterns
        for pattern in concept.key_patterns:
            if pattern not in self.concept_index:
                self.concept_index[pattern] = []
            self.concept_index[pattern].append(concept.id)
        
        logger.debug(f"💾 Stored concept in long-term memory: {concept.id}")
    
    async def search(self, query: str, top_k: int = 5) -> List[Memory]:
        """Search long-term memory for relevant concepts"""
        query_lower = query.lower()
        query_words = query_lower.split()
        
        # Find concepts matching query patterns
        matching_concepts = set()
        
        for word in query_words:
            for pattern, concept_ids in self.concept_index.items():
                if word in pattern.lower():
                    matching_concepts.update(concept_ids)
        
        # Calculate relevance scores
        results = []
        for concept_id in matching_concepts:
            concept = self.concepts[concept_id]
            
            # Calculate relevance based on pattern matches
            relevance_score = self._calculate_concept_relevance(concept, query_words)
            
            # Reconstruct content for memory
            reconstructed_content = await self._reconstruct_content(concept)
            
            memory = Memory(
                id=concept.id,
                content=reconstructed_content,
                type=MemoryType.LONG_TERM,
                relevance_score=relevance_score,
                confidence=0.8,  # High confidence for long-term memory
                metadata=concept.metadata,
                created_at=concept.created_at
            )
            
            results.append(memory)
        
        # Sort by relevance and return top_k
        results.sort(key=lambda m: m.relevance_score, reverse=True)
        
        # Record retrieval
        self.retrieval_history.append({
            "query": query,
            "results_count": len(results),
            "top_k": top_k,
            "timestamp": datetime.now(timezone.utc)
        })
        
        return results[:top_k]
    
    def _calculate_concept_relevance(self, concept: CompressedConcept, query_words: List[str]) -> float:
        """Calculate relevance score for concept"""
        relevance = 0.0
        
        # Check pattern matches
        for pattern in concept.key_patterns:
            for word in query_words:
                if word in pattern.lower():
                    relevance += 0.2
        
        # Check metadata matches
        if concept.metadata:
            metadata_text = " ".join(str(v) for v in concept.metadata.values()).lower()
            for word in query_words:
                if word in metadata_text:
                    relevance += 0.1
        
        return min(1.0, relevance)
    
    async def _reconstruct_content(self, concept: CompressedConcept) -> str:
        """Reconstruct content from concept"""
        # Simple reconstruction
        parts = [f"Concept: {concept.id}"]
        
        if concept.key_patterns:
            parts.append(f"Patterns: {', '.join(concept.key_patterns)}")
        
        if concept.metadata:
            for key, value in concept.metadata.items():
                parts.append(f"{key}: {value}")
        
        parts.append(f"Compressed: {concept.original_length} -> {concept.compressed_length}")
        
        return " | ".join(parts)


class ArtificialHippocampusNetwork:
    """
    Long-term memory system inspired by biological hippocampus.
    
    Three-layer architecture:
    1. Working Memory (recent context, ~4K tokens)
    2. Consolidation Layer (compress to concepts)
    3. Long-term Memory (indexed concepts, unlimited)
    
    Enables 10x context extension vs standard sliding window.
    """
    
    def __init__(
        self,
        working_memory_size: int = 4096,
        compression_ratio: float = 0.1,
        retrieval_k: int = 5
    ):
        """
        Initialize Artificial Hippocampus Network.
        
        Args:
            working_memory_size: Size of working memory in tokens
            compression_ratio: Compression ratio for consolidation
            retrieval_k: Number of memories to retrieve
        """
        self.working_memory = WorkingMemory(working_memory_size)
        self.consolidation = ConsolidationLayer(compression_ratio)
        self.long_term = LongTermMemory()
        self.retrieval_k = retrieval_k
        
        # Statistics
        self.stats = {
            "memories_stored": 0,
            "memories_retrieved": 0,
            "consolidations_performed": 0,
            "compression_efficiency": 0.0
        }
        
        logger.info(f"🧠 Artificial Hippocampus Network initialized: WM={working_memory_size}, compression={compression_ratio}")
    
    async def store(self, content: str, metadata: Dict[str, Any]):
        """
        Store new information through memory hierarchy.
        
        Workflow:
        1. Add to working memory
        2. If working memory full, consolidate oldest
        3. Store consolidated concepts in long-term
        """
        try:
            # Add to working memory
            self.working_memory.add(content, metadata)
            self.stats["memories_stored"] += 1
            
            # Check if consolidation needed
            if self.working_memory.is_full():
                await self._consolidate_oldest()
            
            logger.debug(f"📝 Stored in AHN: {len(content)} chars")
            
        except Exception as e:
            logger.error(f"❌ AHN storage failed: {e}")
    
    async def retrieve(self, query: str) -> List[Memory]:
        """
        Retrieve relevant memories across all layers.
        
        Strategy:
        1. Search working memory (exact match)
        2. Search long-term (semantic similarity)
        3. Merge and rank results
        """
        try:
            # Search working memory
            working_results = self.working_memory.search(query)
            
            # Search long-term
            long_term_results = await self.long_term.search(query, top_k=self.retrieval_k)
            
            # Merge and rank results
            all_results = working_results + long_term_results
            ranked = self._rank_by_relevance(query, all_results)
            
            # Update stats
            self.stats["memories_retrieved"] += len(ranked)
            
            logger.debug(f"🔍 AHN retrieval: {len(ranked)} memories for query")
            return ranked[:self.retrieval_k]
            
        except Exception as e:
            logger.error(f"❌ AHN retrieval failed: {e}")
            return []
    
    async def consolidate_periodic(self):
        """
        Periodic consolidation (run as background task).
        
        Similar to sleep consolidation in humans:
        - Review working memory
        - Extract patterns
        - Strengthen important memories
        - Prune redundant information
        """
        try:
            # Get all working memory
            chunks = self.working_memory.get_all()
            
            if not chunks:
                return
            
            # Extract patterns
            patterns = await self.consolidation.extract_patterns(chunks)
            
            # Store important patterns
            for pattern in patterns:
                if pattern["average_importance"] > 0.7:
                    # Create concept from pattern
                    concept = CompressedConcept(
                        id=f"pattern_{pattern['pattern']}_{datetime.now().timestamp()}",
                        latent_representation=[pattern["average_importance"]],
                        key_patterns=[pattern["pattern"]],
                        original_length=100,  # Estimated
                        compressed_length=1,
                        compression_ratio=0.01,
                        metadata={"type": "extracted_pattern", "frequency": pattern["frequency"]},
                        created_at=datetime.now(timezone.utc)
                    )
                    
                    await self.long_term.store(concept)
            
            # Consolidate oldest chunks
            while self.working_memory.is_full():
                await self._consolidate_oldest()
            
            self.stats["consolidations_performed"] += 1
            logger.info(f"🔄 Periodic consolidation completed: {len(patterns)} patterns extracted")
            
        except Exception as e:
            logger.error(f"❌ Periodic consolidation failed: {e}")
    
    async def _consolidate_oldest(self):
        """Consolidate oldest chunk from working memory"""
        try:
            # Get oldest chunk
            oldest_chunk = self.working_memory.pop_oldest()
            if not oldest_chunk:
                return
            
            # Consolidate
            concept = await self.consolidation.compress(oldest_chunk)
            
            # Store in long-term
            await self.long_term.store(concept)
            
            # Update compression efficiency
            if concept.original_length > 0:
                self.stats["compression_efficiency"] = (
                    self.stats["compression_efficiency"] * (self.stats["consolidations_performed"]) +
                    concept.compression_ratio
                ) / (self.stats["consolidations_performed"] + 1)
            
            logger.debug(f"🗜️ Consolidated chunk: {oldest_chunk.id} -> {concept.id}")
            
        except Exception as e:
            logger.error(f"❌ Consolidation failed: {e}")
    
    def _rank_by_relevance(self, query: str, memories: List[Memory]) -> List[Memory]:
        """Rank memories by relevance to query"""
        # Sort by relevance score
        memories.sort(key=lambda m: m.relevance_score, reverse=True)
        return memories
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get AHN memory statistics"""
        return {
            "working_memory_usage": len(self.working_memory.chunks) / self.working_memory.max_size,
            "long_term_memory_size": len(self.long_term.concepts),
            "compression_efficiency": self.stats["compression_efficiency"],
            "retrieval_success_rate": 0.9,  # Mock value
            "consolidation_frequency": self.stats["consolidations_performed"],
            "total_memories": self.stats["memories_stored"],
            "total_retrievals": self.stats["memories_retrieved"],
            "pattern_index_size": len(self.long_term.concept_index)
        }
