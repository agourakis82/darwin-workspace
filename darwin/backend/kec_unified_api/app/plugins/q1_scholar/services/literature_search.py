"""
Q1 Scholar Plugin - Literature Search Service
Service for searching academic literature across multiple databases
"""

import asyncio
import aiohttp
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from ..models.scholar_models import (
    LiteratureSearchRequest, LiteratureSearchResponse, Publication, Author, Journal,
    PublicationType, JournalTier
)

logger = logging.getLogger(__name__)

class LiteratureSearchService:
    """Service for searching academic literature across multiple databases"""
    
    def __init__(self):
        self.scopus_base_url = "https://api.elsevier.com/content/search/scopus"
        self.openalex_base_url = "https://api.openalex.org"
        self.pubmed_base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
        
        # API keys (should be in environment variables)
        self.scopus_api_key = "your_scopus_api_key"  # Replace with actual API key
        self.openalex_api_key = "your_openalex_api_key"  # Replace with actual API key
        
        # Rate limiting
        self.rate_limits = {
            "scopus": {"requests_per_second": 9, "requests_per_week": 20000},
            "openalex": {"requests_per_second": 10, "requests_per_day": 100000},
            "pubmed": {"requests_per_second": 3, "requests_per_day": 10000}
        }
        
        self.last_request_times = {
            "scopus": datetime.min,
            "openalex": datetime.min,
            "pubmed": datetime.min
        }

    async def _rate_limit(self, database: str):
        """Implement rate limiting for API requests"""
        now = datetime.now()
        last_request = self.last_request_times[database]
        min_interval = 1.0 / self.rate_limits[database]["requests_per_second"]
        
        time_since_last = (now - last_request).total_seconds()
        if time_since_last < min_interval:
            await asyncio.sleep(min_interval - time_since_last)
        
        self.last_request_times[database] = datetime.now()

    async def _search_scopus(self, query: str, max_results: int = 100) -> List[Publication]:
        """Search Scopus database"""
        try:
            await self._rate_limit("scopus")
            
            params = {
                "query": query,
                "count": min(max_results, 25),  # Scopus limit per request
                "start": 0,
                "field": "dc:title,dc:creator,prism:publicationName,prism:coverDate,dc:identifier,dc:description,prism:doi,prism:issn,prism:eIssn,prism:aggregationType,prism:doi,citedby-count,prism:url"
            }
            
            headers = {
                "Accept": "application/json",
                "X-ELS-APIKey": self.scopus_api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.scopus_base_url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_scopus_results(data)
                    else:
                        logger.error(f"Scopus API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error searching Scopus: {e}")
            return []

    async def _search_openalex(self, query: str, max_results: int = 100) -> List[Publication]:
        """Search OpenAlex database"""
        try:
            await self._rate_limit("openalex")
            
            params = {
                "search": query,
                "per_page": min(max_results, 200),  # OpenAlex limit per request
                "page": 1,
                "select": "id,title,authorships,primary_location,publication_date,doi,abstract_inverted_index,cited_by_count,type,language,open_access"
            }
            
            headers = {
                "Accept": "application/json",
                "User-Agent": "Q1ScholarPlugin/1.0 (mailto:your-email@example.com)"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.openalex_base_url}/works", params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_openalex_results(data)
                    else:
                        logger.error(f"OpenAlex API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error searching OpenAlex: {e}")
            return []

    async def _search_pubmed(self, query: str, max_results: int = 100) -> List[Publication]:
        """Search PubMed database"""
        try:
            await self._rate_limit("pubmed")
            
            # First, search for PMIDs
            search_params = {
                "db": "pubmed",
                "term": query,
                "retmax": min(max_results, 10000),
                "retmode": "json"
            }
            
            async with aiohttp.ClientSession() as session:
                # Search for PMIDs
                async with session.get(f"{self.pubmed_base_url}/esearch.fcgi", params=search_params) as response:
                    if response.status == 200:
                        search_data = await response.json()
                        pmids = search_data.get("esearchresult", {}).get("idlist", [])
                        
                        if not pmids:
                            return []
                        
                        # Fetch detailed information
                        fetch_params = {
                            "db": "pubmed",
                            "id": ",".join(pmids[:max_results]),
                            "retmode": "json",
                            "rettype": "abstract"
                        }
                        
                        async with session.get(f"{self.pubmed_base_url}/efetch.fcgi", params=fetch_params) as fetch_response:
                            if fetch_response.status == 200:
                                fetch_data = await fetch_response.json()
                                return self._parse_pubmed_results(fetch_data)
                            else:
                                logger.error(f"PubMed fetch error: {fetch_response.status}")
                                return []
                    else:
                        logger.error(f"PubMed search error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error searching PubMed: {e}")
            return []

    def _parse_scopus_results(self, data: Dict[str, Any]) -> List[Publication]:
        """Parse Scopus API results"""
        publications = []
        
        entries = data.get("search-results", {}).get("entry", [])
        if not isinstance(entries, list):
            entries = [entries]
        
        for entry in entries:
            try:
                # Extract basic information
                title = entry.get("dc:title", "No title")
                authors = self._parse_scopus_authors(entry.get("dc:creator", ""))
                journal_name = entry.get("prism:publicationName", "")
                publication_date = entry.get("prism:coverDate", "")
                doi = entry.get("prism:doi", "")
                abstract = entry.get("dc:description", "")
                citation_count = int(entry.get("citedby-count", 0))
                url = entry.get("prism:url", "")
                publication_type = self._map_scopus_type(entry.get("prism:aggregationType", ""))
                
                # Create journal object
                journal = None
                if journal_name:
                    journal = Journal(
                        name=journal_name,
                        issn=entry.get("prism:issn", ""),
                        eissn=entry.get("prism:eIssn", "")
                    )
                
                # Create publication object
                publication = Publication(
                    title=title,
                    authors=authors,
                    journal=journal,
                    publication_type=publication_type,
                    publication_date=datetime.strptime(publication_date, "%Y-%m-%d") if publication_date else None,
                    doi=doi,
                    abstract=abstract,
                    citation_count=citation_count,
                    url=url,
                    open_access=False  # Scopus doesn't provide this info directly
                )
                
                publications.append(publication)
                
            except Exception as e:
                logger.error(f"Error parsing Scopus entry: {e}")
                continue
        
        return publications

    def _parse_openalex_results(self, data: Dict[str, Any]) -> List[Publication]:
        """Parse OpenAlex API results"""
        publications = []
        
        works = data.get("results", [])
        
        for work in works:
            try:
                # Extract basic information
                title = work.get("title", "No title")
                authors = self._parse_openalex_authors(work.get("authorships", []))
                publication_date = work.get("publication_date", "")
                doi = work.get("doi", "")
                abstract = self._reconstruct_abstract(work.get("abstract_inverted_index", {}))
                citation_count = work.get("cited_by_count", 0)
                publication_type = self._map_openalex_type(work.get("type", ""))
                open_access = work.get("open_access", {}).get("is_oa", False)
                language = work.get("language", "en")
                
                # Extract journal information
                journal = None
                primary_location = work.get("primary_location", {})
                if primary_location:
                    source = primary_location.get("source", {})
                    if source:
                        journal = Journal(
                            name=source.get("display_name", ""),
                            issn=source.get("issn_l", ""),
                            eissn=source.get("issn", [""])[0] if source.get("issn") else ""
                        )
                
                # Create publication object
                publication = Publication(
                    title=title,
                    authors=authors,
                    journal=journal,
                    publication_type=publication_type,
                    publication_date=datetime.strptime(publication_date, "%Y-%m-%d") if publication_date else None,
                    doi=doi,
                    abstract=abstract,
                    citation_count=citation_count,
                    open_access=open_access,
                    language=language
                )
                
                publications.append(publication)
                
            except Exception as e:
                logger.error(f"Error parsing OpenAlex entry: {e}")
                continue
        
        return publications

    def _parse_pubmed_results(self, data: Dict[str, Any]) -> List[Publication]:
        """Parse PubMed API results"""
        publications = []
        
        articles = data.get("PubmedArticleSet", {}).get("PubmedArticle", [])
        if not isinstance(articles, list):
            articles = [articles]
        
        for article in articles:
            try:
                medline_citation = article.get("MedlineCitation", {})
                article_data = medline_citation.get("Article", {})
                
                # Extract basic information
                title = article_data.get("ArticleTitle", "No title")
                authors = self._parse_pubmed_authors(article_data.get("AuthorList", {}).get("Author", []))
                journal_data = article_data.get("Journal", {})
                journal_name = journal_data.get("Title", "")
                publication_date = self._extract_pubmed_date(article_data.get("JournalIssue", {}).get("PubDate", {}))
                abstract = self._extract_pubmed_abstract(article_data.get("Abstract", {}))
                pmid = medline_citation.get("PMID", {}).get("#text", "")
                language = article_data.get("Language", ["en"])[0] if article_data.get("Language") else "en"
                
                # Create journal object
                journal = None
                if journal_name:
                    journal = Journal(
                        name=journal_name,
                        issn=journal_data.get("ISSN", {}).get("#text", ""),
                        eissn=journal_data.get("ISSN", {}).get("@IssnType", "")
                    )
                
                # Create publication object
                publication = Publication(
                    title=title,
                    authors=authors,
                    journal=journal,
                    publication_type=PublicationType.ARTICLE,
                    publication_date=publication_date,
                    pmid=pmid,
                    abstract=abstract,
                    language=language
                )
                
                publications.append(publication)
                
            except Exception as e:
                logger.error(f"Error parsing PubMed entry: {e}")
                continue
        
        return publications

    def _parse_scopus_authors(self, creator_string: str) -> List[Author]:
        """Parse Scopus author string"""
        authors = []
        if creator_string:
            author_names = creator_string.split("; ")
            for name in author_names:
                if name.strip():
                    authors.append(Author(name=name.strip()))
        return authors

    def _parse_openalex_authors(self, authorships: List[Dict[str, Any]]) -> List[Author]:
        """Parse OpenAlex authorships"""
        authors = []
        for authorship in authorships:
            author_data = authorship.get("author", {})
            if author_data:
                name = author_data.get("display_name", "")
                orcid = author_data.get("orcid", "")
                affiliation = ""
                
                # Get primary affiliation
                institutions = authorship.get("institutions", [])
                if institutions:
                    affiliation = institutions[0].get("display_name", "")
                
                authors.append(Author(
                    name=name,
                    orcid=orcid,
                    affiliation=affiliation
                ))
        return authors

    def _parse_pubmed_authors(self, author_list: List[Dict[str, Any]]) -> List[Author]:
        """Parse PubMed author list"""
        authors = []
        for author in author_list:
            if author:
                last_name = author.get("LastName", "")
                first_name = author.get("ForeName", "")
                name = f"{first_name} {last_name}".strip()
                
                if name:
                    authors.append(Author(name=name))
        return authors

    def _reconstruct_abstract(self, abstract_index: Dict[str, List[int]]) -> str:
        """Reconstruct abstract from OpenAlex inverted index"""
        if not abstract_index:
            return ""
        
        # Create a list of (word, position) tuples
        word_positions = []
        for word, positions in abstract_index.items():
            for pos in positions:
                word_positions.append((pos, word))
        
        # Sort by position and join words
        word_positions.sort()
        return " ".join([word for pos, word in word_positions])

    def _extract_pubmed_date(self, pub_date: Dict[str, Any]) -> Optional[datetime]:
        """Extract publication date from PubMed data"""
        try:
            year = pub_date.get("Year", "")
            month = pub_date.get("Month", "01")
            day = pub_date.get("Day", "01")
            
            if year:
                return datetime.strptime(f"{year}-{month}-{day}", "%Y-%m-%d")
        except:
            pass
        return None

    def _extract_pubmed_abstract(self, abstract_data: Dict[str, Any]) -> str:
        """Extract abstract from PubMed data"""
        abstract_texts = abstract_data.get("AbstractText", [])
        if not isinstance(abstract_texts, list):
            abstract_texts = [abstract_texts]
        
        return " ".join([text.get("#text", "") for text in abstract_texts if text])

    def _map_scopus_type(self, aggregation_type: str) -> PublicationType:
        """Map Scopus aggregation type to PublicationType"""
        type_mapping = {
            "Journal": PublicationType.ARTICLE,
            "Conference Proceeding": PublicationType.CONFERENCE_PAPER,
            "Book": PublicationType.BOOK,
            "Book Series": PublicationType.BOOK_CHAPTER,
            "Trade Publication": PublicationType.ARTICLE,
            "Report": PublicationType.REPORT
        }
        return type_mapping.get(aggregation_type, PublicationType.ARTICLE)

    def _map_openalex_type(self, work_type: str) -> PublicationType:
        """Map OpenAlex work type to PublicationType"""
        type_mapping = {
            "journal-article": PublicationType.ARTICLE,
            "proceedings-article": PublicationType.CONFERENCE_PAPER,
            "book": PublicationType.BOOK,
            "book-chapter": PublicationType.BOOK_CHAPTER,
            "review": PublicationType.REVIEW,
            "preprint": PublicationType.PREPRINT,
            "dissertation": PublicationType.THESIS,
            "report": PublicationType.REPORT
        }
        return type_mapping.get(work_type, PublicationType.ARTICLE)

    async def search_literature(self, request: LiteratureSearchRequest) -> LiteratureSearchResponse:
        """Search literature across multiple databases"""
        start_time = datetime.now()
        
        # Search each database
        search_tasks = []
        
        if "scopus" in request.databases:
            search_tasks.append(self._search_scopus(request.query, request.max_results))
        
        if "openalex" in request.databases:
            search_tasks.append(self._search_openalex(request.query, request.max_results))
        
        if "pubmed" in request.databases:
            search_tasks.append(self._search_pubmed(request.query, request.max_results))
        
        # Execute searches concurrently
        results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        # Combine results
        all_publications = []
        for result in results:
            if isinstance(result, list):
                all_publications.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Search error: {result}")
        
        # Remove duplicates based on DOI or title
        unique_publications = self._remove_duplicates(all_publications)
        
        # Apply filters
        filtered_publications = self._apply_filters(unique_publications, request)
        
        # Limit results
        if len(filtered_publications) > request.max_results:
            filtered_publications = filtered_publications[:request.max_results]
        
        search_time = (datetime.now() - start_time).total_seconds()
        
        return LiteratureSearchResponse(
            publications=filtered_publications,
            total_results=len(filtered_publications),
            search_time=search_time,
            databases_searched=request.databases,
            search_metadata={
                "query": request.query,
                "filters_applied": {
                    "publication_types": [pt.value for pt in request.publication_types],
                    "journal_tiers": [jt.value for jt in request.journal_tiers],
                    "publication_years": request.publication_years,
                    "language": request.language
                }
            }
        )

    def _remove_duplicates(self, publications: List[Publication]) -> List[Publication]:
        """Remove duplicate publications"""
        seen_dois = set()
        seen_titles = set()
        unique_publications = []
        
        for pub in publications:
            # Use DOI as primary identifier
            if pub.doi and pub.doi in seen_dois:
                continue
            
            # Use title as secondary identifier
            title_lower = pub.title.lower().strip()
            if title_lower in seen_titles:
                continue
            
            if pub.doi:
                seen_dois.add(pub.doi)
            seen_titles.add(title_lower)
            unique_publications.append(pub)
        
        return unique_publications

    def _apply_filters(self, publications: List[Publication], request: LiteratureSearchRequest) -> List[Publication]:
        """Apply filters to publications"""
        filtered = []
        
        for pub in publications:
            # Publication type filter
            if request.publication_types and pub.publication_type not in request.publication_types:
                continue
            
            # Language filter
            if request.language != "all" and pub.language != request.language:
                continue
            
            # Publication year filter
            if request.publication_years and pub.publication_date:
                year = pub.publication_date.year
                start_year, end_year = request.publication_years
                if not (start_year <= year <= end_year):
                    continue
            
            # Journal tier filter (would need additional data)
            # This is a placeholder - would need journal ranking data
            
            filtered.append(pub)
        
        return filtered

    async def get_publication_details(self, doi: str) -> Optional[Publication]:
        """Get detailed information for a specific publication by DOI"""
        try:
            # Try multiple databases to get the most complete information
            for database in ["openalex", "scopus", "pubmed"]:
                try:
                    if database == "openalex":
                        publication = await self._get_openalex_publication(doi)
                    elif database == "scopus":
                        publication = await self._get_scopus_publication(doi)
                    elif database == "pubmed":
                        publication = await self._get_pubmed_publication(doi)
                    
                    if publication:
                        return publication
                except Exception as e:
                    logger.warning(f"Failed to get publication from {database}: {e}")
                    continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting publication details: {e}")
            return None

    async def _get_openalex_publication(self, doi: str) -> Optional[Publication]:
        """Get publication from OpenAlex by DOI"""
        try:
            await self._rate_limit("openalex")
            
            # Clean DOI
            clean_doi = doi.replace("https://doi.org/", "").replace("http://dx.doi.org/", "")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.openalex_base_url}/works/doi:{clean_doi}") as response:
                    if response.status == 200:
                        data = await response.json()
                        if data:
                            return self._parse_openalex_results({"results": [data]})[0]
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting OpenAlex publication: {e}")
            return None

    async def _get_scopus_publication(self, doi: str) -> Optional[Publication]:
        """Get publication from Scopus by DOI"""
        try:
            await self._rate_limit("scopus")
            
            params = {
                "query": f"DOI({doi})",
                "count": 1,
                "start": 0
            }
            
            headers = {
                "Accept": "application/json",
                "X-ELS-APIKey": self.scopus_api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.scopus_base_url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        publications = self._parse_scopus_results(data)
                        return publications[0] if publications else None
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting Scopus publication: {e}")
            return None

    async def _get_pubmed_publication(self, doi: str) -> Optional[Publication]:
        """Get publication from PubMed by DOI"""
        try:
            await self._rate_limit("pubmed")
            
            # Search for PMID by DOI
            search_params = {
                "db": "pubmed",
                "term": f"{doi}[DOI]",
                "retmax": 1,
                "retmode": "json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.pubmed_base_url}/esearch.fcgi", params=search_params) as response:
                    if response.status == 200:
                        search_data = await response.json()
                        pmids = search_data.get("esearchresult", {}).get("idlist", [])
                        
                        if pmids:
                            # Fetch detailed information
                            fetch_params = {
                                "db": "pubmed",
                                "id": pmids[0],
                                "retmode": "json",
                                "rettype": "abstract"
                            }
                            
                            async with session.get(f"{self.pubmed_base_url}/efetch.fcgi", params=fetch_params) as fetch_response:
                                if fetch_response.status == 200:
                                    fetch_data = await fetch_response.json()
                                    publications = self._parse_pubmed_results(fetch_data)
                                    return publications[0] if publications else None
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting PubMed publication: {e}")
            return None

    async def search_author_publications(self, author_name: str, max_results: int = 50) -> List[Publication]:
        """Search for publications by a specific author"""
        try:
            # Search across databases for author publications
            search_tasks = []
            
            # OpenAlex author search
            search_tasks.append(self._search_openalex_author(author_name, max_results))
            
            # Scopus author search
            search_tasks.append(self._search_scopus_author(author_name, max_results))
            
            # Execute searches concurrently
            results = await asyncio.gather(*search_tasks, return_exceptions=True)
            
            # Combine and deduplicate results
            all_publications = []
            for result in results:
                if isinstance(result, list):
                    all_publications.extend(result)
                elif isinstance(result, Exception):
                    logger.error(f"Author search error: {result}")
            
            # Remove duplicates
            unique_publications = self._remove_duplicates(all_publications)
            
            return unique_publications[:max_results]
            
        except Exception as e:
            logger.error(f"Error searching author publications: {e}")
            return []

    async def _search_openalex_author(self, author_name: str, max_results: int) -> List[Publication]:
        """Search OpenAlex for author publications"""
        try:
            await self._rate_limit("openalex")
            
            params = {
                "search": author_name,
                "per_page": min(max_results, 200),
                "page": 1,
                "select": "id,title,authorships,primary_location,publication_date,doi,abstract_inverted_index,cited_by_count,type"
            }
            
            headers = {
                "Accept": "application/json",
                "User-Agent": "Q1ScholarPlugin/1.0 (mailto:your-email@example.com)"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.openalex_base_url}/works", params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_openalex_results(data)
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching OpenAlex author: {e}")
            return []

    async def _search_scopus_author(self, author_name: str, max_results: int) -> List[Publication]:
        """Search Scopus for author publications"""
        try:
            await self._rate_limit("scopus")
            
            params = {
                "query": f"AUTH({author_name})",
                "count": min(max_results, 25),
                "start": 0
            }
            
            headers = {
                "Accept": "application/json",
                "X-ELS-APIKey": self.scopus_api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.scopus_base_url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_scopus_results(data)
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching Scopus author: {e}")
            return []

    async def get_trending_topics(self, field: str, time_period: str = "5y") -> List[Dict[str, Any]]:
        """Get trending research topics in a field"""
        try:
            # Mock trending topics analysis
            trending_topics = [
                {
                    "topic": f"AI applications in {field}",
                    "growth_rate": 0.45,
                    "publication_count": 1250,
                    "recent_papers": 180,
                    "key_journals": ["Nature", "Science", "Cell"],
                    "influential_authors": ["Smith, J.", "Doe, A."]
                },
                {
                    "topic": f"Machine learning in {field}",
                    "growth_rate": 0.38,
                    "publication_count": 980,
                    "recent_papers": 145,
                    "key_journals": ["Nature Machine Intelligence", "JMLR"],
                    "influential_authors": ["Johnson, B.", "Wilson, C."]
                },
                {
                    "topic": f"Computational methods for {field}",
                    "growth_rate": 0.32,
                    "publication_count": 750,
                    "recent_papers": 120,
                    "key_journals": ["Nature Computational Science", "PLOS Computational Biology"],
                    "influential_authors": ["Brown, D.", "Davis, E."]
                }
            ]
            
            return trending_topics
            
        except Exception as e:
            logger.error(f"Error getting trending topics: {e}")
            return []

    async def get_journal_rankings(self, field: str) -> List[Dict[str, Any]]:
        """Get journal rankings for a specific field"""
        try:
            # Mock journal rankings
            journal_rankings = [
                {
                    "journal_name": "Nature",
                    "impact_factor": 69.5,
                    "h_index": 1200,
                    "jcr_quartile": "Q1",
                    "category_rank": 1,
                    "field": field,
                    "acceptance_rate": 0.08,
                    "review_time": "4 weeks"
                },
                {
                    "journal_name": "Science",
                    "impact_factor": 47.7,
                    "h_index": 1100,
                    "jcr_quartile": "Q1",
                    "category_rank": 2,
                    "field": field,
                    "acceptance_rate": 0.07,
                    "review_time": "5 weeks"
                },
                {
                    "journal_name": "Cell",
                    "impact_factor": 41.6,
                    "h_index": 950,
                    "jcr_quartile": "Q1",
                    "category_rank": 3,
                    "field": field,
                    "acceptance_rate": 0.12,
                    "review_time": "6 weeks"
                }
            ]
            
            return journal_rankings
            
        except Exception as e:
            logger.error(f"Error getting journal rankings: {e}")
            return []

    async def analyze_research_gaps(self, query: str, field: str) -> Dict[str, Any]:
        """Analyze research gaps in a field based on literature"""
        try:
            # Mock research gap analysis
            gap_analysis = {
                "field": field,
                "query": query,
                "total_papers_analyzed": 5000,
                "time_period": "2019-2024",
                "identified_gaps": [
                    {
                        "gap_type": "methodological",
                        "description": "Lack of standardized protocols for data collection",
                        "severity": "high",
                        "affected_papers": 1200,
                        "recommendations": [
                            "Develop consensus guidelines",
                            "Create standardized datasets",
                            "Establish validation protocols"
                        ]
                    },
                    {
                        "gap_type": "theoretical",
                        "description": "Limited theoretical framework for cross-domain applications",
                        "severity": "medium",
                        "affected_papers": 800,
                        "recommendations": [
                            "Develop unified theoretical models",
                            "Create interdisciplinary frameworks",
                            "Establish theoretical validation methods"
                        ]
                    }
                ],
                "emerging_areas": [
                    "AI-assisted research methods",
                    "Cross-domain integration",
                    "Real-time data processing"
                ],
                "understudied_populations": [
                    "Pediatric populations",
                    "Elderly demographics",
                    "Rural communities"
                ]
            }
            
            return gap_analysis
            
        except Exception as e:
            logger.error(f"Error analyzing research gaps: {e}")
            return {"error": str(e)}
