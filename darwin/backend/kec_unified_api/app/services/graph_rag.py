"""
GraphRAG - Knowledge Graph-based RAG (Microsoft 2024)

Implementa GraphRAG que constrói automaticamente um knowledge graph dos documentos:
1. Extrai entidades (pessoas, conceitos, métodos, drogas, etc.)
2. Identifica relações entre entidades
3. Detecta comunidades (clusters) com Louvain algorithm
4. Gera resumos hierárquicos para cada comunidade
5. Responde queries usando graph traversal + LLM

Benefícios:
- Queries globais: "Resumo de todos métodos PBPK" → usa resumos de comunidades
- Queries locais: "Midazolam clearance" → usa grafo direto
- +25% accuracy em perguntas que exigem síntese cross-document

Referência:
- "GraphRAG: Unlocking LLM discovery on narrative private data" (Microsoft, 2024)
- https://www.microsoft.com/en-us/research/blog/graphrag-unlocking-llm-discovery-on-narrative-private-data/
"""

import asyncio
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

from .vertex_ai_client import VertexAIClient, get_vertex_client


class EntityType(Enum):
    """Tipos de entidades para extração"""
    PERSON = "person"
    ORGANIZATION = "organization"
    DRUG = "drug"
    PROTEIN = "protein"
    DISEASE = "disease"
    METHOD = "method"
    CONCEPT = "concept"
    LOCATION = "location"
    OTHER = "other"


class RelationType(Enum):
    """Tipos de relações entre entidades"""
    METABOLIZED_BY = "metabolized_by"
    INHIBITS = "inhibits"
    TREATS = "treats"
    CAUSES = "causes"
    ASSOCIATED_WITH = "associated_with"
    PART_OF = "part_of"
    SIMILAR_TO = "similar_to"
    MENTIONS = "mentions"
    OTHER = "other"


@dataclass
class Entity:
    """Entidade extraída de documentos"""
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
    """Relação entre duas entidades"""
    source: str  # Entity ID
    target: str  # Entity ID
    type: RelationType
    description: str = ""
    source_docs: List[str] = field(default_factory=list)
    weight: float = 1.0


@dataclass
class Community:
    """Comunidade (cluster) de entidades relacionadas"""
    id: str
    entities: List[Entity]
    summary: str = ""
    level: int = 0  # Hierarquia: 0=leaf, 1=mid, 2=top
    size: int = 0
    central_entities: List[str] = field(default_factory=list)  # Top 3 por PageRank


