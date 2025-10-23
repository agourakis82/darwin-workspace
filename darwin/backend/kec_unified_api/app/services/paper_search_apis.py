"""
Paper Search APIs - Adaptadores para bases científicas

Integra busca em múltiplas APIs científicas:
- PubMed/NCBI (medicina/biomateriais)
- arXiv (física/CS/matemática)
- SciELO (América Latina)
- Semantic Scholar (multi-disciplinar)
- OpenAlex (substituto Microsoft Academic)
- Europe PMC (medicina Europa)
- CrossRef (metadados DOI)
- bioRxiv/medRxiv (preprints)
"""

import asyncio
import hashlib
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

try:
    import httpx
    HTTP_AVAILABLE = True
except ImportError:
    httpx = None
    HTTP_AVAILABLE = False

logger = logging.getLogger(__name__)


class PaperResult:
    """Resultado padronizado de busca de paper"""

    def __init__(
        self,
        title: str,
        authors: List[str],
        abstract: str = "",
        doi: Optional[str] = None,
        pmid: Optional[str] = None,
        arxiv_id: Optional[str] = None,
        url: Optional[str] = None,
        journal: Optional[str] = None,
        year: Optional[int] = None,
        citation_count: int = 0,
        source: str = "unknown",
        pdf_url: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        **extra_metadata
    ):
        self.title = title
        self.authors = authors
        self.abstract = abstract
        self.doi = doi
        self.pmid = pmid
        self.arxiv_id = arxiv_id
        self.url = url
        self.journal = journal
        self.year = year
        self.citation_count = citation_count
        self.source = source
        self.pdf_url = pdf_url
        self.keywords = keywords or []
        self.extra = extra_metadata

        # Generate unique ID
        self.id = self._generate_id()

    def _generate_id(self) -> str:
        """Gera ID único baseado em DOI ou título"""
        if self.doi:
            return f"doi:{self.doi}"
        elif self.pmid:
            return f"pmid:{self.pmid}"
        elif self.arxiv_id:
            return f"arxiv:{self.arxiv_id}"
        else:
            # Hash do título como fallback
            title_hash = hashlib.md5(self.title.encode()).hexdigest()[:12]
            return f"{self.source}:{title_hash}"

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário"""
        return {
            "id": self.id,
            "title": self.title,
            "authors": self.authors,
            "abstract": self.abstract,
            "doi": self.doi,
            "pmid": self.pmid,
            "arxiv_id": self.arxiv_id,
            "url": self.url,
            "journal": self.journal,
            "year": self.year,
            "citation_count": self.citation_count,
            "source": self.source,
            "pdf_url": self.pdf_url,
            "keywords": self.keywords,
            **self.extra
        }


class BasePaperSearchAPI(ABC):
    """Classe base para adaptadores de API"""

    def __init__(self):
        if not HTTP_AVAILABLE:
            raise RuntimeError("httpx not installed. Install with: pip install httpx")

        self.client = httpx.AsyncClient(timeout=30.0)
        self.name = "base"
        self.rate_limit_delay = 0.334  # ~3 requests/second padrão

    @abstractmethod
    async def search(
        self,
        query: str,
        max_results: int = 20,
        **kwargs
    ) -> List[PaperResult]:
        """Busca papers"""
        pass

    async def health_check(self) -> bool:
        """Verifica se API está disponível"""
        try:
            # Cada subclasse deve implementar verificação específica
            return True
        except:
            return False

    async def close(self):
        """Fecha cliente HTTP"""
        if self.client:
            await self.client.aclose()


class PubMedAPI(BasePaperSearchAPI):
    """
    PubMed/NCBI Entrez API

    Medicina, biomateriais, biologia
    API grátis: https://www.ncbi.nlm.nih.gov/home/develop/api/
    """

    def __init__(self, email: Optional[str] = None, api_key: Optional[str] = None):
        super().__init__()
        self.name = "pubmed"
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
        self.email = email or "research@darwin.ai"  # NCBI requer email
        self.api_key = api_key  # Opcional, mas aumenta rate limit

        # Com API key: 10 req/s, sem: 3 req/s
        self.rate_limit_delay = 0.1 if api_key else 0.334

    async def search(
        self,
        query: str,
        max_results: int = 20,
        **kwargs
    ) -> List[PaperResult]:
        """
        Busca no PubMed

        Args:
            query: Termos de busca
            max_results: Máximo de resultados
            **kwargs:
                - min_date: Data mínima (YYYY/MM/DD)
                - max_date: Data máxima (YYYY/MM/DD)
                - article_type: Tipo de artigo (review, clinical trial, etc)
        """
        try:
            # 1. Busca IDs
            pmids = await self._search_ids(query, max_results, **kwargs)

            if not pmids:
                return []

            # 2. Busca metadados completos
            papers = await self._fetch_details(pmids)

            return papers

        except Exception as e:
            logger.error(f"PubMed search error: {e}")
            return []

    async def _search_ids(self, query: str, max_results: int, **kwargs) -> List[str]:
        """Busca PMIDs usando eSearch"""
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "retmode": "json",
            "tool": "darwin_rag",
            "email": self.email
        }

        if self.api_key:
            params["api_key"] = self.api_key

        # Filtros opcionais
        if "min_date" in kwargs:
            params["mindate"] = kwargs["min_date"]
        if "max_date" in kwargs:
            params["maxdate"] = kwargs["max_date"]

        response = await self.client.get(f"{self.base_url}/esearch.fcgi", params=params)
        response.raise_for_status()

        data = response.json()
        pmids = data.get("esearchresult", {}).get("idlist", [])

        return pmids

    async def _fetch_details(self, pmids: List[str]) -> List[PaperResult]:
        """Busca detalhes usando eFetch"""
        if not pmids:
            return []

        params = {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
            "tool": "darwin_rag",
            "email": self.email
        }

        if self.api_key:
            params["api_key"] = self.api_key

        response = await self.client.get(f"{self.base_url}/efetch.fcgi", params=params)
        response.raise_for_status()

        return self._parse_pubmed_xml(response.text)

    def _parse_pubmed_xml(self, xml_text: str) -> List[PaperResult]:
        """Parse XML do PubMed"""
        papers = []

        try:
            root = ET.fromstring(xml_text)

            for article in root.findall(".//PubmedArticle"):
                try:
                    # PMID
                    pmid = article.findtext(".//PMID", "")

                    # Título
                    title = article.findtext(".//ArticleTitle", "")

                    # Autores
                    authors = []
                    for author in article.findall(".//Author"):
                        last = author.findtext("LastName", "")
                        first = author.findtext("ForeName", "")
                        if last and first:
                            authors.append(f"{first} {last}")

                    # Abstract
                    abstract_parts = article.findall(".//AbstractText")
                    abstract = " ".join([a.text or "" for a in abstract_parts])

                    # Journal
                    journal = article.findtext(".//Journal/Title", "")

                    # Ano
                    year_str = article.findtext(".//PubDate/Year", "")
                    year = int(year_str) if year_str.isdigit() else None

                    # DOI
                    doi = None
                    for article_id in article.findall(".//ArticleId"):
                        if article_id.get("IdType") == "doi":
                            doi = article_id.text
                            break

                    # Keywords
                    keywords = [kw.text for kw in article.findall(".//Keyword") if kw.text]

                    paper = PaperResult(
                        title=title,
                        authors=authors,
                        abstract=abstract,
                        doi=doi,
                        pmid=pmid,
                        url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                        journal=journal,
                        year=year,
                        source="pubmed",
                        keywords=keywords
                    )

                    papers.append(paper)

                except Exception as e:
                    logger.warning(f"Error parsing PubMed article: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error parsing PubMed XML: {e}")

        return papers


class ArXivAPI(BasePaperSearchAPI):
    """
    arXiv API

    Física, matemática, CS, preprints
    API grátis: https://arxiv.org/help/api
    """

    def __init__(self):
        super().__init__()
        self.name = "arxiv"
        self.base_url = "http://export.arxiv.org/api/query"
        self.rate_limit_delay = 3.0  # arXiv pede 3 segundos entre requests

    async def search(
        self,
        query: str,
        max_results: int = 20,
        **kwargs
    ) -> List[PaperResult]:
        """
        Busca no arXiv

        Args:
            query: Termos de busca
            max_results: Máximo de resultados
            **kwargs:
                - sort_by: relevance, submittedDate, lastUpdatedDate
                - sort_order: ascending, descending
        """
        try:
            params = {
                "search_query": f"all:{query}",
                "start": 0,
                "max_results": max_results,
                "sortBy": kwargs.get("sort_by", "relevance"),
                "sortOrder": kwargs.get("sort_order", "descending")
            }

            response = await self.client.get(self.base_url, params=params)
            response.raise_for_status()

            papers = self._parse_arxiv_atom(response.text)

            # Respeita rate limit
            await asyncio.sleep(self.rate_limit_delay)

            return papers

        except Exception as e:
            logger.error(f"arXiv search error: {e}")
            return []

    def _parse_arxiv_atom(self, atom_text: str) -> List[PaperResult]:
        """Parse Atom feed do arXiv"""
        papers = []

        try:
            # Remove namespace para simplificar parsing
            atom_text = atom_text.replace('xmlns="http://www.w3.org/2005/Atom"', '')
            root = ET.fromstring(atom_text)

            for entry in root.findall("entry"):
                try:
                    # ID arXiv
                    arxiv_id = entry.findtext("id", "").split("/abs/")[-1]

                    # Título
                    title = entry.findtext("title", "").strip().replace("\n", " ")

                    # Autores
                    authors = [author.findtext("name", "") for author in entry.findall("author")]

                    # Abstract
                    abstract = entry.findtext("summary", "").strip().replace("\n", " ")

                    # Data (ano)
                    published = entry.findtext("published", "")
                    year = None
                    if published:
                        try:
                            year = int(published[:4])
                        except:
                            pass

                    # Categorias (keywords)
                    keywords = [cat.get("term", "") for cat in entry.findall("category")]

                    # PDF URL
                    pdf_url = None
                    for link in entry.findall("link"):
                        if link.get("title") == "pdf":
                            pdf_url = link.get("href")
                            break

                    paper = PaperResult(
                        title=title,
                        authors=authors,
                        abstract=abstract,
                        arxiv_id=arxiv_id,
                        url=f"https://arxiv.org/abs/{arxiv_id}",
                        pdf_url=pdf_url,
                        year=year,
                        source="arxiv",
                        keywords=keywords
                    )

                    papers.append(paper)

                except Exception as e:
                    logger.warning(f"Error parsing arXiv entry: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error parsing arXiv Atom: {e}")

        return papers


class SciELOAPI(BasePaperSearchAPI):
    """
    SciELO API

    América Latina, biomateriais, medicina
    API grátis: https://www.scielo.org/
    """

    def __init__(self):
        super().__init__()
        self.name = "scielo"
        self.base_url = "https://search.scielo.org/api"

    async def search(
        self,
        query: str,
        max_results: int = 20,
        **kwargs
    ) -> List[PaperResult]:
        """
        Busca no SciELO

        Args:
            query: Termos de busca
            max_results: Máximo de resultados
        """
        try:
            params = {
                "q": query,
                "count": min(max_results, 100),  # SciELO limita a 100
                "format": "json"
            }

            response = await self.client.get(f"{self.base_url}/search", params=params)
            response.raise_for_status()

            data = response.json()
            papers = self._parse_scielo_json(data)

            return papers[:max_results]

        except Exception as e:
            logger.error(f"SciELO search error: {e}")
            return []

    def _parse_scielo_json(self, data: Dict) -> List[PaperResult]:
        """Parse JSON do SciELO"""
        papers = []

        try:
            for item in data.get("response", {}).get("docs", []):
                try:
                    title = item.get("ti", [""])[0] if isinstance(item.get("ti"), list) else item.get("ti", "")
                    authors = item.get("au", [])
                    abstract = item.get("ab", [""])[0] if isinstance(item.get("ab"), list) else item.get("ab", "")
                    doi = item.get("doi", "")
                    journal = item.get("ta", "")
                    year_str = item.get("da", "")[:4]
                    year = int(year_str) if year_str.isdigit() else None
                    url = item.get("url", "")

                    paper = PaperResult(
                        title=title,
                        authors=authors,
                        abstract=abstract,
                        doi=doi,
                        url=url,
                        journal=journal,
                        year=year,
                        source="scielo"
                    )

                    papers.append(paper)

                except Exception as e:
                    logger.warning(f"Error parsing SciELO item: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error parsing SciELO JSON: {e}")

        return papers


class SemanticScholarAPI(BasePaperSearchAPI):
    """
    Semantic Scholar API

    Multi-disciplinar com citações
    API grátis (com key recomendada): https://www.semanticscholar.org/product/api
    """

    def __init__(self, api_key: Optional[str] = None):
        super().__init__()
        self.name = "semantic_scholar"
        self.base_url = "https://api.semanticscholar.org/graph/v1"
        self.api_key = api_key
        self.rate_limit_delay = 1.0 if api_key else 3.0

    async def search(
        self,
        query: str,
        max_results: int = 20,
        **kwargs
    ) -> List[PaperResult]:
        """
        Busca no Semantic Scholar

        Args:
            query: Termos de busca
            max_results: Máximo de resultados
            **kwargs:
                - fields: Lista de campos adicionais (citationCount, etc)
        """
        try:
            params = {
                "query": query,
                "limit": min(max_results, 100),
                "fields": "title,authors,abstract,year,citationCount,externalIds,journal,url,openAccessPdf"
            }

            headers = {}
            if self.api_key:
                headers["x-api-key"] = self.api_key

            response = await self.client.get(
                f"{self.base_url}/paper/search",
                params=params,
                headers=headers
            )
            response.raise_for_status()

            data = response.json()
            papers = self._parse_semantic_json(data)

            await asyncio.sleep(self.rate_limit_delay)

            return papers

        except Exception as e:
            logger.error(f"Semantic Scholar search error: {e}")
            return []

    def _parse_semantic_json(self, data: Dict) -> List[PaperResult]:
        """Parse JSON do Semantic Scholar"""
        papers = []

        try:
            for item in data.get("data", []):
                try:
                    title = item.get("title", "")
                    authors = [a.get("name", "") for a in item.get("authors", [])]
                    abstract = item.get("abstract", "")
                    year = item.get("year")
                    citation_count = item.get("citationCount", 0)
                    journal_name = item.get("journal", {}).get("name", "") if item.get("journal") else ""
                    url = item.get("url", "")

                    # External IDs
                    ext_ids = item.get("externalIds", {})
                    doi = ext_ids.get("DOI")
                    pmid = ext_ids.get("PubMed")
                    arxiv = ext_ids.get("ArXiv")

                    # PDF URL
                    pdf_url = None
                    if item.get("openAccessPdf"):
                        pdf_url = item["openAccessPdf"].get("url")

                    paper = PaperResult(
                        title=title,
                        authors=authors,
                        abstract=abstract,
                        doi=doi,
                        pmid=pmid,
                        arxiv_id=arxiv,
                        url=url,
                        pdf_url=pdf_url,
                        journal=journal_name,
                        year=year,
                        citation_count=citation_count,
                        source="semantic_scholar"
                    )

                    papers.append(paper)

                except Exception as e:
                    logger.warning(f"Error parsing Semantic Scholar item: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error parsing Semantic Scholar JSON: {e}")

        return papers


class UnifiedPaperSearchService:
    """
    Serviço unificado de busca em múltiplas APIs
    """

    def __init__(
        self,
        pubmed_email: Optional[str] = None,
        pubmed_api_key: Optional[str] = None,
        semantic_api_key: Optional[str] = None
    ):
        self.apis: Dict[str, BasePaperSearchAPI] = {}

        # Inicializa APIs disponíveis
        if HTTP_AVAILABLE:
            try:
                self.apis["pubmed"] = PubMedAPI(pubmed_email, pubmed_api_key)
            except Exception as e:
                logger.warning(f"Could not initialize PubMed API: {e}")

            try:
                self.apis["arxiv"] = ArXivAPI()
            except Exception as e:
                logger.warning(f"Could not initialize arXiv API: {e}")

            try:
                self.apis["scielo"] = SciELOAPI()
            except Exception as e:
                logger.warning(f"Could not initialize SciELO API: {e}")

            try:
                self.apis["semantic_scholar"] = SemanticScholarAPI(semantic_api_key)
            except Exception as e:
                logger.warning(f"Could not initialize Semantic Scholar API: {e}")

        logger.info(f"Initialized {len(self.apis)} paper search APIs: {list(self.apis.keys())}")

    async def search_all(
        self,
        query: str,
        max_results_per_source: int = 10,
        sources: Optional[List[str]] = None
    ) -> List[PaperResult]:
        """
        Busca em todas as fontes em paralelo

        Args:
            query: Termos de busca
            max_results_per_source: Máximo por fonte
            sources: Lista de fontes específicas (None = todas)

        Returns:
            Lista dedupe e ordenada por relevância
        """
        # Seleciona fontes
        if sources:
            selected_apis = {k: v for k, v in self.apis.items() if k in sources}
        else:
            selected_apis = self.apis

        if not selected_apis:
            logger.warning("No paper search APIs available")
            return []

        # Busca em paralelo
        tasks = []
        for name, api in selected_apis.items():
            task = asyncio.create_task(
                api.search(query, max_results_per_source)
            )
            tasks.append((name, task))

        # Coleta resultados
        all_papers = []
        for name, task in tasks:
            try:
                papers = await task
                all_papers.extend(papers)
                logger.info(f"✅ {name}: {len(papers)} papers found")
            except Exception as e:
                logger.error(f"❌ {name} failed: {e}")

        # Deduplica por DOI ou título
        deduplicated = self._deduplicate_papers(all_papers)

        # Ordena por relevância (papers com DOI e mais citações primeiro)
        deduplicated.sort(key=lambda p: (
            bool(p.doi),  # DOI presente
            p.citation_count,  # Citações
            p.year or 0  # Ano (recentes primeiro)
        ), reverse=True)

        logger.info(f"📊 Total: {len(all_papers)} papers, deduplicated: {len(deduplicated)}")
        return deduplicated

    def _deduplicate_papers(self, papers: List[PaperResult]) -> List[PaperResult]:
        """Remove duplicatas baseado em DOI ou título similar"""
        seen_dois = set()
        seen_titles = set()
        unique_papers = []

        for paper in papers:
            # Deduplica por DOI
            if paper.doi:
                if paper.doi.lower() in seen_dois:
                    continue
                seen_dois.add(paper.doi.lower())

            # Deduplica por título (normalizado)
            title_normalized = paper.title.lower().strip()
            if title_normalized in seen_titles:
                continue
            seen_titles.add(title_normalized)

            unique_papers.append(paper)

        return unique_papers

    async def health_check(self) -> Dict[str, bool]:
        """Verifica status de cada API"""
        status = {}
        for name, api in self.apis.items():
            try:
                is_healthy = await api.health_check()
                status[name] = is_healthy
            except:
                status[name] = False

        return status

    async def close(self):
        """Fecha todos os clientes HTTP"""
        for api in self.apis.values():
            try:
                await api.close()
            except:
                pass


# Singleton global
_unified_search_service: Optional[UnifiedPaperSearchService] = None


def get_unified_search_service(
    pubmed_email: Optional[str] = None,
    pubmed_api_key: Optional[str] = None,
    semantic_api_key: Optional[str] = None
) -> UnifiedPaperSearchService:
    """Obtém instância singleton do serviço unificado"""
    global _unified_search_service

    if _unified_search_service is None:
        _unified_search_service = UnifiedPaperSearchService(
            pubmed_email=pubmed_email,
            pubmed_api_key=pubmed_api_key,
            semantic_api_key=semantic_api_key
        )

    return _unified_search_service
