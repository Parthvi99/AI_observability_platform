"""Storage layer for observability data."""

import json
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from uuid import uuid4

from template_mcp_server.src.observability.models import (
    Anomaly,
    Incident,
    LogEntry,
    MetricEntry,
    PredictionResult,
    SystemHealth,
    TraceSpan,
)
from template_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()


class ObservabilityStorage:
    """In-memory storage for observability data with time-series support.
    
    In production, this should be replaced with TimescaleDB, ClickHouse, or similar.
    """

    def __init__(self, retention_hours: int = 24):
        """Initialize storage with retention policy.
        
        Args:
            retention_hours: How long to keep data in memory (default 24 hours)
        """
        self.retention_hours = retention_hours
        
        # Time-series data stores
        self.logs: List[LogEntry] = []
        self.metrics: List[MetricEntry] = []
        self.traces: Dict[str, List[TraceSpan]] = defaultdict(list)
        
        # Analysis results
        self.anomalies: Dict[str, Anomaly] = {}
        self.incidents: Dict[str, Incident] = {}
        self.predictions: List[PredictionResult] = []
        
        # Indexes for fast lookups
        self.metrics_by_name: Dict[str, List[MetricEntry]] = defaultdict(list)
        self.logs_by_source: Dict[str, List[LogEntry]] = defaultdict(list)
        
        logger.info(f"Observability storage initialized with {retention_hours}h retention")

    async def store_log(self, log: LogEntry) -> None:
        """Store a log entry."""
        self.logs.append(log)
        self.logs_by_source[log.source].append(log)
        await self._cleanup_old_data()
        logger.debug(f"Stored log from {log.source}: {log.level}")

    async def store_metric(self, metric: MetricEntry) -> None:
        """Store a metric entry."""
        self.metrics.append(metric)
        self.metrics_by_name[metric.name].append(metric)
        await self._cleanup_old_data()
        logger.debug(f"Stored metric {metric.name} from {metric.source}: {metric.value}")

    async def store_trace_span(self, span: TraceSpan) -> None:
        """Store a trace span."""
        self.traces[span.trace_id].append(span)
        await self._cleanup_old_data()
        logger.debug(f"Stored span {span.span_id} for trace {span.trace_id}")

    async def store_anomaly(self, anomaly: Anomaly) -> None:
        """Store a detected anomaly."""
        self.anomalies[anomaly.id] = anomaly
        logger.info(f"Stored anomaly {anomaly.id}: {anomaly.description}")

    async def store_incident(self, incident: Incident) -> None:
        """Store an incident."""
        self.incidents[incident.id] = incident
        logger.info(f"Stored incident {incident.id}: {incident.title}")

    async def store_prediction(self, prediction: PredictionResult) -> None:
        """Store a prediction result."""
        self.predictions.append(prediction)
        logger.debug(f"Stored prediction for {prediction.metric_name}")

    async def get_logs(
        self,
        source: Optional[str] = None,
        level: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[LogEntry]:
        """Query logs with filters."""
        logs = self.logs_by_source.get(source, self.logs) if source else self.logs
        
        filtered = logs
        if level:
            filtered = [log for log in filtered if log.level.value == level]
        if start_time:
            filtered = [log for log in filtered if log.timestamp >= start_time]
        if end_time:
            filtered = [log for log in filtered if log.timestamp <= end_time]
        
        return sorted(filtered, key=lambda x: x.timestamp, reverse=True)[:limit]

    async def get_metrics(
        self,
        name: Optional[str] = None,
        source: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 1000,
    ) -> List[MetricEntry]:
        """Query metrics with filters."""
        metrics = self.metrics_by_name.get(name, self.metrics) if name else self.metrics
        
        filtered = metrics
        if source:
            filtered = [m for m in filtered if m.source == source]
        if start_time:
            filtered = [m for m in filtered if m.timestamp >= start_time]
        if end_time:
            filtered = [m for m in filtered if m.timestamp <= end_time]
        
        return sorted(filtered, key=lambda x: x.timestamp)[:limit]

    async def get_trace(self, trace_id: str) -> List[TraceSpan]:
        """Get all spans for a trace."""
        return sorted(self.traces.get(trace_id, []), key=lambda x: x.start_time)

    async def get_anomalies(
        self,
        source: Optional[str] = None,
        severity_min: float = 0.0,
        start_time: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[Anomaly]:
        """Query anomalies with filters."""
        anomalies = list(self.anomalies.values())
        
        filtered = anomalies
        if source:
            filtered = [a for a in filtered if a.source == source]
        if severity_min > 0:
            filtered = [a for a in filtered if a.severity >= severity_min]
        if start_time:
            filtered = [a for a in filtered if a.timestamp >= start_time]
        
        return sorted(filtered, key=lambda x: x.timestamp, reverse=True)[:limit]

    async def get_incidents(
        self,
        status: Optional[str] = None,
        severity_min: float = 0.0,
        limit: int = 50,
    ) -> List[Incident]:
        """Query incidents with filters."""
        incidents = list(self.incidents.values())
        
        filtered = incidents
        if status:
            filtered = [i for i in filtered if i.status.value == status]
        if severity_min > 0:
            filtered = [i for i in filtered if i.severity >= severity_min]
        
        return sorted(filtered, key=lambda x: x.created_at, reverse=True)[:limit]

    async def update_incident(self, incident_id: str, **updates) -> Optional[Incident]:
        """Update an incident."""
        if incident_id not in self.incidents:
            return None
        
        incident = self.incidents[incident_id]
        for key, value in updates.items():
            if hasattr(incident, key):
                setattr(incident, key, value)
        incident.updated_at = datetime.utcnow()
        
        logger.info(f"Updated incident {incident_id}")
        return incident

    async def get_system_health(self) -> SystemHealth:
        """Calculate overall system health."""
        # Count active issues
        active_incidents = len([i for i in self.incidents.values() 
                               if i.status.value in ["open", "investigating"]])
        
        recent_anomalies = await self.get_anomalies(
            start_time=datetime.utcnow() - timedelta(hours=1)
        )
        active_anomalies = len(recent_anomalies)
        
        # Calculate risk score
        risk_score = min(
            (active_incidents * 0.3 + active_anomalies * 0.1), 1.0
        )
        
        # Determine status
        from template_mcp_server.src.observability.models import HealthStatus
        if risk_score < 0.3:
            status = HealthStatus.HEALTHY
        elif risk_score < 0.7:
            status = HealthStatus.DEGRADED
        else:
            status = HealthStatus.CRITICAL
        
        return SystemHealth(
            status=status,
            active_incidents=active_incidents,
            active_anomalies=active_anomalies,
            risk_score=risk_score,
            recommendations=self._generate_recommendations(
                active_incidents, active_anomalies, risk_score
            ),
        )

    def _generate_recommendations(
        self, active_incidents: int, active_anomalies: int, risk_score: float
    ) -> List[str]:
        """Generate health recommendations."""
        recommendations = []
        
        if active_incidents > 0:
            recommendations.append(
                f"Address {active_incidents} active incident(s)"
            )
        
        if active_anomalies > 5:
            recommendations.append(
                f"Investigate {active_anomalies} recent anomalies"
            )
        
        if risk_score > 0.7:
            recommendations.append(
                "System health is critical - immediate attention required"
            )
        elif risk_score > 0.5:
            recommendations.append(
                "System health is degraded - monitor closely"
            )
        
        if not recommendations:
            recommendations.append("All systems operating normally")
        
        return recommendations

    async def _cleanup_old_data(self) -> None:
        """Remove data older than retention period."""
        cutoff = datetime.utcnow() - timedelta(hours=self.retention_hours)
        
        # Cleanup logs
        original_count = len(self.logs)
        self.logs = [log for log in self.logs if log.timestamp >= cutoff]
        if len(self.logs) < original_count:
            logger.debug(f"Cleaned up {original_count - len(self.logs)} old logs")
            # Rebuild index
            self.logs_by_source.clear()
            for log in self.logs:
                self.logs_by_source[log.source].append(log)
        
        # Cleanup metrics
        original_count = len(self.metrics)
        self.metrics = [m for m in self.metrics if m.timestamp >= cutoff]
        if len(self.metrics) < original_count:
            logger.debug(f"Cleaned up {original_count - len(self.metrics)} old metrics")
            # Rebuild index
            self.metrics_by_name.clear()
            for metric in self.metrics:
                self.metrics_by_name[metric.name].append(metric)

    async def get_metric_statistics(
        self, metric_name: str, minutes: int = 60
    ) -> Dict[str, float]:
        """Get statistics for a metric over time window."""
        start_time = datetime.utcnow() - timedelta(minutes=minutes)
        metrics = await self.get_metrics(name=metric_name, start_time=start_time)
        
        if not metrics:
            return {
                "count": 0,
                "min": 0.0,
                "max": 0.0,
                "mean": 0.0,
                "latest": 0.0,
            }
        
        values = [m.value for m in metrics]
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "mean": sum(values) / len(values),
            "latest": values[-1] if values else 0.0,
        }


# Global storage instance
_storage: Optional[ObservabilityStorage] = None


def get_storage() -> ObservabilityStorage:
    """Get the global storage instance."""
    global _storage
    if _storage is None:
        _storage = ObservabilityStorage()
    return _storage


async def initialize_storage(retention_hours: int = 24) -> ObservabilityStorage:
    """Initialize the storage layer."""
    global _storage
    _storage = ObservabilityStorage(retention_hours=retention_hours)
    logger.info("Observability storage initialized")
    return _storage
