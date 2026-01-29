"""Data models for observability platform."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class LogLevel(str, Enum):
    """Log severity levels."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogEntry(BaseModel):
    """Model for log entries."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    level: LogLevel
    source: str = Field(..., description="Source of the log (service name, host, etc.)")
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    trace_id: Optional[str] = None
    span_id: Optional[str] = None


class MetricType(str, Enum):
    """Metric types."""

    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class MetricEntry(BaseModel):
    """Model for metric entries."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    name: str
    value: float
    metric_type: MetricType
    source: str = Field(..., description="Source of the metric (host, service, etc.)")
    tags: Dict[str, str] = Field(default_factory=dict)
    unit: Optional[str] = None


class SpanStatus(str, Enum):
    """Span status for distributed tracing."""

    OK = "ok"
    ERROR = "error"
    UNSET = "unset"


class TraceSpan(BaseModel):
    """Model for distributed trace spans."""

    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    service_name: str
    operation_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: Optional[float] = None
    status: SpanStatus = SpanStatus.UNSET
    tags: Dict[str, Any] = Field(default_factory=dict)
    logs: List[Dict[str, Any]] = Field(default_factory=list)


class AnomalyType(str, Enum):
    """Types of detected anomalies."""

    SPIKE = "spike"
    DROP = "drop"
    PATTERN_CHANGE = "pattern_change"
    THRESHOLD_BREACH = "threshold_breach"
    CORRELATION_BREAK = "correlation_break"


class Anomaly(BaseModel):
    """Model for detected anomalies."""

    id: str
    timestamp: datetime
    anomaly_type: AnomalyType
    severity: float = Field(..., ge=0.0, le=1.0, description="Anomaly severity 0-1")
    source: str
    metric_name: Optional[str] = None
    expected_value: Optional[float] = None
    actual_value: Optional[float] = None
    description: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IncidentStatus(str, Enum):
    """Incident status."""

    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Incident(BaseModel):
    """Model for incidents with correlated anomalies."""

    id: str
    title: str
    description: str
    status: IncidentStatus
    severity: float = Field(..., ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    affected_services: List[str] = Field(default_factory=list)
    related_anomalies: List[str] = Field(default_factory=list)
    root_cause: Optional[str] = None
    remediation: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class PredictionResult(BaseModel):
    """Model for predictive analysis results."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metric_name: str
    source: str
    predicted_value: float
    confidence: float = Field(..., ge=0.0, le=1.0)
    prediction_horizon_minutes: int
    warning_threshold: Optional[float] = None
    critical_threshold: Optional[float] = None
    is_alert: bool = False
    alert_reason: Optional[str] = None


class HealthStatus(str, Enum):
    """System health status."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class SystemHealth(BaseModel):
    """Overall system health assessment."""

    status: HealthStatus
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    components: Dict[str, HealthStatus] = Field(default_factory=dict)
    active_incidents: int = 0
    active_anomalies: int = 0
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    recommendations: List[str] = Field(default_factory=list)
