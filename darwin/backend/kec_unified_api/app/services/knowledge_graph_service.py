"""
DARWIN Knowledge Graph Service
Gerenciamento do grafo de conhecimento interdisciplinar
"""

import logging
from datetime import datetime, timezone
from typing import List, Dict, Optional, Set, Tuple, Any
from collections import defaultdict
import uuid

from ..models.knowledge_graph_models import (
    PaperNode, ConceptNode, AuthorNode, GraphNodeBase,
    GraphEdgeBase as GraphEdge, NodeTypes, EdgeTypes, ScientificDomains
)
from ..models.discovery_models import PaperMetadata, CrossDomainInsight

logger = logging.getLogger(__name__)


class KnowledgeGraphService:
    """
    Serviço para gerenciar o Knowledge Graph do DARWIN.

    Implementação em memória com estruturas otimizadas para busca.
    """

    def __init__(self):
        # Graph storage
        self.nodes: Dict[str, GraphNodeBase] = {}
        self.edges: Dict[str, GraphEdge] = {}

        # Indexes for fast lookup
        self.nodes_by_type: Dict[NodeTypes, Set[str]] = defaultdict(set)
        self.nodes_by_domain: Dict[ScientificDomains, Set[str]] = defaultdict(set)
        self.edges_by_type: Dict[EdgeTypes, Set[str]] = defaultdict(set)

        # Adjacency list for graph traversal
        self.adjacency: Dict[str, Set[str]] = defaultdict(set)
        self.reverse_adjacency: Dict[str, Set[str]] = defaultdict(set)

        logger.info("🌐 KnowledgeGraphService initialized")

    # ===== NODE OPERATIONS =====

    def add_node(self, node: GraphNodeBase) -> bool:
        """Adiciona ou atualiza um nó no grafo."""
        try:
            node_id = node.id

            # Update or create
            if node_id in self.nodes:
                node.updated_at = datetime.now(timezone.utc)

            self.nodes[node_id] = node

            # Update indexes
            self.nodes_by_type[node.type].add(node_id)
            self.nodes_by_domain[node.domain].add(node_id)

            logger.debug(f"Added node: {node_id} ({node.type.value})")
            return True

        except Exception as e:
            logger.error(f"Failed to add node: {e}")
            return False

    def get_node(self, node_id: str) -> Optional[GraphNodeBase]:
        """Retorna um nó pelo ID."""
        return self.nodes.get(node_id)

    def get_nodes_by_type(self, node_type: NodeTypes) -> List[GraphNodeBase]:
        """Retorna todos os nós de um tipo."""
        node_ids = self.nodes_by_type.get(node_type, set())
        return [self.nodes[nid] for nid in node_ids if nid in self.nodes]

    def get_nodes_by_domain(self, domain: ScientificDomains) -> List[GraphNodeBase]:
        """Retorna todos os nós de um domínio."""
        node_ids = self.nodes_by_domain.get(domain, set())
        return [self.nodes[nid] for nid in node_ids if nid in self.nodes]

    # ===== EDGE OPERATIONS =====

    def add_edge(self, edge: GraphEdge) -> bool:
        """Adiciona uma aresta ao grafo."""
        try:
            # Verify nodes exist
            if edge.source not in self.nodes or edge.target not in self.nodes:
                logger.warning(f"Cannot add edge: nodes not found ({edge.source} -> {edge.target})")
                return False

            edge_id = edge.id
            self.edges[edge_id] = edge

            # Update indexes
            self.edges_by_type[edge.type].add(edge_id)

            # Update adjacency lists
            self.adjacency[edge.source].add(edge.target)
            self.reverse_adjacency[edge.target].add(edge.source)

            logger.debug(f"Added edge: {edge.source} -[{edge.type.value}]-> {edge.target}")
            return True

        except Exception as e:
            logger.error(f"Failed to add edge: {e}")
            return False

    def get_neighbors(self, node_id: str, edge_type: Optional[EdgeTypes] = None) -> List[GraphNodeBase]:
        """Retorna vizinhos de um nó."""
        neighbor_ids = self.adjacency.get(node_id, set())

        if edge_type:
            # Filter by edge type
            filtered_ids = set()
            for edge_id in self.edges_by_type.get(edge_type, set()):
                edge = self.edges.get(edge_id)
                if edge and edge.source == node_id:
                    filtered_ids.add(edge.target)
            neighbor_ids = filtered_ids

        return [self.nodes[nid] for nid in neighbor_ids if nid in self.nodes]

    # ===== HIGH-LEVEL OPERATIONS =====

    def add_paper(self, paper: PaperMetadata) -> PaperNode:
        """Adiciona um paper ao grafo."""
        # Create paper node
        paper_node = PaperNode(
            id=f"paper_{paper.doc_id}",
            label=paper.title,
            domain=self._map_domain(paper.domain.value if paper.domain else "interdisciplinary"),
            title=paper.title,
            authors=paper.authors or [],
            publication_date=paper.publication_date,
            journal=paper.journal,
            doi=paper.doi,
            abstract=paper.abstract,
            keywords=paper.keywords or []
        )

        self.add_node(paper_node)

        # Add author nodes and edges
        for author_name in (paper.authors or [])[:10]:  # Limit to 10 authors
            author_node = self._get_or_create_author(author_name, paper.domain)

            # Add collaboration edge
            edge = GraphEdge(
                id=str(uuid.uuid4()),
                source=author_node.id,
                target=paper_node.id,
                type=EdgeTypes.COLLABORATES,
                weight=1.0,
                properties={"role": "author"}
            )
            self.add_edge(edge)

        # Add concept nodes from keywords
        for keyword in (paper.keywords or [])[:20]:  # Limit to 20 keywords
            concept_node = self._get_or_create_concept(keyword, paper.domain)

            # Add semantic relation edge
            edge = GraphEdge(
                id=str(uuid.uuid4()),
                source=paper_node.id,
                target=concept_node.id,
                type=EdgeTypes.SEMANTIC_RELATION,
                weight=1.0,
                properties={"context": "keyword"}
            )
            self.add_edge(edge)

        logger.info(f"Added paper to graph: {paper.title[:50]}...")
        return paper_node

    def add_insight(self, insight: CrossDomainInsight) -> GraphNodeBase:
        """Adiciona um insight cross-domain ao grafo."""
        # Create insight node
        insight_node = GraphNodeBase(
            id=f"insight_{insight.insight_id}",
            type=NodeTypes.INSIGHT,
            label=insight.insight_description[:100],
            domain=self._map_domain(insight.primary_domain.value),
            properties={
                "description": insight.insight_description,
                "confidence": insight.confidence_score,
                "connected_domains": [d.value for d in insight.connected_domains],
                "applications": insight.potential_applications
            }
        )

        self.add_node(insight_node)

        # Connect to related papers
        for paper_id in insight.papers_involved:
            paper_node_id = f"paper_{paper_id}"
            if paper_node_id in self.nodes:
                edge = GraphEdge(
                    id=str(uuid.uuid4()),
                    source=insight_node.id,
                    target=paper_node_id,
                    type=EdgeTypes.BRIDGES_DOMAIN,
                    weight=insight.connection_strength,
                    properties={"insight_type": "cross_domain"}
                )
                self.add_edge(edge)

        logger.info(f"Added insight to graph: {insight.insight_description[:50]}...")
        return insight_node

    def add_papers_batch(self, papers: List[PaperMetadata]) -> int:
        """Adiciona múltiplos papers em lote."""
        added = 0
        for paper in papers:
            try:
                self.add_paper(paper)
                added += 1
            except Exception as e:
                logger.warning(f"Failed to add paper {paper.doc_id}: {e}")
                continue

        logger.info(f"✅ Added {added}/{len(papers)} papers to Knowledge Graph")
        return added

    def add_insights_batch(self, insights: List[CrossDomainInsight]) -> int:
        """Adiciona múltiplos insights em lote."""
        added = 0
        for insight in insights:
            try:
                self.add_insight(insight)
                added += 1
            except Exception as e:
                logger.warning(f"Failed to add insight {insight.insight_id}: {e}")
                continue

        logger.info(f"✅ Added {added}/{len(insights)} insights to Knowledge Graph")
        return added

    # ===== HELPER METHODS =====

    def _map_domain(self, domain_str: str) -> ScientificDomains:
        """Mapeia string de domínio para enum."""
        domain_map = {
            "biomaterials": ScientificDomains.BIOMATERIALS,
            "neuroscience": ScientificDomains.NEUROSCIENCE,
            "philosophy": ScientificDomains.PHILOSOPHY,
            "quantum_mechanics": ScientificDomains.QUANTUM_MECHANICS,
            "psychiatry": ScientificDomains.PSYCHIATRY,
            "mathematics": ScientificDomains.MATHEMATICS
        }
        return domain_map.get(domain_str.lower(), ScientificDomains.INTERDISCIPLINARY)

    def _get_or_create_author(self, author_name: str, domain) -> AuthorNode:
        """Retorna ou cria nó de autor."""
        author_id = f"author_{author_name.replace(' ', '_').lower()}"

        if author_id in self.nodes:
            return self.nodes[author_id]

        author_node = AuthorNode(
            id=author_id,
            label=author_name,
            domain=self._map_domain(domain.value if domain else "interdisciplinary")
        )

        self.add_node(author_node)
        return author_node

    def _get_or_create_concept(self, concept_name: str, domain) -> ConceptNode:
        """Retorna ou cria nó de conceito."""
        concept_id = f"concept_{concept_name.replace(' ', '_').lower()}"

        if concept_id in self.nodes:
            existing = self.nodes[concept_id]
            # Increment frequency
            if isinstance(existing, ConceptNode):
                existing.frequency += 1
            return existing

        concept_node = ConceptNode(
            id=concept_id,
            label=concept_name,
            domain=self._map_domain(domain.value if domain else "interdisciplinary"),
            description=concept_name
        )

        self.add_node(concept_node)
        return concept_node

    # ===== GRAPH ANALYSIS =====

    def detect_communities(self) -> List[Dict[str, Any]]:
        """
        Detecta comunidades no grafo usando algoritmo de componentes conectados.

        Retorna lista de comunidades com seus nós e métricas.
        """
        try:
            # Track visited nodes
            visited = set()
            communities = []

            # Find all connected components (communities)
            for node_id in self.nodes.keys():
                if node_id not in visited:
                    # BFS to find connected component
                    community_nodes = set()
                    queue = [node_id]

                    while queue:
                        current = queue.pop(0)
                        if current in visited:
                            continue

                        visited.add(current)
                        community_nodes.add(current)

                        # Add neighbors (both directions)
                        neighbors = self.adjacency.get(current, set()) | self.reverse_adjacency.get(current, set())
                        for neighbor in neighbors:
                            if neighbor not in visited:
                                queue.append(neighbor)

                    # Only include communities with multiple nodes
                    if len(community_nodes) > 1:
                        # Get node types and domains in this community
                        node_types = defaultdict(int)
                        node_domains = defaultdict(int)

                        for nid in community_nodes:
                            node = self.nodes.get(nid)
                            if node:
                                node_types[node.type.value] += 1
                                node_domains[node.domain.value] += 1

                        # Count internal edges
                        internal_edges = sum(
                            1 for edge in self.edges.values()
                            if edge.source in community_nodes and edge.target in community_nodes
                        )

                        communities.append({
                            "id": f"community_{len(communities)}",
                            "size": len(community_nodes),
                            "nodes": list(community_nodes)[:50],  # Limit to 50 nodes per community
                            "node_types": dict(node_types),
                            "domains": dict(node_domains),
                            "internal_edges": internal_edges,
                            "density": internal_edges / (len(community_nodes) * (len(community_nodes) - 1)) if len(community_nodes) > 1 else 0
                        })

            # Sort by size descending
            communities.sort(key=lambda c: c["size"], reverse=True)

            logger.info(f"🔍 Detected {len(communities)} communities in Knowledge Graph")
            return communities

        except Exception as e:
            logger.error(f"Community detection failed: {e}")
            return []

    # ===== STATISTICS =====

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do grafo."""
        stats = {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "nodes_by_type": {
                node_type.value: len(node_ids)
                for node_type, node_ids in self.nodes_by_type.items()
            },
            "nodes_by_domain": {
                domain.value: len(node_ids)
                for domain, node_ids in self.nodes_by_domain.items()
            },
            "edges_by_type": {
                edge_type.value: len(edge_ids)
                for edge_type, edge_ids in self.edges_by_type.items()
            }
        }
        return stats


# Global singleton
_knowledge_graph_service: Optional[KnowledgeGraphService] = None


def get_knowledge_graph_service() -> KnowledgeGraphService:
    """Retorna instância singleton do KnowledgeGraphService."""
    global _knowledge_graph_service
    if _knowledge_graph_service is None:
        _knowledge_graph_service = KnowledgeGraphService()
    return _knowledge_graph_service
