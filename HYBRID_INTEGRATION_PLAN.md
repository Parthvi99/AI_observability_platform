# 🔄 Hybrid Integration Plan: Red Hat Templates + Custom Remediation

## 🎯 Goal
Combine the best of:
- ✅ **Your custom remediation agent** (Prometheus, Llama 3.2, OpenShift)
- ✅ **Red Hat template-agent** (LangGraph orchestration, streaming API)
- ✅ **Red Hat template-ui** (React/TypeScript professional UI)
- ✅ **MCP integration** (AI agent accessibility)

## 🏗️ Hybrid Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│           Red Hat template-ui + Custom Components            │
│  • Chat interface (from template-ui)                        │
│  • Agentic Fix Tab (custom)                                │
│  • Metrics Dashboard (custom)                              │
└───────────────────┬─────────────────────────────────────────┘
                    │ SSE / REST API
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              Backend (FastAPI + LangGraph)                   │
│           Red Hat template-agent + Custom Logic              │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │   LangGraph Agent (from template-agent)              │  │
│  │   • Conversation management                          │  │
│  │   • Streaming support                               │  │
│  │   • Thread persistence                              │  │
│  └──────────────────────────────────────────────────────┘  │
│                    │                                        │
│                    ▼                                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │   Custom Remediation Tools                           │  │
│  │   • PrometheusMonitor                               │  │
│  │   • LlamaRemediationGenerator                       │  │
│  │   • OpenShiftExecutor                               │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└───────────────────┬─────────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌──────────────┐       ┌──────────────┐
│  MCP Server  │       │  External    │
│  (template)  │       │  Services    │
│              │       │  • Prometheus│
│  9 Tools     │       │  • Ollama    │
└──────────────┘       │  • OpenShift │
                       └──────────────┘
```

## 📦 What to Keep from Each

### From template-mcp-server (Current)
✅ **Keep:**
- `template_mcp_server/src/observability/` - All custom logic
  - `remediation_agent.py` 
  - `openshift_executor.py`
  - `ai_engine.py`
  - `models.py`
  - `storage.py`
- `template_mcp_server/src/tools/observability_tools.py` - MCP tools
- MCP server setup in `mcp.py`

### From template-agent (Red Hat)
✅ **Use:**
- Agent orchestration framework
- Streaming API endpoints
- Conversation management
- LangGraph integration
- Langfuse tracing

### From template-ui (Red Hat)
✅ **Use:**
- React/TypeScript base
- shadcn/ui components
- Chat interface
- Add custom "Agentic Fix" tab

## 🔧 Integration Steps

### Step 1: Create Agent Wrapper
```python
# In template-agent/template_agent/src/agents/remediation_agent.py
from template_mcp_server.src.observability.remediation_agent import RemediationAgent
from langgraph.graph import StateGraph

class RemediationAgentWrapper:
    """LangGraph wrapper for remediation agent"""
    
    def __init__(self):
        self.remediation_agent = RemediationAgent()
        self.graph = self._build_graph()
    
    def _build_graph(self):
        # LangGraph workflow
        workflow = StateGraph(dict)
        
        # Nodes
        workflow.add_node("scan", self.scan_infrastructure)
        workflow.add_node("analyze", self.analyze_with_llama)
        workflow.add_node("execute", self.execute_remediation)
        
        # Edges
        workflow.add_edge("scan", "analyze")
        workflow.add_edge("analyze", "execute")
        
        return workflow.compile()
```

### Step 2: Add API Endpoints to template-agent
```python
# In template-agent/template_agent/src/api.py

@app.post("/observability/scan")
async def scan_infrastructure():
    """Scan for infrastructure issues"""
    agent = RemediationAgentWrapper()
    plans = await agent.remediation_agent.scan_and_generate()
    return {"plans": [p.to_dict() for p in plans]}

@app.post("/observability/remediate")
async def execute_remediation(plan_id: str):
    """Execute remediation plan"""
    # Streaming SSE response
    async def event_generator():
        yield {"event": "scanning", "data": "Checking metrics..."}
        yield {"event": "generating", "data": "Llama is thinking..."}
        yield {"event": "executing", "data": "Running on OpenShift..."}
        yield {"event": "complete", "data": "Done!"}
    
    return StreamingResponse(event_generator())
