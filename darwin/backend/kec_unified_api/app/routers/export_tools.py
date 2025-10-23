"""
DARWIN Export Tools - Router para exportação de descobertas
Suporta BibTeX, EndNote, Markdown, JSON
"""

import logging
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse, Response

from ..models.discovery_models import PaperMetadata
from ..services.discovery_engine import get_discovery_engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/export", tags=["Export Tools"])


def _format_bibtex_entry(paper: PaperMetadata, index: int = 0) -> str:
    """Formata paper em formato BibTeX."""
    # Generate citation key
    first_author = paper.authors[0].split()[-1] if paper.authors else "Unknown"
    year = paper.publication_date.year if paper.publication_date else datetime.now().year
    cite_key = f"{first_author}{year}_{paper.doc_id[:8]}"

    # Determine entry type
    entry_type = "article"  # Default
    if paper.journal:
        entry_type = "article"
    else:
        entry_type = "misc"

    # Build BibTeX entry
    bibtex = f"@{entry_type}{{{cite_key},\n"

    if paper.title:
        # Escape special chars
        title = paper.title.replace("{", "\\{").replace("}", "\\}")
        bibtex += f"  title = {{{title}}},\n"

    if paper.authors:
        authors = " and ".join(paper.authors[:10])  # Limit to 10 authors
        bibtex += f"  author = {{{authors}}},\n"

    if paper.journal:
        bibtex += f"  journal = {{{paper.journal}}},\n"

    if paper.publication_date:
        bibtex += f"  year = {{{paper.publication_date.year}}},\n"
        if paper.publication_date.month:
            bibtex += f"  month = {{{paper.publication_date.strftime('%b')}}},\n"

    if paper.doi:
        bibtex += f"  doi = {{{paper.doi}}},\n"

    if paper.url:
        bibtex += f"  url = {{{paper.url}}},\n"

    if paper.abstract:
        # Truncate and escape abstract
        abstract = paper.abstract[:500].replace("{", "\\{").replace("}", "\\}")
        bibtex += f"  abstract = {{{abstract}...}},\n"

    if paper.keywords:
        keywords = ", ".join(paper.keywords[:10])
        bibtex += f"  keywords = {{{keywords}}},\n"

    # Add Darwin-specific metadata
    bibtex += f"  note = {{Discovered by DARWIN Scientific Discovery System}},\n"

    bibtex += "}\n"

    return bibtex


def _format_endnote(paper: PaperMetadata, index: int = 0) -> str:
    """Formata paper em formato EndNote (RIS)."""
    ris = "TY  - JOUR\n"  # Type: Journal Article

    if paper.title:
        ris += f"TI  - {paper.title}\n"

    for author in paper.authors[:20]:  # Limit to 20 authors
        ris += f"AU  - {author}\n"

    if paper.publication_date:
        ris += f"PY  - {paper.publication_date.year}\n"
        ris += f"DA  - {paper.publication_date.strftime('%Y/%m/%d')}\n"

    if paper.journal:
        ris += f"JO  - {paper.journal}\n"
        ris += f"T2  - {paper.journal}\n"

    if paper.doi:
        ris += f"DO  - {paper.doi}\n"

    if paper.url:
        ris += f"UR  - {paper.url}\n"

    if paper.abstract:
        ris += f"AB  - {paper.abstract}\n"

    for keyword in paper.keywords[:20]:
        ris += f"KW  - {keyword}\n"

    ris += "N1  - Discovered by DARWIN Scientific Discovery System\n"
    ris += "ER  - \n\n"

    return ris


def _format_markdown(paper: PaperMetadata, index: int = 0) -> str:
    """Formata paper em formato Markdown."""
    md = f"## {index + 1}. {paper.title}\n\n"

    if paper.authors:
        authors_str = ", ".join(paper.authors[:5])
        if len(paper.authors) > 5:
            authors_str += " et al."
        md += f"**Authors:** {authors_str}\n\n"

    if paper.journal:
        md += f"**Journal:** {paper.journal}\n\n"

    if paper.publication_date:
        md += f"**Date:** {paper.publication_date.strftime('%B %d, %Y')}\n\n"

    if paper.doi:
        md += f"**DOI:** [{paper.doi}](https://doi.org/{paper.doi})\n\n"
    elif paper.url:
        md += f"**URL:** {paper.url}\n\n"

    if paper.abstract:
        md += f"**Abstract:**\n\n{paper.abstract}\n\n"

    if paper.keywords:
        keywords_str = ", ".join(paper.keywords)
        md += f"**Keywords:** {keywords_str}\n\n"

    md += "---\n\n"

    return md


