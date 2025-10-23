"""
DARWIN Smart Alerts - API Router
Endpoints para gerenciamento de alertas inteligentes
"""

import logging
from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import JSONResponse

from ..models.alert_models import (
    AlertRule, AlertEvent, AlertRuleResponse, AlertStatsResponse,
    CreateAlertRuleRequest, UpdateAlertRuleRequest
)
from ..services.alerts_service import get_alerts_service, AlertsService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/alerts", tags=["Smart Alerts"])


# ===== RULE MANAGEMENT =====

@router.post("/rules", response_model=AlertRule, summary="Create Alert Rule")
async def create_alert_rule(
    request: CreateAlertRuleRequest,
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Cria nova regra de alerta.

    **Exemplo - Alerta de Alta Novidade:**
    ```json
    {
      "name": "High Impact Discoveries",
      "description": "Alert me about breakthrough papers",
      "conditions": [
        {
          "trigger_type": "high_novelty",
          "min_novelty": 0.9
        }
      ],
      "destinations": [
        {
          "channel": "log_only"
        }
      ],
      "priority": "high"
    }
    ```

    **Exemplo - Alerta de Keywords:**
    ```json
    {
      "name": "Biomaterials Research",
      "description": "Monitor biomaterials papers",
      "conditions": [
        {
          "trigger_type": "keyword_match",
          "keywords": ["biomaterials", "scaffolds", "tissue engineering"]
        }
      ],
      "destinations": [
        {
          "channel": "webhook",
          "webhook_url": "https://example.com/webhook"
        }
      ]
    }
    ```
    """
    try:
        rule = alerts.create_rule(request, created_by="api_user")
        logger.info(f"✅ Alert rule created: {rule.name}")
        return rule

    except Exception as e:
        logger.error(f"Failed to create alert rule: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create rule: {str(e)}")


@router.get("/rules", response_model=List[AlertRule], summary="List Alert Rules")
async def list_alert_rules(
    active_only: bool = Query(default=False, description="Only active rules"),
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Lista todas as regras de alerta.

    - **active_only**: Apenas regras ativas
    """
    try:
        rules = alerts.list_rules(active_only=active_only)
        return rules

    except Exception as e:
        logger.error(f"Failed to list rules: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rules/{rule_id}", response_model=AlertRuleResponse, summary="Get Alert Rule")
async def get_alert_rule(
    rule_id: str,
    include_events: bool = Query(default=True, description="Include recent events"),
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Retorna regra de alerta por ID.

    - **rule_id**: ID da regra
    - **include_events**: Incluir eventos recentes
    """
    try:
        rule = alerts.get_rule(rule_id)
        if not rule:
            raise HTTPException(status_code=404, detail="Rule not found")

        recent_events = []
        if include_events:
            recent_events = alerts.get_events(rule_id=rule_id, limit=10)

        return AlertRuleResponse(rule=rule, recent_events=recent_events)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/rules/{rule_id}", response_model=AlertRule, summary="Update Alert Rule")
async def update_alert_rule(
    rule_id: str,
    request: UpdateAlertRuleRequest,
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Atualiza regra de alerta existente.

    **Exemplo - Desabilitar regra:**
    ```json
    {
      "enabled": false
    }
    ```

    **Exemplo - Atualizar threshold:**
    ```json
    {
      "conditions": [
        {
          "trigger_type": "high_novelty",
          "min_novelty": 0.95
        }
      ]
    }
    ```
    """
    try:
        rule = alerts.update_rule(rule_id, request)
        if not rule:
            raise HTTPException(status_code=404, detail="Rule not found")

        logger.info(f"📝 Alert rule updated: {rule.name}")
        return rule

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/rules/{rule_id}", summary="Delete Alert Rule")
async def delete_alert_rule(
    rule_id: str,
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Deleta regra de alerta.
    """
    try:
        success = alerts.delete_rule(rule_id)
        if not success:
            raise HTTPException(status_code=404, detail="Rule not found")

        return {"status": "deleted", "rule_id": rule_id}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ===== EVENTS & HISTORY =====

@router.get("/events", response_model=List[AlertEvent], summary="Get Alert Events")
async def get_alert_events(
    rule_id: Optional[str] = Query(default=None, description="Filter by rule ID"),
    hours: int = Query(default=24, ge=1, le=168, description="Events from last N hours"),
    limit: int = Query(default=100, ge=1, le=500, description="Max events to return"),
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Retorna histórico de eventos de alerta.

    - **rule_id**: Filtrar por regra específica (opcional)
    - **hours**: Eventos das últimas N horas
    - **limit**: Máximo de eventos
    """
    try:
        since = datetime.now() - timedelta(hours=hours)
        events = alerts.get_events(since=since, rule_id=rule_id, limit=limit)

        return events

    except Exception as e:
        logger.error(f"Failed to get events: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=AlertStatsResponse, summary="Get Alert Statistics")
async def get_alert_stats(
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Retorna estatísticas do sistema de alertas.

    **Inclui:**
    - Total de regras ativas/inativas
    - Eventos disparados hoje/semana
    - Distribuição por prioridade
    - Distribuição por tipo de trigger
    - Eventos recentes
    """
    try:
        stats = alerts.get_stats()
        return AlertStatsResponse(**stats)

    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ===== UTILITY ENDPOINTS =====

@router.post("/rules/{rule_id}/test", summary="Test Alert Rule")
async def test_alert_rule(
    rule_id: str,
    alerts: AlertsService = Depends(get_alerts_service)
):
    """
    Testa regra de alerta com paper fictício.

    Útil para validar configuração antes de ativar.
    """
    try:
        rule = alerts.get_rule(rule_id)
        if not rule:
            raise HTTPException(status_code=404, detail="Rule not found")

        # Create test paper
        from ..models.discovery_models import PaperMetadata, ScientificDomain
        from datetime import datetime

        test_paper = PaperMetadata(
            doc_id="test-paper-123",
            title="Test Paper: Novel Biomaterial for Tissue Engineering",
            authors=["John Doe", "Jane Smith"],
            abstract="This is a test paper to validate alert rule configuration.",
            journal="Test Journal",
            domain=ScientificDomain.BIOMATERIALS,
            keywords=["biomaterials", "scaffolds", "test"],
            url="https://example.com/paper",
            publication_date=datetime.now()
        )

        # Create test novelty result
        from ..models.discovery_models import NoveltyAnalysisResult, NoveltyLevel
        test_novelty = NoveltyAnalysisResult(
            paper_id="test-paper-123",
            novelty_level=NoveltyLevel.REVOLUTIONARY,
            semantic_score=0.92,
            citation_score=0.88,
            keyword_score=0.90,
            temporal_score=0.94,
            overall_score=0.95,
            justification="Test novelty result - high impact discovery with revolutionary insights",
            detected_innovations=["novel biomaterial approach", "innovative synthesis method"]
        )

        # Evaluate
        events = await alerts.evaluate_paper(test_paper, test_novelty)

        if events:
            return {
                "status": "triggered",
                "message": f"Rule would trigger for this test paper",
                "events": events
            }
        else:
            return {
                "status": "not_triggered",
                "message": "Rule would NOT trigger for this test paper",
                "suggestion": "Consider adjusting rule conditions"
            }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to test rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", summary="Alerts Health Check")
async def alerts_health_check(
    alerts: AlertsService = Depends(get_alerts_service)
):
    """Health check para sistema de alertas."""
    try:
        stats = alerts.get_stats()

        return {
            "status": "healthy",
            "service": "smart_alerts",
            "total_rules": stats["total_rules"],
            "active_rules": stats["active_rules"],
            "events_today": stats["total_events_today"],
            "timestamp": datetime.now()
        }

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": str(e)}
        )
