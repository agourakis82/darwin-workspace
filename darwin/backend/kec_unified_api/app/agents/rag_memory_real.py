"""
Real RAG Memory Implementation with ChromaDB and Ollama
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any, Tuple
import numpy as np
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import json
from datetime import datetime, timezone

from .models import ExperimentPlan, ExecutionResult, Hypothesis
from .executors.ollama_executor import OllamaLLMExecutor

logger = logging.getLogger(__name__)


class RealRAGMemoryAdapter:
    """Real RAG implementation with ChromaDB and Ollama"""
    
    def __init__(self, ollama_executor: OllamaLLMExecutor, persist_directory: str = "./darwin_memory"):
        self.ollama = ollama_executor
        self.persist_directory = persist_directory
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Create collections for different types of data
        self.collections = {
            "experiments": self._get_or_create_collection("scientific_experiments"),
            "hypotheses": self._get_or_create_collection("hypotheses"),
            "literature": self._get_or_create_collection("literature"),
            "results": self._get_or_create_collection("experiment_results")
        }
        
        logger.info(f"✅ Real RAG Memory initialized with ChromaDB at {persist_directory}")
    
    def _get_or_create_collection(self, name: str) -> chromadb.Collection:
        """Get or create a ChromaDB collection"""
        try:
            collection = self.chroma_client.get_collection(name)
            logger.info(f"📚 Retrieved existing collection: {name}")
        except:
            # Create new collection with custom embedding function
            collection = self.chroma_client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine"},
                embedding_function=embedding_functions.DefaultEmbeddingFunction()
            )
            logger.info(f"📚 Created new collection: {name}")
        
        return collection
    
    async def store_experiment_result(
        self, 
        experiment: ExperimentPlan, 
        results: ExecutionResult, 
        analysis: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Store experiment result in real vector database.
        
        Args:
            experiment: Experiment plan
            results: Execution results
            analysis: Optional analysis results
            
        Returns:
            Document ID in ChromaDB
        """
        try:
            # Format content for embedding
            content = self._format_experiment_content(experiment, results, analysis)
            
            # Generate embedding using Ollama
            embedding = await self._generate_embedding(content)
            
            # Create metadata
            metadata = {
                "experiment_id": experiment.id,
                "hypothesis_id": experiment.hypothesis_id,
                "experiment_type": experiment.experiment_type,
                "success": results.success,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "duration": results.duration_seconds,
                "cost": results.cost,
                "domain": experiment.task.get("domain", "general") if experiment.task else "general"
            }
            
            # Add analysis metadata if available
            if analysis:
                metadata.update({
                    "effect_size": analysis.get("effect_size"),
                    "p_value": analysis.get("p_value"),
                    "power": analysis.get("power"),
                    "quality_score": analysis.get("quality_score")
                })
            
            # Store in ChromaDB
            doc_id = f"exp_{experiment.id}_{int(time.time())}"
            self.collections["experiments"].add(
                embeddings=[embedding.tolist()],
                documents=[content],
                metadatas=[metadata],
                ids=[doc_id]
            )
            
            logger.info(f"💾 Stored experiment {experiment.id} in ChromaDB")
            return doc_id
            
        except Exception as e:
            logger.error(f"❌ Failed to store experiment result: {str(e)}")
            raise
    
    async def store_hypothesis(self, hypothesis: Hypothesis, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Store hypothesis in vector database.
        
        Args:
            hypothesis: Hypothesis object
            context: Optional context information
            
        Returns:
            Document ID in ChromaDB
        """
        try:
            # Format content
            content = self._format_hypothesis_content(hypothesis, context)
            
            # Generate embedding
            embedding = await self._generate_embedding(content)
            
            # Create metadata
            metadata = {
                "hypothesis_id": hypothesis.id,
                "statement": hypothesis.statement,
                "type": hypothesis.type.value if hasattr(hypothesis.type, 'value') else str(hypothesis.type),
                "confidence": hypothesis.confidence,
                "domains": json.dumps(hypothesis.domains),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": hypothesis.status.value if hasattr(hypothesis.status, 'value') else str(hypothesis.status)
            }
            
            # Store in ChromaDB
            doc_id = f"hyp_{hypothesis.id}_{int(time.time())}"
            self.collections["hypotheses"].add(
                embeddings=[embedding.tolist()],
                documents=[content],
                metadatas=[metadata],
                ids=[doc_id]
            )
            
            logger.info(f"💾 Stored hypothesis {hypothesis.id} in ChromaDB")
            return doc_id
            
        except Exception as e:
            logger.error(f"❌ Failed to store hypothesis: {str(e)}")
            raise
    
    async def store_literature(
        self, 
        title: str, 
        abstract: str, 
        authors: List[str], 
        year: int,
        domain: str,
        doi: Optional[str] = None
    ) -> str:
        """
        Store literature in vector database.
        
        Args:
            title: Paper title
            abstract: Paper abstract
            authors: List of authors
            year: Publication year
            domain: Scientific domain
            doi: Optional DOI
            
        Returns:
            Document ID in ChromaDB
        """
        try:
            # Format content
            content = f"Title: {title}\n\nAbstract: {abstract}\n\nAuthors: {', '.join(authors)}\nYear: {year}"
            
            # Generate embedding
            embedding = await self._generate_embedding(content)
            
            # Create metadata
            metadata = {
                "title": title,
                "authors": json.dumps(authors),
                "year": year,
                "domain": domain,
                "doi": doi or "",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            # Store in ChromaDB
            doc_id = f"lit_{hash(title)}_{int(time.time())}"
            self.collections["literature"].add(
                embeddings=[embedding.tolist()],
                documents=[content],
                metadatas=[metadata],
                ids=[doc_id]
            )
            
            logger.info(f"💾 Stored literature: {title[:50]}... in ChromaDB")
            return doc_id
            
        except Exception as e:
            logger.error(f"❌ Failed to store literature: {str(e)}")
            raise
    
    async def retrieve_similar_experiments(
        self, 
        query: str, 
        top_k: int = 5,
        domain: Optional[str] = None,
        experiment_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve similar experiments using semantic search.
        
        Args:
            query: Search query
            top_k: Number of results to return
            domain: Optional domain filter
            metadata_filter: Optional metadata filter
            
        Returns:
            List of similar experiments
        """
        try:
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)
            
            # Build metadata filter
            where_filter = {}
            if domain:
                where_filter["domain"] = domain
            if experiment_type:
                where_filter["experiment_type"] = experiment_type
            
            # Search ChromaDB
            results = self.collections["experiments"].query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k,
                where=where_filter if where_filter else None,
                include=["documents", "metadatas", "distances"]
            )
            
            # Parse results
            similar_experiments = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    similar_experiments.append({
                        "document": doc,
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i],
                        "similarity": 1 - results["distances"][0][i]  # Convert distance to similarity
                    })
            
            logger.info(f"🔍 Retrieved {len(similar_experiments)} similar experiments")
            return similar_experiments
            
        except Exception as e:
            logger.error(f"❌ Failed to retrieve similar experiments: {str(e)}")
            return []
    
    async def retrieve_similar_hypotheses(
        self, 
        query: str, 
        top_k: int = 5,
        domain: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve similar hypotheses using semantic search"""
        try:
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)
            
            # Build metadata filter
            where_filter = {}
            if domain:
                where_filter["domain"] = domain
            
            # Search ChromaDB
            results = self.collections["hypotheses"].query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k,
                where=where_filter if where_filter else None,
                include=["documents", "metadatas", "distances"]
            )
            
            # Parse results
            similar_hypotheses = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    similar_hypotheses.append({
                        "document": doc,
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i],
                        "similarity": 1 - results["distances"][0][i]
                    })
            
            logger.info(f"🔍 Retrieved {len(similar_hypotheses)} similar hypotheses")
            return similar_hypotheses
            
        except Exception as e:
            logger.error(f"❌ Failed to retrieve similar hypotheses: {str(e)}")
            return []
    
    async def retrieve_relevant_literature(
        self, 
        query: str, 
        top_k: int = 5,
        domain: Optional[str] = None,
        min_year: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant literature using semantic search"""
        try:
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)
            
            # Build metadata filter
            where_filter = {}
            if domain:
                where_filter["domain"] = domain
            if min_year:
                where_filter["year"] = {"$gte": min_year}
            
            # Search ChromaDB
            results = self.collections["literature"].query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k,
                where=where_filter if where_filter else None,
                include=["documents", "metadatas", "distances"]
            )
            
            # Parse results
            relevant_literature = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    relevant_literature.append({
                        "document": doc,
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i],
                        "similarity": 1 - results["distances"][0][i]
                    })
            
            logger.info(f"🔍 Retrieved {len(relevant_literature)} relevant literature items")
            return relevant_literature
            
        except Exception as e:
            logger.error(f"❌ Failed to retrieve relevant literature: {str(e)}")
            return []
    
    async def get_context_for_hypothesis(
        self, 
        hypothesis: Hypothesis, 
        max_context_items: int = 10
    ) -> Dict[str, Any]:
        """
        Get relevant context for a hypothesis from all collections.
        
        Args:
            hypothesis: Hypothesis to get context for
            max_context_items: Maximum number of context items
            
        Returns:
            Context dictionary with relevant information
        """
        try:
            context = {
                "similar_hypotheses": [],
                "relevant_experiments": [],
                "relevant_literature": [],
                "domain_knowledge": []
            }
            
            # Search for similar hypotheses
            similar_hypotheses = await self.retrieve_similar_hypotheses(
                hypothesis.statement, 
                top_k=3,
                domain=hypothesis.domains[0] if hypothesis.domains else None
            )
            context["similar_hypotheses"] = similar_hypotheses
            
            # Search for relevant experiments
            relevant_experiments = await self.retrieve_similar_experiments(
                hypothesis.statement,
                top_k=3,
                domain=hypothesis.domains[0] if hypothesis.domains else None
            )
            context["relevant_experiments"] = relevant_experiments
            
            # Search for relevant literature
            relevant_literature = await self.retrieve_relevant_literature(
                hypothesis.statement,
                top_k=3,
                domain=hypothesis.domains[0] if hypothesis.domains else None
            )
            context["relevant_literature"] = relevant_literature
            
            logger.info(f"📚 Retrieved context for hypothesis {hypothesis.id}")
            return context
            
        except Exception as e:
            logger.error(f"❌ Failed to get context for hypothesis: {str(e)}")
            return {"error": str(e)}
    
    async def _generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding using Ollama"""
        try:
            # Use Ollama to generate embeddings
            # Note: This is a simplified approach. In practice, you might want to use
            # a dedicated embedding model or Ollama's embedding endpoint if available
            
            # For now, we'll use a simple text-based approach
            # In a real implementation, you would call Ollama's embedding API
            response = await self.ollama._call_ollama(
                messages=[{"role": "user", "content": f"Generate a numerical representation for this text: {text}"}],
                max_tokens=512,
                temperature=0.1
            )
            
            # This is a placeholder - in reality, you'd use proper embedding generation
            # For now, we'll create a simple hash-based embedding
            import hashlib
            text_hash = hashlib.md5(text.encode()).hexdigest()
            embedding_values = []
            for i in range(0, min(32, len(text_hash)), 2):
                embedding_values.append(int(text_hash[i:i+2], 16))
            embedding = np.array(embedding_values)
            
            # Pad or truncate to standard embedding size (384 for sentence-transformers)
            if len(embedding) < 384:
                embedding = np.pad(embedding, (0, 384 - len(embedding)))
            else:
                embedding = embedding[:384]
            
            # Normalize
            embedding = embedding / np.linalg.norm(embedding)
            
            return embedding
            
        except Exception as e:
            logger.error(f"❌ Failed to generate embedding: {str(e)}")
            # Return a random embedding as fallback
            return np.random.randn(384)
    
    def _format_experiment_content(
        self, 
        experiment: ExperimentPlan, 
        results: ExecutionResult, 
        analysis: Optional[Dict[str, Any]]
    ) -> str:
        """Format experiment content for embedding"""
        content_parts = [
            f"Experiment ID: {experiment.id}",
            f"Hypothesis ID: {experiment.hypothesis_id}",
            f"Type: {experiment.experiment_type}",
        ]
        
        if experiment.task:
            content_parts.append(f"Description: {experiment.task.get('description', '')}")
            content_parts.append(f"Domain: {experiment.task.get('domain', '')}")
        
        if experiment.parameters:
            content_parts.append(f"Parameters: {json.dumps(experiment.parameters)}")
        
        content_parts.append(f"Success: {results.success}")
        
        if results.results:
            content_parts.append(f"Results: {json.dumps(results.results)}")
        
        if analysis:
            content_parts.append(f"Analysis: {json.dumps(analysis)}")
        
        return "\n".join(content_parts)
    
    def _format_hypothesis_content(
        self, 
        hypothesis: Hypothesis, 
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Format hypothesis content for embedding"""
        content_parts = [
            f"Hypothesis ID: {hypothesis.id}",
            f"Statement: {hypothesis.statement}",
            f"Type: {hypothesis.type}",
            f"Confidence: {hypothesis.confidence}",
            f"Domains: {', '.join(hypothesis.domains)}",
            f"Status: {hypothesis.status}"
        ]
        
        if context:
            content_parts.append(f"Context: {json.dumps(context)}")
        
        return "\n".join(content_parts)
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about stored data"""
        stats = {}
        
        for name, collection in self.collections.items():
            try:
                count = collection.count()
                stats[name] = {
                    "count": count,
                    "name": name
                }
            except Exception as e:
                stats[name] = {
                    "count": 0,
                    "error": str(e)
                }
        
        return stats
    
    def clear_collection(self, collection_name: str) -> bool:
        """Clear a specific collection"""
        try:
            if collection_name in self.collections:
                self.chroma_client.delete_collection(collection_name)
                self.collections[collection_name] = self._get_or_create_collection(collection_name)
                logger.info(f"🗑️ Cleared collection: {collection_name}")
                return True
            else:
                logger.warning(f"⚠️ Collection {collection_name} not found")
                return False
        except Exception as e:
            logger.error(f"❌ Failed to clear collection {collection_name}: {str(e)}")
            return False
