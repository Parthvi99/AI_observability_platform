# 🚀 Quick Hybrid Setup Guide

## What This Does
Combines your custom remediation logic with Red Hat's template-agent framework in **5 minutes**.

## 📋 Prerequisites
- ✅ Custom remediation logic working (in template-mcp-server)
- ✅ Red Hat template-agent cloned
- ✅ Python 3.9+ environment

## 🔧 Setup Steps

### Step 1: Install template-agent (2 minutes)

```bash
cd ~/template-agent

# Install the agent
pip install -e .

# Verify
python -c "from template_agent.src import api; print('✓ Agent imported')"
```

### Step 2: Add Remediation Integration (1 minute)

The integration files are already created:
- `~/template-agent/template_agent/src/remediation_integration.py`
- `~/template-agent/template_agent/src/remediation_routes.py`

### Step 3: Update template-agent API (1 minute)

Edit `~/template-agent/template_agent/src/api.py`:

```python
# Add at the top with other imports
from template_agent.src.remediation_routes import router as remediation_router

# Add after other router includes (around line 50-60)
app.include_router(remediation_router)
```

### Step 4: Run the Hybrid System (1 minute)

```bash
# Terminal 1: Start template-agent backend
cd ~/template-agent
python -m template_agent.src.main

# Terminal 2: Access the API
curl http://localhost:8000/remediation/health
```

## 🎯 What You Get

### New API Endpoints

1. **Health Check**
   ```bash
   GET http://localhost:8000/remediation/health
   ```

2. **Scan Infrastructure**
   ```bash
   POST http://localhost:8000/remediation/scan
   {
     "prometheus_url": "http://localhost:9090",
     "llama_endpoint": "http://localhost:11434"
   }
   ```

3. **Execute Remediation**
   ```bash
   POST http://localhost:8000/remediation/execute
   {
     "plan_id": "plan-001",
     "plan_data": {...},
     "dry_run": false
   }
   ```

4. **Stream Progress (SSE)**
   ```bash
   POST http://localhost:8000/remediation/stream
   ```

5. **Get History**
   ```bash
   GET http://localhost:8000/remediation/history?limit=10
   ```

### Benefits

✅ **Red Hat template-agent features:**
- LangGraph orchestration
- Conversation management
- Langfuse tracing
- PostgreSQL checkpointing

✅ **Your custom features:**
- Prometheus monitoring
- Llama 3.2 playbook generation
- OpenShift execution
- TrustyAI integration

✅ **Best of both:**
- Streaming API
- Enterprise logging
- Production-ready
- MCP compatible

## 🎨 UI Options

### Option A: Keep Streamlit (Quick)
```bash
cd ~/template-mcp-server
streamlit run streamlit_app/app.py

# Update API URL to:
# http://localhost:8000/remediation/*
```

### Option B: Use template-ui (Better)
```bash
cd ~/template-ui

# Install dependencies
npm install

# Update API endpoint in src/frontend/config.ts:
export const API_BASE = "http://localhost:8000"

# Run
npm run dev
```

### Option C: Hybrid Dashboard
Create a new tab in template-ui that calls your remediation endpoints!

## 🧪 Testing

### Test 1: Health Check
```bash
curl http://localhost:8000/remediation/health
# Should return: {"status": "healthy", ...}
```

### Test 2: Scan (Requires Prometheus)
```bash
curl -X POST http://localhost:8000/remediation/scan \
  -H "Content-Type: application/json" \
  -d '{
    "prometheus_url": "http://localhost:9090"
  }'
```

### Test 3: Via Python
```python
import requests

# Scan
response = requests.post(
    "http://localhost:8000/remediation/scan",
    json={"prometheus_url": "http://localhost:9090"}
)
print(response.json())

# Execute
response = requests.post(
    "http://localhost:8000/remediation/execute",
    json={
        "plan_id": "test-001",
        "plan_data": {},
        "dry_run": True
    }
)
print(response.json())
```

## 📊 Architecture

```
┌──────────────┐         ┌──────────────┐
│  Streamlit   │    OR   │ template-ui  │
│  Dashboard   │         │  (React)     │
└──────┬───────┘         └──────┬───────┘
       │                        │
       │   HTTP/SSE            │
       ▼                        ▼
┌────────────────────────────────────────┐
│     template-agent (FastAPI)           │
│  ┌──────────────────────────────────┐  │
│  │  /remediation/* endpoints        │  │
│  └──────────┬───────────────────────┘  │
│             │                           │
│             ▼                           │
│  ┌──────────────────────────────────┐  │
│  │  Your Custom Logic               │  │
│  │  • PrometheusMonitor             │  │
│  │  • LlamaRemediationGenerator     │  │
│  │  • OpenShiftExecutor             │  │
│  └──────────────────────────────────┘  │
└────────────────────────────────────────┘
```

## 🎯 For Your Hackathon Demo

### Quick Demo Flow

1. **Start Backend**
   ```bash
   cd ~/template-agent
   python -m template_agent.src.main
   ```

2. **Start UI** (Choose one)
   ```bash
   # Option A: Streamlit
   cd ~/template-mcp-server
   streamlit run streamlit_app/app.py
   
   # Option B: React
   cd ~/template-ui
   npm run dev
   ```

3. **Show Integration**
   - Point out Red Hat template-agent backend
   - Show custom remediation endpoints
   - Demonstrate streaming progress
   - Execute remediation

### Talking Points

- ✅ "Built on Red Hat's template-agent framework"
- ✅ "Custom AI remediation integrated seamlessly"
- ✅ "Enterprise features: streaming, tracing, persistence"
- ✅ "Production-ready with proper error handling"

## 🔧 Troubleshooting

### Error: Module not found 'template_mcp_server'
```bash
# Add to Python path
export PYTHONPATH="${PYTHONPATH}:~/template-mcp-server"

# Or in Python:
import sys
sys.path.insert(0, "~/template-mcp-server")
```

### Error: Port 8000 already in use
```bash
# Change port in template-agent
# Edit template_agent/src/main.py, change port to 8001
```

### Remediation not available
```bash
# Install dependencies
cd ~/template-mcp-server
pip install -e .
```

## 🎊 You're Ready!

You now have:
- ✅ Red Hat template-agent (enterprise framework)
- ✅ Your custom remediation (AI-powered fixes)
- ✅ Unified API (easy to use)
- ✅ Multiple UI options (Streamlit or React)
- ✅ Hackathon ready (impressive demo!)

**Go build something awesome!** 🚀
