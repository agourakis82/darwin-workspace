"""
Meta-Discovery Plugin - Hypothesis Generation Router
Endpoints for cross-domain hypothesis generation and management
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from ..models.meta_discovery_models import (
    Hypothesis, HypothesisGenerationRequest, HypothesisGenerationResponse,
    HypothesisRankingRequest, HypothesisRankingResponse, HypothesisType, Domain,
    NoveltyLevel, FeasibilityLevel
)
from ..services.hypothesis_generator import HypothesisGenerator

router = APIRouter()

def get_hypothesis_generator():
    return HypothesisGenerator()

@router.post("/generate", response_model=HypothesisGenerationResponse, summary="Generate Cross-Domain Hypotheses")
async def generate_hypotheses(
    domains: List[Domain] = Query(..., min_length=2, description="Scientific domains to connect"),
    hypothesis_type: Optional[HypothesisType] = Query(None, description="Preferred hypothesis type"),
    novelty_preference: Optional[NoveltyLevel] = Query(None, description="Preferred novelty level"),
    max_hypotheses: int = Query(5, ge=1, le=20, description="Maximum number of hypotheses to generate"),
    include_literature: bool = Query(True, description="Include literature search"),
    include_experimental_design: bool = Query(True, description="Include experimental design suggestions"),
    generator: HypothesisGenerator = Depends(get_hypothesis_generator)
):
    """
    Generate cross-domain scientific hypotheses connecting multiple scientific domains.
    
    This revolutionary endpoint creates novel hypotheses by connecting different scientific
    domains in ways that human researchers might not think of. It uses AI-powered analysis
    to identify unexpected connections and generate testable predictions.
    
    **Key Features:**
    - Cross-domain connection analysis
    - Novelty and feasibility assessment
    - Testable prediction generation
    - Experimental design suggestions
    - Literature support integration
    
    **Example Domains:**
    - biomaterials + chemistry: Drug-biomaterial interactions
    - psychiatry + heliobiology: Solar activity effects on mental health
    - philosophy + psychiatry: Ethical frameworks for mental health treatment
    - complex_systems + biomaterials: Network analysis of tissue engineering
    """
    try:
        if len(domains) < 2:
            raise HTTPException(status_code=400, detail="At least 2 domains are required for cross-domain hypothesis generation")
        
        request = HypothesisGenerationRequest(
            domains=domains,
            hypothesis_type=hypothesis_type,
            novelty_preference=novelty_preference,
            max_hypotheses=max_hypotheses,
            include_literature=include_literature,
            include_experimental_design=include_experimental_design
        )
        
        result = await generator.generate_hypotheses(request)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating hypotheses: {str(e)}")

@router.post("/rank", response_model=HypothesisRankingResponse, summary="Rank Hypotheses")
async def rank_hypotheses(
    hypotheses: List[Hypothesis] = Query(..., min_length=1, description="Hypotheses to rank"),
    ranking_criteria: List[str] = Query(
        default=["novelty", "feasibility", "impact", "evidence_strength"],
        description="Criteria for ranking hypotheses"
    ),
    weights: Optional[dict] = Query(None, description="Weights for ranking criteria"),
    generator: HypothesisGenerator = Depends(get_hypothesis_generator)
):
    """
    Rank hypotheses based on multiple criteria to identify the most promising ones.
    
    This endpoint evaluates hypotheses across multiple dimensions:
    - Novelty: How original and unexpected the hypothesis is
    - Feasibility: How practical it is to test the hypothesis
    - Impact: Potential scientific and practical impact
    - Evidence Strength: Quality of supporting evidence
    
    **Ranking Criteria:**
    - novelty: Revolutionary > High > Moderate > Incremental
    - feasibility: Immediate > High > Medium > Low
    - impact: Based on cross-domain potential and practical applications
    - evidence_strength: Quality and quantity of supporting evidence
    """
    try:
        if not hypotheses:
            raise HTTPException(status_code=400, detail="At least one hypothesis is required for ranking")
        
        request = HypothesisRankingRequest(
            hypotheses=hypotheses,
            ranking_criteria=ranking_criteria,
            weights=weights
        )
        
        # Use the ranking method from hypothesis generator
        ranked_hypotheses = await generator._rank_hypotheses(hypotheses)
        
        # Generate ranking scores
        ranking_scores = {}
        for i, hypothesis in enumerate(ranked_hypotheses):
            ranking_scores[hypothesis.hypothesis_id] = {
                "novelty": hypothesis.novelty_level.value,
                "feasibility": hypothesis.feasibility_level.value,
                "confidence": hypothesis.confidence_score,
                "evidence_strength": hypothesis.evidence_strength,
                "overall_rank": i + 1
            }
        
        explanation = f"Hypotheses ranked by {', '.join(ranking_criteria)}. " \
                    f"Top hypothesis: {ranked_hypotheses[0].title} " \
                    f"(Novelty: {ranked_hypotheses[0].novelty_level.value}, " \
                    f"Feasibility: {ranked_hypotheses[0].feasibility_level.value})"
        
        return HypothesisRankingResponse(
            ranked_hypotheses=ranked_hypotheses,
            ranking_scores=ranking_scores,
            ranking_explanation=explanation
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error ranking hypotheses: {str(e)}")

@router.get("/domains", summary="Get Available Scientific Domains")
async def get_available_domains():
    """
    Get list of all available scientific domains for cross-domain hypothesis generation.
    
    Returns comprehensive information about each domain including:
    - Domain name and description
    - Available hypothesis types
    - Example cross-domain connections
    - Key research areas
    """
    try:
        domains_info = [
            {
                "domain": "biomaterials",
                "name": "Biomaterials",
                "description": "Materials designed to interact with biological systems for medical applications",
                "key_areas": ["scaffold design", "biocompatibility", "tissue engineering", "drug delivery"],
                "example_connections": ["chemistry", "physics", "complex_systems"],
                "hypothesis_types": ["mechanistic", "intervention", "predictive"]
            },
            {
                "domain": "chemistry",
                "name": "Chemistry",
                "description": "Study of matter, its properties, and chemical reactions",
                "key_areas": ["molecular design", "synthesis", "reaction mechanisms", "materials chemistry"],
                "example_connections": ["biomaterials", "physics", "huggingface"],
                "hypothesis_types": ["mechanistic", "correlational", "explanatory"]
            },
            {
                "domain": "physics",
                "name": "Physics",
                "description": "Study of matter, energy, and their interactions",
                "key_areas": ["quantum mechanics", "thermodynamics", "electromagnetism", "materials physics"],
                "example_connections": ["chemistry", "biomaterials", "complex_systems"],
                "hypothesis_types": ["mechanistic", "predictive", "explanatory"]
            },
            {
                "domain": "psychiatry",
                "name": "Psychiatry",
                "description": "Medical specialty dealing with mental health and behavioral disorders",
                "key_areas": ["diagnosis", "treatment", "neurobiology", "psychopharmacology"],
                "example_connections": ["philosophy", "heliobiology", "huggingface"],
                "hypothesis_types": ["intervention", "correlational", "mechanistic"]
            },
            {
                "domain": "internal_medicine",
                "name": "Internal Medicine",
                "description": "Medical specialty dealing with adult diseases and internal organ systems",
                "key_areas": ["diagnosis", "treatment", "prevention", "chronic disease management"],
                "example_connections": ["complex_systems", "philosophy", "q1_scholar"],
                "hypothesis_types": ["intervention", "predictive", "mechanistic"]
            },
            {
                "domain": "philosophy",
                "name": "Philosophy",
                "description": "Study of fundamental questions about existence, knowledge, values, and reasoning",
                "key_areas": ["ethics", "logic", "epistemology", "philosophy of mind"],
                "example_connections": ["psychiatry", "internal_medicine", "complex_systems"],
                "hypothesis_types": ["explanatory", "correlational", "intervention"]
            },
            {
                "domain": "complex_systems",
                "name": "Complex Systems",
                "description": "Study of systems with many interacting components and emergent properties",
                "key_areas": ["network analysis", "dynamics", "emergence", "self-organization"],
                "example_connections": ["biomaterials", "heliobiology", "internal_medicine"],
                "hypothesis_types": ["predictive", "explanatory", "mechanistic"]
            },
            {
                "domain": "heliobiology",
                "name": "Heliobiology",
                "description": "Study of the effects of solar activity on biological systems",
                "key_areas": ["solar-terrestrial relations", "biological rhythms", "health effects", "geomagnetic effects"],
                "example_connections": ["psychiatry", "complex_systems", "internal_medicine"],
                "hypothesis_types": ["correlational", "mechanistic", "predictive"]
            },
            {
                "domain": "huggingface",
                "name": "HuggingFace AI",
                "description": "AI and machine learning models for natural language processing and beyond",
                "key_areas": ["text generation", "classification", "embeddings", "model optimization"],
                "example_connections": ["psychiatry", "philosophy", "q1_scholar"],
                "hypothesis_types": ["intervention", "predictive", "mechanistic"]
            },
            {
                "domain": "q1_scholar",
                "name": "Q1 Scholar",
                "description": "Academic research and bibliometric analysis of scientific literature",
                "key_areas": ["literature analysis", "impact metrics", "trend analysis", "research synthesis"],
                "example_connections": ["biomaterials", "internal_medicine", "huggingface"],
                "hypothesis_types": ["correlational", "explanatory", "predictive"]
            }
        ]
        
        return {
            "domains": domains_info,
            "total_count": len(domains_info),
            "cross_domain_potential": "High - All domains can be connected for novel hypothesis generation"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving domains: {str(e)}")

@router.get("/hypothesis-types", summary="Get Available Hypothesis Types")
async def get_hypothesis_types():
    """
    Get list of all available hypothesis types for cross-domain research.
    """
    try:
        hypothesis_types = [
            {
                "type": "cross_domain",
                "name": "Cross-Domain",
                "description": "Hypotheses that connect multiple scientific domains in novel ways",
                "example": "Solar activity affects biomaterial degradation rates through electromagnetic field interactions"
            },
            {
                "type": "mechanistic",
                "name": "Mechanistic",
                "description": "Hypotheses explaining causal mechanisms between domains",
                "example": "Chemical surface modifications in biomaterials cause specific neural responses through protein adsorption"
            },
            {
                "type": "correlational",
                "name": "Correlational",
                "description": "Hypotheses about relationships between variables across domains",
                "example": "Geomagnetic activity correlates with psychiatric symptom severity in bipolar patients"
            },
            {
                "type": "causal",
                "name": "Causal",
                "description": "Hypotheses about cause-and-effect relationships between domains",
                "example": "Philosophical reasoning training improves psychiatric treatment outcomes"
            },
            {
                "type": "intervention",
                "name": "Intervention",
                "description": "Hypotheses about applying one domain's methods to another",
                "example": "AI-powered text analysis can improve psychiatric diagnosis accuracy"
            },
            {
                "type": "predictive",
                "name": "Predictive",
                "description": "Hypotheses about predicting outcomes using cross-domain data",
                "example": "Complex systems analysis can predict biomaterial biocompatibility"
            },
            {
                "type": "explanatory",
                "name": "Explanatory",
                "description": "Hypotheses explaining phenomena using principles from other domains",
                "example": "Philosophical frameworks explain the ethical dimensions of AI in medicine"
            }
        ]
        
        return {
            "hypothesis_types": hypothesis_types,
            "total_count": len(hypothesis_types)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving hypothesis types: {str(e)}")

@router.get("/novelty-levels", summary="Get Novelty Assessment Levels")
async def get_novelty_levels():
    """
    Get information about novelty assessment levels for hypotheses.
    """
    try:
        novelty_levels = [
            {
                "level": "incremental",
                "name": "Incremental",
                "description": "Small improvements or extensions to existing knowledge",
                "characteristics": ["Builds on established work", "Minor modifications", "Expected outcomes"]
            },
            {
                "level": "moderate",
                "name": "Moderate",
                "description": "Significant but not revolutionary advances",
                "characteristics": ["Novel combinations", "Unexpected connections", "Moderate impact potential"]
            },
            {
                "level": "high",
                "name": "High",
                "description": "Major advances that challenge existing paradigms",
                "characteristics": ["Paradigm-shifting", "High impact potential", "Novel methodologies"]
            },
            {
                "level": "revolutionary",
                "name": "Revolutionary",
                "description": "Transformative discoveries that create new fields",
                "characteristics": ["Field-creating", "Revolutionary impact", "Completely novel approaches"]
            }
        ]
        
        return {
            "novelty_levels": novelty_levels,
            "total_count": len(novelty_levels)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving novelty levels: {str(e)}")

@router.get("/feasibility-levels", summary="Get Feasibility Assessment Levels")
async def get_feasibility_levels():
    """
    Get information about feasibility assessment levels for hypotheses.
    """
    try:
        feasibility_levels = [
            {
                "level": "low",
                "name": "Low",
                "description": "Difficult to test with current technology and resources",
                "characteristics": ["High resource requirements", "Technical challenges", "Long timeline"]
            },
            {
                "level": "medium",
                "name": "Medium",
                "description": "Testable with moderate effort and resources",
                "characteristics": ["Moderate resources", "Some technical challenges", "Medium timeline"]
            },
            {
                "level": "high",
                "name": "High",
                "description": "Easily testable with available resources",
                "characteristics": ["Available resources", "Proven methods", "Short timeline"]
            },
            {
                "level": "immediate",
                "name": "Immediate",
                "description": "Can be tested immediately with existing tools",
                "characteristics": ["Ready-to-use tools", "Minimal setup", "Immediate execution"]
            }
        ]
        
        return {
            "feasibility_levels": feasibility_levels,
            "total_count": len(feasibility_levels)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving feasibility levels: {str(e)}")

@router.get("/health", summary="Hypothesis Generation Health Check")
async def health_check():
    """
    Health check endpoint for the hypothesis generation service.
    """
    return {
        "status": "healthy",
        "service": "Hypothesis Generation",
        "version": "1.0.0",
        "endpoints": [
            "/generate",
            "/rank",
            "/domains",
            "/hypothesis-types",
            "/novelty-levels",
            "/feasibility-levels"
        ],
        "capabilities": [
            "Cross-domain hypothesis generation",
            "Novelty and feasibility assessment",
            "Hypothesis ranking and evaluation",
            "Testable prediction generation",
            "Experimental design suggestions"
        ]
    }
