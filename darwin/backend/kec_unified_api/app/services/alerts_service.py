"""
DARWIN Smart Alerts Service
Sistema inteligente de notificações para descobertas científicas
"""

import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Any
import asyncio

from ..models.alert_models import (
    AlertRule, AlertEvent, AlertCondition, AlertTriggerType,
    AlertChannel, AlertPriority, CreateAlertRuleRequest, UpdateAlertRuleRequest
)
from ..models.discovery_models import PaperMetadata, NoveltyAnalysisResult

logger = logging.getLogger(__name__)


class AlertsService:
    """Serviço de gerenciamento de alertas inteligentes."""

    def __init__(self):
        self.rules: Dict[str, AlertRule] = {}
        self.events: List[AlertEvent] = []
        self.max_events_history = 1000  # Keep last 1000 events
        logger.info("🔔 AlertsService initialized")

    # ===== RULE MANAGEMENT =====

    def create_rule(self, request: CreateAlertRuleRequest, created_by: str = "system") -> AlertRule:
        """Cria nova regra de alerta."""
        rule_id = str(uuid.uuid4())

        rule = AlertRule(
            rule_id=rule_id,
            name=request.name,
            description=request.description,
            conditions=request.conditions,
            destinations=request.destinations,
            priority=request.priority,
            enabled=request.enabled,
            created_by=created_by
        )

        self.rules[rule_id] = rule
        logger.info(f"✅ Created alert rule: {rule.name} ({rule_id})")
        return rule

    def get_rule(self, rule_id: str) -> Optional[AlertRule]:
        """Retorna regra por ID."""
        return self.rules.get(rule_id)

    def list_rules(self, active_only: bool = False) -> List[AlertRule]:
        """Lista todas as regras."""
        rules = list(self.rules.values())
        if active_only:
            rules = [r for r in rules if r.enabled]
        return rules

    def update_rule(self, rule_id: str, request: UpdateAlertRuleRequest) -> Optional[AlertRule]:
        """Atualiza regra existente."""
        rule = self.rules.get(rule_id)
        if not rule:
            return None

        # Update fields if provided
        if request.name is not None:
            rule.name = request.name
        if request.description is not None:
            rule.description = request.description
        if request.conditions is not None:
            rule.conditions = request.conditions
        if request.destinations is not None:
            rule.destinations = request.destinations
        if request.priority is not None:
            rule.priority = request.priority
        if request.enabled is not None:
            rule.enabled = request.enabled

        logger.info(f"📝 Updated alert rule: {rule.name} ({rule_id})")
        return rule

    def delete_rule(self, rule_id: str) -> bool:
        """Deleta regra de alerta."""
        if rule_id in self.rules:
            rule_name = self.rules[rule_id].name
            del self.rules[rule_id]
            logger.info(f"🗑️ Deleted alert rule: {rule_name} ({rule_id})")
            return True
        return False

    # ===== ALERT EVALUATION =====

    async def evaluate_paper(
        self,
        paper: PaperMetadata,
        novelty_result: Optional[NoveltyAnalysisResult] = None
    ) -> List[AlertEvent]:
        """
        Avalia paper contra todas as regras ativas.
        Retorna lista de eventos de alerta disparados.
        """
        events = []

        for rule in self.list_rules(active_only=True):
            # Check each condition (OR logic)
            for condition in rule.conditions:
                if self._condition_matches(paper, novelty_result, condition):
                    event = await self._create_alert_event(rule, paper, novelty_result, condition)
                    events.append(event)

                    # Update rule stats
                    rule.last_triggered = datetime.now()
                    rule.trigger_count += 1

                    # Deliver notifications
                    await self._deliver_alert(event, rule.destinations, paper)
                    break  # One event per rule per paper

        if events:
            # Store events (with limit)
            self.events.extend(events)
            self.events = self.events[-self.max_events_history:]

        return events

    def _condition_matches(
        self,
        paper: PaperMetadata,
        novelty_result: Optional[NoveltyAnalysisResult],
        condition: AlertCondition
    ) -> bool:
        """Verifica se paper atende condição."""

        # HIGH_NOVELTY trigger
        if condition.trigger_type == AlertTriggerType.HIGH_NOVELTY:
            if novelty_result and novelty_result.overall_score >= condition.min_novelty:
                return True

        # KEYWORD_MATCH trigger
        elif condition.trigger_type == AlertTriggerType.KEYWORD_MATCH:
            if condition.keywords:
                paper_text = f"{paper.title} {paper.abstract or ''}".lower()
                for keyword in condition.keywords:
                    if keyword.lower() in paper_text:
                        return True

        # DOMAIN_MATCH trigger
        elif condition.trigger_type == AlertTriggerType.DOMAIN_MATCH:
            if condition.domains and paper.domain:
                if paper.domain.value in condition.domains:
                    return True

        # AUTHOR_MATCH trigger
        elif condition.trigger_type == AlertTriggerType.AUTHOR_MATCH:
            if condition.authors and paper.authors:
                for monitored_author in condition.authors:
                    for paper_author in paper.authors:
                        if monitored_author.lower() in paper_author.lower():
                            return True

        # JOURNAL_MATCH trigger
        elif condition.trigger_type == AlertTriggerType.JOURNAL_MATCH:
            if condition.journals and paper.journal:
                for monitored_journal in condition.journals:
                    if monitored_journal.lower() in paper.journal.lower():
                        return True

        # CROSS_DOMAIN trigger (would need cross-domain insights data)
        elif condition.trigger_type == AlertTriggerType.CROSS_DOMAIN:
            # This would require cross-domain analysis results
            # For now, we'll skip this trigger type
            pass

        return False

    async def _create_alert_event(
        self,
        rule: AlertRule,
        paper: PaperMetadata,
        novelty_result: Optional[NoveltyAnalysisResult],
        condition: AlertCondition
    ) -> AlertEvent:
        """Cria evento de alerta."""
        event_id = str(uuid.uuid4())

        event = AlertEvent(
            event_id=event_id,
            rule_id=rule.rule_id,
            rule_name=rule.name,
            trigger_type=condition.trigger_type,
            priority=rule.priority,
            paper_id=paper.doc_id,
            paper_title=paper.title,
            paper_url=paper.url,
            novelty_score=novelty_result.overall_score if novelty_result else None,
            condition_matched=f"{condition.trigger_type.value}",
            metadata={
                "journal": paper.journal,
                "authors": paper.authors[:3] if paper.authors else [],
                "domain": paper.domain.value if paper.domain else None,
                "keywords": paper.keywords[:5] if paper.keywords else []
            }
        )

        logger.info(f"🔔 Alert triggered: {rule.name} - {paper.title[:50]}...")
        return event

    async def _deliver_alert(
        self,
        event: AlertEvent,
        destinations: List,
        paper: PaperMetadata
    ) -> None:
        """Entrega alerta para destinos configurados."""
        delivery_tasks = []

        for dest in destinations:
            if dest.channel == AlertChannel.LOG_ONLY:
                self._log_alert(event, paper, dest)
                event.delivery_channels.append("log")

            elif dest.channel == AlertChannel.WEBHOOK:
                task = self._send_webhook(event, paper, dest)
                delivery_tasks.append(task)

            elif dest.channel == AlertChannel.EMAIL:
                # Email delivery would go here
                logger.info(f"📧 Email alert to {dest.email}: {event.paper_title[:50]}...")
                event.delivery_channels.append(f"email:{dest.email}")

            # Add other channels as needed (Slack, Discord, etc.)

        # Execute webhook deliveries concurrently
        if delivery_tasks:
            results = await asyncio.gather(*delivery_tasks, return_exceptions=True)
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    error_msg = f"Webhook delivery failed: {str(result)}"
                    if event.delivery_errors is None:
                        event.delivery_errors = []
                    event.delivery_errors.append(error_msg)
                    logger.error(error_msg)

        event.delivered = True

    def _log_alert(self, event: AlertEvent, paper: PaperMetadata, dest) -> None:
        """Log alert to console."""
        priority_emoji = {
            AlertPriority.LOW: "ℹ️",
            AlertPriority.MEDIUM: "⚡",
            AlertPriority.HIGH: "⚠️",
            AlertPriority.CRITICAL: "🚨"
        }

        emoji = priority_emoji.get(event.priority, "🔔")
        logger.info(
            f"{emoji} ALERT [{event.priority.value.upper()}] {event.rule_name}\n"
            f"   Paper: {paper.title}\n"
            f"   Novelty: {event.novelty_score:.2f if event.novelty_score else 'N/A'}\n"
            f"   Trigger: {event.trigger_type.value}\n"
            f"   URL: {paper.url or 'N/A'}"
        )

    async def _send_webhook(self, event: AlertEvent, paper: PaperMetadata, dest) -> None:
        """Send alert to webhook."""
        try:
            import httpx

            payload = {
                "event_id": event.event_id,
                "rule_name": event.rule_name,
                "priority": event.priority.value,
                "trigger_type": event.trigger_type.value,
                "paper": {
                    "id": paper.doc_id,
                    "title": paper.title,
                    "url": paper.url,
                    "novelty_score": event.novelty_score,
                    "journal": paper.journal,
                    "authors": paper.authors[:5] if paper.authors else [],
                },
                "timestamp": event.triggered_at.isoformat()
            }

            if dest.include_abstract and paper.abstract:
                payload["paper"]["abstract"] = paper.abstract[:500]

            if dest.include_metadata:
                payload["paper"]["keywords"] = paper.keywords[:10] if paper.keywords else []
                payload["paper"]["domain"] = paper.domain.value if paper.domain else None

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(dest.webhook_url, json=payload)
                response.raise_for_status()

            event.delivery_channels.append(f"webhook:{dest.webhook_url}")
            logger.info(f"✅ Webhook delivered to {dest.webhook_url}")

        except Exception as e:
            logger.error(f"❌ Webhook delivery failed: {e}")
            raise

    # ===== STATISTICS =====

    def get_events(
        self,
        since: Optional[datetime] = None,
        rule_id: Optional[str] = None,
        limit: int = 100
    ) -> List[AlertEvent]:
        """Retorna eventos de alerta."""
        events = self.events

        if rule_id:
            events = [e for e in events if e.rule_id == rule_id]

        if since:
            events = [e for e in events if e.triggered_at >= since]

        # Most recent first
        events = sorted(events, key=lambda e: e.triggered_at, reverse=True)

        return events[:limit]

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do sistema de alertas."""
        now = datetime.now()
        today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = now - timedelta(days=7)

        events_today = [e for e in self.events if e.triggered_at >= today]
        events_week = [e for e in self.events if e.triggered_at >= week_ago]

        # Events by priority
        events_by_priority = {}
        for priority in AlertPriority:
            events_by_priority[priority.value] = len([
                e for e in events_week if e.priority == priority
            ])

        # Events by trigger type
        events_by_trigger = {}
        for trigger in AlertTriggerType:
            events_by_trigger[trigger.value] = len([
                e for e in events_week if e.trigger_type == trigger
            ])

        return {
            "total_rules": len(self.rules),
            "active_rules": len([r for r in self.rules.values() if r.enabled]),
            "total_events_today": len(events_today),
            "total_events_week": len(events_week),
            "events_by_priority": events_by_priority,
            "events_by_trigger_type": events_by_trigger,
            "recent_events": self.get_events(limit=10)
        }


# Global singleton
_alerts_service: Optional[AlertsService] = None


def get_alerts_service() -> AlertsService:
    """Retorna instância singleton do AlertsService."""
    global _alerts_service
    if _alerts_service is None:
        _alerts_service = AlertsService()
    return _alerts_service
