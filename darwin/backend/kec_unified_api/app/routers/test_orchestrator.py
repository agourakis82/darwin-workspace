"""Quick test endpoint for 6-agent orchestrator."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import asyncio

router = APIRouter()


class HypothesisRequest(BaseModel):
    objective: str
    domain: str = "biomaterials"
    constraints: List[str] = []
    metrics: List[str] = []
    num_hypotheses: int = 12


class HypothesisResponse(BaseModel):
    status: str
    total_hypotheses: int
    hypotheses: List[dict]
    agents_used: List[str]


@router.post("/test/generate-hypotheses", response_model=HypothesisResponse)
async def generate_hypotheses(request: HypothesisRequest):
    """
    Test endpoint to generate hypotheses using 6-agent ensemble.
    """
    try:
        from app.domains.discovery.agents.orchestrator import MultiAgentOrchestrator

        # Get API keys from environment
        import os

        # Initialize orchestrator with explicit config
        orchestrator = MultiAgentOrchestrator(config={
            "enable_gemini": True,
            "enable_gpt4": True,
            "enable_claude": True,
            "enable_ollama": True,
            "openai_api_key": os.getenv("OPENAI_API_KEY"),
            "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
            "google_api_key": os.getenv("GOOGLE_API_KEY"),
            "ollama_models": ["llama3.1:8b", "mistral:7b", "deepseek-coder:6.7b"],
            "ollama_host": "http://localhost:11434"
        })

        # Create ResearchQuestion object
        from app.domains.discovery.core.models import ResearchQuestion
        from uuid import uuid4

        question = ResearchQuestion(
            id=uuid4(),
            objective=request.objective,
            domain=request.domain,
            constraints=request.constraints,
            metrics=request.metrics
        )

        # Generate hypotheses
        hypotheses = await orchestrator.generate_hypotheses(
            question=question,
            n=request.num_hypotheses
        )

        # Convert Hypothesis objects to dicts
        hypotheses_dicts = []
        for h in hypotheses:
            hypotheses_dicts.append({
                "id": str(h.id),
                "agent_name": h.agent_name,
                "title": h.title,
                "description": h.description,
                "novelty_score": h.novelty_score,
                "feasibility_score": h.feasibility_score
            })

        # Get list of agents used
        agents_used = list(set([h.agent_name for h in hypotheses]))

        return HypothesisResponse(
            status="success",
            total_hypotheses=len(hypotheses),
            hypotheses=hypotheses_dicts,
            agents_used=agents_used
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating hypotheses: {str(e)}")


@router.get("/test/agents-status")
async def get_agents_status():
    """
    Check status of all 6 agents.
    """
    try:
        from app.domains.discovery.agents.orchestrator import MultiAgentOrchestrator

        import os

        orchestrator = MultiAgentOrchestrator(config={
            "enable_gemini": True,
            "enable_gpt4": True,
            "enable_claude": True,
            "enable_ollama": True,
            "openai_api_key": os.getenv("OPENAI_API_KEY"),
            "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
            "google_api_key": os.getenv("GOOGLE_API_KEY"),
            "ollama_models": ["llama3.1:8b", "mistral:7b", "deepseek-coder:6.7b"],
            "ollama_host": "http://localhost:11434"
        })

        status = {
            "total_agents": len(orchestrator.agents),
            "agents": {}
        }

        for role, agent in orchestrator.agents.items():
            status["agents"][role] = {
                "name": agent.get("name", "unknown"),
                "model": agent.get("model", "unknown"),
                "role_description": agent.get("role", "unknown"),
                "temperature": agent.get("temperature", 0.7)
            }

        return status

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking agents: {str(e)}")