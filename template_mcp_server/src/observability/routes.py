"""API routes for observability data ingestion and querying."""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from template_mcp_server.src.observability.models import (
    LogEntry,
    MetricEntry,
    TraceSpan,
)
from template_mcp_server.src.observability.storage import get_storage
from template_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()

router = APIRouter(prefix="/observability", tags=["Observability"])


# Batch ingestion models
class LogBatch(BaseModel):
    """Batch of log entries."""

    logs: List[LogEntry]


class MetricBatch(BaseModel):
    """Batch of metric entries."""

    metrics: List[MetricEntry]


class TraceBatch(BaseModel):
    """Batch of trace spans."""

    spans: List[TraceSpan]


# --- INGESTION ENDPOINTS ---


@router.post("/ingest/logs", response_model=Dict[str, Any])
async def ingest_logs(batch: LogBatch):
    """Ingest a batch of log entries.
    
    Args:
        batch: Batch of log entries
        
    Returns:
        Ingestion result with count
    """
    storage = get_storage()
    
    try:
        for log in batch.logs:
            await storage.store_log(log)
        
        logger.info(f"Ingested {len(batch.logs)} logs")
        return {"status": "success", "count": len(batch.logs)}
    except Exception as e:
        logger.error(f"Failed to ingest logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/metrics", response_model=Dict[str, Any])
async def ingest_metrics(batch: MetricBatch):
    """Ingest a batch of metric entries.
    
    Args:
        batch: Batch of metric entries
        
    Returns:
        Ingestion result with count
    """
    storage = get_storage()
    
    try:
        for metric in batch.metrics:
            await storage.store_metric(metric)
        
        logger.info(f"Ingested {len(batch.metrics)} metrics")
        return {"status": "success", "count": len(batch.metrics)}
    except Exception as e:
        logger.error(f"Failed to ingest metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/traces", response_model=Dict[str, Any])
