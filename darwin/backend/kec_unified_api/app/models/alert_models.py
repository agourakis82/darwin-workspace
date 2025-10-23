"""
DARWIN Smart Alerts - Data Models
Modelos para sistema de alertas inteligentes
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class AlertChannel(str, Enum):
    """Canais de notificação disponíveis."""
    EMAIL = "email"
    WEBHOOK = "webhook"
    SLACK = "slack"
    DISCORD = "discord"
    LOG_ONLY = "log_only"


class AlertTriggerType(str, Enum):
    """Tipos de triggers para alertas."""
    HIGH_NOVELTY = "high_novelty"  # Papers com novidade alta
    KEYWORD_MATCH = "keyword_match"  # Papers com keywords específicas
    DOMAIN_MATCH = "domain_match"  # Papers de domínios específicos
    CROSS_DOMAIN = "cross_domain"  # Insights cross-domain
    AUTHOR_MATCH = "author_match"  # Papers de autores específicos
    JOURNAL_MATCH = "journal_match"  # Papers de journals específicos


class AlertPriority(str, Enum):
    """Prioridade do alerta."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertCondition(BaseModel):
    """Condições para disparar alerta."""
    trigger_type: AlertTriggerType

    # Thresholds
    min_novelty: Optional[float] = Field(default=0.8, ge=0.0, le=1.0)

    # Match criteria
    keywords: Optional[List[str]] = Field(default=None, description="Keywords para monitorar")
    domains: Optional[List[str]] = Field(default=None, description="Domínios científicos")
    authors: Optional[List[str]] = Field(default=None, description="Autores para monitorar")
    journals: Optional[List[str]] = Field(default=None, description="Journals para monitorar")

    # Cross-domain specific
    min_cross_domain_insights: Optional[int] = Field(default=1, description="Mínimo de insights cross-domain")


class AlertDestination(BaseModel):
    """Destino de notificação."""
    channel: AlertChannel

    # Channel-specific config
    email: Optional[str] = Field(default=None, description="Email address")
    webhook_url: Optional[str] = Field(default=None, description="Webhook URL")
    slack_webhook: Optional[str] = Field(default=None, description="Slack webhook URL")
    discord_webhook: Optional[str] = Field(default=None, description="Discord webhook URL")

    # Additional settings
    include_abstract: bool = Field(default=True, description="Include paper abstract")
    include_metadata: bool = Field(default=True, description="Include full metadata")

    @field_validator('email')
    @classmethod
    def validate_email_channel(cls, v, info):
        if info.data.get('channel') == AlertChannel.EMAIL and not v:
            raise ValueError("Email address required for email channel")
        return v

    @field_validator('webhook_url')
    @classmethod
    def validate_webhook_channel(cls, v, info):
        if info.data.get('channel') == AlertChannel.WEBHOOK and not v:
            raise ValueError("Webhook URL required for webhook channel")
        return v


class AlertRule(BaseModel):
    """Regra de alerta configurável."""
    rule_id: str = Field(default="", description="Unique rule ID")
    name: str = Field(..., description="Rule name")
    description: Optional[str] = Field(default=None, description="Rule description")

    # Rule logic
    conditions: List[AlertCondition] = Field(..., description="Alert conditions (OR logic)")
    destinations: List[AlertDestination] = Field(..., description="Notification destinations")

    # Settings
    priority: AlertPriority = Field(default=AlertPriority.MEDIUM)
    enabled: bool = Field(default=True, description="Rule active/inactive")

    # Metadata
    created_at: datetime = Field(default_factory=lambda: datetime.now())
    created_by: Optional[str] = Field(default=None, description="User ID or system")
    last_triggered: Optional[datetime] = Field(default=None)
    trigger_count: int = Field(default=0, description="Number of times triggered")


class AlertEvent(BaseModel):
    """Evento de alerta disparado."""
    event_id: str = Field(..., description="Unique event ID")
    rule_id: str = Field(..., description="Rule that triggered")
    rule_name: str = Field(..., description="Rule name")

    # Trigger info
    trigger_type: AlertTriggerType
    priority: AlertPriority

    # Paper info
    paper_id: str = Field(..., description="Paper doc_id")
    paper_title: str = Field(..., description="Paper title")
    paper_url: Optional[str] = Field(default=None)
    novelty_score: Optional[float] = Field(default=None)

    # Event metadata
    triggered_at: datetime = Field(default_factory=lambda: datetime.now())
    condition_matched: str = Field(..., description="Which condition was matched")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional event data")

    # Delivery status
    delivered: bool = Field(default=False)
    delivery_channels: List[str] = Field(default_factory=list)
    delivery_errors: Optional[List[str]] = Field(default=None)


class CreateAlertRuleRequest(BaseModel):
    """Request para criar regra de alerta."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    conditions: List[AlertCondition] = Field(..., min_length=1)
    destinations: List[AlertDestination] = Field(..., min_length=1)
    priority: AlertPriority = Field(default=AlertPriority.MEDIUM)
    enabled: bool = Field(default=True)


class UpdateAlertRuleRequest(BaseModel):
    """Request para atualizar regra de alerta."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    conditions: Optional[List[AlertCondition]] = Field(default=None, min_length=1)
    destinations: Optional[List[AlertDestination]] = Field(default=None, min_length=1)
    priority: Optional[AlertPriority] = Field(default=None)
    enabled: Optional[bool] = Field(default=None)


class AlertRuleResponse(BaseModel):
    """Response com informações da regra."""
    rule: AlertRule
    recent_events: List[AlertEvent] = Field(default_factory=list, description="Recent alert events")


class AlertStatsResponse(BaseModel):
    """Estatísticas do sistema de alertas."""
    total_rules: int
    active_rules: int
    total_events_today: int
    total_events_week: int
    events_by_priority: Dict[str, int]
    events_by_trigger_type: Dict[str, int]
    recent_events: List[AlertEvent] = Field(default_factory=list)
