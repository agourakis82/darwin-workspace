"""
Q1 Scholar Plugin - Literature Search Router
Endpoints for literature search and bibliometric analysis
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import List, Optional
from ..models.scholar_models import (
    LiteratureSearchRequest, LiteratureSearchResponse, ImpactAnalysisRequest, 
    ImpactAnalysisResponse, PublicationType, JournalTier, ImpactMetric
)
from ..services.literature_search import LiteratureSearchService
from ..services.impact_analyzer import ImpactAnalyzer

router = APIRouter()

def get_literature_search_service():
    return LiteratureSearchService()

def get_impact_analyzer():
    return ImpactAnalyzer()

@router.post("/search", response_model=LiteratureSearchResponse, summary="Search Academic Literature")
async def search_literature(
    query: str = Query(..., min_length=3, description="Search query"),
    databases: List[str] = Query(default=["scopus", "openalex"], description="Databases to search"),
    publication_years: Optional[tuple] = Query(None, description="Publication year range (start, end)"),
    publication_types: List[PublicationType] = Query(default_factory=list, description="Types of publications to include"),
    journal_tiers: List[JournalTier] = Query(default_factory=list, description="Journal tiers to include"),
    max_results: int = Query(default=100, ge=1, le=1000, description="Maximum number of results"),
    include_abstracts: bool = Query(default=True, description="Include abstracts in results"),
    include_citations: bool = Query(default=True, description="Include citation information"),
    language: str = Query(default="en", description="Publication language"),
    service: LiteratureSearchService = Depends(get_literature_search_service)
):
    """
    Search academic literature across multiple databases.
    
    This endpoint searches across multiple academic databases including:
    - Scopus: Comprehensive scientific literature database
    - OpenAlex: Open academic database with free access
    - PubMed: Biomedical literature database
    
    **Search Capabilities:**
    - Multi-database search with unified results
    - Advanced filtering by publication type, journal tier, and year
    - Automatic deduplication across databases
    - Comprehensive metadata extraction
    - Rate limiting and error handling
    
    **Example Queries:**
    - "biomaterials AND tissue engineering"
    - "machine learning AND drug discovery"
    - "solar activity AND mental health"
    - "philosophy AND artificial intelligence"
    
    **Filters:**
    - Publication types: article, conference_paper, book, review, etc.
    - Journal tiers: Q1, Q2, Q3, Q4
    - Publication years: Custom date range
    - Language: English, Spanish, French, etc.
    """
    try:
        request = LiteratureSearchRequest(
            query=query,
            databases=databases,
            publication_years=publication_years,
            publication_types=publication_types,
            journal_tiers=journal_tiers,
            max_results=max_results,
            include_abstracts=include_abstracts,
            include_citations=include_citations,
            language=language
        )
        
        result = await service.search_literature(request)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching literature: {str(e)}")

@router.post("/analyze-impact", response_model=ImpactAnalysisResponse, summary="Analyze Research Impact")
async def analyze_impact(
    publications: List[dict] = Body(..., min_length=1, description="Publications to analyze"),
    metrics: List[ImpactMetric] = Body(default=[ImpactMetric.CITATIONS, ImpactMetric.H_INDEX], description="Metrics to calculate"),
    time_period: Optional[tuple] = Body(None, description="Time period for analysis (start, end)"),
    comparison_group: Optional[List[dict]] = Body(None, description="Publications for comparison"),
    include_trends: bool = Body(default=True, description="Include trend analysis"),
    analyzer: ImpactAnalyzer = Depends(get_impact_analyzer)
):
    """
    Analyze research impact and bibliometric metrics.
    
    This endpoint provides comprehensive impact analysis including:
    - Citation metrics (total, average, median, h-index, i10-index, g-index)
    - Altmetric metrics (social media mentions, news coverage)
    - Journal impact factors and rankings
    - Trend analysis over time
    - Comparison with reference groups
    
    **Available Metrics:**
    - citations: Total citation count
    - h_index: H-index calculation
    - i10_index: I10-index (publications with 10+ citations)
    - impact_factor: Journal impact factor
    - sjr: SCImago Journal Rank
    - snip: Source Normalized Impact per Paper
    - eigenfactor: Eigenfactor score
    - article_influence: Article influence score
    
    **Analysis Features:**
    - Individual publication metrics
    - Overall portfolio metrics
    - Trend analysis and growth rates
    - Comparative analysis with reference groups
    - Percentile rankings
    - Network analysis capabilities
    """
    try:
        # Convert dict publications to Publication objects
        from ..models.scholar_models import Publication, Author, Journal, PublicationType
        
        publication_objects = []
        for pub_dict in publications:
            # Extract authors
            authors = []
            for author_dict in pub_dict.get("authors", []):
                authors.append(Author(
                    name=author_dict.get("name", ""),
                    orcid=author_dict.get("orcid"),
                    affiliation=author_dict.get("affiliation"),
                    h_index=author_dict.get("h_index"),
                    citation_count=author_dict.get("citation_count")
                ))
            
            # Extract journal
            journal = None
            if pub_dict.get("journal"):
                journal_dict = pub_dict["journal"]
                journal = Journal(
                    name=journal_dict.get("name", ""),
                    issn=journal_dict.get("issn"),
                    eissn=journal_dict.get("eissn"),
                    publisher=journal_dict.get("publisher"),
                    tier=journal_dict.get("tier"),
                    impact_factor=journal_dict.get("impact_factor"),
                    sjr=journal_dict.get("sjr"),
                    snip=journal_dict.get("snip")
                )
            
            # Create publication object
            pub = Publication(
                title=pub_dict.get("title", ""),
                authors=authors,
                journal=journal,
                publication_type=PublicationType(pub_dict.get("publication_type", "article")),
                publication_date=pub_dict.get("publication_date"),
                doi=pub_dict.get("doi"),
                pmid=pub_dict.get("pmid"),
                pmcid=pub_dict.get("pmcid"),
                abstract=pub_dict.get("abstract"),
                keywords=pub_dict.get("keywords", []),
                citation_count=pub_dict.get("citation_count", 0),
                reference_count=pub_dict.get("reference_count", 0),
                url=pub_dict.get("url"),
                open_access=pub_dict.get("open_access", False),
                language=pub_dict.get("language", "en")
            )
            publication_objects.append(pub)
        
        # Convert comparison group if provided
        comparison_objects = None
        if comparison_group:
            comparison_objects = []
            for pub_dict in comparison_group:
                # Similar conversion logic as above
                authors = []
                for author_dict in pub_dict.get("authors", []):
                    authors.append(Author(
                        name=author_dict.get("name", ""),
                        orcid=author_dict.get("orcid"),
                        affiliation=author_dict.get("affiliation"),
                        h_index=author_dict.get("h_index"),
                        citation_count=author_dict.get("citation_count")
                    ))
                
                journal = None
                if pub_dict.get("journal"):
                    journal_dict = pub_dict["journal"]
                    journal = Journal(
                        name=journal_dict.get("name", ""),
                        issn=journal_dict.get("issn"),
                        eissn=journal_dict.get("eissn"),
                        publisher=journal_dict.get("publisher"),
                        tier=journal_dict.get("tier"),
                        impact_factor=journal_dict.get("impact_factor"),
                        sjr=journal_dict.get("sjr"),
                        snip=journal_dict.get("snip")
                    )
                
                pub = Publication(
                    title=pub_dict.get("title", ""),
                    authors=authors,
                    journal=journal,
                    publication_type=PublicationType(pub_dict.get("publication_type", "article")),
                    publication_date=pub_dict.get("publication_date"),
                    doi=pub_dict.get("doi"),
                    pmid=pub_dict.get("pmid"),
                    pmcid=pub_dict.get("pmcid"),
                    abstract=pub_dict.get("abstract"),
                    keywords=pub_dict.get("keywords", []),
                    citation_count=pub_dict.get("citation_count", 0),
                    reference_count=pub_dict.get("reference_count", 0),
                    url=pub_dict.get("url"),
                    open_access=pub_dict.get("open_access", False),
                    language=pub_dict.get("language", "en")
                )
                comparison_objects.append(pub)
        
        request = ImpactAnalysisRequest(
            publications=publication_objects,
            metrics=metrics,
            time_period=time_period,
            comparison_group=comparison_objects,
            include_trends=include_trends
        )
        
        result = await analyzer.analyze_impact(request)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing impact: {str(e)}")

@router.get("/databases", summary="Get Available Databases")
async def get_available_databases():
    """
    Get list of available academic databases for literature search.
    
    Returns information about each database including:
    - Database name and description
    - Coverage and specialties
    - API access requirements
    - Rate limits and usage policies
    - Supported search features
    """
    try:
        databases = [
            {
                "name": "scopus",
                "display_name": "Scopus",
                "description": "Comprehensive scientific literature database by Elsevier",
                "coverage": "Scientific, technical, medical, and social sciences literature",
                "specialties": ["Biomedical sciences", "Engineering", "Social sciences", "Arts and humanities"],
                "api_access": "Requires API key",
                "rate_limits": "9 requests/second, 20,000 requests/week",
                "features": ["Advanced search", "Citation analysis", "Author profiles", "Journal metrics"],
                "cost": "Paid subscription required"
            },
            {
                "name": "openalex",
                "display_name": "OpenAlex",
                "description": "Open academic database with free access to scholarly works",
                "coverage": "All academic disciplines with open access focus",
                "specialties": ["Open access publications", "All disciplines", "Free access"],
                "api_access": "Free with registration",
                "rate_limits": "10 requests/second, 100,000 requests/day",
                "features": ["Free access", "Comprehensive coverage", "Open data", "API access"],
                "cost": "Free"
            },
            {
                "name": "pubmed",
                "display_name": "PubMed",
                "description": "Biomedical literature database by the National Library of Medicine",
                "coverage": "Biomedical and life sciences literature",
                "specialties": ["Medicine", "Biology", "Biochemistry", "Pharmacology"],
                "api_access": "Free with rate limits",
                "rate_limits": "3 requests/second, 10,000 requests/day",
                "features": ["Medical literature", "Clinical studies", "Biomedical research", "Free access"],
                "cost": "Free"
            }
        ]
        
        return {
            "databases": databases,
            "total_count": len(databases),
            "recommended_combination": "scopus + openalex for comprehensive coverage",
            "free_options": ["openalex", "pubmed"],
            "premium_options": ["scopus"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving databases: {str(e)}")

@router.get("/publication-types", summary="Get Available Publication Types")
async def get_publication_types():
    """
    Get list of available publication types for filtering.
    """
    try:
        publication_types = [
            {
                "type": "article",
                "name": "Journal Article",
                "description": "Peer-reviewed articles published in academic journals",
                "typical_length": "3000-8000 words",
                "review_process": "Peer review required"
            },
            {
                "type": "conference_paper",
                "name": "Conference Paper",
                "description": "Papers presented at academic conferences",
                "typical_length": "2000-6000 words",
                "review_process": "Conference peer review"
            },
            {
                "type": "book",
                "name": "Book",
                "description": "Complete books on academic topics",
                "typical_length": "50,000+ words",
                "review_process": "Editorial review"
            },
            {
                "type": "book_chapter",
                "name": "Book Chapter",
                "description": "Chapters in edited academic books",
                "typical_length": "5000-15000 words",
                "review_process": "Editorial review"
            },
            {
                "type": "review",
                "name": "Review Article",
                "description": "Comprehensive reviews of existing literature",
                "typical_length": "5000-20000 words",
                "review_process": "Peer review required"
            },
            {
                "type": "preprint",
                "name": "Preprint",
                "description": "Unpublished manuscripts shared before peer review",
                "typical_length": "Variable",
                "review_process": "No peer review"
            },
            {
                "type": "thesis",
                "name": "Thesis/Dissertation",
                "description": "Academic theses and dissertations",
                "typical_length": "50,000+ words",
                "review_process": "Academic committee review"
            },
            {
                "type": "patent",
                "name": "Patent",
                "description": "Patent documents and applications",
                "typical_length": "Variable",
                "review_process": "Patent office review"
            },
            {
                "type": "report",
                "name": "Technical Report",
                "description": "Technical and research reports",
                "typical_length": "Variable",
                "review_process": "Internal review"
            }
        ]
        
        return {
            "publication_types": publication_types,
            "total_count": len(publication_types)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving publication types: {str(e)}")

@router.get("/journal-tiers", summary="Get Journal Quality Tiers")
async def get_journal_tiers():
    """
    Get information about journal quality tiers and rankings.
    """
    try:
        journal_tiers = [
            {
                "tier": "Q1",
                "name": "Quartile 1",
                "description": "Top 25% of journals in a subject area",
                "characteristics": ["Highest impact", "Most prestigious", "Rigorous peer review", "High citation rates"],
                "typical_impact_factor": "> 3.0",
                "acceptance_rate": "5-15%"
            },
            {
                "tier": "Q2",
                "name": "Quartile 2",
                "description": "Second quartile (25-50%) of journals in a subject area",
                "characteristics": ["High quality", "Good reputation", "Strong peer review", "Moderate citation rates"],
                "typical_impact_factor": "1.5-3.0",
                "acceptance_rate": "15-30%"
            },
            {
                "tier": "Q3",
                "name": "Quartile 3",
                "description": "Third quartile (50-75%) of journals in a subject area",
                "characteristics": ["Moderate quality", "Established journals", "Standard peer review", "Lower citation rates"],
                "typical_impact_factor": "0.5-1.5",
                "acceptance_rate": "30-50%"
            },
            {
                "tier": "Q4",
                "name": "Quartile 4",
                "description": "Bottom quartile (75-100%) of journals in a subject area",
                "characteristics": ["Lower quality", "Newer journals", "Basic peer review", "Limited citation rates"],
                "typical_impact_factor": "< 0.5",
                "acceptance_rate": "50-80%"
            },
            {
                "tier": "unranked",
                "name": "Unranked",
                "description": "Journals not included in ranking systems",
                "characteristics": ["New journals", "Specialized journals", "Regional journals", "Limited indexing"],
                "typical_impact_factor": "Not available",
                "acceptance_rate": "Variable"
            }
        ]
        
        return {
            "journal_tiers": journal_tiers,
            "total_count": len(journal_tiers),
            "ranking_systems": ["SCImago Journal Rank", "Journal Citation Reports", "CiteScore"],
            "note": "Tier rankings are subject-specific and may vary by discipline"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving journal tiers: {str(e)}")

@router.get("/impact-metrics", summary="Get Available Impact Metrics")
async def get_impact_metrics():
    """
    Get information about available impact metrics for analysis.
    """
    try:
        impact_metrics = [
            {
                "metric": "citations",
                "name": "Citation Count",
                "description": "Total number of times a publication has been cited",
                "calculation": "Sum of all citations received",
                "use_case": "Measure of research impact and influence"
            },
            {
                "metric": "h_index",
                "name": "H-Index",
                "description": "Number of publications with at least h citations each",
                "calculation": "Maximum h where h publications have ≥h citations",
                "use_case": "Measure of researcher productivity and impact"
            },
            {
                "metric": "i10_index",
                "name": "I10-Index",
                "description": "Number of publications with at least 10 citations",
                "calculation": "Count of publications with ≥10 citations",
                "use_case": "Measure of high-impact publications"
            },
            {
                "metric": "impact_factor",
                "name": "Impact Factor",
                "description": "Average number of citations per article in a journal",
                "calculation": "Citations in year Y to articles published in years Y-1 and Y-2 / Articles published in years Y-1 and Y-2",
                "use_case": "Measure of journal quality and prestige"
            },
            {
                "metric": "sjr",
                "name": "SCImago Journal Rank",
                "description": "Journal ranking based on citation network analysis",
                "calculation": "Weighted citations considering journal prestige",
                "use_case": "Alternative to impact factor with network analysis"
            },
            {
                "metric": "snip",
                "name": "Source Normalized Impact per Paper",
                "description": "Citation impact normalized by subject field",
                "calculation": "Citations per paper / Average citations per paper in subject field",
                "use_case": "Field-normalized impact measurement"
            },
            {
                "metric": "eigenfactor",
                "name": "Eigenfactor Score",
                "description": "Journal ranking based on citation network analysis",
                "calculation": "Network analysis of citation relationships",
                "use_case": "Measure of journal influence in citation network"
            },
            {
                "metric": "article_influence",
                "name": "Article Influence Score",
                "description": "Average influence of articles in a journal",
                "calculation": "Eigenfactor score / Fraction of articles in journal",
                "use_case": "Per-article influence measurement"
            }
        ]
        
        return {
            "impact_metrics": impact_metrics,
            "total_count": len(impact_metrics),
            "categories": {
                "citation_metrics": ["citations", "h_index", "i10_index"],
                "journal_metrics": ["impact_factor", "sjr", "snip", "eigenfactor", "article_influence"]
            },
            "recommended_combination": "citations + h_index + impact_factor for comprehensive analysis"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving impact metrics: {str(e)}")

@router.get("/health", summary="Literature Search Health Check")
async def health_check():
    """
    Health check endpoint for the literature search service.
    """
    return {
        "status": "healthy",
        "service": "Literature Search",
        "version": "1.0.0",
        "endpoints": [
            "/search",
            "/analyze-impact",
            "/databases",
            "/publication-types",
            "/journal-tiers",
            "/impact-metrics"
        ],
        "capabilities": [
            "Multi-database literature search",
            "Advanced filtering and deduplication",
            "Comprehensive impact analysis",
            "Bibliometric metrics calculation",
            "Trend analysis and comparison",
            "Rate limiting and error handling"
        ],
        "supported_databases": ["scopus", "openalex", "pubmed"],
        "supported_metrics": ["citations", "h_index", "i10_index", "impact_factor", "sjr", "snip", "eigenfactor", "article_influence"]
    }
