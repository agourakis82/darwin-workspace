"""
DARWIN Multi-AI Comparison - API Router
Endpoints para comparação de respostas entre Anthropic, OpenAI e Google
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field

from ..models.multi_ai_models import AIProvider
from ..services.multi_ai_comparison import get_multi_ai_service, MultiAIComparisonService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/multi-ai", tags=["Multi-AI Comparison"])


class ComparisonRequest(BaseModel):
    """Request para comparação entre provedores."""
    prompt: str = Field(..., min_length=10, description="Prompt para todos os provedores")
    providers: Optional[List[AIProvider]] = Field(
        default=None,
        description="Provedores a comparar (null = todos disponíveis)"
    )
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, ge=100, le=4096)
    system_prompt: Optional[str] = Field(default=None, description="System prompt (opcional)")


@router.post("/compare", summary="Compare AI Providers")
async def compare_providers(
    request: ComparisonRequest,
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """
    Compara respostas de múltiplos provedores de AI em paralelo.

    **Provedores suportados:**
    - `claude` - Anthropic Claude (requer ANTHROPIC_API_KEY)
    - `chatgpt` - OpenAI GPT (requer OPENAI_API_KEY)
    - `gemini` - Google Gemini (requer GOOGLE_API_KEY)

    **Exemplo:**
    ```json
    {
      "prompt": "Explique entropia em biomateriais",
      "providers": ["claude", "chatgpt", "gemini"],
      "temperature": 0.7,
      "max_tokens": 500
    }
    ```

    **Retorna:**
    - Respostas de cada provedor
    - Métricas de latência e custo
    - Provedor "vencedor" (resposta mais completa)
    """
    try:
        result = await service.compare(
            prompt=request.prompt,
            providers=request.providers,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            system_prompt=request.system_prompt
        )

        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])

        return {
            "status": "success",
            "data": result,
            "message": f"Compared {len(result['responses'])} AI providers"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Comparison failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers/status", summary="Get Providers Status")
async def get_providers_status(
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """
    Retorna status de cada provedor de AI.

    **Inclui:**
    - API key configurada
    - Provedor habilitado
    - Modelo padrão
    """
    try:
        stats = service.get_stats()

        providers_info = []
        for provider in AIProvider:
            client = service.clients[provider]
            status = stats["providers_status"][provider.value]

            providers_info.append({
                "provider": provider.value,
                "enabled": client.enabled,
                "api_key_configured": status["api_key_configured"],
                "default_model": service._get_default_model(provider),
                "requests_count": stats["requests_by_provider"].get(provider.value, 0)
            })

        return {
            "status": "success",
            "providers": providers_info,
            "summary": {
                "total_available": len(stats["available_providers"]),
                "available_providers": stats["available_providers"]
            }
        }

    except Exception as e:
        logger.error(f"Failed to get providers status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", summary="Get Usage Statistics")
async def get_usage_stats(
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """
    Retorna estatísticas de uso do Multi-AI.

    **Inclui:**
    - Total de requests
    - Requests por provedor
    - Total de tokens usados
    - Custo total estimado
    """
    try:
        stats = service.get_stats()

        return {
            "status": "success",
            "data": {
                "total_requests": stats["total_requests"],
                "requests_by_provider": stats["requests_by_provider"],
                "total_tokens": stats["total_tokens"],
                "total_cost_usd": round(stats["total_cost_usd"], 4),
                "available_providers": stats["available_providers"]
            }
        }

    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat", summary="Chat with Specific Provider")
async def chat_with_provider(
    prompt: str = Query(..., min_length=10),
    provider: AIProvider = Query(..., description="AI provider to use"),
    temperature: float = Query(default=0.7, ge=0.0, le=2.0),
    max_tokens: int = Query(default=1024, ge=100, le=4096),
    system_prompt: Optional[str] = Query(default=None),
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """
    Envia mensagem para um provedor específico de AI.

    **Parâmetros:**
    - `prompt`: Mensagem para o AI
    - `provider`: claude, chatgpt ou gemini
    - `temperature`: Criatividade (0.0 = conservador, 2.0 = criativo)
    - `max_tokens`: Máximo de tokens na resposta
    - `system_prompt`: Instruções de sistema (opcional)
    """
    try:
        client = service.clients[provider]

        if not client.enabled:
            raise HTTPException(
                status_code=400,
                detail=f"Provider {provider.value} not configured. Please set API key."
            )

        model = service._get_default_model(provider)

        result = await client.generate(
            prompt=prompt,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            system_prompt=system_prompt
        )

        if "error" in result and result["content"] is None:
            raise HTTPException(status_code=500, detail=result["error"])

        # Update stats
        service.total_requests += 1
        service.requests_by_provider[provider.value] = service.requests_by_provider.get(provider.value, 0) + 1
        service.total_tokens += result.get("tokens", 0)
        service.total_cost += result.get("cost", 0.0)

        return {
            "status": "success",
            "provider": provider.value,
            "model": result["model"],
            "response": result["content"],
            "metrics": {
                "tokens_used": result.get("tokens", 0),
                "cost_usd": round(result.get("cost", 0.0), 6),
                "latency_ms": round(result.get("latency_ms", 0.0), 2)
            },
            "metadata": result.get("metadata", {})
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/debate", summary="AI Debate - Multiple Models Discuss a Topic")
async def ai_debate(
    topic: str = Query(..., min_length=10, description="Topic for debate"),
    rounds: int = Query(default=2, ge=1, le=5, description="Number of debate rounds"),
    temperature: float = Query(default=0.8, ge=0.0, le=2.0),
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """
    Cria um debate entre múltiplos LLMs sobre um tema específico.

    **Como funciona:**
    1. **Round 1**: Cada LLM apresenta sua posição inicial sobre o tema
    2. **Rounds seguintes**: Cada LLM lê as respostas dos outros e rebate/concorda

    **Exemplo:**
    ```
    POST /api/v1/multi-ai/debate?topic=Consciência artificial é possível?&rounds=3
    ```

    **Retorna:**
    - Histórico completo do debate
    - Todas as trocas entre os modelos
    - Participantes do debate

    **Provedores participantes:**
    - Claude (Anthropic) - se API key configurada
    - GPT (OpenAI) - se API key configurada
    - Gemini (Google) - se API key configurada
    - Llama3 (Ollama local) - sempre disponível
    """
    try:
        result = await service.debate(
            topic=topic,
            rounds=rounds,
            temperature=temperature
        )

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        return {
            "status": "success",
            "data": result,
            "message": f"Debate completed with {result['total_exchanges']} exchanges across {rounds} rounds"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Debate failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/debates", summary="List Saved Debates (Frontend Compatible)")
async def list_debates(
    limit: int = Query(10, ge=1, le=100, description="Maximum debates to return"),
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """
    Lista debates salvos anteriormente.

    **Query Params:**
    - `limit`: Máximo de debates a retornar (padrão: 10)

    **Retorna:**
    - Lista de debates com metadata
    - Prompt original de cada debate
    - Respostas dos provedores
    - Timestamps e estatísticas
    """
    try:
        # Get debates from service storage (if implemented)
        # For now, return structure that frontend expects
        debates = getattr(service, 'debates_history', [])

        # Limit results
        debates = debates[-limit:] if debates else []

        logger.info(f"📋 Returning {len(debates)} saved debates")
        return {
            "debates": debates,
            "total": len(debates)
        }

    except Exception as e:
        logger.error(f"Failed to list debates: {e}")
        return {
            "debates": [],
            "total": 0,
            "error": str(e)
        }


@router.post("/debate/{debate_id}/round", summary="Continue Debate with New Round")
async def continue_debate_round(
    debate_id: str,
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """
    Continua um debate existente com uma nova rodada.

    **Path Params:**
    - `debate_id`: ID do debate a continuar

    **Retorna:**
    - Debate atualizado com nova rodada
    - Novas respostas dos provedores
    - Estatísticas atualizadas
    """
    try:
        # Get debates history
        debates = getattr(service, 'debates_history', [])

        # Find specific debate
        debate = next((d for d in debates if d.get('id') == debate_id), None)

        if not debate:
            raise HTTPException(status_code=404, detail="Debate not found")

        topic = debate.get('topic', '')

        result = await service.debate(
            topic=topic,
            rounds=1,
            temperature=debate.get('temperature', 0.8),
            continue_from=debate
        )

        logger.info(f"🔄 Continued debate {debate_id}")
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to continue debate: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", summary="Multi-AI Health Check")
async def multi_ai_health(
    service: MultiAIComparisonService = Depends(get_multi_ai_service)
):
    """Health check para serviço Multi-AI."""
    try:
        stats = service.get_stats()

        return {
            "status": "healthy",
            "service": "multi_ai_comparison",
            "providers_available": len(stats["available_providers"]),
            "providers": stats["available_providers"],
            "total_requests": stats["total_requests"],
            "features": [
                "anthropic_claude",
                "openai_gpt",
                "google_gemini",
                "ollama_local",
                "parallel_comparison",
                "multi_ai_debate",
                "cost_tracking",
                "performance_metrics",
                "debate_history",  # New
                "debate_continuation"  # New
            ]
        }

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail=str(e))
