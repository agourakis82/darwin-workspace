"""AI Models Router - REST API for DARWIN Specialized Models

🤖 SPECIALIZED AI MODELS API
FastAPI router exposing DARWIN's local Ollama models via REST endpoints.

Endpoints:
- POST /api/v1/ai/biomaterials - Biomaterials & scaffolds expert
- POST /api/v1/ai/medical - Clinical diagnosis & treatment
- POST /api/v1/ai/pharmacology - Precision pharmacology
- POST /api/v1/ai/quantum - Quantum mechanics
- POST /api/v1/ai/philosophy - Philosophy of mind
- POST /api/v1/ai/mathematics - Mathematical analysis
- POST /api/v1/ai/code - Code generation
- GET /api/v1/ai/models - List available models
- POST /api/v1/ai/auto - Auto-select best model for query
"""

from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

from ..services.ollama_client import (
    get_ollama_client,
    OllamaModel,
    OllamaClient,
    OllamaResponse,
)
from ..services.ai_orchestrator import get_orchestrator, AIOrchestrator, OrchestrationResult
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/ai", tags=["AI Models"])


# ==================== REQUEST/RESPONSE MODELS ====================

class AIRequest(BaseModel):
    """Base request for AI model."""
    query: str = Field(..., description="Question or prompt for the AI model")
    context: Optional[str] = Field(None, description="Additional context or background")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(512, ge=10, le=4096, description="Maximum tokens to generate")


class CodeRequest(BaseModel):
    """Request for code generation."""
    task: str = Field(..., description="Coding task description")
    language: str = Field("python", description="Programming language")
    temperature: Optional[float] = Field(0.3, ge=0.0, le=1.0, description="Lower temp for code precision")


class AIResponse(BaseModel):
    """Response from AI model."""
    success: bool
    model_used: str
    content: str
    tokens_generated: int
    response_time_ms: float
    timestamp: datetime
    domain_detected: Optional[str] = None


class ModelInfo(BaseModel):
    """Information about available model."""
    name: str
    type: str
    specialization: str
    size_gb: float
    available: bool


class ModelsListResponse(BaseModel):
    """List of available models."""
    total_models: int
    base_models: int
    specialized_models: int
    models: List[ModelInfo]


class OrchestrationResponse(BaseModel):
    """Response from orchestrator."""
    success: bool
    content: str
    domain_detected: str
    confidence: float
    model_used: str
    reasoning: str
    complexity: str
    total_time_ms: float
    timestamp: datetime


# ==================== DEPENDENCY ====================

async def get_client() -> OllamaClient:
    """Dependency to get initialized Ollama client."""
    client = get_ollama_client()
    if not client.is_initialized:
        await client.initialize()
    return client


async def get_ai_orchestrator() -> AIOrchestrator:
    """Dependency to get initialized orchestrator."""
    orchestrator = get_orchestrator()
    if not hasattr(orchestrator, 'ollama_client') or orchestrator.ollama_client is None:
        await orchestrator.initialize()
    return orchestrator


def _build_ai_response(
    ollama_response: OllamaResponse,
    domain: Optional[str] = None,
) -> AIResponse:
    """
    Convert OllamaResponse into API response, ensuring failures bubble up.
    """
    if not ollama_response.success or not ollama_response.content:
        detail = ollama_response.error_message or "Model generation failed"
        raise HTTPException(status_code=503, detail=detail)

    return AIResponse(
        success=True,
        model_used=ollama_response.model_used,
        content=ollama_response.content,
        tokens_generated=ollama_response.tokens_used,
        response_time_ms=ollama_response.response_time_ms,
        timestamp=ollama_response.timestamp or datetime.utcnow(),
        domain_detected=domain,
    )


def _handle_generation_error(message: str, error: Exception) -> None:
    """
    Normalize exceptions raised during model invocation.
    """
    logger.error(f"{message}: {error}")
    if isinstance(error, HTTPException):
        raise error
    raise HTTPException(status_code=500, detail=str(error)) from error


# ==================== ENDPOINTS ====================

