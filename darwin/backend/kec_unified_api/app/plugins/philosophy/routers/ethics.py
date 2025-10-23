"""
Philosophy Plugin - Ethics Router
Endpoints for ethical reasoning and evaluation
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from ..models.philosophy_models import (
    EthicalReasoning, EthicalDilemma, EthicalEvaluationResult,
    EthicalFramework, EthicalPrinciple, EthicalValue
)
from ..services.ethics_framework import EthicsFramework

router = APIRouter()

def get_ethics_framework():
    return EthicsFramework()

@router.post("/analyze-dilemma", response_model=EthicalReasoning, summary="Analyze Ethical Dilemma")
async def analyze_ethical_dilemma(
    scenario: str = Query(..., min_length=20, description="Description of the ethical dilemma scenario"),
    options: List[str] = Query(..., min_length=2, description="List of possible courses of action"),
    stakeholders: Optional[List[str]] = Query(None, description="List of affected parties/stakeholders"),
    ethics_framework: EthicsFramework = Depends(get_ethics_framework)
):
    """
    Analyzes an ethical dilemma using multiple ethical frameworks.
    
    This endpoint provides comprehensive ethical analysis including:
    - Stakeholder identification
    - Multi-framework analysis (utilitarianism, deontology, virtue ethics, etc.)
    - Conflict identification
    - Ethical recommendations
    - Complexity assessment
    """
    try:
        if not scenario.strip():
            raise HTTPException(status_code=400, detail="Scenario description cannot be empty")
        
        if len(options) < 2:
            raise HTTPException(status_code=400, detail="At least two options are required")
        
        # Create ethical dilemma
        dilemma = EthicalDilemma(
            scenario=scenario,
            options=options,
            stakeholders=stakeholders or []
        )
        
        result = await ethics_framework.analyze_ethical_dilemma(dilemma)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing ethical dilemma: {str(e)}")

@router.post("/evaluate-decision", response_model=EthicalEvaluationResult, summary="Evaluate Ethical Decision")
async def evaluate_ethical_decision(
    decision: str = Query(..., min_length=10, description="The decision being evaluated"),
    context: str = Query(..., min_length=20, description="Context and background information"),
    framework: str = Query("utilitarianism", description="Ethical framework to use: 'utilitarianism', 'deontology', 'virtue_ethics', 'care_ethics', 'justice_ethics'"),
    ethics_framework: EthicsFramework = Depends(get_ethics_framework)
):
    """
    Evaluates a specific ethical decision using a chosen framework.
    
    This endpoint provides:
    - Ethical score (-1 to 1)
    - Framework-based justification
    - Consequence analysis
    - Ethical assessment
    """
    try:
        if not decision.strip():
            raise HTTPException(status_code=400, detail="Decision description cannot be empty")
        
        if not context.strip():
            raise HTTPException(status_code=400, detail="Context description cannot be empty")
        
        # Validate framework
        valid_frameworks = ["utilitarianism", "deontology", "virtue_ethics", "care_ethics", "justice_ethics"]
        if framework not in valid_frameworks:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid framework. Must be one of: {', '.join(valid_frameworks)}"
            )
        
        result = await ethics_framework.evaluate_ethical_decision(decision, context, framework)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error evaluating ethical decision: {str(e)}")

@router.get("/frameworks", summary="Get Available Ethical Frameworks")
async def get_ethical_frameworks():
    """
    Returns a list of all available ethical frameworks for analysis.
    """
    try:
        frameworks = [
            {
                "framework_id": "utilitarianism",
                "name": "Utilitarianism",
                "description": "Maximize overall happiness and minimize suffering",
                "key_principles": [
                    "Greatest good for the greatest number",
                    "Consequences matter most",
                    "Equal consideration of interests"
                ],
                "strengths": [
                    "Clear decision criterion",
                    "Considers all affected parties",
                    "Practical for policy decisions"
                ],
                "weaknesses": [
                    "Difficult to measure happiness",
                    "May justify harmful actions",
                    "Ignores individual rights"
                ]
            },
            {
                "framework_id": "deontology",
                "name": "Deontological Ethics",
                "description": "Focus on duties and rules, not consequences",
                "key_principles": [
                    "Act according to moral rules",
                    "Respect for persons",
                    "Categorical imperative"
                ],
                "strengths": [
                    "Protects individual rights",
                    "Clear moral rules",
                    "Respects human dignity"
                ],
                "weaknesses": [
                    "Rigid application of rules",
                    "May lead to bad outcomes",
                    "Conflicting duties"
                ]
            },
            {
                "framework_id": "virtue_ethics",
                "name": "Virtue Ethics",
                "description": "Focus on character and virtues",
                "key_principles": [
                    "Develop virtuous character",
                    "Act as a virtuous person would",
                    "Balance between extremes"
                ],
                "strengths": [
                    "Focuses on character development",
                    "Flexible application",
                    "Considers context"
                ],
                "weaknesses": [
                    "Vague guidance",
                    "Cultural relativism",
                    "Difficult to apply consistently"
                ]
            },
            {
                "framework_id": "care_ethics",
                "name": "Care Ethics",
                "description": "Focus on relationships and care",
                "key_principles": [
                    "Maintain relationships",
                    "Show care and compassion",
                    "Consider context and relationships"
                ],
                "strengths": [
                    "Values relationships",
                    "Considers emotions",
                    "Practical for personal decisions"
                ],
                "weaknesses": [
                    "May favor partiality",
                    "Difficult to generalize",
                    "May ignore justice"
                ]
            },
            {
                "framework_id": "justice_ethics",
                "name": "Justice Ethics",
                "description": "Focus on fairness and equality",
                "key_principles": [
                    "Treat equals equally",
                    "Distribute benefits and burdens fairly",
                    "Respect human rights"
                ],
                "strengths": [
                    "Promotes fairness",
                    "Protects vulnerable groups",
                    "Clear principles"
                ],
                "weaknesses": [
                    "May conflict with efficiency",
                    "Difficult to define fairness",
                    "May ignore individual needs"
                ]
            }
        ]
        
        return {
            "ethical_frameworks": frameworks,
            "total_count": len(frameworks)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving ethical frameworks: {str(e)}")

@router.get("/principles", summary="Get Available Ethical Principles")
async def get_ethical_principles():
    """
    Returns a list of all available ethical principles for analysis.
    """
    try:
        principles = [
            {
                "principle_id": "autonomy",
                "name": "Autonomy",
                "description": "Respect for individual self-determination",
                "importance": 0.9,
                "conflicts_with": ["paternalism", "coercion"]
            },
            {
                "principle_id": "beneficence",
                "name": "Beneficence",
                "description": "Do good and promote well-being",
                "importance": 0.8,
                "conflicts_with": ["maleficence", "harm"]
            },
            {
                "principle_id": "non_maleficence",
                "name": "Non-maleficence",
                "description": "Do no harm",
                "importance": 0.9,
                "conflicts_with": ["harm", "maleficence"]
            },
            {
                "principle_id": "justice",
                "name": "Justice",
                "description": "Fairness and equality",
                "importance": 0.8,
                "conflicts_with": ["discrimination", "unfairness"]
            },
            {
                "principle_id": "fidelity",
                "name": "Fidelity",
                "description": "Keep promises and maintain trust",
                "importance": 0.7,
                "conflicts_with": ["betrayal", "deception"]
            },
            {
                "principle_id": "veracity",
                "name": "Veracity",
                "description": "Truthfulness and honesty",
                "importance": 0.8,
                "conflicts_with": ["lying", "deception"]
            }
        ]
        
        return {
            "ethical_principles": principles,
            "total_count": len(principles)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving ethical principles: {str(e)}")

@router.get("/values", summary="Get Available Ethical Values")
async def get_ethical_values():
    """
    Returns a list of all available ethical values for analysis.
    """
    try:
        values = [
            {
                "value_id": "human_dignity",
                "name": "Human Dignity",
                "description": "Inherent worth of all human beings",
                "importance": 0.95,
                "universal": True
            },
            {
                "value_id": "freedom",
                "name": "Freedom",
                "description": "Individual liberty and choice",
                "importance": 0.8,
                "universal": True
            },
            {
                "value_id": "equality",
                "name": "Equality",
                "description": "Equal treatment and opportunity",
                "importance": 0.8,
                "universal": True
            },
            {
                "value_id": "compassion",
                "name": "Compassion",
                "description": "Empathy and care for others",
                "importance": 0.7,
                "universal": True
            },
            {
                "value_id": "honesty",
                "name": "Honesty",
                "description": "Truthfulness and integrity",
                "importance": 0.8,
                "universal": True
            },
            {
                "value_id": "responsibility",
                "name": "Responsibility",
                "description": "Accountability for actions",
                "importance": 0.7,
                "universal": True
            }
        ]
        
        return {
            "ethical_values": values,
            "total_count": len(values)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving ethical values: {str(e)}")

@router.get("/stakeholder-types", summary="Get Common Stakeholder Types")
async def get_stakeholder_types():
    """
    Returns a list of common stakeholder types for ethical analysis.
    """
    try:
        stakeholder_types = [
            {
                "type": "patients",
                "name": "Patients",
                "description": "Individuals receiving medical care or treatment",
                "typical_interests": ["Health", "Safety", "Autonomy", "Quality care"],
                "power_level": 0.3,
                "vulnerability_level": 0.8
            },
            {
                "type": "doctors",
                "name": "Doctors/Physicians",
                "description": "Medical professionals providing care",
                "typical_interests": ["Patient care", "Professional standards", "Ethics", "Safety"],
                "power_level": 0.7,
                "vulnerability_level": 0.3
            },
            {
                "type": "family",
                "name": "Family Members",
                "description": "Relatives and loved ones of affected individuals",
                "typical_interests": ["Loved one's welfare", "Information", "Involvement", "Support"],
                "power_level": 0.4,
                "vulnerability_level": 0.6
            },
            {
                "type": "society",
                "name": "Society/Public",
                "description": "General public and community",
                "typical_interests": ["Public health", "Safety", "Justice", "Resource allocation"],
                "power_level": 0.6,
                "vulnerability_level": 0.4
            },
            {
                "type": "employers",
                "name": "Employers",
                "description": "Organizations and businesses",
                "typical_interests": ["Efficiency", "Profit", "Compliance", "Reputation"],
                "power_level": 0.8,
                "vulnerability_level": 0.2
            },
            {
                "type": "employees",
                "name": "Employees",
                "description": "Workers and staff members",
                "typical_interests": ["Job security", "Fair treatment", "Safety", "Rights"],
                "power_level": 0.4,
                "vulnerability_level": 0.6
            },
            {
                "type": "government",
                "name": "Government",
                "description": "Public authorities and officials",
                "typical_interests": ["Public interest", "Compliance", "Justice", "Order"],
                "power_level": 0.9,
                "vulnerability_level": 0.1
            },
            {
                "type": "environment",
                "name": "Environment",
                "description": "Natural environment and ecosystems",
                "typical_interests": ["Protection", "Sustainability", "Biodiversity", "Health"],
                "power_level": 0.2,
                "vulnerability_level": 0.9
            }
        ]
        
        return {
            "stakeholder_types": stakeholder_types,
            "total_count": len(stakeholder_types)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving stakeholder types: {str(e)}")

@router.get("/conflict-types", summary="Get Common Ethical Conflict Types")
async def get_ethical_conflict_types():
    """
    Returns a list of common ethical conflict types that may arise in dilemmas.
    """
    try:
        conflict_types = [
            {
                "type": "stakeholder_interests",
                "name": "Stakeholder Interests",
                "description": "Conflicting interests between different stakeholders",
                "severity": "moderate",
                "resolution_suggestions": ["Seek compromise", "Prioritize most vulnerable"]
            },
            {
                "type": "power_imbalance",
                "name": "Power Imbalance",
                "description": "Significant power imbalance between stakeholders",
                "severity": "high",
                "resolution_suggestions": ["Protect vulnerable stakeholders", "Ensure fair representation"]
            },
            {
                "type": "vulnerability_protection",
                "name": "Vulnerability Protection",
                "description": "Need to protect vulnerable stakeholders",
                "severity": "high",
                "resolution_suggestions": ["Extra protection for vulnerable", "Consider their needs first"]
            },
            {
                "type": "principle_conflict",
                "name": "Principle Conflict",
                "description": "Conflicting ethical principles",
                "severity": "moderate",
                "resolution_suggestions": ["Prioritize principles", "Seek balance"]
            },
            {
                "type": "resource_allocation",
                "name": "Resource Allocation",
                "description": "Fair distribution of limited resources",
                "severity": "high",
                "resolution_suggestions": ["Use fair allocation criteria", "Consider need and merit"]
            },
            {
                "type": "autonomy_vs_beneficence",
                "name": "Autonomy vs Beneficence",
                "description": "Conflict between individual choice and doing good",
                "severity": "high",
                "resolution_suggestions": ["Respect autonomy when possible", "Intervene only when necessary"]
            }
        ]
        
        return {
            "conflict_types": conflict_types,
            "total_count": len(conflict_types)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving conflict types: {str(e)}")

@router.get("/health", summary="Ethics Analysis Health Check")
async def health_check():
    """
    Health check endpoint for the ethics analysis service.
    """
    return {
        "status": "healthy",
        "service": "Ethics Analysis",
        "version": "1.0.0",
        "endpoints": [
            "/analyze-dilemma",
            "/evaluate-decision",
            "/frameworks",
            "/principles",
            "/values",
            "/stakeholder-types",
            "/conflict-types"
        ]
    }
