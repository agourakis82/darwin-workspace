"""AI Orchestrator - Intelligent Query Routing and Model Selection."""

import numpy as np
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timezone

from ..core.logging import get_logger
from .ollama_client import get_ollama_client, OllamaModel, OllamaClient
from .vllm_client import VLLMClient
from .setfit_classifier import get_classifier

logger = get_logger("darwin.orchestrator")

# Optional embeddings support
try:
    from sentence_transformers import SentenceTransformer

    EMBEDDINGS_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency
    SentenceTransformer = None
    EMBEDDINGS_AVAILABLE = False
    logger.warning("sentence-transformers not available - using keyword-based classification")


class QueryDomain(str, Enum):
    """Supported query domains."""

    BIOMATERIALS = "biomaterials"
    MEDICAL = "medical"
    PHARMACOLOGY = "pharmacology"
    QUANTUM = "quantum"
    PHILOSOPHY = "philosophy"
    MATHEMATICS = "mathematics"
    CODE_GENERATION = "code_generation"
    GENERAL = "general"


@dataclass
class QueryClassification:
    """Query classification result."""

    domain: QueryDomain
    confidence: float
    complexity: str
    keywords: List[str]
    estimated_tokens: int

    def __post_init__(self) -> None:
        self.confidence = max(0.0, min(1.0, float(self.confidence)))
        self.complexity = (self.complexity or "moderate").lower()
        self.estimated_tokens = max(0, int(self.estimated_tokens))


@dataclass
class ModelSelection:
    """Model selection decision."""

    model: OllamaModel
    confidence: float
    reasoning: str
    estimated_cost_usd: float
    estimated_time_ms: float
    model_name: str

    def __post_init__(self) -> None:
        self.confidence = max(0.0, min(1.0, float(self.confidence)))
        self.estimated_cost_usd = max(0.0, float(self.estimated_cost_usd))
        self.estimated_time_ms = max(0.0, float(self.estimated_time_ms))
        self.model_name = self.model.value if isinstance(self.model, OllamaModel) else str(self.model_name)


@dataclass
class OrchestrationResult:
    """Result of orchestrated AI request."""

    success: bool
    content: str
    classification: QueryClassification
    model_selection: ModelSelection
    total_time_ms: float
    timestamp: datetime
    error_message: Optional[str] = None