@router.post("/biomaterials", response_model=AIResponse)
async def biomaterials_expert(
    request: AIRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    🧬 Biomaterials & Scaffolds Expert

    Specialized in:
    - Scaffold design and KEC metrics analysis
    - Tissue engineering applications
    - Biocompatibility assessment
    - Material selection and optimization
    - Clinical translation guidance
    """
    try:
        # Build prompt
        prompt = request.query
        if request.context:
            prompt = f"Context: {request.context}\n\nQuestion: {request.query}"

        # Generate response
        response = await client.generate_text(
            prompt=prompt,
            model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return _build_ai_response(response, domain="biomaterials")

    except Exception as e:
        _handle_generation_error("Biomaterials expert error", e)


@router.post("/medical", response_model=AIResponse)
async def medical_expert(
    request: AIRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    🏥 Medical & Clinical Expert

    Specialized in:
    - Clinical diagnosis and differential diagnosis
    - Treatment planning and precision medicine
    - Evidence-based medicine (Cochrane/Oxford)
    - Clinical trial methodology
    - Biostatistics and data analysis
    """
    try:
        prompt = request.query
        if request.context:
            prompt = f"Patient context: {request.context}\n\nClinical question: {request.query}"

        response = await client.generate_text(
            prompt=prompt,
            model=OllamaModel.DARWIN_MEDICAL_LOCAL,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return _build_ai_response(response, domain="medical")

    except Exception as e:
        _handle_generation_error("Medical expert error", e)


@router.post("/pharmacology", response_model=AIResponse)
async def pharmacology_expert(
    request: AIRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    💊 Pharmacology & Precision Dosing Expert

    Specialized in:
    - Pharmacogenomics (CYP450, transporters)
    - Precision dosing and TDM
    - Drug-drug interactions
    - Quantum pharmacology
    - Personalized medicine
    """
    try:
        prompt = request.query
        if request.context:
            prompt = f"Genetic/clinical info: {request.context}\n\nPharmacology question: {request.query}"

        response = await client.generate_text(
            prompt=prompt,
            model=OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return _build_ai_response(response, domain="pharmacology")

    except Exception as e:
        _handle_generation_error("Pharmacology expert error", e)


@router.post("/quantum", response_model=AIResponse)
async def quantum_expert(
    request: AIRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    🌌 Quantum Mechanics & Biology Expert

    Specialized in:
    - Quantum mechanics fundamentals
    - Quantum coherence and entanglement
    - Quantum biology applications
    - Quantum-biomaterial interactions
    - Theoretical physics
    """
    try:
        response = await client.generate_text(
            prompt=request.query,
            model=OllamaModel.DARWIN_QUANTUM_LOCAL,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return _build_ai_response(response, domain="quantum")

    except Exception as e:
        _handle_generation_error("Quantum expert error", e)


@router.post("/philosophy", response_model=AIResponse)
async def philosophy_expert(
    request: AIRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    🧠 Philosophy & Consciousness Expert

    Specialized in:
    - Philosophy of mind and consciousness
    - Consciousness theories (IIT, GWT, HOT)
    - Epistemology and scientific philosophy
    - Bioethics and medical ethics
    - Philosophical analysis
    """
    try:
        response = await client.generate_text(
            prompt=request.query,
            model=OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return _build_ai_response(response, domain="philosophy")

    except Exception as e:
        _handle_generation_error("Philosophy expert error", e)


@router.post("/mathematics", response_model=AIResponse)
async def mathematics_expert(
    request: AIRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    📊 Mathematics & Analysis Expert

    Specialized in:
    - Mathematical proofs and analysis
    - Spectral theory and graph theory
    - KEC metrics mathematical foundations
    - Topology and geometry
    - Numerical methods
    """
    try:
        response = await client.generate_text(
            prompt=request.query,
            model=OllamaModel.DARWIN_MATHEMATICS_LOCAL,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return _build_ai_response(response, domain="mathematics")

    except Exception as e:
        _handle_generation_error("Mathematics expert error", e)


@router.post("/code", response_model=AIResponse)
async def code_generation(
    request: CodeRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    🔨 Code Generation Expert (Qwen2.5-Coder)

    Specialized in:
    - Python code generation
    - Scientific computing
    - Algorithm implementation
    - Data analysis and visualization
    - Clean, documented code
    """
    try:
        response = await client.generate_code(
            prompt=request.task,
            language=request.language
        )

        return _build_ai_response(response, domain="code")

    except Exception as e:
        _handle_generation_error("Code generation error", e)


@router.get("/models", response_model=ModelsListResponse)
async def list_models(
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    📋 List Available AI Models

    Returns information about all available DARWIN specialized models.
    """
    try:
        models_data = await client.get_available_models()

        # Convert to ModelInfo objects
        models_list = []
        for name, info in models_data["available_models"].items():
            model_type = info.get("type", "unknown")

            # Determine specialization
            if "biomaterials" in name:
                specialization = "Biomaterials & Tissue Engineering"
            elif "medical" in name:
                specialization = "Clinical Medicine & Diagnosis"
            elif "pharmaco" in name:
                specialization = "Pharmacology & Precision Dosing"
            elif "quantum" in name:
                specialization = "Quantum Mechanics & Biology"
            elif "philosophy" in name:
                specialization = "Philosophy & Consciousness"
            elif "mathematics" in name:
                specialization = "Mathematics & Analysis"
            elif "coder" in name:
                specialization = "Code Generation"
            else:
                specialization = "General Intelligence"

            models_list.append(ModelInfo(
                name=name,
                type=model_type,
                specialization=specialization,
                size_gb=info.get("size_gb", 0.0),
                available=info.get("available", False)
            ))

        return ModelsListResponse(
            total_models=models_data["total_models"],
            base_models=models_data.get("base_models", 0),
            specialized_models=models_data.get("custom_darwin_models", 0),
            models=models_list
        )

    except Exception as e:
        _handle_generation_error("List models error", e)


@router.post("/orchestrate", response_model=OrchestrationResponse)
async def orchestrate_query(
    request: AIRequest,
    orchestrator: AIOrchestrator = Depends(get_ai_orchestrator),
    authorization: Optional[str] = Header(None)
):
    """
    🎯 Intelligent Orchestration (RECOMMENDED)

    Advanced AI routing with semantic understanding:
    - Automatic domain classification (embeddings or keywords)
    - Optimal model selection
    - Cost and performance optimization
    - Detailed classification metadata

    **This is the recommended endpoint** - provides best results with full transparency.
    """
    try:
        result = await orchestrator.orchestrate(
            query=request.query,
            context=request.context,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return OrchestrationResponse(
            success=result.success,
            content=result.content,
            domain_detected=result.classification.domain.value,
            confidence=result.classification.confidence,
            model_used=result.model_selection.model_name,
            reasoning=result.model_selection.reasoning,
            complexity=result.classification.complexity,
            total_time_ms=result.total_time_ms,
            timestamp=result.timestamp
        )

    except Exception as e:
        _handle_generation_error("Orchestration error", e)


@router.post("/auto", response_model=AIResponse)
async def auto_select_model(
    request: AIRequest,
    client: OllamaClient = Depends(get_client),
    authorization: Optional[str] = Header(None)
):
    """
    🎯 Auto-Select Best Model (Simple)

    Simple keyword-based routing. For better results, use `/orchestrate` endpoint.

    Keywords detection:
    - scaffold, porosity, biocompatibility → Biomaterials
    - diagnosis, treatment, clinical → Medical
    - CYP, drug, dosing → Pharmacology
    - quantum, coherence, tunneling → Quantum
    - consciousness, ethics, philosophy → Philosophy
    - proof, theorem, spectral → Mathematics
    """
    try:
        query_lower = request.query.lower()

        # Simple keyword-based routing
        if any(kw in query_lower for kw in ["scaffold", "porosity", "biocompat", "kec", "tissue", "bone"]):
            model = OllamaModel.DARWIN_BIOMATERIALS_LOCAL
            domain = "biomaterials"
        elif any(kw in query_lower for kw in ["diagnosis", "treatment", "clinical", "patient", "disease"]):
            model = OllamaModel.DARWIN_MEDICAL_LOCAL
            domain = "medical"
        elif any(kw in query_lower for kw in ["cyp", "drug", "dosing", "pharmacog", "metabolism"]):
            model = OllamaModel.DARWIN_PHARMACOLOGY_LOCAL
            domain = "pharmacology"
        elif any(kw in query_lower for kw in ["quantum", "coherence", "tunneling", "entangle"]):
            model = OllamaModel.DARWIN_QUANTUM_LOCAL
            domain = "quantum"
        elif any(kw in query_lower for kw in ["consciousness", "ethics", "philosophy", "mind"]):
            model = OllamaModel.DARWIN_PHILOSOPHY_LOCAL
            domain = "philosophy"
        elif any(kw in query_lower for kw in ["proof", "theorem", "spectral", "eigenvalue", "matrix"]):
            model = OllamaModel.DARWIN_MATHEMATICS_LOCAL
            domain = "mathematics"
        else:
            # Default to general model
            model = OllamaModel.LLAMA3_1_8B
            domain = "general"

        response = await client.generate_text(
            prompt=request.query,
            model=model,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )

        return _build_ai_response(response, domain=domain)

    except Exception as e:
        _handle_generation_error("Auto-select error", e)
