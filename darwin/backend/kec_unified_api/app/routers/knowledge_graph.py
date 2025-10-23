"""
DARWIN Knowledge Graph - API Router
Endpoints para consultar e gerenciar o Knowledge Graph interdisciplinar
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Depends

from ..models.knowledge_graph_models import (
    GraphNodeBase, PaperNode, ConceptNode, AuthorNode,
    NodeTypes, EdgeTypes, ScientificDomains
)
from ..services.knowledge_graph_service import get_knowledge_graph_service, KnowledgeGraphService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/knowledge-graph", tags=["Knowledge Graph"])


@router.get("/stats", summary="Get Knowledge Graph Statistics")
async def get_graph_stats(
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Retorna estatísticas gerais do Knowledge Graph.

    **Inclui:**
    - Total de nós e arestas
    - Distribuição por tipo de nó
    - Distribuição por domínio científico
    - Distribuição por tipo de conexão
    """
    try:
        stats = kg_service.get_stats()
        return {
            "status": "success",
            "data": stats,
            "message": f"Knowledge Graph contains {stats['total_nodes']} nodes and {stats['total_edges']} edges"
        }

    except Exception as e:
        logger.error(f"Failed to get graph stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nodes", response_model=List[GraphNodeBase], summary="List Nodes")
async def list_nodes(
    node_type: Optional[NodeTypes] = Query(default=None, description="Filter by node type"),
    domain: Optional[ScientificDomains] = Query(default=None, description="Filter by domain"),
    limit: int = Query(default=100, ge=1, le=500),
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Lista nós do Knowledge Graph com filtros opcionais.

    **Filtros:**
    - `node_type`: Tipo de nó (paper, concept, author, etc.)
    - `domain`: Domínio científico
    - `limit`: Máximo de nós a retornar
    """
    try:
        # Get nodes
        if node_type:
            nodes = kg_service.get_nodes_by_type(node_type)
        elif domain:
            nodes = kg_service.get_nodes_by_domain(domain)
        else:
            # Get all nodes (limit applied)
            nodes = list(kg_service.nodes.values())

        # Apply limit
        nodes = nodes[:limit]

        logger.info(f"Returning {len(nodes)} nodes")
        return nodes

    except Exception as e:
        logger.error(f"Failed to list nodes: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nodes/{node_id}", response_model=GraphNodeBase, summary="Get Node")
async def get_node(
    node_id: str,
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Retorna detalhes de um nó específico por ID.
    """
    try:
        node = kg_service.get_node(node_id)

        if not node:
            raise HTTPException(status_code=404, detail="Node not found")

        return node

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get node: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nodes/{node_id}/neighbors", response_model=List[GraphNodeBase], summary="Get Node Neighbors")
async def get_node_neighbors(
    node_id: str,
    edge_type: Optional[EdgeTypes] = Query(default=None, description="Filter by edge type"),
    limit: int = Query(default=50, ge=1, le=200),
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Retorna vizinhos de um nó.

    **Parâmetros:**
    - `node_id`: ID do nó
    - `edge_type`: Tipo de conexão (opcional)
    - `limit`: Máximo de vizinhos
    """
    try:
        # Verify node exists
        node = kg_service.get_node(node_id)
        if not node:
            raise HTTPException(status_code=404, detail="Node not found")

        # Get neighbors
        neighbors = kg_service.get_neighbors(node_id, edge_type)

        # Apply limit
        neighbors = neighbors[:limit]

        logger.info(f"Found {len(neighbors)} neighbors for node {node_id}")
        return neighbors

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get neighbors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/papers", response_model=List[PaperNode], summary="List Papers")
async def list_papers(
    domain: Optional[ScientificDomains] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Lista papers no Knowledge Graph.

    **Filtros:**
    - `domain`: Domínio científico
    - `limit`: Máximo de papers
    """
    try:
        # Get all paper nodes
        if domain:
            all_nodes = kg_service.get_nodes_by_domain(domain)
            papers = [n for n in all_nodes if n.type == NodeTypes.PAPER]
        else:
            papers = kg_service.get_nodes_by_type(NodeTypes.PAPER)

        # Cast to PaperNode (they are already PaperNode instances)
        papers = papers[:limit]

        logger.info(f"Returning {len(papers)} papers")
        return papers

    except Exception as e:
        logger.error(f"Failed to list papers: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/concepts", response_model=List[ConceptNode], summary="List Concepts")
async def list_concepts(
    domain: Optional[ScientificDomains] = Query(default=None),
    min_frequency: int = Query(default=1, ge=1),
    limit: int = Query(default=100, ge=1, le=500),
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Lista conceitos científicos no Knowledge Graph.

    **Filtros:**
    - `domain`: Domínio científico
    - `min_frequency`: Frequência mínima de aparição
    - `limit`: Máximo de conceitos
    """
    try:
        # Get all concept nodes
        if domain:
            all_nodes = kg_service.get_nodes_by_domain(domain)
            concepts = [n for n in all_nodes if n.type == NodeTypes.CONCEPT]
        else:
            concepts = kg_service.get_nodes_by_type(NodeTypes.CONCEPT)

        # Filter by frequency
        concepts = [c for c in concepts if isinstance(c, ConceptNode) and c.frequency >= min_frequency]

        # Sort by frequency descending
        concepts.sort(key=lambda c: c.frequency if isinstance(c, ConceptNode) else 0, reverse=True)

        # Apply limit
        concepts = concepts[:limit]

        logger.info(f"Returning {len(concepts)} concepts")
        return concepts

    except Exception as e:
        logger.error(f"Failed to list concepts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/authors", response_model=List[AuthorNode], summary="List Authors")
async def list_authors(
    domain: Optional[ScientificDomains] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Lista autores no Knowledge Graph.

    **Filtros:**
    - `domain`: Domínio científico
    - `limit`: Máximo de autores
    """
    try:
        # Get all author nodes
        if domain:
            all_nodes = kg_service.get_nodes_by_domain(domain)
            authors = [n for n in all_nodes if n.type == NodeTypes.AUTHOR]
        else:
            authors = kg_service.get_nodes_by_type(NodeTypes.AUTHOR)

        # Apply limit
        authors = authors[:limit]

        logger.info(f"Returning {len(authors)} authors")
        return authors

    except Exception as e:
        logger.error(f"Failed to list authors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/concepts", response_model=List[ConceptNode], summary="Search Concepts")
async def search_concepts(
    query: str = Query(..., min_length=2, description="Search query"),
    limit: int = Query(default=20, ge=1, le=100),
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Busca conceitos por nome.

    **Parâmetros:**
    - `query`: Texto de busca
    - `limit`: Máximo de resultados
    """
    try:
        # Get all concepts
        all_concepts = kg_service.get_nodes_by_type(NodeTypes.CONCEPT)

        # Simple text search (case-insensitive)
        query_lower = query.lower()
        matching = [
            c for c in all_concepts
            if isinstance(c, ConceptNode) and query_lower in c.label.lower()
        ]

        # Sort by frequency
        matching.sort(key=lambda c: c.frequency, reverse=True)

        # Apply limit
        matching = matching[:limit]

        logger.info(f"Found {len(matching)} concepts matching '{query}'")
        return matching

    except Exception as e:
        logger.error(f"Failed to search concepts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/graph", summary="Get Complete Graph Data (Frontend Compatible)")
async def get_graph_data(
    domain: Optional[str] = Query(None, description="Filter by domain"),
    type: Optional[str] = Query(None, description="Filter by node type"),
    min_connections: int = Query(1, ge=0, le=100, description="Minimum connections"),
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Retorna dados completos do grafo para visualização.

    **Query Params:**
    - `domain`: Filtrar por domínio específico
    - `type`: Filtrar por tipo de nó (concept, paper, author, domain)
    - `min_connections`: Conexões mínimas para incluir nó

    **Retorna:**
    - `nodes`: Lista de nós do grafo
    - `edges`: Lista de arestas (conexões)
    """
    try:
        # Get nodes based on filters
        if type:
            nodes = kg_service.get_nodes_by_type(NodeTypes(type))
        elif domain and domain != "all":
            nodes = kg_service.get_nodes_by_domain(ScientificDomains(domain))
        else:
            nodes = list(kg_service.nodes.values())

        # Filter by minimum connections
        if min_connections > 0:
            # Count connections for each node
            node_connections = {}
            for edge in kg_service.edges:
                node_connections[edge.source] = node_connections.get(edge.source, 0) + 1
                node_connections[edge.target] = node_connections.get(edge.target, 0) + 1

            nodes = [n for n in nodes if node_connections.get(n.id, 0) >= min_connections]

        # Get relevant edges (only between filtered nodes)
        node_ids = {n.id for n in nodes}
        edges = [
            {
                "source": e.source,
                "target": e.target,
                "type": e.type,
                "weight": e.weight
            }
            for e in kg_service.edges
            if e.source in node_ids and e.target in node_ids
        ]

        # Convert nodes to dict format
        nodes_data = [
            {
                "id": n.id,
                "label": n.label,
                "type": n.type,
                "domain": n.domain,
                "weight": getattr(n, 'weight', 1.0),
                "connections": len([e for e in kg_service.edges if e.source == n.id or e.target == n.id]),
                "metadata": getattr(n, 'metadata', {})
            }
            for n in nodes
        ]

        logger.info(f"🌐 Frontend: Returning graph with {len(nodes_data)} nodes and {len(edges)} edges")
        return {
            "nodes": nodes_data,
            "edges": edges
        }

    except Exception as e:
        logger.error(f"Failed to get graph data: {e}")
        return {
            "nodes": [],
            "edges": [],
            "error": str(e)
        }


@router.get("/communities", summary="Get Graph Communities")
async def get_communities(
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """
    Detecta e retorna comunidades no Knowledge Graph.

    Usa algoritmos de detecção de comunidades para identificar
    grupos de nós fortemente conectados.

    **Retorna:**
    - Lista de comunidades com seus nós e métricas
    """
    try:
        # Detect communities using service
        communities = kg_service.detect_communities()

        logger.info(f"🔍 Detected {len(communities)} communities")
        return {"communities": communities}

    except Exception as e:
        logger.error(f"Failed to detect communities: {e}")
        # Return empty list if detection fails
        return {"communities": [], "error": str(e)}


@router.get("/health", summary="Knowledge Graph Health Check")
async def kg_health_check(
    kg_service: KnowledgeGraphService = Depends(get_knowledge_graph_service)
):
    """Health check para Knowledge Graph service."""
    try:
        stats = kg_service.get_stats()

        return {
            "status": "healthy",
            "service": "knowledge_graph",
            "total_nodes": stats["total_nodes"],
            "total_edges": stats["total_edges"],
            "features": [
                "paper_nodes",
                "concept_nodes",
                "author_nodes",
                "cross_domain_insights",
                "semantic_relations",
                "collaboration_network",
                "graph_visualization",  # New
                "community_detection"  # New
            ]
        }

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail=str(e))
