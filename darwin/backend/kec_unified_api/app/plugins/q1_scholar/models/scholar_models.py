"""
Q1 Scholar Plugin - Pydantic Models
Models for bibliometric analysis and academic research
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum

class PublicationType(str, Enum):
    """Types of academic publications"""
    ARTICLE = "article"
    CONFERENCE_PAPER = "conference_paper"
    BOOK = "book"
    BOOK_CHAPTER = "book_chapter"
    REVIEW = "review"
    PREPRINT = "preprint"
    THESIS = "thesis"
    PATENT = "patent"
    REPORT = "report"

class JournalTier(str, Enum):
    """Journal quality tiers"""
    Q1 = "Q1"
    Q2 = "Q2"
    Q3 = "Q3"
    Q4 = "Q4"
    UNRANKED = "unranked"

class ImpactMetric(str, Enum):
    """Types of impact metrics"""
    CITATIONS = "citations"
    H_INDEX = "h_index"
    I10_INDEX = "i10_index"
    IMPACT_FACTOR = "impact_factor"
    SJR = "sjr"
    SNIP = "snip"
    EIGENFACTOR = "eigenfactor"
    ARTICLE_INFLUENCE = "article_influence"

class Author(BaseModel):
    """Author information"""
    name: str = Field(..., description="Author name")
    orcid: Optional[str] = Field(None, description="ORCID identifier")
    affiliation: Optional[str] = Field(None, description="Author affiliation")
    email: Optional[str] = Field(None, description="Author email")
    h_index: Optional[int] = Field(None, description="Author h-index")
    citation_count: Optional[int] = Field(None, description="Total citation count")

class Journal(BaseModel):
    """Journal information"""
    name: str = Field(..., description="Journal name")
    issn: Optional[str] = Field(None, description="ISSN")
    eissn: Optional[str] = Field(None, description="E-ISSN")
    publisher: Optional[str] = Field(None, description="Publisher")
    tier: Optional[JournalTier] = Field(None, description="Journal tier (Q1-Q4)")
    impact_factor: Optional[float] = Field(None, description="Impact factor")
    sjr: Optional[float] = Field(None, description="SCImago Journal Rank")
    snip: Optional[float] = Field(None, description="Source Normalized Impact per Paper")

class Publication(BaseModel):
    """Academic publication"""
    title: str = Field(..., description="Publication title")
    authors: List[Author] = Field(..., description="List of authors")
    journal: Optional[Journal] = Field(None, description="Journal information")
    publication_type: PublicationType = Field(..., description="Type of publication")
    publication_date: Optional[datetime] = Field(None, description="Publication date")
    doi: Optional[str] = Field(None, description="Digital Object Identifier")
    pmid: Optional[str] = Field(None, description="PubMed ID")
    pmcid: Optional[str] = Field(None, description="PubMed Central ID")
    abstract: Optional[str] = Field(None, description="Abstract")
    keywords: List[str] = Field(default_factory=list, description="Keywords")
    citation_count: int = Field(default=0, description="Number of citations")
    reference_count: int = Field(default=0, description="Number of references")
    url: Optional[HttpUrl] = Field(None, description="Publication URL")
    open_access: bool = Field(default=False, description="Open access status")
    language: str = Field(default="en", description="Publication language")

class ResearchArea(BaseModel):
    """Research area classification"""
    name: str = Field(..., description="Research area name")
    code: Optional[str] = Field(None, description="Research area code")
    parent_area: Optional[str] = Field(None, description="Parent research area")
    sub_areas: List[str] = Field(default_factory=list, description="Sub-research areas")

class Institution(BaseModel):
    """Research institution"""
    name: str = Field(..., description="Institution name")
    country: Optional[str] = Field(None, description="Country")
    city: Optional[str] = Field(None, description="City")
    type: Optional[str] = Field(None, description="Institution type (university, research_center, etc.)")
    ranking: Optional[int] = Field(None, description="Global ranking")
    research_areas: List[ResearchArea] = Field(default_factory=list, description="Research areas")

class CitationNetwork(BaseModel):
    """Citation network analysis"""
    cited_by: List[Publication] = Field(default_factory=list, description="Publications that cite this work")
    references: List[Publication] = Field(default_factory=list, description="Publications referenced by this work")
    co_citations: List[Publication] = Field(default_factory=list, description="Co-cited publications")
    bibliographic_coupling: List[Publication] = Field(default_factory=list, description="Bibliographically coupled publications")

class TrendAnalysis(BaseModel):
    """Research trend analysis"""
    topic: str = Field(..., description="Research topic")
    time_period: str = Field(..., description="Time period analyzed")
    publication_count: int = Field(..., description="Number of publications")
    citation_count: int = Field(..., description="Total citations")
    growth_rate: float = Field(..., description="Growth rate percentage")
    trending_keywords: List[str] = Field(default_factory=list, description="Trending keywords")
    emerging_authors: List[Author] = Field(default_factory=list, description="Emerging authors")
    top_journals: List[Journal] = Field(default_factory=list, description="Top journals in the area")

class CollaborationNetwork(BaseModel):
    """Research collaboration network"""
    authors: List[Author] = Field(..., description="Authors in the network")
    collaborations: List[Dict[str, Any]] = Field(default_factory=list, description="Collaboration relationships")
    institutions: List[Institution] = Field(default_factory=list, description="Institutions in the network")
    countries: List[str] = Field(default_factory=list, description="Countries involved")
    network_metrics: Dict[str, float] = Field(default_factory=dict, description="Network analysis metrics")

class LiteratureSearchRequest(BaseModel):
    """Request for literature search"""
    query: str = Field(..., min_length=3, description="Search query")
    databases: List[str] = Field(default=["scopus", "openalex"], description="Databases to search")
    publication_years: Optional[tuple] = Field(None, description="Publication year range (start, end)")
    publication_types: List[PublicationType] = Field(default_factory=list, description="Types of publications to include")
    journal_tiers: List[JournalTier] = Field(default_factory=list, description="Journal tiers to include")
    max_results: int = Field(default=100, ge=1, le=1000, description="Maximum number of results")
    include_abstracts: bool = Field(default=True, description="Include abstracts in results")
    include_citations: bool = Field(default=True, description="Include citation information")
    language: str = Field(default="en", description="Publication language")

class LiteratureSearchResponse(BaseModel):
    """Response from literature search"""
    publications: List[Publication] = Field(..., description="Found publications")
    total_results: int = Field(..., description="Total number of results found")
    search_time: float = Field(..., description="Search execution time in seconds")
    databases_searched: List[str] = Field(..., description="Databases that were searched")
    search_metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional search metadata")

class ImpactAnalysisRequest(BaseModel):
    """Request for impact analysis"""
    publications: List[Publication] = Field(..., min_length=1, description="Publications to analyze")
    metrics: List[ImpactMetric] = Field(default=[ImpactMetric.CITATIONS, ImpactMetric.H_INDEX], description="Metrics to calculate")
    time_period: Optional[tuple] = Field(None, description="Time period for analysis (start, end)")
    comparison_group: Optional[List[Publication]] = Field(None, description="Publications for comparison")
    include_trends: bool = Field(default=True, description="Include trend analysis")

class ImpactAnalysisResponse(BaseModel):
    """Response from impact analysis"""
    overall_metrics: Dict[str, Union[int, float]] = Field(..., description="Overall impact metrics")
    publication_metrics: List[Dict[str, Any]] = Field(..., description="Metrics for individual publications")
    trends: Optional[TrendAnalysis] = Field(None, description="Trend analysis")
    comparison: Optional[Dict[str, Any]] = Field(None, description="Comparison with reference group")
    analysis_metadata: Dict[str, Any] = Field(default_factory=dict, description="Analysis metadata")

class CollaborationAnalysisRequest(BaseModel):
    """Request for collaboration analysis"""
    authors: List[str] = Field(..., min_length=1, description="Authors to analyze")
    institutions: Optional[List[str]] = Field(None, description="Institutions to include")
    time_period: Optional[tuple] = Field(None, description="Time period for analysis")
    min_collaborations: int = Field(default=1, description="Minimum number of collaborations")
    include_metrics: bool = Field(default=True, description="Include network metrics")

class CollaborationAnalysisResponse(BaseModel):
    """Response from collaboration analysis"""
    collaboration_network: CollaborationNetwork = Field(..., description="Collaboration network")
    network_metrics: Dict[str, float] = Field(..., description="Network analysis metrics")
    top_collaborators: List[Author] = Field(..., description="Top collaborators")
    institutional_analysis: Dict[str, Any] = Field(default_factory=dict, description="Institutional collaboration analysis")
    geographic_analysis: Dict[str, Any] = Field(default_factory=dict, description="Geographic collaboration analysis")

class ResearchGapAnalysisRequest(BaseModel):
    """Request for research gap analysis"""
    topic: str = Field(..., min_length=3, description="Research topic")
    time_period: tuple = Field(..., description="Time period for analysis (start, end)")
    databases: List[str] = Field(default=["scopus", "openalex"], description="Databases to search")
    min_publications: int = Field(default=10, description="Minimum publications for analysis")
    include_predictions: bool = Field(default=True, description="Include future trend predictions")

class ResearchGapAnalysisResponse(BaseModel):
    """Response from research gap analysis"""
    identified_gaps: List[str] = Field(..., description="Identified research gaps")
    understudied_areas: List[str] = Field(..., description="Understudied research areas")
    emerging_topics: List[str] = Field(..., description="Emerging research topics")
    future_directions: List[str] = Field(..., description="Suggested future research directions")
    gap_analysis_metadata: Dict[str, Any] = Field(default_factory=dict, description="Analysis metadata")

class BibliometricReport(BaseModel):
    """Comprehensive bibliometric report"""
    topic: str = Field(..., description="Research topic")
    analysis_period: str = Field(..., description="Analysis period")
    total_publications: int = Field(..., description="Total publications analyzed")
    total_citations: int = Field(..., description="Total citations")
    top_authors: List[Author] = Field(..., description="Top authors in the field")
    top_journals: List[Journal] = Field(..., description="Top journals")
    top_institutions: List[Institution] = Field(..., description="Top institutions")
    research_trends: List[TrendAnalysis] = Field(..., description="Research trends")
    collaboration_network: Optional[CollaborationNetwork] = Field(None, description="Collaboration network")
    impact_metrics: Dict[str, Union[int, float]] = Field(..., description="Impact metrics")
    research_gaps: List[str] = Field(default_factory=list, description="Identified research gaps")
    future_directions: List[str] = Field(default_factory=list, description="Future research directions")
    report_metadata: Dict[str, Any] = Field(default_factory=dict, description="Report metadata")
