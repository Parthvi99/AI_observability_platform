# 🤖 AI-Powered Observability Platform

A comprehensive infrastructure monitoring platform with intelligent anomaly detection, predictive alerting, root cause analysis, and automated incident correlation.

## 🌟 Features

### Core Capabilities

1. **Multi-Source Data Collection**
   - **Logs**: Structured log ingestion with multiple severity levels
   - **Metrics**: Time-series metrics collection (gauges, counters, histograms)
   - **Traces**: Distributed tracing across microservices

2. **AI-Powered Analysis**
   - **Anomaly Detection**: Statistical anomaly detection using Z-score and moving averages
   - **Predictive Alerting**: Linear regression-based prediction for metric trends
   - **Root Cause Analysis**: Correlation-based RCA for incident investigation
   - **Intelligent Incident Correlation**: Automatic grouping of related anomalies

3. **MCP Integration**
   - Full Model Context Protocol support
   - AI agents can query and analyze observability data
   - Natural language interaction with infrastructure monitoring

4. **Modern Dashboard**
   - Real-time system health visualization
   - Interactive metric charts
   - Anomaly and incident management
   - Log viewer with filtering

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Data Sources                             │
│  (Applications, Services, Infrastructure)                    │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              Data Ingestion API (FastAPI)                    │
│  • POST /observability/ingest/logs                          │
│  • POST /observability/ingest/metrics                       │
│  • POST /observability/ingest/traces                        │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              Storage Layer (In-Memory/TimeSeries)            │
│  • Time-series data with retention policies                 │
│  • Indexed queries for fast retrieval                       │
│  • Automatic data cleanup                                   │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              AI Analysis Engine                              │
│  • Anomaly Detector (Statistical)                           │
│  • Predictive Analyzer (Linear Regression)                  │
│  • Root Cause Analyzer (Correlation)                        │
│  • Incident Correlator (Time-window grouping)              │
└───────────────────┬─────────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌──────────────┐       ┌──────────────┐
│  MCP Tools   │       │  Dashboard   │
│  (AI Agents) │       │  (React UI)  │
└──────────────┘       └──────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+ (for dashboard)
- uv (Python package manager)

### 1. Install Backend Dependencies

```bash
cd /Users/parthvi/template-mcp-server

# Create virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -e .
```

### 2. Start the Backend Server

```bash
# Run the MCP server with observability platform
python -m template_mcp_server.src.main

# Server will start on http://localhost:3000
```

### 3. Install and Start the Dashboard

```bash
cd dashboard

# Install dependencies
npm install

# Start development server
npm run dev

# Dashboard will be available at http://localhost:3001
```

### 4. Generate Test Data

```bash
# In a new terminal, with virtual environment activated
python examples/generate_test_data.py
```

## 📊 Using the Platform

### Data Ingestion

#### Ingest Metrics

```bash
curl -X POST http://localhost:3000/observability/ingest/metrics \
  -H "Content-Type: application/json" \
  -d '{
    "metrics": [{
      "timestamp": "2024-01-24T10:00:00Z",
      "name": "cpu_usage",
      "value": 75.5,
      "metric_type": "gauge",
      "source": "web-server-1",
      "tags": {"environment": "production"},
      "unit": "%"
    }]
  }'
```

#### Ingest Logs

```bash
curl -X POST http://localhost:3000/observability/ingest/logs \
  -H "Content-Type: application/json" \
  -d '{
    "logs": [{
      "timestamp": "2024-01-24T10:00:00Z",
      "level": "ERROR",
      "source": "api-gateway",
      "message": "Database connection timeout",
      "metadata": {"request_id": "req-1234"}
    }]
  }'
```

#### Ingest Traces

```bash
curl -X POST http://localhost:3000/observability/ingest/traces \
  -H "Content-Type: application/json" \
  -d '{
    "spans": [{
      "trace_id": "trace-001",
      "span_id": "span-001",
      "service_name": "api-gateway",
      "operation_name": "http.request",
      "start_time": "2024-01-24T10:00:00Z",
      "end_time": "2024-01-24T10:00:01Z",
      "duration_ms": 1000,
      "status": "ok",
      "tags": {"http.method": "GET"}
    }]
  }'
```

### Querying Data

#### Get System Health

```bash
curl http://localhost:3000/observability/health
```

#### Query Metrics

```bash
curl "http://localhost:3000/observability/metrics?name=cpu_usage&minutes=60&limit=100"
```

#### Query Anomalies

```bash
curl "http://localhost:3000/observability/anomalies?severity_min=0.7&minutes=60"
```

#### Get Incidents

```bash
curl "http://localhost:3000/observability/incidents?status=open"
```

### Triggering AI Analysis

```bash
curl -X POST http://localhost:3000/observability/analysis/run
```

## 🤖 MCP Tools for AI Agents

The platform exposes the following MCP tools for AI agents:

