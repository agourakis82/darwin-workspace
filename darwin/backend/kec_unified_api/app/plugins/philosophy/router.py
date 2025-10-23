"""
Philosophy Plugin Router

API endpoints for philosophical analysis, argument evaluation,
concept analysis, and ethical reasoning.
"""

import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime

from .core.philosophy_core import PhilosophyCoreService, PhilosophyAnalysis
from .services.ethics_analyzer import EthicalDilemmaType

logger = logging.getLogger(__name__)

# Initialize router
philosophy_router = APIRouter(prefix="/philosophy", tags=["Philosophy"])

# Initialize core service
philosophy_core = PhilosophyCoreService()

# Pydantic models for request/response
class PhilosophyAnalysisRequest(BaseModel):
    """Request model for philosophical analysis"""
    text: str = Field(..., description="Text to analyze philosophically")
    analysis_types: List[str] = Field(
        default=["argument", "concept", "ethics"],
        description="Types of analysis to perform"
    )
    context: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional context information"
    )

class ArgumentAnalysisRequest(BaseModel):
    """Request model for argument analysis"""
    text: str = Field(..., description="Text containing arguments to analyze")
    analysis_depth: str = Field(
        default="comprehensive",
        description="Depth of analysis (basic, intermediate, comprehensive)"
    )

class ConceptAnalysisRequest(BaseModel):
    """Request model for concept analysis"""
    concept_name: str = Field(..., description="Name of the concept to analyze")
    analysis_depth: str = Field(
        default="comprehensive",
        description="Depth of analysis (basic, intermediate, comprehensive)"
    )

class EthicalDilemmaRequest(BaseModel):
    """Request model for ethical dilemma analysis"""
    dilemma_description: str = Field(..., description="Description of the ethical dilemma")
    dilemma_type: str = Field(..., description="Type of ethical dilemma")
    context: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional context information"
    )

class ConceptualFrameworkRequest(BaseModel):
    """Request model for creating conceptual framework"""
    framework_name: str = Field(..., description="Name of the framework")
    domain: str = Field(..., description="Domain of the framework")
    concepts: List[str] = Field(..., description="List of concept IDs")
    description: str = Field(default="", description="Description of the framework")

class ConceptSearchRequest(BaseModel):
    """Request model for concept search"""
    query: str = Field(..., description="Search query")
    search_type: str = Field(
        default="name",
        description="Type of search (name, definition, philosopher, tradition)"
    )

# API Endpoints

