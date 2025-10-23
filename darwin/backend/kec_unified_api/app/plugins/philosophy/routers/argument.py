"""
Philosophy Plugin - Argument Analysis Router
Endpoints for argument analysis and logical reasoning
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from ..models.philosophy_models import (
    ArgumentAnalysis, LogicalReasoning, LogicalStatement, LogicalValidityResult,
    ArgumentType, PhilosophicalDomain
)
from ..services.argument_analyzer import ArgumentAnalyzer
from ..services.logic_engine import LogicEngine

router = APIRouter()

def get_argument_analyzer():
    return ArgumentAnalyzer()

def get_logic_engine():
    return LogicEngine()

@router.post("/analyze", response_model=ArgumentAnalysis, summary="Analyze Philosophical Argument")
async def analyze_argument(
    argument_text: str = Query(..., min_length=10, description="The argument text to analyze"),
    analysis_type: str = Query("comprehensive", description="Type of analysis: 'comprehensive', 'basic', 'fallacy_only'"),
    analyzer: ArgumentAnalyzer = Depends(get_argument_analyzer)
):
    """
    Analyzes a philosophical argument for logical structure, fallacies, and quality.
    
    This endpoint performs comprehensive analysis including:
    - Logical structure identification
    - Fallacy detection
    - Philosophical domain classification
    - Quality assessment
    - Improvement suggestions
    """
    try:
        if not argument_text.strip():
            raise HTTPException(status_code=400, detail="Argument text cannot be empty")
        
        result = await analyzer.analyze_argument(argument_text, analysis_type)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing argument: {str(e)}")

@router.post("/logical-reasoning", response_model=LogicalReasoning, summary="Analyze Logical Reasoning")
async def analyze_logical_reasoning(
    statements: List[str] = Query(..., min_length=1, description="List of premises/statements"),
    conclusion: str = Query(..., min_length=5, description="The conclusion being drawn"),
    logic_engine: LogicEngine = Depends(get_logic_engine)
):
    """
    Analyzes logical reasoning from premises to conclusion.
    
    This endpoint evaluates:
    - Logical validity
    - Soundness
    - Proof generation
    - Error identification
    - Quality assessment
    """
    try:
        if not statements:
            raise HTTPException(status_code=400, detail="At least one statement is required")
        
        if not conclusion.strip():
            raise HTTPException(status_code=400, detail="Conclusion cannot be empty")
        
        result = await logic_engine.analyze_logical_reasoning(statements, conclusion)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing logical reasoning: {str(e)}")

@router.post("/validate-statement", response_model=LogicalValidityResult, summary="Validate Logical Statement")
async def validate_logical_statement(
    statement: str = Query(..., min_length=5, description="The logical statement to validate"),
    format_type: str = Query("natural_language", description="Format: 'natural_language', 'symbolic_logic', 'first_order_logic'"),
    logic_engine: LogicEngine = Depends(get_logic_engine)
):
    """
    Validates a single logical statement for correctness and well-formedness.
    
    This endpoint checks:
    - Logical syntax
    - Well-formedness
    - Error identification
    - Validity assessment
    """
    try:
        if not statement.strip():
            raise HTTPException(status_code=400, detail="Statement cannot be empty")
        
        result = await logic_engine.validate_logical_statement(statement, format_type)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating statement: {str(e)}")

@router.get("/fallacy-types", summary="Get Available Fallacy Types")
async def get_fallacy_types():
    """
    Returns a list of all available logical fallacy types that can be detected.
    """
    try:
        fallacy_types = [
            {
                "type": "ad_hominem",
                "name": "Ad Hominem",
                "description": "Attacking the person instead of the argument",
                "example": "You can't trust his opinion because he's just a student."
            },
            {
                "type": "straw_man",
                "name": "Straw Man",
                "description": "Misrepresenting someone's argument to make it easier to attack",
                "example": "So you're saying we should never help anyone?"
            },
            {
                "type": "false_dilemma",
                "name": "False Dilemma",
                "description": "Presenting only two options when more exist",
                "example": "You're either with us or against us."
            },
            {
                "type": "slippery_slope",
                "name": "Slippery Slope",
                "description": "Claiming one event will lead to extreme consequences",
                "example": "If we allow this, then everything will fall apart."
            },
            {
                "type": "appeal_to_authority",
                "name": "Appeal to Authority",
                "description": "Using authority as evidence without proper justification",
                "example": "Experts say this is true, so it must be."
            },
            {
                "type": "appeal_to_emotion",
                "name": "Appeal to Emotion",
                "description": "Using emotional manipulation instead of logical reasoning",
                "example": "Think of the children! We can't let this happen."
            },
            {
                "type": "begging_the_question",
                "name": "Begging the Question",
                "description": "Assuming what you're trying to prove",
                "example": "It's obvious that this is the right thing to do."
            },
            {
                "type": "hasty_generalization",
                "name": "Hasty Generalization",
                "description": "Making broad generalizations from limited evidence",
                "example": "All politicians are corrupt."
            },
            {
                "type": "post_hoc",
                "name": "Post Hoc",
                "description": "Assuming causation from correlation",
                "example": "After the new policy, crime increased, so the policy caused it."
            },
            {
                "type": "red_herring",
                "name": "Red Herring",
                "description": "Introducing irrelevant information to distract from the main issue",
                "example": "But what about the other problems we have?"
            }
        ]
        
        return {
            "fallacy_types": fallacy_types,
            "total_count": len(fallacy_types)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving fallacy types: {str(e)}")

@router.get("/argument-types", summary="Get Available Argument Types")
async def get_argument_types():
    """
    Returns a list of all available argument types that can be identified.
    """
    try:
        argument_types = [
            {
                "type": "deductive",
                "name": "Deductive",
                "description": "Arguments where the conclusion necessarily follows from the premises",
                "example": "All humans are mortal. Socrates is human. Therefore, Socrates is mortal."
            },
            {
                "type": "inductive",
                "name": "Inductive",
                "description": "Arguments where the conclusion probably follows from the premises",
                "example": "Most birds can fly. This is a bird. Therefore, this bird can probably fly."
            },
            {
                "type": "abductive",
                "name": "Abductive",
                "description": "Arguments that infer the best explanation",
                "example": "The grass is wet. The best explanation is that it rained."
            },
            {
                "type": "analogical",
                "name": "Analogical",
                "description": "Arguments based on similarity between cases",
                "example": "This case is similar to that case, so the same conclusion applies."
            }
        ]
        
        return {
            "argument_types": argument_types,
            "total_count": len(argument_types)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving argument types: {str(e)}")

@router.get("/philosophical-domains", summary="Get Available Philosophical Domains")
async def get_philosophical_domains():
    """
    Returns a list of all available philosophical domains for classification.
    """
    try:
        domains = [
            {
                "domain": "ethics",
                "name": "Ethics",
                "description": "Moral philosophy and ethical reasoning",
                "keywords": ["moral", "ethical", "right", "wrong", "good", "bad", "virtue", "duty"]
            },
            {
                "domain": "epistemology",
                "name": "Epistemology",
                "description": "Theory of knowledge and belief",
                "keywords": ["knowledge", "belief", "truth", "justification", "evidence", "certainty"]
            },
            {
                "domain": "metaphysics",
                "name": "Metaphysics",
                "description": "Fundamental nature of reality and existence",
                "keywords": ["reality", "existence", "being", "substance", "causation", "free will"]
            },
            {
                "domain": "logic",
                "name": "Logic",
                "description": "Formal reasoning and argumentation",
                "keywords": ["argument", "premise", "conclusion", "valid", "invalid", "logical"]
            },
            {
                "domain": "political_philosophy",
                "name": "Political Philosophy",
                "description": "Philosophy of government, power, and society",
                "keywords": ["government", "state", "power", "authority", "liberty", "equality"]
            },
            {
                "domain": "philosophy_of_mind",
                "name": "Philosophy of Mind",
                "description": "Nature of consciousness and mental phenomena",
                "keywords": ["consciousness", "mind", "mental", "brain", "cognition", "perception"]
            }
        ]
        
        return {
            "philosophical_domains": domains,
            "total_count": len(domains)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving philosophical domains: {str(e)}")

@router.get("/logical-rules", summary="Get Available Logical Rules")
async def get_logical_rules():
    """
    Returns a list of all available logical rules for reasoning validation.
    """
    try:
        logical_rules = [
            {
                "rule_id": "modus_ponens",
                "name": "Modus Ponens",
                "description": "If P implies Q, and P is true, then Q is true",
                "pattern": "P → Q, P ⊢ Q",
                "validity": True
            },
            {
                "rule_id": "modus_tollens",
                "name": "Modus Tollens",
                "description": "If P implies Q, and Q is false, then P is false",
                "pattern": "P → Q, ¬Q ⊢ ¬P",
                "validity": True
            },
            {
                "rule_id": "hypothetical_syllogism",
                "name": "Hypothetical Syllogism",
                "description": "If P implies Q, and Q implies R, then P implies R",
                "pattern": "P → Q, Q → R ⊢ P → R",
                "validity": True
            },
            {
                "rule_id": "disjunctive_syllogism",
                "name": "Disjunctive Syllogism",
                "description": "If P or Q is true, and P is false, then Q is true",
                "pattern": "P ∨ Q, ¬P ⊢ Q",
                "validity": True
            },
            {
                "rule_id": "conjunction",
                "name": "Conjunction",
                "description": "If P is true and Q is true, then P and Q is true",
                "pattern": "P, Q ⊢ P ∧ Q",
                "validity": True
            },
            {
                "rule_id": "simplification",
                "name": "Simplification",
                "description": "If P and Q is true, then P is true",
                "pattern": "P ∧ Q ⊢ P",
                "validity": True
            },
            {
                "rule_id": "addition",
                "name": "Addition",
                "description": "If P is true, then P or Q is true",
                "pattern": "P ⊢ P ∨ Q",
                "validity": True
            }
        ]
        
        return {
            "logical_rules": logical_rules,
            "total_count": len(logical_rules)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving logical rules: {str(e)}")

@router.get("/health", summary="Argument Analysis Health Check")
async def health_check():
    """
    Health check endpoint for the argument analysis service.
    """
    return {
        "status": "healthy",
        "service": "Argument Analysis",
        "version": "1.0.0",
        "endpoints": [
            "/analyze",
            "/logical-reasoning",
            "/validate-statement",
            "/fallacy-types",
            "/argument-types",
            "/philosophical-domains",
            "/logical-rules"
        ]
    }
