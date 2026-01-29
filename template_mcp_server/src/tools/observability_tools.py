"""MCP tools for AI-powered observability platform."""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from template_mcp_server.src.observability.ai_engine import AIObservabilityEngine
from template_mcp_server.src.observability.storage import get_storage
from template_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()


async def query_logs_tool(
    source: Optional[str] = None,
    level: Optional[str] = None,
    minutes: int = 60,
    limit: int = 100,
) -> Dict[str, Any]:
    """Query logs from the observability platform.
    
    Args:
        source: Filter by source (service name, host, etc.)
        level: Filter by log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        minutes: Time window in minutes (default: 60)
        limit: Maximum number of results (default: 100)
        
    Returns:
        Dictionary containing logs and metadata
    """
    try:
        storage = get_storage()
        start_time = datetime.utcnow() - timedelta(minutes=minutes)
        
        logs = await storage.get_logs(
            source=source, level=level, start_time=start_time, limit=limit
        )
        
        return {
            "status": "success",
            "count": len(logs),
            "logs": [
                {
                    "timestamp": log.timestamp.isoformat(),
                    "level": log.level.value,
                    "source": log.source,
                    "message": log.message,
                    "metadata": log.metadata,
                }
                for log in logs
            ],
        }
    except Exception as e:
        logger.error(f"Error querying logs: {e}")
        return {"status": "error", "error": str(e)}


async def query_metrics_tool(
    metric_name: Optional[str] = None,
    source: Optional[str] = None,
    minutes: int = 60,
    limit: int = 1000,
) -> Dict[str, Any]:
    """Query metrics from the observability platform.
    
    Args:
        metric_name: Filter by metric name (e.g., 'cpu_usage', 'memory_usage')
        source: Filter by source (host, service, etc.)
        minutes: Time window in minutes (default: 60)
        limit: Maximum number of results (default: 1000)
        
    Returns:
        Dictionary containing metrics and metadata
    """
    try:
        storage = get_storage()
        start_time = datetime.utcnow() - timedelta(minutes=minutes)
        
        metrics = await storage.get_metrics(
            name=metric_name, source=source, start_time=start_time, limit=limit
        )
        
        return {
            "status": "success",
            "count": len(metrics),
            "metrics": [
                {
                    "timestamp": metric.timestamp.isoformat(),
                    "name": metric.name,
                    "value": metric.value,
                    "source": metric.source,
                    "type": metric.metric_type.value,
                    "tags": metric.tags,
                    "unit": metric.unit,
                }
                for metric in metrics
            ],
        }
    except Exception as e:
        logger.error(f"Error querying metrics: {e}")
        return {"status": "error", "error": str(e)}


async def get_metric_statistics_tool(
    metric_name: str, minutes: int = 60
) -> Dict[str, Any]:
    """Get statistics for a specific metric.
    
    Args:
        metric_name: Name of the metric to analyze
        minutes: Time window in minutes (default: 60)
        
    Returns:
        Dictionary with statistics (min, max, mean, count, latest)
    """
    try:
        storage = get_storage()
        stats = await storage.get_metric_statistics(metric_name, minutes)
        
        return {
            "status": "success",
            "metric_name": metric_name,
            "time_window_minutes": minutes,
            "statistics": stats,
        }
    except Exception as e:
        logger.error(f"Error getting metric statistics: {e}")
        return {"status": "error", "error": str(e)}


async def query_anomalies_tool(
    source: Optional[str] = None,
    severity_min: float = 0.0,
    minutes: int = 60,
    limit: int = 100,
) -> Dict[str, Any]:
    """Query detected anomalies from the AI analysis engine.
    
    Args:
        source: Filter by source
        severity_min: Minimum severity (0.0 to 1.0)
        minutes: Time window in minutes (default: 60)
        limit: Maximum number of results (default: 100)
        
    Returns:
        Dictionary containing anomalies
    """
    try:
        storage = get_storage()
        start_time = datetime.utcnow() - timedelta(minutes=minutes)
        
        anomalies = await storage.get_anomalies(
            source=source, severity_min=severity_min, start_time=start_time, limit=limit
        )
        
        return {
            "status": "success",
            "count": len(anomalies),
            "anomalies": [
                {
                    "id": anomaly.id,
                    "timestamp": anomaly.timestamp.isoformat(),
                    "type": anomaly.anomaly_type.value,
                    "severity": anomaly.severity,
                    "source": anomaly.source,
                    "metric_name": anomaly.metric_name,
                    "expected_value": anomaly.expected_value,
                    "actual_value": anomaly.actual_value,
                    "description": anomaly.description,
                    "metadata": anomaly.metadata,
                }
                for anomaly in anomalies
            ],
        }
    except Exception as e:
        logger.error(f"Error querying anomalies: {e}")
        return {"status": "error", "error": str(e)}


