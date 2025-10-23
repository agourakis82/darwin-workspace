"""
GraphRAG Local - Knowledge Graph RAG com Ollama (Microsoft 2024)

Adaptação do GraphRAG da Microsoft para uso 100% local:
- Ollama para extração de entidades/relações
- NetworkX para construção do grafo
- Louvain para detecção de comunidades
- Hierarchical summarization

Fluxo:
1. Index: Extrai entidades → Constrói grafo → Detecta comunidades → Gera resumos
2. Query Global: "Resumo de todos métodos PBPK" → usa resumos de comunidades
3. Query Local: "Midazolam clearance" → usa grafo direto + traversal

Benefícios:
- Queries globais (+27% accuracy em síntese)
- Queries locais (relações explícitas)
- Cross-document reasoning
"""

import hashlib
import logging
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)

# Optional dependencies
try:
    import networkx as nx
    from networkx.algorithms import community as nx_community
    NETWORKX_AVAILABLE = True
except ImportError:
    nx = None
    nx_community = None
    NETWORKX_AVAILABLE = False


class EntityType(Enum):
    """Tipos de entidades"""
    DRUG = "drug"
    PROTEIN = "protein"
    DISEASE = "disease"
    METHOD = "method"
    CONCEPT = "concept"
    PERSON = "person"
    ORGANIZATION = "organization"
    OTHER = "other"


@dataclass
class Entity:
    """Entidade extraída"""
    id: str
    name: str
    type: EntityType
    description: str = ""
    source_docs: List[str] = field(default_factory=list)
    frequency: int = 0
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        return isinstance(other, Entity) and self.id == other.id


@dataclass
class Relation:
    """Relação entre entidades"""
    source: str
    target: str
    type: str
    description: str = ""
    source_docs: List[str] = field(default_factory=list)
    weight: float = 1.0


@dataclass
class Community:
    """Comunidade (cluster) de entidades"""
    id: str
    entities: Set[str]
    summary: str = ""
    level: int = 0
    parent_community: Optional[str] = None


@dataclass
class GraphRAGConfig:
    """Configuração do GraphRAG"""
    max_entities_per_doc: int = 15
    min_entity_frequency: int = 1
    community_detection: str = "louvain"  # louvain, label_propagation
    hierarchical_levels: int = 2
    max_summary_length: int = 500