1. **query_logs_tool**: Query and filter logs
2. **query_metrics_tool**: Query time-series metrics
3. **get_metric_statistics_tool**: Get statistical analysis of metrics
4. **query_anomalies_tool**: Query detected anomalies
5. **query_incidents_tool**: Query incidents
6. **get_system_health_tool**: Get overall system health
7. **run_ai_analysis_tool**: Trigger AI analysis cycle
8. **get_trace_tool**: Get distributed trace details
9. **resolve_incident_tool**: Mark incidents as resolved

### Example: Using with Claude

```python
# Example interaction with an AI agent using MCP

User: "What's the current system health?"

Agent calls: get_system_health_tool()
Response: {
  "status": "degraded",
  "active_incidents": 2,
  "active_anomalies": 5,
  "risk_score": 0.65,
  "recommendations": [
    "Address 2 active incident(s)",
    "Investigate 5 recent anomalies",
    "System health is degraded - monitor closely"
  ]
}

User: "Show me the anomalies causing issues"

Agent calls: query_anomalies_tool(severity_min=0.7)
Response: Lists high-severity anomalies with details
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file:

```bash
# Server Configuration
MCP_HOST=0.0.0.0
MCP_PORT=3000
MCP_TRANSPORT_PROTOCOL=streamable-http

# Observability Configuration
OBSERVABILITY_RETENTION_HOURS=24
OBSERVABILITY_ANOMALY_DETECTION_SENSITIVITY=3.0
OBSERVABILITY_CORRELATION_WINDOW_MINUTES=15
OBSERVABILITY_ENABLE_AUTO_ANALYSIS=true
OBSERVABILITY_ANALYSIS_INTERVAL_MINUTES=5

# Logging
PYTHON_LOG_LEVEL=INFO
```

### Metric Thresholds

Configure in `template_mcp_server/src/observability/config.py`:

```python
METRIC_THRESHOLDS = {
    "cpu_usage": (75.0, 90.0),        # (warning, critical)
    "memory_usage": (80.0, 95.0),
    "disk_usage": (85.0, 95.0),
    "error_rate": (0.05, 0.1),
    "response_time_ms": (1000.0, 3000.0),
}
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=template_mcp_server

# Run specific test category
pytest -k observability
```

### Manual Testing

1. Start the server
2. Run the test data generator
3. Open the dashboard
4. Trigger AI analysis
5. Verify anomalies and incidents are detected

## 📈 Dashboard Features

### Overview Tab
- System health status indicator
- Active anomalies count
- Open incidents count
- Risk score
- Recent anomalies list
- Active incidents list
- AI-generated recommendations

### Metrics Tab
- Interactive time-series charts
- Multi-metric visualization
- Real-time updates

### Logs Tab
- Color-coded log levels
- Timestamp and source filtering
- Real-time log streaming

### Incidents Tab
- Detailed incident information
- Status tracking
- Root cause analysis
- Affected services
- Resolution history

## 🔍 AI Analysis Details

### Anomaly Detection Algorithm

Uses Z-score method with sliding windows:
1. Collect recent data points (configurable window size)
2. Calculate mean and standard deviation
3. Compute Z-score for new data points
4. Flag anomalies if Z-score > threshold (default: 3.0)
5. Classify as SPIKE or DROP based on direction

### Predictive Analysis

Uses simple linear regression:
1. Fit linear model to recent metric history
2. Project future value based on trend
3. Calculate confidence using R-squared
4. Alert if strong trend detected with high confidence

### Incident Correlation

Time-window based correlation:
1. Group anomalies within time window (default: 15 minutes)
2. Identify common patterns (services, types)
3. Create incident when 2+ anomalies correlate
4. Calculate incident severity from anomaly severities

### Root Cause Analysis

Pattern-based analysis:
1. Gather logs and anomalies around incident time
2. Identify error patterns across services
3. Correlate service failures
4. Generate hypothesis about root cause

## 🚀 Production Deployment

### Storage Backend

Replace in-memory storage with production database:

```python
# Option 1: TimescaleDB (PostgreSQL extension)
# Option 2: ClickHouse (columnar database)
# Option 3: Elasticsearch

# Update template_mcp_server/src/observability/storage.py
```

### Monitoring Agents

Deploy agents to collect data:

```python
# Example: Prometheus exporter
# Example: Fluentd for logs
# Example: OpenTelemetry for traces
```

### Auto-Analysis

Enable periodic analysis:

```python
# Add background task in api.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_analysis_cycle,
        'interval',
        minutes=5
    )
    scheduler.start()
    yield
    scheduler.shutdown()
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

Apache 2.0 - See LICENSE file

## 🙏 Acknowledgments

Built on top of:
- FastMCP for MCP integration
- FastAPI for REST API
- React for dashboard
- NumPy for statistical analysis
- Recharts for data visualization

---

**Need help?** Open an issue or check the documentation in the `template_mcp_server/src/observability/` directory.