async def query_incidents_tool(
    status: Optional[str] = None,
    severity_min: float = 0.0,
    limit: int = 50,
) -> Dict[str, Any]:
    """Query incidents from the observability platform.
    
    Args:
        status: Filter by status (open, investigating, resolved, closed)
        severity_min: Minimum severity (0.0 to 1.0)
        limit: Maximum number of results (default: 50)
        
    Returns:
        Dictionary containing incidents
    """
    try:
        storage = get_storage()
        
        incidents = await storage.get_incidents(
            status=status, severity_min=severity_min, limit=limit
        )
        
        return {
            "status": "success",
            "count": len(incidents),
            "incidents": [
                {
                    "id": incident.id,
                    "title": incident.title,
                    "description": incident.description,
                    "status": incident.status.value,
                    "severity": incident.severity,
                    "created_at": incident.created_at.isoformat(),
                    "updated_at": incident.updated_at.isoformat(),
                    "resolved_at": (
                        incident.resolved_at.isoformat()
                        if incident.resolved_at
                        else None
                    ),
                    "affected_services": incident.affected_services,
                    "related_anomalies": incident.related_anomalies,
                    "root_cause": incident.root_cause,
                    "remediation": incident.remediation,
                }
                for incident in incidents
            ],
        }
    except Exception as e:
        logger.error(f"Error querying incidents: {e}")
        return {"status": "error", "error": str(e)}


async def get_system_health_tool() -> Dict[str, Any]:
    """Get overall system health assessment.
    
    Returns:
        Dictionary with system health status and recommendations
    """
    try:
        storage = get_storage()
        health = await storage.get_system_health()
        
        return {
            "status": "success",
            "health": {
                "status": health.status.value,
                "timestamp": health.timestamp.isoformat(),
                "components": {
                    name: status.value for name, status in health.components.items()
                },
                "active_incidents": health.active_incidents,
                "active_anomalies": health.active_anomalies,
                "risk_score": health.risk_score,
                "recommendations": health.recommendations,
            },
        }
    except Exception as e:
        logger.error(f"Error getting system health: {e}")
        return {"status": "error", "error": str(e)}


async def run_ai_analysis_tool() -> Dict[str, Any]:
    """Trigger an AI analysis cycle for anomaly detection and incident correlation.
    
    This tool runs:
    - Anomaly detection on recent metrics
    - Predictive analysis for metric trends
    - Incident correlation from multiple anomalies
    - Root cause analysis on open incidents
    
    Returns:
        Dictionary with analysis results summary
    """
    try:
        storage = get_storage()
        engine = AIObservabilityEngine(storage)
        
        results = await engine.run_analysis_cycle()
        
        return {
            "status": "success",
            "analysis_results": results,
            "message": (
                f"Analysis complete: {results['anomalies_detected']} anomalies detected, "
                f"{results['predictions_generated']} predictions made, "
                f"{results['incidents_created']} incidents created, "
                f"{results['incidents_analyzed']} incidents analyzed"
            ),
        }
    except Exception as e:
        logger.error(f"Error running AI analysis: {e}")
        return {"status": "error", "error": str(e)}


async def get_trace_tool(trace_id: str) -> Dict[str, Any]:
    """Get detailed trace information including all spans.
    
    Args:
        trace_id: The trace identifier
        
    Returns:
        Dictionary with trace spans and timing information
    """
    try:
        storage = get_storage()
        spans = await storage.get_trace(trace_id)
        
        if not spans:
            return {
                "status": "not_found",
                "message": f"No trace found with id: {trace_id}",
            }
        
        # Calculate total trace duration
        start_times = [s.start_time for s in spans]
        end_times = [s.end_time for s in spans if s.end_time]
        
        total_duration = None
        if start_times and end_times:
            total_duration = (max(end_times) - min(start_times)).total_seconds() * 1000
        
        return {
            "status": "success",
            "trace_id": trace_id,
            "span_count": len(spans),
            "total_duration_ms": total_duration,
            "spans": [
                {
                    "span_id": span.span_id,
                    "parent_span_id": span.parent_span_id,
                    "service_name": span.service_name,
                    "operation_name": span.operation_name,
                    "start_time": span.start_time.isoformat(),
                    "end_time": span.end_time.isoformat() if span.end_time else None,
                    "duration_ms": span.duration_ms,
                    "status": span.status.value,
                    "tags": span.tags,
                }
                for span in spans
            ],
        }
    except Exception as e:
        logger.error(f"Error getting trace: {e}")
        return {"status": "error", "error": str(e)}


async def resolve_incident_tool(incident_id: str, resolution: str) -> Dict[str, Any]:
    """Mark an incident as resolved with a resolution description.
    
    Args:
        incident_id: The incident identifier
        resolution: Description of how the incident was resolved
        
    Returns:
        Dictionary with updated incident information
    """
    try:
        storage = get_storage()
        
        from template_mcp_server.src.observability.models import IncidentStatus
        
        incident = await storage.update_incident(
            incident_id,
            status=IncidentStatus.RESOLVED,
            resolved_at=datetime.utcnow(),
            remediation=resolution,
        )
        
        if not incident:
            return {
                "status": "not_found",
                "message": f"No incident found with id: {incident_id}",
            }
        
        return {
            "status": "success",
            "message": f"Incident {incident_id} marked as resolved",
            "incident": {
                "id": incident.id,
                "title": incident.title,
                "status": incident.status.value,
                "resolved_at": (
                    incident.resolved_at.isoformat() if incident.resolved_at else None
                ),
                "remediation": incident.remediation,
            },
        }
    except Exception as e:
        logger.error(f"Error resolving incident: {e}")
        return {"status": "error", "error": str(e)}
