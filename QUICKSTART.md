# 🚀 Quick Start Guide - AI Observability Platform

## What You've Built

A complete AI-powered observability platform with:
- ✅ Data ingestion for logs, metrics, and traces
- ✅ AI-powered anomaly detection
- ✅ Predictive alerting
- ✅ Root cause analysis
- ✅ Incident correlation
- ✅ MCP tools for AI agents
- ✅ React dashboard for visualization

## 3-Step Launch

### Step 1: Install Dependencies

```bash
# Create virtual environment and install Python packages
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .

# Install dashboard dependencies
cd dashboard
npm install
cd ..
```

### Step 2: Start the Platform

**Option A - Automatic (Linux/Mac):**
```bash
./start_platform.sh
```

**Option B - Manual:**

Terminal 1 (Backend):
```bash
source .venv/bin/activate
python -m template_mcp_server.src.main
```

Terminal 2 (Dashboard):
```bash
cd dashboard
npm run dev
```

### Step 3: Generate Test Data

Terminal 3:
```bash
source .venv/bin/activate
python examples/generate_test_data.py
```

## Access Points

- 🎨 **Dashboard**: http://localhost:3001
- 🔌 **API**: http://localhost:3000/observability
- 📖 **API Docs**: http://localhost:3000/docs
- 📊 **Health Check**: http://localhost:3000/observability/health

## Quick Test

Once running, try these commands:

```bash
# Check system health
curl http://localhost:3000/observability/health

# Query metrics
curl "http://localhost:3000/observability/metrics?minutes=60"

# Get anomalies
curl "http://localhost:3000/observability/anomalies?severity_min=0.5"

# Trigger AI analysis
curl -X POST http://localhost:3000/observability/analysis/run
```

## Using MCP Tools

The platform exposes 9 MCP tools that AI agents can use:

1. `query_logs_tool` - Search logs
2. `query_metrics_tool` - Query metrics
3. `get_metric_statistics_tool` - Get metric stats
4. `query_anomalies_tool` - Find anomalies
5. `query_incidents_tool` - List incidents
6. `get_system_health_tool` - Check health
7. `run_ai_analysis_tool` - Trigger AI analysis
8. `get_trace_tool` - Get trace details
9. `resolve_incident_tool` - Resolve incidents

### Example with Claude

```
You: "What's the current health of our infrastructure?"
Claude: [calls get_system_health_tool()]
Claude: "System is degraded with 3 active anomalies..."

You: "What anomalies are detected?"
Claude: [calls query_anomalies_tool(severity_min=0.6)]
Claude: "Found CPU spike on web-server-1 at 85%..."

You: "Run a full analysis"
Claude: [calls run_ai_analysis_tool()]
Claude: "Analysis complete. Detected 5 anomalies, created 2 incidents..."
```

## Next Steps

1. **Explore the Dashboard**: Open http://localhost:3001 and browse different tabs
2. **Read Full Docs**: See `PLATFORM_OVERVIEW.md` for complete documentation
3. **Customize**: Edit `template_mcp_server/src/observability/config.py` for settings
4. **Connect Real Data**: Use the API endpoints to send your actual metrics/logs

## Configuration

Key settings in `.env` file:

```bash
# Observability
OBSERVABILITY_RETENTION_HOURS=24
OBSERVABILITY_ANOMALY_DETECTION_SENSITIVITY=3.0
OBSERVABILITY_CORRELATION_WINDOW_MINUTES=15

# Server
MCP_HOST=0.0.0.0
MCP_PORT=3000
```

## Troubleshooting

**"Module not found" errors:**
```bash
source .venv/bin/activate
uv pip install -e .
```

**Dashboard won't start:**
```bash
cd dashboard
npm install
npm run dev
```

**No data showing:**
```bash
python examples/generate_test_data.py
```

**Port already in use:**
```bash
# Change ports in .env (backend) and dashboard/vite.config.ts (frontend)
```

## File Structure

```
template-mcp-server/
├── template_mcp_server/src/observability/  # Core platform
├── dashboard/                              # React UI
├── examples/generate_test_data.py          # Test data
├── PLATFORM_OVERVIEW.md                    # Full docs
└── QUICKSTART.md                           # This file
```

## Support

- 📖 Full documentation: `PLATFORM_OVERVIEW.md`
- 📝 Detailed README: `OBSERVABILITY_README.md`
- 🔍 Code examples: `examples/` directory

---

**Ready to monitor!** 🎉