async def ingest_traces(batch: TraceBatch):
    """Ingest a batch of trace spans.
    
    Args:
        batch: Batch of trace spans
        
    Returns:
        Ingestion result with count
    """
    storage = get_storage()
    
    try:
        for span in batch.spans:
            await storage.store_trace_span(span)
        
        logger.info(f"Ingested {len(batch.spans)} trace spans")
        return {"status": "success", "count": len(batch.spans)}
    except Exception as e:
        logger.error(f"Failed to ingest traces: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- QUERY ENDPOINTS ---


@router.get("/logs", response_model=List[Dict[str, Any]])
async def query_logs(
    source: Optional[str] = None,
    level: Optional[str] = None,
    minutes: int = Query(60, ge=1, le=1440),
    limit: int = Query(100, ge=1, le=1000),
):
    """Query logs with filters.
    
    Args:
        source: Filter by source
        level: Filter by log level
        minutes: Time window in minutes
        limit: Maximum number of results
        
    Returns:
        List of log entries
    """
    storage = get_storage()
    start_time = datetime.utcnow() - timedelta(minutes=minutes)
    
    logs = await storage.get_logs(
        source=source, level=level, start_time=start_time, limit=limit
    )
    
    return [log.model_dump() for log in logs]


@router.get("/metrics", response_model=List[Dict[str, Any]])
async def query_metrics(
    name: Optional[str] = None,
    source: Optional[str] = None,
    minutes: int = Query(60, ge=1, le=1440),
    limit: int = Query(1000, ge=1, le=10000),
):
    """Query metrics with filters.
    
    Args:
        name: Filter by metric name
        source: Filter by source
        minutes: Time window in minutes
        limit: Maximum number of results
        
    Returns:
        List of metric entries
    """
    storage = get_storage()
    start_time = datetime.utcnow() - timedelta(minutes=minutes)
    
    metrics = await storage.get_metrics(
        name=name, source=source, start_time=start_time, limit=limit
    )
    
    return [metric.model_dump() for metric in metrics]


@router.get("/metrics/{metric_name}/stats", response_model=Dict[str, float])
async def get_metric_statistics(
    metric_name: str, minutes: int = Query(60, ge=1, le=1440)
):
    """Get statistics for a specific metric.
    
    Args:
        metric_name: Name of the metric
        minutes: Time window in minutes
        
    Returns:
        Statistics (min, max, mean, count, latest)
    """
    storage = get_storage()
    stats = await storage.get_metric_statistics(metric_name, minutes)
    return stats


@router.get("/traces/{trace_id}", response_model=List[Dict[str, Any]])
async def get_trace(trace_id: str):
    """Get all spans for a trace.
    
    Args:
        trace_id: Trace identifier
        
    Returns:
        List of spans in the trace
    """
    storage = get_storage()
    spans = await storage.get_trace(trace_id)
    
    if not spans:
        raise HTTPException(status_code=404, detail="Trace not found")
    
    return [span.model_dump() for span in spans]


@router.get("/anomalies", response_model=List[Dict[str, Any]])
async def query_anomalies(
    source: Optional[str] = None,
    severity_min: float = Query(0.0, ge=0.0, le=1.0),
    minutes: int = Query(60, ge=1, le=1440),
    limit: int = Query(100, ge=1, le=500),
):
    """Query detected anomalies.
    
    Args:
        source: Filter by source
        severity_min: Minimum severity threshold
        minutes: Time window in minutes
        limit: Maximum number of results
        
    Returns:
        List of anomalies
    """
    storage = get_storage()
    start_time = datetime.utcnow() - timedelta(minutes=minutes)
    
    anomalies = await storage.get_anomalies(
        source=source, severity_min=severity_min, start_time=start_time, limit=limit
    )
    
    return [anomaly.model_dump() for anomaly in anomalies]


@router.get("/incidents", response_model=List[Dict[str, Any]])
async def query_incidents(
    status: Optional[str] = None,
    severity_min: float = Query(0.0, ge=0.0, le=1.0),
    limit: int = Query(50, ge=1, le=200),
):
    """Query incidents.
    
    Args:
        status: Filter by status
        severity_min: Minimum severity threshold
        limit: Maximum number of results
        
    Returns:
        List of incidents
    """
    storage = get_storage()
    
    incidents = await storage.get_incidents(
        status=status, severity_min=severity_min, limit=limit
    )
    
    return [incident.model_dump() for incident in incidents]


@router.get("/health", response_model=Dict[str, Any])
async def get_system_health():
    """Get overall system health assessment.
    
    Returns:
        System health information
    """
    storage = get_storage()
    health = await storage.get_system_health()
    return health.model_dump()


@router.post("/incidents/{incident_id}/resolve", response_model=Dict[str, Any])
async def resolve_incident(incident_id: str, resolution: str):
    """Mark an incident as resolved.
    
    Args:
        incident_id: Incident identifier
        resolution: Resolution description
        
    Returns:
        Updated incident
    """
    storage = get_storage()
    
    from template_mcp_server.src.observability.models import IncidentStatus
    
    incident = await storage.update_incident(
        incident_id,
        status=IncidentStatus.RESOLVED,
        resolved_at=datetime.utcnow(),
        remediation=resolution,
    )
    
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    logger.info(f"Incident {incident_id} resolved")
    return incident.model_dump()


@router.post("/analysis/run", response_model=Dict[str, Any])
async def run_analysis():
    """Trigger an AI analysis cycle.
    
    Returns:
        Analysis results summary
    """
    from template_mcp_server.src.observability.ai_engine import AIObservabilityEngine
    
    storage = get_storage()
    engine = AIObservabilityEngine(storage)
    
    try:
        results = await engine.run_analysis_cycle()
        return results
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def register_observability_routes(app):
    """Register observability routes with the FastAPI app."""
    app.include_router(router)
    logger.info("Observability routes registered")
