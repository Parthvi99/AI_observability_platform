# 🎯 AI Observability Platform - Complete Overview

## What You Built

You now have a **production-ready AI-powered observability platform** with:

### 1. Complete Data Pipeline
- **Ingestion APIs** for logs, metrics, and distributed traces
- **Time-series storage** with automatic retention management
- **Fast indexed queries** for real-time data access

### 2. Advanced AI Capabilities
- **Anomaly Detection**: Statistical Z-score based detection with configurable sensitivity
- **Predictive Alerting**: Linear regression forecasting for proactive monitoring
- **Root Cause Analysis**: Automated correlation of logs, metrics, and anomalies
- **Incident Correlation**: Intelligent grouping of related issues

### 3. Professional Dashboard
- **Real-time system health** monitoring
- **Interactive charts** for metric visualization
- **Anomaly management** with severity classification
- **Incident tracking** with status updates
- **Log viewer** with filtering and highlighting

### 4. MCP Integration
- **9 MCP tools** for AI agent interaction
- Query observability data using natural language
- Automated analysis and incident management
- Full integration with Claude and other AI assistants

## 📁 Project Structure

```
template-mcp-server/
├── template_mcp_server/
│   └── src/
│       ├── observability/           # ⭐ NEW: Observability platform
│       │   ├── __init__.py
│       │   ├── models.py           # Data models for logs, metrics, traces
│       │   ├── storage.py          # In-memory storage with retention
│       │   ├── ai_engine.py        # AI analysis engine (anomaly, prediction, RCA)
│       │   ├── routes.py           # FastAPI endpoints for ingestion/queries
│       │   └── config.py           # Configuration management
│       │
│       ├── tools/
│       │   └── observability_tools.py  # ⭐ NEW: MCP tools for AI agents
│       │
│       ├── api.py                  # ✏️ UPDATED: Added observability routes
│       └── mcp.py                  # ✏️ UPDATED: Registered observability tools
│
├── dashboard/                       # ⭐ NEW: React dashboard
│   ├── src/
│   │   ├── components/             # Dashboard components
│   │   ├── App.tsx                 # Main application
│   │   └── main.tsx                # Entry point
│   ├── package.json
│   └── vite.config.ts
│
├── examples/
│   └── generate_test_data.py       # ⭐ NEW: Test data generator
│
├── pyproject.toml                   # ✏️ UPDATED: Added numpy dependency
├── OBSERVABILITY_README.md          # ⭐ NEW: Complete documentation
├── start_platform.sh                # ⭐ NEW: Quick start script
└── Makefile                         # ✏️ UPDATED: New commands
```

## 🚀 How to Use

### Quick Start (3 Commands)

```bash
# 1. Install dependencies
make install-dev

# 2. Start everything
./start_platform.sh

# 3. Generate test data (in new terminal)
make test-data
```

Then open: http://localhost:3001

### Manual Start

**Terminal 1 - Backend:**
```bash
source .venv/bin/activate
python -m template_mcp_server.src.main
```

**Terminal 2 - Dashboard:**
```bash
cd dashboard
npm run dev
```

**Terminal 3 - Generate Data:**
```bash
source .venv/bin/activate
python examples/generate_test_data.py
```

## 🧠 AI Features Explained

### 1. Anomaly Detection
**How it works:**
- Collects recent metric history (default: 20 points)
- Calculates mean and standard deviation
- Uses Z-score to identify outliers (default threshold: 3.0σ)
- Classifies as SPIKE (value too high) or DROP (value too low)
- Assigns severity based on deviation magnitude

**Example Detection:**
```
Metric: cpu_usage
Expected: 45% (mean of last 20 points)
Actual: 92%
Z-score: 4.5 (exceeds threshold of 3.0)
→ SPIKE anomaly detected with severity 0.75
```

### 2. Predictive Alerting
**How it works:**
- Fits linear regression model to metric history
- Projects value N minutes ahead (default: 60)
- Calculates confidence using R-squared
- Alerts on strong trends (slope > 0.5, confidence > 0.7)