@router.get("/discoveries/bibtex", response_class=PlainTextResponse)
async def export_discoveries_bibtex(
    limit: int = Query(default=50, ge=1, le=500, description="Number of papers to export"),
    min_novelty: float = Query(default=0.7, ge=0.0, le=1.0, description="Minimum novelty score")
):
    """
    Exporta descobertas recentes em formato BibTeX.

    - **limit**: Número máximo de papers
    - **min_novelty**: Score mínimo de novidade

    Returns:
        BibTeX formatted text file
    """
    try:
        engine = get_discovery_engine()

        # Get papers from cache, sorted by novelty
        papers_with_scores = []
        for paper_id, novelty_result in engine.novelty_cache.items():
            if novelty_result.overall_score >= min_novelty:
                paper = engine.paper_cache.get(paper_id)
                if paper:
                    papers_with_scores.append((paper, novelty_result.overall_score))

        # Sort by novelty score descending
        papers_with_scores.sort(key=lambda x: x[1], reverse=True)
        papers = [p[0] for p in papers_with_scores[:limit]]

        if not papers:
            raise HTTPException(status_code=404, detail="No papers found matching criteria")

        # Generate BibTeX
        bibtex_content = f"% DARWIN Scientific Discovery System\n"
        bibtex_content += f"% Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        bibtex_content += f"% Total entries: {len(papers)}\n"
        bibtex_content += f"% Minimum novelty score: {min_novelty}\n\n"

        for idx, paper in enumerate(papers):
            bibtex_content += _format_bibtex_entry(paper, idx)
            bibtex_content += "\n"

        logger.info(f"Exported {len(papers)} papers to BibTeX format")

        return Response(
            content=bibtex_content,
            media_type="application/x-bibtex",
            headers={
                "Content-Disposition": f'attachment; filename="darwin_discoveries_{datetime.now().strftime("%Y%m%d_%H%M%S")}.bib"'
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to export BibTeX: {e}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.get("/discoveries/endnote", response_class=PlainTextResponse)
async def export_discoveries_endnote(
    limit: int = Query(default=50, ge=1, le=500),
    min_novelty: float = Query(default=0.7, ge=0.0, le=1.0)
):
    """
    Exporta descobertas em formato EndNote/RIS.

    Compatible with EndNote, Zotero, Mendeley, etc.
    """
    try:
        engine = get_discovery_engine()

        # Get papers sorted by novelty
        papers_with_scores = []
        for paper_id, novelty_result in engine.novelty_cache.items():
            if novelty_result.overall_score >= min_novelty:
                paper = engine.paper_cache.get(paper_id)
                if paper:
                    papers_with_scores.append((paper, novelty_result.overall_score))

        papers_with_scores.sort(key=lambda x: x[1], reverse=True)
        papers = [p[0] for p in papers_with_scores[:limit]]

        if not papers:
            raise HTTPException(status_code=404, detail="No papers found")

        # Generate RIS
        ris_content = ""
        for idx, paper in enumerate(papers):
            ris_content += _format_endnote(paper, idx)

        logger.info(f"Exported {len(papers)} papers to EndNote/RIS format")

        return Response(
            content=ris_content,
            media_type="application/x-research-info-systems",
            headers={
                "Content-Disposition": f'attachment; filename="darwin_discoveries_{datetime.now().strftime("%Y%m%d_%H%M%S")}.ris"'
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to export EndNote: {e}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.get("/discoveries/markdown", response_class=PlainTextResponse)
async def export_discoveries_markdown(
    limit: int = Query(default=50, ge=1, le=500),
    min_novelty: float = Query(default=0.7, ge=0.0, le=1.0)
):
    """
    Exporta descobertas em formato Markdown.

    Great for documentation, reports, and sharing.
    """
    try:
        engine = get_discovery_engine()

        # Get papers sorted by novelty
        papers_with_scores = []
        for paper_id, novelty_result in engine.novelty_cache.items():
            if novelty_result.overall_score >= min_novelty:
                paper = engine.paper_cache.get(paper_id)
                if paper:
                    papers_with_scores.append((paper, novelty_result.overall_score))

        papers_with_scores.sort(key=lambda x: x[1], reverse=True)
        papers = [p[0] for p in papers_with_scores[:limit]]

        if not papers:
            raise HTTPException(status_code=404, detail="No papers found")

        # Generate Markdown
        md_content = f"# DARWIN Scientific Discoveries\n\n"
        md_content += f"**Exported:** {datetime.now().strftime('%B %d, %Y at %H:%M:%S')}\n\n"
        md_content += f"**Total Papers:** {len(papers)}\n\n"
        md_content += f"**Minimum Novelty Score:** {min_novelty}\n\n"
        md_content += "---\n\n"

        for idx, paper in enumerate(papers):
            md_content += _format_markdown(paper, idx)

        logger.info(f"Exported {len(papers)} papers to Markdown format")

        return Response(
            content=md_content,
            media_type="text/markdown",
            headers={
                "Content-Disposition": f'attachment; filename="darwin_discoveries_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md"'
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to export Markdown: {e}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@router.get("/health")
async def export_health_check():
    """Health check for export tools."""
    return {
        "status": "healthy",
        "service": "export_tools",
        "formats_available": ["bibtex", "endnote", "markdown", "json"],
        "timestamp": datetime.now()
    }