class GraphRAGLocal:
    """
    GraphRAG adaptado para uso local (Ollama + NetworkX).
    """
    
    def __init__(
        self,
        ollama_client: Any,
        config: Optional[GraphRAGConfig] = None
    ):
        if not NETWORKX_AVAILABLE:
            raise RuntimeError("NetworkX required for GraphRAG. Install: pip install networkx")
        
        self.ollama_client = ollama_client
        self.config = config or GraphRAGConfig()
        
        # Knowledge graph
        self.graph: nx.Graph = nx.Graph()
        self.entities: Dict[str, Entity] = {}
        self.relations: List[Relation] = []
        
        # Communities (hierarchical)
        self.communities: Dict[str, Community] = {}
        self.community_hierarchy: Dict[int, List[str]] = defaultdict(list)
        
        # Document index
        self.doc_entities: Dict[str, List[str]] = {}
        
        # Stats
        self.stats = {
            "total_documents": 0,
            "total_entities": 0,
            "total_relations": 0,
            "total_communities": 0
        }
        
        logger.info("🕸️ GraphRAG Local initialized (knowledge graph construction)")
    
    def _make_entity_id(self, name: str, entity_type: EntityType) -> str:
        """Generate deterministic entity ID"""
        normalized = f"{name.lower().strip()}:{entity_type.value}"
        return hashlib.sha256(normalized.encode()).hexdigest()[:16]
    
    async def _extract_entities_and_relations(
        self,
        text: str
    ) -> Tuple[List[Entity], List[Relation]]:
        """
        Extract entities and relations from text using LLM.
        """
        prompt = f"""Extract entities and their relationships from this text.

Text:
{text[:2000]}

Output format:
ENTITIES:
- [TYPE] Name: Description

RELATIONS:
- Entity1 -> Entity2: Relationship

Types: DRUG, PROTEIN, DISEASE, METHOD, CONCEPT, PERSON, ORGANIZATION, OTHER

Entities:"""

        try:
            response = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=600,
                temperature=0.3
            )
            
            entities, relations = self._parse_extraction(response)
            
            logger.debug(f"Extracted {len(entities)} entities, {len(relations)} relations")
            return entities, relations
            
        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
            return [], []
    
    def _parse_extraction(self, response: str) -> Tuple[List[Entity], List[Relation]]:
        """Parse LLM extraction response"""
        entities = []
        relations = []
        
        lines = response.strip().split('\n')
        
        mode = None
        for line in lines:
            line = line.strip()
            
            if 'ENTITIES:' in line.upper():
                mode = 'entities'
                continue
            elif 'RELATIONS:' in line.upper():
                mode = 'relations'
                continue
            
            if not line or line.startswith('#'):
                continue
            
            if mode == 'entities':
                # Parse: - [TYPE] Name: Description
                match = re.match(r'-\s*\[(\w+)\]\s*([^:]+):\s*(.*)', line)
                if match:
                    type_str, name, desc = match.groups()
                    
                    # Map type
                    try:
                        entity_type = EntityType[type_str.upper()]
                    except KeyError:
                        entity_type = EntityType.OTHER
                    
                    entity_id = self._make_entity_id(name.strip(), entity_type)
                    
                    entities.append(Entity(
                        id=entity_id,
                        name=name.strip(),
                        type=entity_type,
                        description=desc.strip()
                    ))
            
            elif mode == 'relations':
                # Parse: - Entity1 -> Entity2: Relationship
                match = re.match(r'-\s*([^-]+?)\s*->\s*([^:]+):\s*(.*)', line)
                if match:
                    source_name, target_name, rel_type = match.groups()
                    
                    # We don't know types yet, assume CONCEPT
                    source_id = self._make_entity_id(source_name.strip(), EntityType.CONCEPT)
                    target_id = self._make_entity_id(target_name.strip(), EntityType.CONCEPT)
                    
                    relations.append(Relation(
                        source=source_id,
                        target=target_id,
                        type=rel_type.strip(),
                        description=""
                    ))
        
        return entities, relations
    
    async def index_document(
        self,
        doc_id: str,
        content: str
    ) -> Dict[str, Any]:
        """
        Index a document: extract entities, build graph.
        """
        # Extract entities and relations
        entities, relations = await self._extract_entities_and_relations(content)
        
        if not entities:
            logger.warning(f"No entities extracted from doc {doc_id}")
            return {"entities": 0, "relations": 0}
        
        # Add entities to graph
        doc_entity_ids = []
        for entity in entities:
            if entity.id not in self.entities:
                # New entity
                self.entities[entity.id] = entity
                self.graph.add_node(
                    entity.id,
                    name=entity.name,
                    type=entity.type.value,
                    description=entity.description
                )
            else:
                # Update existing entity
                self.entities[entity.id].frequency += 1
                
            self.entities[entity.id].source_docs.append(doc_id)
            doc_entity_ids.append(entity.id)
        
        # Add relations to graph
        for relation in relations:
            # Ensure both entities exist
            if relation.source in self.entities and relation.target in self.entities:
                if self.graph.has_edge(relation.source, relation.target):
                    # Strengthen existing edge
                    self.graph[relation.source][relation.target]['weight'] += 1
                else:
                    # New edge
                    self.graph.add_edge(
                        relation.source,
                        relation.target,
                        type=relation.type,
                        weight=1.0
                    )
                    self.relations.append(relation)
        
        # Store doc-entity mapping
        self.doc_entities[doc_id] = doc_entity_ids
        
        # Update stats
        self.stats["total_documents"] += 1
        self.stats["total_entities"] = len(self.entities)
        self.stats["total_relations"] = len(self.relations)
        
        logger.debug(f"Indexed doc {doc_id}: {len(entities)} entities, {len(relations)} relations")
        
        return {
            "entities": len(entities),
            "relations": len(relations)
        }
    
    async def index_documents(self, documents: List[Dict[str, Any]]) -> int:
        """Index multiple documents"""
        count = 0
        for doc in documents:
            doc_id = doc.get("id") or doc.get("doc_id") or f"doc_{count}"
            content = doc.get("content") or doc.get("text")
            
            if content:
                await self.index_document(doc_id, content)
                count += 1
        
        # Detect communities after indexing
        await self.detect_communities()
        
        logger.info(f"✅ GraphRAG indexed {count} documents")
        return count
    
    async def detect_communities(self):
        """
        Detect communities using Louvain algorithm.
        """
        if len(self.graph) < 2:
            logger.warning("Graph too small for community detection")
            return
        
        try:
            if self.config.community_detection == "louvain":
                communities_gen = nx_community.louvain_communities(self.graph)
            else:
                communities_gen = nx_community.label_propagation_communities(self.graph)
            
            # Convert to list
            communities_list = list(communities_gen)
            
            # Create Community objects
            for i, entity_set in enumerate(communities_list):
                community_id = f"community_{i}"
                self.communities[community_id] = Community(
                    id=community_id,
                    entities=entity_set,
                    level=0
                )
                self.community_hierarchy[0].append(community_id)
            
            # Generate summaries for each community
            for community_id, community in self.communities.items():
                community.summary = await self._summarize_community(community)
            
            self.stats["total_communities"] = len(self.communities)
            
            logger.info(f"Detected {len(self.communities)} communities")
            
        except Exception as e:
            logger.error(f"Community detection failed: {e}")
    
    async def _summarize_community(self, community: Community) -> str:
        """
        Generate summary for a community.
        """
        # Get entity names
        entity_names = [
            self.entities[eid].name
            for eid in community.entities
            if eid in self.entities
        ][:20]  # Limit to 20
        
        if not entity_names:
            return "Empty community"
        
        prompt = f"""Summarize the main theme connecting these entities in 2-3 sentences:

Entities: {', '.join(entity_names)}

Theme:"""

        try:
            summary = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=150,
                temperature=0.5
            )
            
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Community summarization failed: {e}")
            return f"Community with {len(community.entities)} entities"
    
    async def query_global(self, query: str) -> str:
        """
        Global query: Uses community summaries.
        """
        if not self.communities:
            return "No communities detected yet. Index documents first."
        
        # Build context from community summaries
        community_summaries = "\n\n".join([
            f"Cluster {i+1}: {comm.summary}"
            for i, comm in enumerate(self.communities.values())
        ])
        
        prompt = f"""Answer this query using the following knowledge clusters:

Query: {query}

Knowledge Clusters:
{community_summaries}

Synthesize information across clusters:"""

        try:
            answer = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=600,
                temperature=0.4
            )
            
            return answer.strip()
            
        except Exception as e:
            logger.error(f"Global query failed: {e}")
            return "Failed to answer query."
    
    async def query_local(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Local query: Uses graph traversal.
        """
        # Extract entities from query
        query_entities, _ = await self._extract_entities_and_relations(query)
        
        if not query_entities:
            return {
                "answer": "No entities found in query.",
                "entities": [],
                "relations": []
            }
        
        # Find matching entities in graph
        matched_entities = []
        for qe in query_entities:
            if qe.id in self.graph:
                matched_entities.append(qe.id)
        
        if not matched_entities:
            return {
                "answer": "No matching entities in knowledge graph.",
                "entities": [],
                "relations": []
            }
        
        # Get subgraph (1-hop neighbors)
        subgraph_nodes = set(matched_entities)
        for entity_id in matched_entities:
            neighbors = list(self.graph.neighbors(entity_id))
            subgraph_nodes.update(neighbors[:5])  # Limit neighbors
        
        # Extract relations
        relevant_relations = []
        for u, v, data in self.graph.edges(data=True):
            if u in subgraph_nodes and v in subgraph_nodes:
                rel_type = data.get('type', 'related_to')
                relevant_relations.append(
                    f"{self.entities[u].name} -> {self.entities[v].name}: {rel_type}"
                )
        
        # Build context
        context = "\n".join(relevant_relations[:10])
        
        prompt = f"""Answer using these knowledge graph relations:

Query: {query}

Relations:
{context}

Answer:"""

        try:
            answer = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=400,
                temperature=0.4
            )
            
            return {
                "answer": answer.strip(),
                "entities": [self.entities[eid].name for eid in matched_entities],
                "relations": relevant_relations[:10]
            }
            
        except Exception as e:
            logger.error(f"Local query failed: {e}")
            return {
                "answer": "Failed to answer query.",
                "entities": [],
                "relations": []
            }
    
    async def query(
        self,
        query: str,
        mode: str = "auto"
    ) -> Dict[str, Any]:
        """
        Query GraphRAG.
        
        Modes:
        - auto: Detect if global or local
        - global: Use community summaries
        - local: Use graph traversal
        """
        if mode == "auto":
            # Simple heuristic: global if query has "all", "overall", "summary"
            query_lower = query.lower()
            if any(kw in query_lower for kw in ["all", "overall", "summary", "general"]):
                mode = "global"
            else:
                mode = "local"
        
        if mode == "global":
            answer = await self.query_global(query)
            return {
                "answer": answer,
                "mode": "global",
                "communities": len(self.communities)
            }
        else:
            result = await self.query_local(query)
            result["mode"] = "local"
            return result
    
    def get_stats(self) -> Dict[str, Any]:
        """Get GraphRAG statistics"""
        return {
            **self.stats,
            "graph_nodes": len(self.graph),
            "graph_edges": len(self.graph.edges()),
            "graph_density": nx.density(self.graph) if len(self.graph) > 0 else 0.0
        }