class AIOrchestrator:
    """Routes incoming queries to the most appropriate local model."""

    def __init__(self, ollama_client: Optional[OllamaClient] = None, use_vllm: bool = True):
        self.ollama_client: OllamaClient = ollama_client or get_ollama_client()
        self.vllm_client: VLLMClient = VLLMClient()
        self.use_vllm: bool = use_vllm  # Toggle for vLLM (with Ollama fallback)
        self.embedding_model: Optional[Any] = None
        self.setfit_classifier = get_classifier()  # ML query classifier
        self.initialized: bool = False
        
        logger.info(f"AI Orchestrator initialized (vLLM: {use_vllm}, SetFit: {self.setfit_classifier._initialized})")

        self.domain_keywords: Dict[QueryDomain, List[str]] = {
            QueryDomain.BIOMATERIALS: [
                "scaffold",
                "porosity",
                "biocompatibility",
                "kec",
                "tissue",
                "bone",
                "cartilage",
                "h_spectral",
                "k_forman",
                "regeneration",
                "biomaterial",
                "implant",
                "bioengineering",
                "cell",
                "matrix",
            ],
            QueryDomain.MEDICAL: [
                "diagnosis",
                "treatment",
                "clinical",
                "patient",
                "disease",
                "symptom",
                "therapy",
                "medication",
                "hospital",
                "surgery",
                "medical",
                "health",
                "disorder",
                "syndrome",
                "condition",
            ],
            QueryDomain.PHARMACOLOGY: [
                "cyp",
                "drug",
                "dosing",
                "dose",
                "metabolism",
                "interaction",
                "vancomycin",
                "pharmacogenomic",
                "medication",
                "adverse",
                "toxicity",
                "pharmacokinetic",
                "pharmacodynamic",
                "genotype",
                "enzyme",
                "crcl",
                "creatinine clearance",
            ],
            QueryDomain.QUANTUM: [
                "quantum",
                "coherence",
                "entanglement",
                "tunneling",
                "superposition",
                "wave",
                "particle",
                "eigenvalue",
                "hamiltonian",
                "schrodinger",
                "heisenberg",
                "decoherence",
                "qubit",
            ],
            QueryDomain.PHILOSOPHY: [
                "consciousness",
                "mind",
                "ethics",
                "philosophy",
                "epistemology",
                "phenomenology",
                "ontology",
                "qualia",
                "intentionality",
                "free will",
                "determinism",
                "moral",
                "metaphysics",
            ],
            QueryDomain.MATHEMATICS: [
                "proof",
                "prove",
                "theorem",
                "lemma",
                "eigenvalue",
                "matrix",
                "topology",
                "algebra",
                "calculus",
                "integral",
                "derivative",
                "spectral",
                "graph",
                "homology",
                "manifold",
                "dimension",
                "irrational",
                "square root",
            ],
            QueryDomain.CODE_GENERATION: [
                "code",
                "function",
                "class",
                "algorithm",
                "implement",
                "write",
                "program",
                "script",
                "debug",
                "optimize",
                "python",
                "javascript",
                "syntax",
                "compile",
                "runtime",
            ],
        }

        self.domain_to_model: Dict[QueryDomain, OllamaModel] = {
            QueryDomain.BIOMATERIALS: OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
            QueryDomain.MEDICAL: OllamaModel.DARWIN_MEDICAL_LOCAL,
            QueryDomain.PHARMACOLOGY: OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
            QueryDomain.QUANTUM: OllamaModel.DARWIN_QUANTUM_LOCAL,
            QueryDomain.PHILOSOPHY: OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
            QueryDomain.MATHEMATICS: OllamaModel.DARWIN_MATHEMATICS_LOCAL,
            QueryDomain.CODE_GENERATION: OllamaModel.QWEN_CODER,
            QueryDomain.GENERAL: OllamaModel.LLAMA3_1_8B,
        }

        logger.info("🎯 AI Orchestrator created")

    async def initialize(self) -> None:
        """Initialise auxiliary resources."""

        if self.initialized:
            return

        # Initialize vLLM if enabled
        if self.use_vllm:
            vllm_ready = await self.vllm_client.initialize()
            if vllm_ready:
                logger.info("✅ vLLM initialized (2-3x faster inference)")
            else:
                logger.warning("⚠️  vLLM not available, falling back to Ollama")
                self.use_vllm = False

        # Initialize Ollama (fallback or primary)
        if not self.ollama_client.is_initialized:
            await self.ollama_client.initialize()

        if EMBEDDINGS_AVAILABLE and self.embedding_model is None:
            try:
                self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
                logger.info("✅ Embedding model loaded: all-MiniLM-L6-v2")
            except Exception as exc:  # pragma: no cover - defensive
                logger.warning(f"Failed to load embedding model: {exc}")
                self.embedding_model = None

        self.initialized = True
        logger.info("✅ AI Orchestrator ready")
    
    async def query_model(
        self,
        model: str,
        prompt: str,
        max_tokens: int = 2048,
        temperature: float = 0.7
    ) -> str:
        """
        Query a model with automatic vLLM/Ollama fallback.
        
        Args:
            model: Model name
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
        
        Returns:
            Generated text
        """
        # Try vLLM first if enabled
        if self.use_vllm:
            try:
                result = await self.vllm_client.generate(
                    model=model,
                    prompt=prompt,
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                logger.debug(f"✅ vLLM generation successful ({len(result)} chars)")
                return result
            except Exception as e:
                logger.warning(f"vLLM failed, falling back to Ollama: {e}")
        
        # Fallback to Ollama
        try:
            result = await self.ollama_client.generate(
                model=OllamaModel(model) if isinstance(model, str) else model,
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature
            )
            logger.debug(f"✅ Ollama generation successful ({len(result)} chars)")
            return result
        except Exception as e:
            logger.error(f"Both vLLM and Ollama failed: {e}")
            raise

    def classify_query(self, query: str) -> QueryClassification:
        """
        Classify the query domain using ML (SetFit) first, then fallback to keywords.
        
        Priority:
        1. SetFit ML classifier (95%+ accuracy, confidence > 0.70)
        2. Embedding similarity (if available)
        3. Keyword matching (baseline)
        """
        query = query or ""
        
        try:
            # Try SetFit ML classifier first (best accuracy)
            if self.setfit_classifier._initialized:
                try:
                    result = self.setfit_classifier.classify(query)
                    
                    # If confidence is high enough, use ML classification
                    if result['confidence'] >= 0.70 and result['method'] == 'setfit':
                        # Map to QueryDomain enum
                        domain_map = {
                            'pbpk': QueryDomain.PHARMACOLOGY,
                            'biomaterials': QueryDomain.BIOMATERIALS,
                            'quantum': QueryDomain.QUANTUM,
                            'philosophy': QueryDomain.PHILOSOPHY,
                            'chemistry': QueryDomain.GENERAL,  # No dedicated chemistry model
                            'research': QueryDomain.GENERAL,
                            'psychiatry': QueryDomain.MEDICAL,
                            'internal_medicine': QueryDomain.MEDICAL,
                            'general': QueryDomain.GENERAL
                        }
                        
                        domain = domain_map.get(result['domain'], QueryDomain.GENERAL)
                        
                        logger.debug(f"✅ SetFit classification: {result['domain']} (confidence={result['confidence']:.2f})")
                        
                        return QueryClassification(
                            domain=domain,
                            confidence=result['confidence'],
                            complexity=self._assess_complexity(query),
                            keywords=[result['domain']],
                            estimated_tokens=self._estimate_tokens(query),
                        )
                except Exception as e:
                    logger.warning(f"SetFit classification failed: {e}, using fallback")
            
            # Fallback to embedding-based (if available)
            if self.embedding_model and EMBEDDINGS_AVAILABLE:
                classification = self._classify_with_embeddings(query)
            else:
                # Final fallback: keyword-based
                classification = self._classify_with_keywords(query.lower())
                
        except Exception as exc:  # pragma: no cover - defensive fallback
            logger.warning(f"Classification error, using fallback: {exc}")
            classification = QueryClassification(
                domain=QueryDomain.GENERAL,
                confidence=0.5,
                complexity=self._assess_complexity(query),
                keywords=[],
                estimated_tokens=self._estimate_tokens(query),
            )

        return classification

    def _classify_with_keywords(self, query_lower: str) -> QueryClassification:
        domain_scores: Dict[QueryDomain, int] = {}

        for domain, keywords in self.domain_keywords.items():
            score = sum(1 for keyword in keywords if keyword in query_lower)
            if score:
                domain_scores[domain] = score

        estimated_tokens = self._estimate_tokens(query_lower)
        complexity = self._assess_complexity(query_lower)

        if not domain_scores:
            return QueryClassification(
                domain=QueryDomain.GENERAL,
                confidence=0.55,
                complexity=complexity,
                keywords=[],
                estimated_tokens=estimated_tokens,
            )

        best_domain = max(domain_scores, key=domain_scores.get)
        max_score = domain_scores[best_domain]
        total_keywords = len(self.domain_keywords[best_domain])
        confidence = min(0.99, 0.55 + (max_score / max(3, total_keywords * 0.2)) * 0.45)

        matched_keywords = [
            kw for kw in self.domain_keywords[best_domain] if kw in query_lower
        ][:5]

        return QueryClassification(
            domain=best_domain,
            confidence=confidence,
            complexity=complexity,
            keywords=matched_keywords,
            estimated_tokens=estimated_tokens,
        )

    def _classify_with_embeddings(self, query: str) -> QueryClassification:
        domain_descriptions = {
            QueryDomain.BIOMATERIALS: "biomaterials scaffolds tissue engineering KEC metrics porosity biocompatibility",
            QueryDomain.MEDICAL: "clinical diagnosis treatment medical patient disease therapy intensive care",
            QueryDomain.PHARMACOLOGY: "drug dosing pharmacology metabolism interactions toxicity pharmacokinetics pharmacodynamics",
            QueryDomain.QUANTUM: "quantum mechanics physics coherence entanglement tunneling wavefunction",
            QueryDomain.PHILOSOPHY: "philosophy consciousness mind ethics epistemology phenomenology metaphysics",
            QueryDomain.MATHEMATICS: "mathematics proof theorem algebra topology spectral analysis graph theory",
            QueryDomain.CODE_GENERATION: "programming code algorithm software engineering python javascript development",
            QueryDomain.GENERAL: "general knowledge reasoning explanation analysis discussion",
        }

        try:
            query_embedding = self.embedding_model.encode([query])[0]
            similarities: Dict[QueryDomain, float] = {}

            for domain, description in domain_descriptions.items():
                domain_embedding = self.embedding_model.encode([description])[0]
                similarity = float(
                    np.dot(query_embedding, domain_embedding)
                    / (
                        np.linalg.norm(query_embedding)
                        * np.linalg.norm(domain_embedding)
                    )
                )
                similarities[domain] = similarity

            best_domain = max(similarities, key=similarities.get)
            confidence = max(0.55, min(0.99, similarities[best_domain]))
        except Exception as exc:
            logger.warning(f"Embedding classification failed: {exc}")
            return self._classify_with_keywords(query.lower())

        keyword_hint = self._classify_with_keywords(query.lower())
        if (
            keyword_hint.domain != QueryDomain.GENERAL
            and keyword_hint.keywords
            and keyword_hint.confidence >= 0.55
        ):
            if (
                keyword_hint.domain != best_domain
                and keyword_hint.confidence + 0.05 >= confidence
            ):
                best_domain = keyword_hint.domain
                confidence = max(confidence, keyword_hint.confidence + 0.05)
                matched_keywords = keyword_hint.keywords
            else:
                matched_keywords = keyword_hint.keywords
        else:
            matched_keywords = [
                kw
                for kw in self.domain_keywords.get(best_domain, [])
                if kw in query.lower()
            ][:5]

        return QueryClassification(
            domain=best_domain,
            confidence=confidence,
            complexity=self._assess_complexity(query),
            keywords=matched_keywords,
            estimated_tokens=self._estimate_tokens(query),
        )

    def select_model(
        self,
        classification: QueryClassification,
        prefer_local: bool = True,
    ) -> ModelSelection:
        """Select the best model for the classified query."""

        model = self.domain_to_model.get(classification.domain, OllamaModel.LLAMA3_1_8B)
        cost = 0.0 if prefer_local else 0.002 * (classification.estimated_tokens / 1000)
        estimated_time_ms = self._estimate_response_time(classification.estimated_tokens)

        reasoning = (
            f"Selected {model.value} for {classification.domain.value} query "
            f"({classification.complexity} complexity, confidence {classification.confidence:.2f})"
        )

        return ModelSelection(
            model=model,
            confidence=classification.confidence,
            reasoning=reasoning,
            estimated_cost_usd=cost,
            estimated_time_ms=estimated_time_ms,
            model_name=model.value,
        )

    async def orchestrate(
        self,
        query: str,
        context: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> OrchestrationResult:
        """Run the full orchestration pipeline for a query."""

        if not self.initialized:
            await self.initialize()

        start_time = datetime.now(timezone.utc)
        classification = self.classify_query(query)
        model_selection = self.select_model(classification)

        response = await self.ollama_client.generate_text(
            prompt=query,
            context=context,
            model=model_selection.model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        total_time_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000

        if not getattr(response, "success", False):
            error_message = getattr(response, "error_message", "Model generation failed")
            content = getattr(response, "content", "")
            return OrchestrationResult(
                success=False,
                content=content,
                classification=classification,
                model_selection=model_selection,
                total_time_ms=total_time_ms,
                timestamp=datetime.now(timezone.utc),
                error_message=error_message,
            )

        content = getattr(response, "content", "")
        return OrchestrationResult(
            success=True,
            content=content,
            classification=classification,
            model_selection=model_selection,
            total_time_ms=total_time_ms,
            timestamp=datetime.now(timezone.utc),
        )

    def _estimate_tokens(self, query: str) -> int:
        """Rough token estimation based on query length."""

        word_count = len(query.split())
        char_count = len(query)
        estimated = int(word_count * 12 + char_count / 8)
        return max(32, estimated)

    def _assess_complexity(self, query: str) -> str:
        word_count = len(query.split())
        if word_count < 10:
            return "simple"
        if word_count < 30:
            return "moderate"
        return "complex"

    def _estimate_response_time(self, estimated_tokens: int) -> float:
        """Estimate latency (ms) for a local model generation."""

        base = 900.0
        per_token = 15.0
        estimate = base + estimated_tokens * per_token
        return float(min(5000.0, max(1000.0, estimate)))


__all__ = [
    "AIOrchestrator",
    "QueryDomain",
    "QueryClassification",
    "ModelSelection",
    "OrchestrationResult",
    "get_orchestrator",
]

_ORCHESTRATOR_INSTANCE: Optional[AIOrchestrator] = None


def get_orchestrator() -> AIOrchestrator:
    """
    Return a lazily-instantiated AIOrchestrator singleton.
    """
    global _ORCHESTRATOR_INSTANCE
    if _ORCHESTRATOR_INSTANCE is None:
        _ORCHESTRATOR_INSTANCE = AIOrchestrator()
    return _ORCHESTRATOR_INSTANCE