```

### Step 3: Add UI Components to template-ui
```typescript
// In template-ui/src/frontend/components/AgenticFix.tsx

export function AgenticFixTab() {
  return (
    <Card className="border-red-500">
      <CardHeader>
        <CardTitle className="text-red-600">
          🤖 Agentic Remediation
        </CardTitle>
      </CardHeader>
      <CardContent>
        <Button 
          onClick={scanInfrastructure}
          className="bg-red-600 hover:bg-red-700"
        >
          🔍 Scan Infrastructure
        </Button>
        
        {issues.map(issue => (
          <IssueCard issue={issue} />
        ))}
      </CardContent>
    </Card>
  )
}
```

### Step 4: Connect via MCP
```python
# The MCP tools are already integrated
# template-agent can call them via:
from template_mcp_server.src.tools.observability_tools import (
    query_logs_tool,
    run_ai_analysis_tool,
    # ... etc
)
```

## 📂 Directory Structure (Hybrid)

```
/Users/parthvi/
├── template-mcp-server/           # MCP Server + Observability Logic
│   ├── template_mcp_server/
│   │   ├── src/
│   │   │   ├── observability/     ⭐ Your custom logic (KEEP)
│   │   │   └── tools/             ⭐ MCP tools (KEEP)
│   │   └── ...
│   └── ...
│
├── template-agent/                # Agent Orchestration
│   ├── template_agent/
│   │   └── src/
│   │       ├── agents/
│   │       │   └── remediation_agent.py  🆕 ADD: Wrapper
│   │       ├── api.py             ✏️ UPDATE: Add endpoints
│   │       └── ...
│   └── ...
│
└── template-ui/                   # Frontend
    ├── src/
    │   └── frontend/
    │       ├── components/
    │       │   └── AgenticFix.tsx  🆕 ADD: Custom tab
    │       └── ...
    └── ...
```

## 🚀 Implementation Priority

### Phase 1: Quick Win (30 minutes)
1. ✅ Copy remediation logic to template-agent
2. ✅ Add API endpoints
3. ✅ Test with curl/Postman

### Phase 2: UI Integration (1 hour)
1. ✅ Add Agentic Fix tab to template-ui
2. ✅ Connect to backend API
3. ✅ Red Hat styling

### Phase 3: Advanced (2 hours)
1. ✅ LangGraph workflow integration
2. ✅ Streaming SSE responses
3. ✅ Conversation memory

## 🎯 Benefits of Hybrid Approach

| Feature | Pure Custom | Pure Template | Hybrid |
|---------|------------|---------------|--------|
| **Quick Demo** | ✅ | ❌ | ✅ |
| **Red Hat Branding** | ⚠️ | ✅ | ✅ |
| **AI Capabilities** | ✅ | ⚠️ | ✅ |
| **Production Ready** | ⚠️ | ✅ | ✅ |
| **MCP Integration** | ✅ | ⚠️ | ✅ |
| **Streaming API** | ❌ | ✅ | ✅ |
| **Enterprise Features** | ❌ | ✅ | ✅ |

## 🎬 Demo Flow with Hybrid

**User interacts with React UI (template-ui):**
1. Opens "Agentic Fix" tab (custom component)
2. Clicks "Scan Infrastructure"
3. Backend (template-agent) orchestrates:
   - Calls your PrometheusMonitor
   - Uses Llama via your generator
   - Executes via OpenShiftExecutor
4. Streams progress back to UI in real-time
5. Shows results with Red Hat styling

**AI Agent interacts via MCP:**
```
Claude: "Check system health"
→ MCP Tool: get_system_health_tool()
→ Returns: Current status

Claude: "Fix any issues"
→ MCP Tool: run_ai_analysis_tool()
→ Generates remediation plans
→ Returns: Action items
```

## ✅ Next Steps

Would you like me to:

**Option A: Quick Integration (Recommended for Hackathon)**
- Add your remediation logic to template-agent
- Create basic endpoints
- Keep Streamlit for now, add React later

**Option B: Full Hybrid (More Time)**
- Complete LangGraph integration
- Build React components in template-ui
- Full streaming support

**Option C: Focused MCP Enhancement**
- Enhance MCP tools
- Better agent integration
- Keep current UI

**Which option do you prefer?** 🚀