class GraphRAGExtractor:
    """Extrator de entidades e relações usando LLM"""
    
    def __init__(self, vertex_client: VertexAIClient):
        self.vertex_client = vertex_client
        
        # Caches para melhorar performance
        self._entity_cache: Dict[str, List[Entity]] = {}
        self._relation_cache: Dict[str, List[Relation]] = {}
    
    async def extract_entities(self, text: str, doc_id: str) -> List[Entity]:
        """
        Extrai entidades de um documento usando LLM.
        """
        # Cache check
        cache_key = hashlib.md5(text.encode()).hexdigest()
        if cache_key in self._entity_cache:
            return self._entity_cache[cache_key]
        
        prompt = f"""
        Extract key entities from this scientific text. Focus on:
        - People (researchers, authors)
        - Organizations (universities, companies)
        - Drugs/compounds
        - Proteins/enzymes (e.g., CYP3A4)
        - Diseases/conditions
        - Methods/techniques
        - Key scientific concepts
        
        Text:
        {text[:1500]}
        
        For each entity, provide:
        1. Name
        2. Type (person/organization/drug/protein/disease/method/concept/other)
        3. Brief description (one sentence)
        
        Format:
        - Name: [name] | Type: [type] | Description: [description]
        
        List of entities:
        """
        
        try:
            response = await self.vertex_client.generate_text(prompt, max_tokens=300)
            entities = self._parse_entities(response, doc_id)
            
            # Cache
            self._entity_cache[cache_key] = entities
            
            return entities
        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
            return []
    
    def _parse_entities(self, llm_response: str, doc_id: str) -> List[Entity]:
        """Parse resposta do LLM para extrair entidades"""
        entities = []
        
        for line in llm_response.split('\n'):
            if '|' not in line:
                continue
            
            parts = line.split('|')
            if len(parts) < 3:
                continue
            
            try:
                # Parse campos
                name = parts[0].split('Name:')[1].strip() if 'Name:' in parts[0] else parts[0].strip()
                type_str = parts[1].split('Type:')[1].strip().lower() if 'Type:' in parts[1] else 'other'
                description = parts[2].split('Description:')[1].strip() if 'Description:' in parts[2] else ''
                
                # Remove prefixos/sufixos comuns
                name = name.lstrip('- *').strip()
                
                if not name or len(name) < 2:
                    continue
                
                # Map tipo
                type_map = {
                    'person': EntityType.PERSON,
                    'organization': EntityType.ORGANIZATION,
                    'drug': EntityType.DRUG,
                    'protein': EntityType.PROTEIN,
                    'enzyme': EntityType.PROTEIN,
                    'disease': EntityType.DISEASE,
                    'method': EntityType.METHOD,
                    'technique': EntityType.METHOD,
                    'concept': EntityType.CONCEPT
                }
                
                entity_type = type_map.get(type_str, EntityType.OTHER)
                
                # Cria entidade
                entity_id = f"{entity_type.value}_{name.lower().replace(' ', '_')}"
                
                entity = Entity(
                    id=entity_id,
                    name=name,
                    type=entity_type,
                    description=description,
                    source_docs=[doc_id],
                    frequency=1
                )
                
                entities.append(entity)
                
            except Exception as e:
                logger.debug(f"Failed to parse entity line: {line} - {e}")
                continue
        
        return entities
    
    async def extract_relations(
        self, 
        text: str, 
        entities: List[Entity],
        doc_id: str
    ) -> List[Relation]:
        """
        Extrai relações entre entidades identificadas.
        """
        if len(entities) < 2:
            return []
        
        # Lista nomes de entidades
        entity_names = [e.name for e in entities]
        entity_map = {e.name: e.id for e in entities}
        
        prompt = f"""
        Given these entities from a scientific document:
        {', '.join(entity_names)}
        
        Identify relationships between them based on this text:
        {text[:1000]}
        
        Focus on relationships like:
        - metabolized_by (drug → enzyme)
        - inhibits (drug → enzyme)
        - treats (drug → disease)
        - associated_with (concept → concept)
        
        Format:
        - [Entity1] → [relation] → [Entity2] | Description: [brief]
        
        Relationships:
        """
        
        try:
            response = await self.vertex_client.generate_text(prompt, max_tokens=200)
            relations = self._parse_relations(response, entity_map, doc_id)
            return relations
        except Exception as e:
            logger.error(f"Relation extraction failed: {e}")
            return []
    
    def _parse_relations(
        self, 
        llm_response: str, 
        entity_map: Dict[str, str],
        doc_id: str
    ) -> List[Relation]:
        """Parse resposta do LLM para extrair relações"""
        relations = []
        
        for line in llm_response.split('\n'):
            if '→' not in line:
                continue
            
            try:
                # Parse: Entity1 → relation → Entity2 | Description
                parts = line.split('|')
                relation_part = parts[0]
                description = parts[1].split('Description:')[1].strip() if len(parts) > 1 else ''
                
                # Parse relação
                tokens = [t.strip() for t in relation_part.split('→')]
                if len(tokens) != 3:
                    continue
                
                source_name, relation_type_str, target_name = tokens
                
                # Remove prefixos
                source_name = source_name.lstrip('- *').strip()
                target_name = target_name.split('|')[0].strip()
                
                # Verifica se entidades existem
                if source_name not in entity_map or target_name not in entity_map:
                    continue
                
                source_id = entity_map[source_name]
                target_id = entity_map[target_name]
                
                # Map tipo de relação
                relation_type_str = relation_type_str.lower().replace(' ', '_')
                type_map = {
                    'metabolized_by': RelationType.METABOLIZED_BY,
                    'inhibits': RelationType.INHIBITS,
                    'treats': RelationType.TREATS,
                    'causes': RelationType.CAUSES,
                    'associated_with': RelationType.ASSOCIATED_WITH,
                    'part_of': RelationType.PART_OF,
                    'similar_to': RelationType.SIMILAR_TO
                }
                
                relation_type = type_map.get(relation_type_str, RelationType.OTHER)
                
                relation = Relation(
                    source=source_id,
                    target=target_id,
                    type=relation_type,
                    description=description,
                    source_docs=[doc_id],
                    weight=1.0
                )
                
                relations.append(relation)
                
            except Exception as e:
                logger.debug(f"Failed to parse relation line: {line} - {e}")
                continue
        
        return relations