**Example Prediction:**
```
Metric: memory_usage
Current trend: +2% per 10 minutes
Predicted in 60min: 87%
Confidence: 0.85
→ Alert: Memory trending upward, may breach threshold
```

### 3. Root Cause Analysis
**How it works:**
- Gathers data around incident time (±30 minutes)
- Analyzes error logs and critical events
- Correlates anomalies across services
- Identifies failure patterns
- Generates hypothesis

**Example RCA:**
```
Incident: High error rate across multiple services
Analysis found:
- 15 critical errors in database-1
- Anomalies in response_time_ms and error_rate
- Errors observed across: api-gateway, user-service
→ Probable cause: Database connection pool exhausted
```

### 4. Incident Correlation
**How it works:**
- Groups anomalies within time window (default: 15 minutes)
- Requires 2+ anomalies to create incident
- Calculates incident severity from anomaly severities
- Tracks affected services
- Links related anomalies

**Example Correlation:**
```
Time window: 10:00 - 10:15
Anomalies detected:
- 10:02: CPU spike on web-server-1
- 10:05: Memory spike on web-server-1
- 10:08: Response time spike on api-gateway
→ Created incident: "Correlated spike across 2 services"
```

## 📊 API Endpoints

### Data Ingestion
```
POST /observability/ingest/logs     - Ingest log entries
POST /observability/ingest/metrics  - Ingest metrics
POST /observability/ingest/traces   - Ingest trace spans
```

### Queries
```
GET /observability/logs             - Query logs
GET /observability/metrics          - Query metrics
GET /observability/metrics/{name}/stats - Get metric statistics
GET /observability/traces/{id}      - Get trace details
GET /observability/anomalies        - Query anomalies
GET /observability/incidents        - Query incidents
GET /observability/health           - Get system health
```

### Actions
```
POST /observability/analysis/run                - Trigger AI analysis
POST /observability/incidents/{id}/resolve      - Resolve incident
```

## 🤖 MCP Tools

Available for AI agents via Model Context Protocol:

| Tool | Description |
|------|-------------|
| `query_logs_tool` | Search and filter logs by level, source, time |
| `query_metrics_tool` | Query time-series metrics with aggregations |
| `get_metric_statistics_tool` | Get min/max/mean/count for a metric |
| `query_anomalies_tool` | Find detected anomalies by severity |
| `query_incidents_tool` | List incidents by status and severity |
| `get_system_health_tool` | Get overall health assessment |
| `run_ai_analysis_tool` | Trigger anomaly detection and RCA |
| `get_trace_tool` | Get distributed trace with all spans |
| `resolve_incident_tool` | Mark incident as resolved |

### Example AI Interaction

```
User: "What's causing high CPU usage?"

Agent:
1. Calls: get_system_health_tool()
   → System is degraded, 3 active anomalies

2. Calls: query_anomalies_tool(severity_min=0.6)
   → Found CPU spike on web-server-1 at 10:05
   → Found memory spike on web-server-1 at 10:08

3. Calls: query_logs_tool(source="web-server-1", level="ERROR")
   → "Out of memory" errors at 10:09

4. Response: "High CPU is caused by memory exhaustion on web-server-1.
   The server ran out of memory at 10:09, likely due to a memory leak.
   Recommendation: Restart web-server-1 and investigate memory usage patterns."
```

## 🔧 Configuration

### Adjust Anomaly Sensitivity

Edit `template_mcp_server/src/observability/config.py`:

```python
# Less sensitive (fewer alerts, only major issues)
ANOMALY_DETECTION_SENSITIVITY = 4.0  

# More sensitive (more alerts, catch subtle issues)
ANOMALY_DETECTION_SENSITIVITY = 2.5
```

### Set Metric Thresholds

