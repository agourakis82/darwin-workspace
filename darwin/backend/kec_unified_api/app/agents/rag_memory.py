"""
RAG++ Memory Adapter for Scientific Agents
Bridge between Scientific Agent and RAG++ system for experiment storage and retrieval
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
import json

from .models import ExperimentPlan, ExecutionResult, CriticReport, Hypothesis

logger = logging.getLogger(__name__)


class RAGMemoryAdapter:
    """
    Bridge between Scientific Agent and RAG++ system.
    
    Provides seamless integration with existing RAG++ infrastructure
    for storing and retrieving experiment results and scientific knowledge.
    """
    
    def __init__(self, rag_engine=None):
        """
        Initialize RAG++ Memory Adapter.
        
        Args:
            rag_engine: RAG++ engine instance (optional, will create if not provided)
        """
        self.rag = rag_engine
        self.experiment_index: Dict[str, str] = {}  # experiment_id -> document_id
        self.hypothesis_index: Dict[str, List[str]] = {}  # hypothesis_id -> document_ids
        
        # Initialize RAG engine if not provided
        if self.rag is None:
            self.rag = self._create_rag_engine()
        
        logger.info("🔗 RAG++ Memory Adapter initialized")
    
    def _create_rag_engine(self):
        """Create RAG++ engine instance"""
        try:
            from ..services.hf_rag_engine import LocalHFRagEngine
            return LocalHFRagEngine()
        except ImportError:
            logger.warning("⚠️ LocalHFRagEngine not available, using mock RAG engine")
            return MockRAGEngine()
    
    async def store_experiment_result(
        self,
        experiment: ExperimentPlan,
        results: ExecutionResult,
        analysis: CriticReport
    ) -> str:
        """
        Store experiment in RAG++ with rich metadata.
        
        Args:
            experiment: Experiment plan
            results: Execution results
            analysis: Critic analysis
            
        Returns:
            Document ID in RAG++ system
        """
        # Format experiment data for RAG++
        document_content = self._format_experiment(experiment, results, analysis)
        
        # Create document with metadata
        document = {
            "content": document_content,
            "metadata": {
                "experiment_id": experiment.id,
                "hypothesis_id": experiment.hypothesis_id,
                "experiment_type": experiment.experiment_type,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "success": results.success,
                "duration_seconds": results.duration_seconds,
                "cost": results.cost,
                "quality_score": analysis.quality_score,
                "reproducibility_score": analysis.reproducibility_score,
                "novelty_score": analysis.novelty_score,
                "tags": [
                    f"experiment_{experiment.experiment_type}",
                    f"hypothesis_{experiment.hypothesis_id}",
                    f"success_{results.success}",
                    f"quality_{analysis.quality_score:.2f}"
                ]
            }
        }
        
        # Store in RAG++
        try:
            if hasattr(self.rag, 'add_document'):
                doc_id = await self.rag.add_document(document)
            else:
                # Mock implementation
                doc_id = f"exp_{experiment.id}_{datetime.now().timestamp()}"
                self.rag.documents[doc_id] = document
            
            # Update indices
            self.experiment_index[experiment.id] = doc_id
            if experiment.hypothesis_id not in self.hypothesis_index:
                self.hypothesis_index[experiment.hypothesis_id] = []
            self.hypothesis_index[experiment.hypothesis_id].append(doc_id)
            
            logger.info(f"📚 Stored experiment {experiment.id} in RAG++ (doc_id: {doc_id})")
            return doc_id
            
        except Exception as e:
            logger.error(f"❌ Failed to store experiment in RAG++: {e}")
            return None
    
    def _format_experiment(
        self,
        experiment: ExperimentPlan,
        results: ExecutionResult,
        analysis: CriticReport
    ) -> str:
        """
        Format experiment data for RAG++ storage.
        
        Args:
            experiment: Experiment plan
            results: Execution results
            analysis: Critic analysis
            
        Returns:
            Formatted document content
        """
        content_parts = [
            f"# Experiment: {experiment.id}",
            f"**Hypothesis ID**: {experiment.hypothesis_id}",
            f"**Type**: {experiment.experiment_type}",
            f"**Executor**: {experiment.executor_type}",
            "",
            "## Task Definition",
            f"```json\n{json.dumps(experiment.task, indent=2)}\n```",
            "",
            "## Parameters",
            f"```json\n{json.dumps(experiment.parameters, indent=2)}\n```",
            "",
            "## Results",
            f"**Success**: {results.success}",
            f"**Duration**: {results.duration_seconds:.2f} seconds",
            f"**Cost**: {results.cost:.2f}",
            "",
            "### Metrics",
            f"```json\n{json.dumps(results.metrics, indent=2)}\n```",
            "",
            "### Raw Results",
            f"```json\n{json.dumps(results.results, indent=2)}\n```",
            "",
            "## Analysis",
            f"**Quality Score**: {analysis.quality_score:.3f}",
            f"**Reproducibility Score**: {analysis.reproducibility_score:.3f}",
            f"**Novelty Score**: {analysis.novelty_score:.3f}",
            "",
            "### Detected Biases",
            for bias in analysis.biases:
                f"- {bias.get('type', 'Unknown')}: {bias.get('description', 'No description')}",
            "",
            "### Suggestions",
            for suggestion in analysis.suggestions:
                f"- {suggestion}",
            "",
            "### Power Analysis",
            f"```json\n{json.dumps(analysis.power_analysis, indent=2)}\n```",
            "",
            "## Artifacts",
            for artifact_type, artifact_path in results.artifacts.items():
                f"- **{artifact_type}**: {artifact_path}",
            "",
            f"**Timestamp**: {results.executed_at.isoformat()}",
            f"**Error**: {results.error_message or 'None'}"
        ]
        
        return "\n".join(content_parts)
    
    async def retrieve_similar_experiments(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve similar past experiments using RAG++.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filters: Additional filters (experiment_type, success, etc.)
            
        Returns:
            List of similar experiments
        """
        try:
            if hasattr(self.rag, 'hybrid_search'):
                # Use hybrid search if available
                results = await self.rag.hybrid_search(query, top_k=top_k)
            elif hasattr(self.rag, 'search'):
                # Use basic search
                results = await self.rag.search(query, top_k=top_k)
            else:
                # Mock search
                results = self._mock_search(query, top_k)
            
            # Apply additional filters
            if filters:
                results = self._apply_filters(results, filters)
            
            # Convert to experiment format
            experiments = []
            for result in results:
                if isinstance(result, dict):
                    experiment_data = self._extract_experiment_data(result)
                    if experiment_data:
                        experiments.append(experiment_data)
            
            logger.info(f"🔍 Retrieved {len(experiments)} similar experiments for query: {query}")
            return experiments
            
        except Exception as e:
            logger.error(f"❌ Failed to retrieve similar experiments: {e}")
            return []
    
    def _apply_filters(self, results: List[Dict], filters: Dict[str, Any]) -> List[Dict]:
        """Apply additional filters to search results"""
        filtered_results = []
        
        for result in results:
            metadata = result.get('metadata', {})
            
            # Check experiment type filter
            if 'experiment_type' in filters:
                if metadata.get('experiment_type') != filters['experiment_type']:
                    continue
            
            # Check success filter
            if 'success' in filters:
                if metadata.get('success') != filters['success']:
                    continue
            
            # Check quality score filter
            if 'min_quality_score' in filters:
                if metadata.get('quality_score', 0) < filters['min_quality_score']:
                    continue
            
            # Check hypothesis ID filter
            if 'hypothesis_id' in filters:
                if metadata.get('hypothesis_id') != filters['hypothesis_id']:
                    continue
            
            filtered_results.append(result)
        
        return filtered_results
    
    def _extract_experiment_data(self, result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract experiment data from RAG++ result"""
        try:
            metadata = result.get('metadata', {})
            content = result.get('content', '')
            
            return {
                'experiment_id': metadata.get('experiment_id'),
                'hypothesis_id': metadata.get('hypothesis_id'),
                'experiment_type': metadata.get('experiment_type'),
                'success': metadata.get('success'),
                'quality_score': metadata.get('quality_score'),
                'reproducibility_score': metadata.get('reproducibility_score'),
                'novelty_score': metadata.get('novelty_score'),
                'duration_seconds': metadata.get('duration_seconds'),
                'cost': metadata.get('cost'),
                'timestamp': metadata.get('timestamp'),
                'content': content,
                'similarity_score': result.get('score', 0.0)
            }
        except Exception as e:
            logger.warning(f"⚠️ Failed to extract experiment data: {e}")
            return None
    
    async def store_hypothesis_context(
        self,
        hypothesis: Hypothesis,
        context: Dict[str, Any]
    ) -> str:
        """
        Store hypothesis context and background information.
        
        Args:
            hypothesis: Hypothesis to store
            context: Additional context information
            
        Returns:
            Document ID
        """
        content_parts = [
            f"# Hypothesis: {hypothesis.id}",
            f"**Statement**: {hypothesis.statement}",
            f"**Type**: {hypothesis.type}",
            f"**Domains**: {', '.join(hypothesis.domains)}",
            f"**Novelty Level**: {hypothesis.novelty_level}",
            f"**Feasibility Level**: {hypothesis.feasibility_level}",
            f"**Confidence**: {hypothesis.confidence:.3f}",
            "",
            "## Evidence",
            for evidence_type, evidence_value in hypothesis.evidence.items():
                f"- **{evidence_type}**: {evidence_value:.3f}",
            "",
            "## Context",
            f"```json\n{json.dumps(context, indent=2)}\n```",
            "",
            f"**Created**: {hypothesis.created_at.isoformat()}",
            f"**Updated**: {hypothesis.updated_at.isoformat()}"
        ]
        
        document = {
            "content": "\n".join(content_parts),
            "metadata": {
                "hypothesis_id": hypothesis.id,
                "type": "hypothesis",
                "domains": hypothesis.domains,
                "novelty_level": hypothesis.novelty_level,
                "feasibility_level": hypothesis.feasibility_level,
                "confidence": hypothesis.confidence,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "tags": [
                    f"hypothesis_{hypothesis.type}",
                    f"novelty_{hypothesis.novelty_level}",
                    f"feasibility_{hypothesis.feasibility_level}"
                ] + [f"domain_{domain}" for domain in hypothesis.domains]
            }
        }
        
        try:
            if hasattr(self.rag, 'add_document'):
                doc_id = await self.rag.add_document(document)
            else:
                doc_id = f"hyp_{hypothesis.id}_{datetime.now().timestamp()}"
                self.rag.documents[doc_id] = document
            
            # Update hypothesis index
            if hypothesis.id not in self.hypothesis_index:
                self.hypothesis_index[hypothesis.id] = []
            self.hypothesis_index[hypothesis.id].append(doc_id)
            
            logger.info(f"📚 Stored hypothesis context {hypothesis.id} in RAG++ (doc_id: {doc_id})")
            return doc_id
            
        except Exception as e:
            logger.error(f"❌ Failed to store hypothesis context: {e}")
            return None
    
    async def get_hypothesis_experiments(self, hypothesis_id: str) -> List[Dict[str, Any]]:
        """
        Get all experiments for a specific hypothesis.
        
        Args:
            hypothesis_id: Hypothesis ID
            
        Returns:
            List of experiment data
        """
        doc_ids = self.hypothesis_index.get(hypothesis_id, [])
        experiments = []
        
        for doc_id in doc_ids:
            try:
                if hasattr(self.rag, 'get_document'):
                    document = await self.rag.get_document(doc_id)
                else:
                    document = self.rag.documents.get(doc_id)
                
                if document:
                    experiment_data = self._extract_experiment_data(document)
                    if experiment_data:
                        experiments.append(experiment_data)
                        
            except Exception as e:
                logger.warning(f"⚠️ Failed to retrieve document {doc_id}: {e}")
        
        # Sort by timestamp
        experiments.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        logger.info(f"📋 Retrieved {len(experiments)} experiments for hypothesis {hypothesis_id}")
        return experiments
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get statistics about RAG++ memory usage"""
        total_docs = len(self.experiment_index) + sum(len(docs) for docs in self.hypothesis_index.values())
        
        return {
            "total_experiments": len(self.experiment_index),
            "total_hypotheses": len(self.hypothesis_index),
            "total_documents": total_docs,
            "rag_engine_type": type(self.rag).__name__,
            "experiment_types": list(set(
                doc.get('metadata', {}).get('experiment_type', 'unknown')
                for doc in getattr(self.rag, 'documents', {}).values()
            )),
            "domains_covered": list(set(
                domain
                for docs in self.hypothesis_index.values()
                for doc_id in docs
                for domain in getattr(self.rag, 'documents', {}).get(doc_id, {}).get('metadata', {}).get('domains', [])
            ))
        }


class MockRAGEngine:
    """Mock RAG engine for testing when real RAG++ is not available"""
    
    def __init__(self):
        self.documents: Dict[str, Dict[str, Any]] = {}
        self.query_count = 0
    
    async def add_document(self, document: Dict[str, Any]) -> str:
        """Mock add document"""
        doc_id = f"mock_{len(self.documents)}_{datetime.now().timestamp()}"
        self.documents[doc_id] = document
        return doc_id
    
    async def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Mock search"""
        self.query_count += 1
        
        # Simple keyword matching
        query_lower = query.lower()
        results = []
        
        for doc_id, doc in self.documents.items():
            content = doc.get('content', '').lower()
            if any(word in content for word in query_lower.split()):
                results.append({
                    'content': doc.get('content', ''),
                    'metadata': doc.get('metadata', {}),
                    'score': 0.8,  # Mock similarity score
                    'doc_id': doc_id
                })
        
        # Sort by score and return top_k
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    async def hybrid_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Mock hybrid search"""
        return await self.search(query, top_k)
    
    def _mock_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Mock search for internal use"""
        return asyncio.run(self.search(query, top_k))
