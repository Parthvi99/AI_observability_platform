"""Generate test observability data for the platform."""

import asyncio
import random
from datetime import datetime, timedelta

import httpx

API_BASE = "http://localhost:3000/observability"


async def generate_metrics():
    """Generate sample metrics data."""
    print("Generating metrics...")
    
    metrics = []
    sources = ["web-server-1", "web-server-2", "database-1", "cache-1"]
    metric_names = {
        "cpu_usage": (20, 90, "%"),
        "memory_usage": (40, 95, "%"),
        "disk_usage": (30, 85, "%"),
        "response_time_ms": (50, 2000, "ms"),
        "request_rate": (100, 10000, "req/s"),
        "error_rate": (0, 0.05, "ratio"),
    }
    
    # Generate metrics over the last hour
    now = datetime.utcnow()
    for minute in range(60):
        timestamp = now - timedelta(minutes=60 - minute)
        
        for source in sources:
            for metric_name, (min_val, max_val, unit) in metric_names.items():
                # Add some variation and occasional spikes
                base_value = random.uniform(min_val, max_val * 0.6)
                
                # 10% chance of spike
                if random.random() < 0.1:
                    value = random.uniform(max_val * 0.8, max_val)
                else:
                    value = base_value
                
                metrics.append({
                    "timestamp": timestamp.isoformat(),
                    "name": metric_name,
                    "value": value,
                    "metric_type": "gauge",
                    "source": source,
                    "tags": {"environment": "production", "region": "us-east-1"},
                    "unit": unit,
                })
    
    # Send in batches
    async with httpx.AsyncClient() as client:
        for i in range(0, len(metrics), 100):
            batch = metrics[i:i+100]
            response = await client.post(
                f"{API_BASE}/ingest/metrics",
                json={"metrics": batch},
                timeout=30.0
            )
            print(f"Sent {len(batch)} metrics, status: {response.status_code}")
    
    print(f"✓ Generated {len(metrics)} metrics")


async def generate_logs():
    """Generate sample log entries."""
    print("Generating logs...")
    
    logs = []
    sources = ["web-server-1", "web-server-2", "api-gateway", "database-1"]
    levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    messages = {
        "DEBUG": [
            "Request processing started",
            "Cache lookup performed",
            "Database query executed",
        ],
        "INFO": [
            "Request completed successfully",
            "User authenticated",
            "Configuration reloaded",
        ],
        "WARNING": [
            "High memory usage detected",
            "Slow query detected",
            "Rate limit approaching",
        ],
        "ERROR": [
            "Database connection failed",
            "Request timeout",
            "Authentication failed",
        ],
        "CRITICAL": [
            "Service unavailable",
            "Out of memory",
            "Disk space critically low",
        ],
    }
    
    now = datetime.utcnow()
    for minute in range(60):
        timestamp = now - timedelta(minutes=60 - minute)
        
        # Generate 5-10 logs per minute
        for _ in range(random.randint(5, 10)):
            # Weight towards INFO and DEBUG
            weights = [0.3, 0.5, 0.15, 0.04, 0.01]
            level = random.choices(levels, weights=weights)[0]
            source = random.choice(sources)
            message = random.choice(messages[level])
            
            logs.append({
                "timestamp": timestamp.isoformat(),
                "level": level,
                "source": source,
                "message": message,
                "metadata": {
                    "request_id": f"req-{random.randint(1000, 9999)}",
                    "user_id": f"user-{random.randint(1, 100)}",
                },
            })
    
    # Send in batches
    async with httpx.AsyncClient() as client:
        for i in range(0, len(logs), 50):
            batch = logs[i:i+50]
            response = await client.post(
                f"{API_BASE}/ingest/logs",
                json={"logs": batch},
                timeout=30.0
            )
            print(f"Sent {len(batch)} logs, status: {response.status_code}")
    
    print(f"✓ Generated {len(logs)} logs")


async def generate_traces():
    """Generate sample trace data."""
    print("Generating traces...")
    
    spans = []
    services = ["api-gateway", "auth-service", "user-service", "database"]
    
    # Generate 20 traces
    now = datetime.utcnow()
    for i in range(20):
        trace_id = f"trace-{i:04d}"
        start_time = now - timedelta(minutes=random.randint(1, 60))
        
        # Root span (API Gateway)
        root_span_id = f"span-{i:04d}-0"
        root_duration = random.uniform(100, 500)
        spans.append({
            "trace_id": trace_id,
            "span_id": root_span_id,
            "parent_span_id": None,
            "service_name": "api-gateway",
            "operation_name": "http.request",
            "start_time": start_time.isoformat(),
            "end_time": (start_time + timedelta(milliseconds=root_duration)).isoformat(),
            "duration_ms": root_duration,
            "status": "ok" if random.random() < 0.9 else "error",
            "tags": {"http.method": "GET", "http.status_code": 200},
        })
        
        # Child spans
        for j, service in enumerate(services[1:], 1):
            span_id = f"span-{i:04d}-{j}"
            span_start = start_time + timedelta(milliseconds=random.uniform(10, 50))
            span_duration = random.uniform(20, 200)
            
            spans.append({
                "trace_id": trace_id,
                "span_id": span_id,
                "parent_span_id": root_span_id,
                "service_name": service,
                "operation_name": f"{service}.process",
                "start_time": span_start.isoformat(),
                "end_time": (span_start + timedelta(milliseconds=span_duration)).isoformat(),
                "duration_ms": span_duration,
                "status": "ok" if random.random() < 0.95 else "error",
                "tags": {"service.version": "1.0.0"},
            })
    
    # Send traces
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/ingest/traces",
            json={"spans": spans},
            timeout=30.0
        )
        print(f"Sent {len(spans)} spans, status: {response.status_code}")
    
    print(f"✓ Generated {len(spans)} trace spans across 20 traces")


async def run_analysis():
    """Trigger AI analysis."""
    print("\nTriggering AI analysis...")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{API_BASE}/analysis/run", timeout=60.0)
        result = response.json()
        print(f"Analysis complete: {result}")


async def main():
    """Generate all test data."""
    print("=== AI Observability Platform - Test Data Generator ===\n")
    
    try:
        await generate_metrics()
        await generate_logs()
        await generate_traces()
        await run_analysis()
        
        print("\n✓ All test data generated successfully!")
        print("\nView the dashboard at: http://localhost:3001")
        print("API endpoints at: http://localhost:3000/observability")
        
    except Exception as e:
        print(f"\n✗ Error generating data: {e}")
        print("Make sure the server is running: python -m template_mcp_server.src.main")


if __name__ == "__main__":
    asyncio.run(main())