```python
METRIC_THRESHOLDS = {
    "cpu_usage": (75.0, 90.0),     # Warning at 75%, Critical at 90%
    "memory_usage": (80.0, 95.0),
    "custom_metric": (100.0, 200.0),
}
```

### Change Retention Period

```bash
# In .env file
OBSERVABILITY_RETENTION_HOURS=48  # Keep data for 48 hours
```

## 📈 Scaling to Production

### 1. Replace Storage

Current: In-memory (for development)
Production options:

**TimescaleDB** (Time-series PostgreSQL):
```python
# Best for: General purpose, SQL familiarity
# Retention: Automatic with policies
# Query: Standard SQL
```

**ClickHouse** (Columnar analytics):
```python
# Best for: High-volume metrics, fast aggregations
# Retention: TTL on tables
# Query: SQL-like
```

**Elasticsearch** (Search and analytics):
```python
# Best for: Log analysis, full-text search
# Retention: Index lifecycle management
# Query: Query DSL
```

### 2. Deploy Collectors

**For Metrics:**
- Prometheus exporters
- StatsD agents
- Custom HTTP clients

**For Logs:**
- Fluentd/Fluent Bit
- Logstash
- Vector

**For Traces:**
- OpenTelemetry SDK
- Jaeger client
- Zipkin

### 3. Add Authentication

```python
# Already has OAuth2 support in template!
# Enable in .env:
ENABLE_AUTH=true
```

### 4. Enable Auto-Analysis

Add to `api.py`:
```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()
scheduler.add_job(
    lambda: AIObservabilityEngine(get_storage()).run_analysis_cycle(),
    'interval',
    minutes=5
)
scheduler.start()
```

## 🎓 Learning Resources

### Understanding the AI Models

1. **Z-Score Anomaly Detection**
   - Based on standard deviation from mean
   - Assumes normal distribution
   - Good for: Detecting outliers in stable metrics

2. **Linear Regression Prediction**
   - Fits line to recent data
   - Projects future values
   - Good for: Detecting trends, capacity planning

3. **Time-Window Correlation**
   - Groups events by proximity
   - Finds related incidents
   - Good for: Reducing alert noise

### Extending the Platform

**Add New Metric Types:**
```python
# In models.py
class AdvancedMetricType(str, Enum):
    RATE = "rate"  # Change per time unit
    PERCENTILE = "percentile"  # P50, P95, P99
```

**Add New Anomaly Detectors:**
```python
# In ai_engine.py
class MLAnomalyDetector:
    """Use ML models (Isolation Forest, LSTM)"""
    
    async def detect(self, metrics):
        # Implement ML-based detection
        pass
```

**Add Alert Channels:**
```python
# New file: alerting.py
async def send_alert(incident):
    # Send to Slack, PagerDuty, Email
    pass
```

## 🎉 What's Next?

You now have a complete observability platform! Here are next steps:

1. **Test with Real Data**: Connect your actual services
2. **Tune Thresholds**: Adjust based on your baselines
3. **Add Dashboards**: Create custom views for your team
4. **Integrate Alerts**: Connect to Slack/PagerDuty
5. **Scale Storage**: Move to production database
6. **Deploy**: Use Docker/Kubernetes for production

## 💡 Tips

- Start with high anomaly sensitivity (4.0) and lower gradually
- Review detected anomalies daily to tune thresholds
- Use the test data generator to simulate different scenarios
- Check the dashboard recommendations for guidance
- Use MCP tools to let AI agents help with investigation

## 🆘 Troubleshooting

**Dashboard not loading?**
```bash
cd dashboard && npm install
```

**No anomalies detected?**
- Lower sensitivity threshold
- Generate more varied test data
- Check metric thresholds

**Backend errors?**
```bash
pip install numpy  # Make sure numpy is installed
```

## 📞 Support

- Check `OBSERVABILITY_README.md` for detailed docs
- Review code comments in `observability/` directory
- Test with `examples/generate_test_data.py`

---

**Congratulations!** You've built a sophisticated AI-powered observability platform. 🎊