@philosophy_router.post("/analyze", response_model=Dict[str, Any])
async def analyze_philosophical_text(request: PhilosophyAnalysisRequest):
    """
    Perform comprehensive philosophical analysis of text
    
    This endpoint analyzes text using multiple philosophical approaches:
    - Argument analysis (logical structure, fallacies, strength)
    - Concept analysis (philosophical concepts and their relationships)
    - Ethics analysis (ethical frameworks and moral reasoning)
    """
    try:
        analysis = philosophy_core.analyze_philosophical_text(
            text=request.text,
            analysis_types=request.analysis_types,
            context=request.context
        )
        
        # Generate summary
        summary = philosophy_core.generate_philosophical_summary(analysis)
        
        return {
            "success": True,
            "analysis": summary,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in philosophical analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.post("/analyze/argument", response_model=Dict[str, Any])
async def analyze_argument_structure(request: ArgumentAnalysisRequest):
    """
    Analyze argument structure in text
    
    Analyzes logical structure, identifies fallacies, and evaluates
    argument strength and validity.
    """
    try:
        analysis = philosophy_core.analyze_argument_structure(
            text=request.text,
            analysis_depth=request.analysis_depth
        )
        
        return {
            "success": True,
            "argument_analysis": {
                "argument_type": analysis.argument_type,
                "logical_structure": analysis.logical_structure,
                "premises": analysis.premises,
                "conclusion": analysis.conclusion,
                "fallacies_detected": analysis.fallacies_detected,
                "argument_strength": analysis.argument_strength,
                "overall_quality": analysis.overall_quality,
                "improvement_suggestions": analysis.improvement_suggestions
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in argument analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.post("/analyze/concept", response_model=Dict[str, Any])
async def analyze_philosophical_concept(request: ConceptAnalysisRequest):
    """
    Analyze a philosophical concept
    
    Provides comprehensive analysis of philosophical concepts including
    their definitions, relationships, historical evolution, and contemporary relevance.
    """
    try:
        analysis = philosophy_core.analyze_philosophical_concept(
            concept_name=request.concept_name,
            analysis_depth=request.analysis_depth
        )
        
        return {
            "success": True,
            "concept_analysis": {
                "concept": {
                    "concept_id": analysis.concept.concept_id,
                    "name": analysis.concept.name,
                    "definition": analysis.concept.definition,
                    "concept_type": analysis.concept.concept_type.value,
                    "traditions": [t.value for t in analysis.concept.traditions],
                    "philosophers": analysis.concept.philosophers,
                    "complexity_score": analysis.concept.complexity_score,
                    "importance_score": analysis.concept.importance_score
                },
                "relationships": [
                    {
                        "concept2_id": rel.concept2_id,
                        "relation_type": rel.relation_type.value,
                        "strength": rel.strength,
                        "evidence": rel.evidence
                    }
                    for rel in analysis.relationships
                ],
                "centrality_metrics": analysis.centrality_metrics,
                "tradition_analysis": analysis.tradition_analysis,
                "evolution_analysis": analysis.evolution_analysis,
                "contemporary_relevance": analysis.contemporary_relevance,
                "conceptual_clarity": analysis.conceptual_clarity,
                "philosophical_significance": analysis.philosophical_significance
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in concept analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.post("/analyze/ethics", response_model=Dict[str, Any])
async def analyze_ethical_dilemma(request: EthicalDilemmaRequest):
    """
    Analyze an ethical dilemma
    
    Provides comprehensive ethical analysis using multiple frameworks
    including deontology, consequentialism, and virtue ethics.
    """
    try:
        # Convert string to enum
        try:
            dilemma_type = EthicalDilemmaType(request.dilemma_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid dilemma type. Available types: {[t.value for t in EthicalDilemmaType]}"
            )
        
        analysis = philosophy_core.analyze_ethical_dilemma(
            dilemma_description=request.dilemma_description,
            dilemma_type=dilemma_type,
            context=request.context
        )
        
        return {
            "success": True,
            "ethics_analysis": {
                "dilemma": {
                    "dilemma_id": analysis.dilemma.dilemma_id,
                    "title": analysis.dilemma.title,
                    "description": analysis.dilemma.description,
                    "dilemma_type": analysis.dilemma.dilemma_type.value,
                    "stakeholders": analysis.dilemma.stakeholders,
                    "conflicting_values": analysis.dilemma.conflicting_values,
                    "relevant_principles": analysis.dilemma.relevant_principles,
                    "complexity_score": analysis.dilemma.complexity_score
                },
                "stakeholder_analysis": analysis.stakeholder_analysis,
                "principle_analysis": {
                    principle_id: {
                        "principle": {
                            "name": principle_data["principle"].name,
                            "description": principle_data["principle"].description,
                            "framework": principle_data["principle"].framework.value
                        },
                        "relevance_score": principle_data["relevance_score"],
                        "application_guidance": principle_data["application_guidance"],
                        "potential_conflicts": principle_data["potential_conflicts"],
                        "weight": principle_data["weight"]
                    }
                    for principle_id, principle_data in analysis.principle_analysis.items()
                },
                "framework_analysis": analysis.framework_analysis,
                "moral_reasoning": [
                    {
                        "framework_used": reasoning.framework_used.value,
                        "principles_applied": reasoning.principles_applied,
                        "reasoning_steps": reasoning.reasoning_steps,
                        "conclusion": reasoning.conclusion,
                        "confidence": reasoning.confidence,
                        "alternative_approaches": reasoning.alternative_approaches,
                        "limitations": reasoning.limitations
                    }
                    for reasoning in analysis.moral_reasoning
                ],
                "recommendations": analysis.recommendations,
                "ethical_implications": analysis.ethical_implications,
                "risk_assessment": analysis.risk_assessment
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in ethics analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.post("/framework/create", response_model=Dict[str, Any])
async def create_conceptual_framework(request: ConceptualFrameworkRequest):
    """
    Create a conceptual framework from a set of concepts
    
    Creates a framework that shows relationships between philosophical
    concepts and provides coherence and completeness analysis.
    """
    try:
        framework = philosophy_core.create_conceptual_framework(
            framework_name=request.framework_name,
            domain=request.domain,
            concepts=request.concepts,
            description=request.description
        )
        
        return {
            "success": True,
            "framework": {
                "framework_id": framework.framework_id,
                "name": framework.name,
                "description": framework.description,
                "domain": framework.domain,
                "concepts": framework.concepts,
                "relationships": [
                    {
                        "concept1_id": rel.concept1_id,
                        "concept2_id": rel.concept2_id,
                        "relation_type": rel.relation_type.value,
                        "strength": rel.strength
                    }
                    for rel in framework.relationships
                ],
                "central_concepts": framework.central_concepts,
                "boundary_concepts": framework.boundary_concepts,
                "coherence_score": framework.coherence_score,
                "completeness_score": framework.completeness_score
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error creating conceptual framework: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.post("/concepts/search", response_model=Dict[str, Any])
async def search_philosophical_concepts(request: ConceptSearchRequest):
    """
    Search for philosophical concepts
    
    Searches the concept database by name, definition, philosopher, or tradition.
    """
    try:
        results = philosophy_core.search_philosophical_concepts(
            query=request.query,
            search_type=request.search_type
        )
        
        return {
            "success": True,
            "search_results": results,
            "query": request.query,
            "search_type": request.search_type,
            "result_count": len(results),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error searching concepts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.get("/concepts/available", response_model=Dict[str, Any])
async def get_available_concepts():
    """
    Get list of available philosophical concepts
    
    Returns all concepts in the database with their basic information.
    """
    try:
        concepts = philosophy_core.concept_analyzer.get_available_concepts()
        
        return {
            "success": True,
            "concepts": concepts,
            "total_count": len(concepts),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting available concepts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.get("/ethics/frameworks", response_model=Dict[str, Any])
async def get_ethical_frameworks():
    """
    Get available ethical frameworks
    
    Returns information about different ethical frameworks including
    their principles, strengths, and limitations.
    """
    try:
        frameworks = philosophy_core.get_available_ethical_frameworks()
        
        return {
            "success": True,
            "frameworks": frameworks,
            "total_count": len(frameworks),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting ethical frameworks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.get("/ethics/principles", response_model=Dict[str, Any])
async def get_ethical_principles():
    """
    Get available ethical principles
    
    Returns information about different ethical principles including
    their definitions, applications, and limitations.
    """
    try:
        principles = philosophy_core.get_available_ethical_principles()
        
        return {
            "success": True,
            "principles": principles,
            "total_count": len(principles),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting ethical principles: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.get("/ethics/dilemma-types", response_model=Dict[str, Any])
async def get_dilemma_types():
    """
    Get available ethical dilemma types
    
    Returns information about different types of ethical dilemmas
    and their characteristics.
    """
    try:
        dilemma_types = philosophy_core.get_available_dilemma_types()
        
        return {
            "success": True,
            "dilemma_types": dilemma_types,
            "total_count": len(dilemma_types),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting dilemma types: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.get("/domains", response_model=Dict[str, Any])
async def get_philosophical_domains():
    """
    Get available philosophical domains
    
    Returns information about different areas of philosophy including
    their key concepts and philosophers.
    """
    try:
        domains = philosophy_core.get_philosophical_domains()
        
        return {
            "success": True,
            "domains": domains,
            "total_count": len(domains),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting philosophical domains: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.get("/traditions", response_model=Dict[str, Any])
async def get_philosophical_traditions():
    """
    Get available philosophical traditions
    
    Returns information about different philosophical traditions
    including their historical periods and characteristics.
    """
    try:
        traditions = philosophy_core.get_philosophical_traditions()
        
        return {
            "success": True,
            "traditions": traditions,
            "total_count": len(traditions),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting philosophical traditions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@philosophy_router.get("/status", response_model=Dict[str, Any])
async def get_philosophy_plugin_status():
    """
    Get philosophy plugin status and capabilities
    
    Returns information about the plugin's status, available services,
    and current capabilities.
    """
    try:
        status = {
            "plugin_name": "Philosophy",
            "version": "1.0.0",
            "status": "active",
            "services": {
                "argument_analysis": {
                    "available": True,
                    "description": "Analyze argument structure and logical reasoning"
                },
                "concept_analysis": {
                    "available": True,
                    "description": "Analyze philosophical concepts and their relationships"
                },
                "ethics_analysis": {
                    "available": True,
                    "description": "Analyze ethical dilemmas using multiple frameworks"
                },
                "conceptual_frameworks": {
                    "available": True,
                    "description": "Create and analyze conceptual frameworks"
                }
            },
            "capabilities": [
                "Logical fallacy detection",
                "Argument strength evaluation",
                "Concept relationship analysis",
                "Ethical framework application",
                "Moral reasoning generation",
                "Philosophical tradition analysis",
                "Cross-domain philosophical insights"
            ],
            "supported_analysis_types": [
                "argument",
                "concept",
                "ethics"
            ],
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "status": status
        }
        
    except Exception as e:
        logger.error(f"Error getting plugin status: {e}")
        raise HTTPException(status_code=500, detail=str(e))