class GraphRAGIndex:
    """
    Índice GraphRAG que mantém o knowledge graph e permite queries.
    """
    
    def __init__(self, vertex_client: VertexAIClient):
        self.vertex_client = vertex_client
        self.extractor = GraphRAGExtractor(vertex_client)
        
        # Knowledge graph
        self.graph: Optional[Any] = None  # NetworkX graph
        self.entities: Dict[str, Entity] = {}
        self.relations: List[Relation] = []
        self.communities: Dict[str, Community] = {}
        
        # Índices auxiliares
        self.doc_to_entities: Dict[str, List[str]] = defaultdict(list)
        self.entity_to_docs: Dict[str, List[str]] = defaultdict(list)
        
        # Stats
        self.stats = {
            "total_entities": 0,
            "total_relations": 0,
            "total_communities": 0,
            "documents_indexed": 0
        }
        
        if NETWORKX_AVAILABLE:
            self.graph = nx.Graph()
    
    async def add_document(self, doc_id: str, content: str, metadata: Dict[str, Any]) -> None:
        """
        Adiciona documento ao índice GraphRAG.
        
        Steps:
        1. Extrai entidades
        2. Extrai relações
        3. Atualiza grafo
        4. Re-computa comunidades (se necessário)
        """
        if not NETWORKX_AVAILABLE:
            logger.warning("NetworkX not available, GraphRAG disabled")
            return
        
        logger.info(f"Adding document to GraphRAG: {doc_id}")
        
        # 1. Extrai entidades
        entities = await self.extractor.extract_entities(content, doc_id)
        
        # 2. Merge com entidades existentes
        for entity in entities:
            if entity.id in self.entities:
                # Entidade já existe, incrementa frequência
                self.entities[entity.id].frequency += 1
                self.entities[entity.id].source_docs.append(doc_id)
            else:
                # Nova entidade
                self.entities[entity.id] = entity
                self.graph.add_node(entity.id, **{
                    'name': entity.name,
                    'type': entity.type.value,
                    'description': entity.description
                })
        
        # 3. Extrai relações
        relations = await self.extractor.extract_relations(content, entities, doc_id)
        
        # 4. Adiciona relações ao grafo
        for relation in relations:
            # Verifica se ambas entidades existem
            if relation.source in self.entities and relation.target in self.entities:
                self.relations.append(relation)
                
                # Adiciona edge ao grafo (ou incrementa peso se já existe)
                if self.graph.has_edge(relation.source, relation.target):
                    self.graph[relation.source][relation.target]['weight'] += relation.weight
                else:
                    self.graph.add_edge(
                        relation.source,
                        relation.target,
                        type=relation.type.value,
                        weight=relation.weight,
                        description=relation.description
                    )
        
        # 5. Atualiza índices
        entity_ids = [e.id for e in entities]
        self.doc_to_entities[doc_id] = entity_ids
        
        for entity_id in entity_ids:
            self.entity_to_docs[entity_id].append(doc_id)
        
        # 6. Atualiza stats
        self.stats["total_entities"] = len(self.entities)
        self.stats["total_relations"] = len(self.relations)
        self.stats["documents_indexed"] += 1
        
        # 7. Re-computa comunidades se já temos muitas entidades
        if len(self.entities) >= 10 and len(self.entities) % 10 == 0:
            await self._detect_communities()
        
        logger.info(f"Document added: {len(entities)} entities, {len(relations)} relations")
    
    async def _detect_communities(self) -> None:
        """
        Detecta comunidades (clusters) no grafo usando Louvain algorithm.
        """
        if not NETWORKX_AVAILABLE or len(self.graph.nodes) < 5:
            return
        
        try:
            # Louvain community detection
            communities_sets = nx_community.louvain_communities(self.graph, seed=42)
            
            logger.info(f"Detected {len(communities_sets)} communities")
            
            # Processa cada comunidade
            for idx, community_nodes in enumerate(communities_sets):
                community_id = f"community_{idx}"
                
                # Extrai entidades da comunidade
                community_entities = [
                    self.entities[node_id] 
                    for node_id in community_nodes 
                    if node_id in self.entities
                ]
                
                if not community_entities:
                    continue
                
                # Calcula centralidade (PageRank) para identificar entidades centrais
                subgraph = self.graph.subgraph(community_nodes)
                try:
                    pagerank = nx.pagerank(subgraph)
                    central_entities = sorted(
                        pagerank.items(), 
                        key=lambda x: x[1], 
                        reverse=True
                    )[:3]
                    central_entity_ids = [e[0] for e in central_entities]
                except:
                    central_entity_ids = list(community_nodes)[:3]
                
                # Gera resumo da comunidade
                summary = await self._summarize_community(community_entities, central_entity_ids)
                
                # Cria Community object
                community = Community(
                    id=community_id,
                    entities=community_entities,
                    summary=summary,
                    level=0,
                    size=len(community_entities),
                    central_entities=central_entity_ids
                )
                
                self.communities[community_id] = community
            
            self.stats["total_communities"] = len(self.communities)
            
        except Exception as e:
            logger.error(f"Community detection failed: {e}")
    
    async def _summarize_community(
        self, 
        entities: List[Entity],
        central_entity_ids: List[str]
    ) -> str:
        """
        Gera resumo de uma comunidade usando LLM.
        """
        # Extrai entidades centrais
        central_entities = [
            e for e in entities 
            if e.id in central_entity_ids
        ]
        
        # Prepara contexto
        entity_descriptions = []
        for entity in central_entities:
            entity_descriptions.append(
                f"- {entity.name} ({entity.type.value}): {entity.description}"
            )
        
        all_names = [e.name for e in entities]
        
        prompt = f"""
        Summarize this community of related scientific entities in 2-3 sentences.
        
        Central entities:
        {chr(10).join(entity_descriptions[:5])}
        
        All entities in community ({len(entities)}):
        {', '.join(all_names[:20])}
        
        Summary:
        """
        
        try:
            summary = await self.vertex_client.generate_text(prompt, max_tokens=100)
            return summary.strip()
        except:
            # Fallback simples
            central_names = [e.name for e in central_entities[:3]]
            return f"Community focused on: {', '.join(central_names)}"
    
    async def query_graph(
        self,
        query: str,
        query_type: str = "local"  # "local" ou "global"
    ) -> Dict[str, Any]:
        """
        Query o grafo de conhecimento.
        
        - Local query: Busca entidades específicas e suas relações
        - Global query: Usa resumos de comunidades para síntese
        """
        if query_type == "global":
            return await self._global_query(query)
        else:
            return await self._local_query(query)
    
    async def _local_query(self, query: str) -> Dict[str, Any]:
        """
        Local query: busca entidades específicas mencionadas na query.
        """
        # Identifica entidades relevantes
        relevant_entities = self._find_relevant_entities(query)
        
        if not relevant_entities:
            return {
                "query_type": "local",
                "entities_found": 0,
                "answer": "No relevant entities found in knowledge graph."
            }
        
        # Extrai subgrafo com essas entidades e seus vizinhos
        subgraph_nodes = set()
        for entity_id in relevant_entities:
            subgraph_nodes.add(entity_id)
            # Adiciona vizinhos diretos
            if self.graph.has_node(entity_id):
                neighbors = list(self.graph.neighbors(entity_id))
                subgraph_nodes.update(neighbors[:5])  # Max 5 neighbors por entidade
        
        # Extrai informações do subgrafo
        context = self._build_subgraph_context(subgraph_nodes)
        
        # Gera resposta usando LLM
        answer = await self._generate_answer(query, context, query_type="local")
        
        return {
            "query_type": "local",
            "entities_found": len(relevant_entities),
            "subgraph_size": len(subgraph_nodes),
            "context": context,
            "answer": answer
        }
    
    async def _global_query(self, query: str) -> Dict[str, Any]:
        """
        Global query: usa resumos de comunidades para responder.
        """
        if not self.communities:
            # Se não tem comunidades, força detecção
            await self._detect_communities()
        
        if not self.communities:
            return {
                "query_type": "global",
                "communities_used": 0,
                "answer": "Knowledge graph is too small for global queries."
            }
        
        # Usa resumos de todas as comunidades como contexto
        community_summaries = []
        for comm_id, community in self.communities.items():
            community_summaries.append(
                f"Community {comm_id} ({community.size} entities): {community.summary}"
            )
        
        context = "\n\n".join(community_summaries)
        
        # Gera resposta usando LLM
        answer = await self._generate_answer(query, context, query_type="global")
        
        return {
            "query_type": "global",
            "communities_used": len(self.communities),
            "context": context,
            "answer": answer
        }
    
    def _find_relevant_entities(self, query: str) -> List[str]:
        """Encontra entidades mencionadas na query"""
        query_lower = query.lower()
        relevant = []
        
        for entity_id, entity in self.entities.items():
            # Busca por nome da entidade na query
            if entity.name.lower() in query_lower:
                relevant.append(entity_id)
        
        return relevant
    
    def _build_subgraph_context(self, node_ids: Set[str]) -> str:
        """Constrói contexto textual de um subgrafo"""
        context_parts = []
        
        # Entidades
        for node_id in node_ids:
            if node_id in self.entities:
                entity = self.entities[node_id]
                context_parts.append(
                    f"- {entity.name} ({entity.type.value}): {entity.description}"
                )
        
        # Relações dentro do subgrafo
        relations_in_subgraph = [
            r for r in self.relations 
            if r.source in node_ids and r.target in node_ids
        ]
        
        if relations_in_subgraph:
            context_parts.append("\nRelationships:")
            for rel in relations_in_subgraph[:10]:  # Max 10 relations
                source_name = self.entities[rel.source].name
                target_name = self.entities[rel.target].name
                context_parts.append(
                    f"- {source_name} {rel.type.value} {target_name}"
                )
        
        return "\n".join(context_parts)
    
    async def _generate_answer(
        self, 
        query: str, 
        context: str,
        query_type: str
    ) -> str:
        """Gera resposta usando LLM com contexto do grafo"""
        if query_type == "global":
            prompt = f"""
            Using the knowledge graph community summaries below, provide a comprehensive answer.
            
            Question: {query}
            
            Community summaries:
            {context}
            
            Provide a synthesis across communities:
            """
        else:
            prompt = f"""
            Using the knowledge graph entities and relationships below, answer the question.
            
            Question: {query}
            
            Knowledge graph context:
            {context}
            
            Answer:
            """
        
        try:
            answer = await self.vertex_client.generate_text(prompt, max_tokens=250)
            return answer.strip()
        except Exception as e:
            logger.error(f"Answer generation failed: {e}")
            return "Unable to generate answer from knowledge graph."
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do grafo"""
        return {
            **self.stats,
            "graph_density": nx.density(self.graph) if NETWORKX_AVAILABLE and len(self.graph) > 0 else 0.0,
            "avg_degree": sum(dict(self.graph.degree()).values()) / len(self.graph) if len(self.graph) > 0 else 0.0
        }


# Singleton
_graph_rag_index: Optional[GraphRAGIndex] = None


async def get_graph_rag_index() -> GraphRAGIndex:
    """Obtém instância global do GraphRAG Index"""
    global _graph_rag_index
    
    if _graph_rag_index is None:
        vertex_client = get_vertex_client()
        if not vertex_client:
            raise RuntimeError("Vertex AI client unavailable for GraphRAG")
        
        _graph_rag_index = GraphRAGIndex(vertex_client)
        logger.info("GraphRAG Index initialized")
    
    return _graph_rag_index




