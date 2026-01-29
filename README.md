# 🤖 AI-Powered Observability & Remediation Platform

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Built with FastAPI](https://img.shields.io/badge/Built%20with-FastAPI-009688.svg)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)](https://streamlit.io)

> **An intelligent infrastructure observability platform that detects anomalies, predicts issues, and autonomously generates remediation playbooks using local AI.**

Built on Red Hat's MCP (Model Context Protocol) server template, this platform combines **Prometheus monitoring**, **Llama 3.2 AI**, and **OpenShift automation** to provide intelligent, self-healing infrastructure management.

---

## 🎯 What This Does

This platform monitors your infrastructure metrics (vLLM GPU usage, request success rates, model drift) and **automatically generates Ansible playbooks** to fix issues before they become incidents. Think of it as an **AI Site Reliability Engineer** that works 24/7.

### Key Features

- 🔍 **Real-Time Monitoring**: Prometheus integration for vLLM, TrustyAI, and custom metrics
- 🧠 **AI-Powered Analysis**: Local Llama 3.2 for intelligent root cause analysis
- 🤖 **Autonomous Remediation**: Auto-generated Ansible playbooks for common issues
- 📊 **Interactive Dashboard**: Beautiful Streamlit UI with historical data (30 days)
- 🔒 **Privacy-First**: All AI inference runs locally - no external APIs
- 🚀 **Production-Ready**: OpenShift deployment with RBAC and secret management

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Streamlit Dashboard (UI)                    │
│  • Live Metrics  • AI Analysis  • Playbook Execution  • RAG    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   Remediation Agent (Core Logic)                │
│  • Anomaly Detection  • Threshold Monitoring  • AI Generation  │
└─────────────────────────────────────────────────────────────────┘
          ↓                   ↓                      ↓
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│   Prometheus     │  │   Llama 3.2      │  │   OpenShift      │
│   (Metrics)      │  │   (AI/Ollama)    │  │   (Execution)    │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | FastAPI + MCP | API server & tool framework |
| **Frontend** | Streamlit | Interactive dashboard |
| **AI Engine** | Llama 3.2 (Ollama) | Local playbook generation |
| **Monitoring** | Prometheus | Metrics collection |
| **Orchestration** | OpenShift/Kubernetes | Playbook execution |
| **Automation** | Ansible | Infrastructure remediation |
| **Drift Detection** | TrustyAI | Model quality monitoring |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+**
- **Ollama** (for Llama 3.2): [Install Ollama](https://ollama.com)
- **Prometheus** (optional, demo mode available)
- **OpenShift/Kubernetes** (optional, for execution)

### 1. Clone & Install

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ai-observability-platform.git
cd ai-observability-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
cd streamlit_app
pip install -r requirements.txt
```

### 2. Set Up Llama 3.2

```bash
# Install and pull Llama 3.2 model
ollama pull llama3.2

# Verify it's running
ollama list
```

### 3. Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit .env with your settings (optional)
# - PROMETHEUS_URL (if you have Prometheus)
# - OPENSHIFT_TOKEN (if you want execution)
# - Or leave blank for demo mode!
```

### 4. Launch the Dashboard

```bash
# Start the Streamlit app
cd streamlit_app
streamlit run app.py
```

**Open your browser to [http://localhost:8501](http://localhost:8501)** 🎉

---

## 💡 How It Works

### 1️⃣ Detection
The platform continuously monitors Prometheus metrics:
- `vllm:gpu_cache_usage_perc` - GPU memory usage
- `vllm:request_success_total` - API success rates
- `trusty-ai:model_drift_score` - Model quality drift

### 2️⃣ Analysis
When a threshold is breached (e.g., GPU cache > 90%):
- **Llama 3.2** analyzes the issue locally
- Generates root cause analysis
- Determines optimal remediation strategy

### 3️⃣ Remediation
The AI creates an **Ansible playbook** with:
- Vertical Pod Autoscaler updates
- Cache clearing commands
- Model fallback strategies
- Rollback procedures

### 4️⃣ Execution
One-click deployment via OpenShift API:
- Creates Kubernetes Job
- Runs Ansible playbook
- Monitors execution
- Provides rollback option

---

## 📊 Dashboard Features

### Agentic Fix Tab
- **Issue Detection**: Real-time display of infrastructure problems
- **AI Reasoning**: Transparent explanation of what's wrong and why
- **Generated Playbooks**: View Ansible YAML before execution
- **One-Click Remediation**: Execute fixes with a button
- **Rollback Plans**: Undo changes if needed

### RAG Status Tab
- **Vector Database**: Monitor embedding health
- **Retrieval System**: Query performance metrics
- **LLM Status**: Model availability and response times
- **Knowledge Base**: Document counts and freshness

### Overview Tab (System Health)
- **30-Day Historical Data**: GPU, latency, success rates
- **Interactive Charts**: Plotly visualizations
- **Live Metrics**: Real-time system status
- **Anomaly Highlighting**: Visual alerts for issues

---

## 🎯 Use Cases

### 1. vLLM GPU Management
**Problem**: GPU cache fills up, causing OOM crashes

**Solution**: AI detects high cache usage and generates a playbook to clear the vLLM prefix cache or scale the pod vertically.

### 2. TrustyAI Drift Detection
**Problem**: Model predictions degrade over time

**Solution**: AI detects drift and creates a playbook to roll back to the last validated stable model version.

### 3. Request Failure Remediation
**Problem**: Success rate drops below SLA

**Solution**: AI scales replicas and clears stuck requests to restore service health.

---

## 🛠️ Development

### Project Structure

```
ai-observability-platform/
├── streamlit_app/                  # Interactive dashboard
│   ├── app.py                      # Main Streamlit UI
│   └── requirements.txt            # UI dependencies
├── template_mcp_server/            # Backend server
│   └── src/
│       ├── observability/          # Core logic (YOUR INNOVATION)
│       │   ├── remediation_agent.py   # AI agent + Prometheus
│       │   ├── openshift_executor.py  # Kubernetes integration
│       │   ├── ai_engine.py           # Anomaly detection
│       │   └── models.py              # Data models
│       ├── api.py                  # FastAPI app
│       ├── mcp.py                  # MCP tool system
│       └── tools/
│           └── observability_tools.py  # 9 MCP tools
├── deployment/                     # OpenShift YAML
├── examples/                       # Demo scripts
└── docs/                          # Documentation
```

### Run Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run test suite
pytest

# With coverage
pytest --cov=template_mcp_server
```

### Code Quality

```bash
# Format code
ruff format .

# Lint
ruff check . --fix

# Type checking
mypy template_mcp_server/
```

---

## 🚢 Deployment

### Docker/Podman

```bash
# Build image
podman build -t ai-observability-platform .

# Run container
podman run -p 8501:8501 \
  -e PROMETHEUS_URL=http://prometheus:9090 \
  ai-observability-platform
```

### OpenShift

```bash
# Deploy to OpenShift
oc apply -f deployment/openshift/

# Or use Makefile
make deploy openshift NAMESPACE=observability
```

See [deployment/openshift/README.md](deployment/openshift/README.md) for detailed instructions.

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [AGENTIC_REMEDIATION_README.md](docs/AGENTIC_REMEDIATION_README.md) | Technical deep dive |
| [HOW_I_USED_TEMPLATES.md](docs/HOW_I_USED_TEMPLATES.md) | Architecture decisions |
| [WHY_LLAMA_3.2.md](docs/WHY_LLAMA_3.2.md) | AI model choice rationale |
| [DEMO_PREP_GUIDE.md](docs/DEMO_PREP_GUIDE.md) | Presentation guide |

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Quick Contribution Guide

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest`)
5. Commit (`git commit -m 'feat: add amazing feature'`)
6. Push (`git push origin feature/amazing-feature`)
7. Open a Pull Request

---

## 🔒 Security & Privacy

- ✅ **Local AI**: Llama 3.2 runs on-premise via Ollama
- ✅ **No External APIs**: All inference happens locally
- ✅ **RBAC**: Kubernetes Role-Based Access Control
- ✅ **Secret Management**: Kubernetes secrets for credentials
- ✅ **Audit Logs**: Comprehensive structured logging

**Perfect for enterprise environments with strict data privacy requirements!**

---

## 📈 Performance

- **Anomaly Detection**: < 100ms response time
- **AI Playbook Generation**: 2-5 seconds (local Llama 3.2)
- **Dashboard Load**: < 1 second for 30 days of data
- **Concurrent Monitoring**: 100+ metrics simultaneously

---

## 🏆 Acknowledgments

- **Built on**: [Red Hat MCP Server Template](https://github.com/redhat-data-and-ai/template-mcp-server)
- **AI Model**: [Meta's Llama 3.2](https://ollama.com/library/llama3.2)
- **Inspired by**: Red Hat Hackathon 2024

---

## 📜 License

Apache License 2.0 - see [LICENSE](LICENSE) for details.

---

## 🚀 Roadmap

- [ ] Multi-cluster support
- [ ] Custom metric definitions
- [ ] Slack/Teams notifications
- [ ] Fine-tuned Llama models
- [ ] Predictive alerting (ML-based)
- [ ] Integration with Grafana
- [ ] Custom playbook templates
- [ ] Historical incident analysis

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/ai-observability-platform/issues)
- **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/ai-observability-platform/discussions)
- **Documentation**: [Full Docs](docs/)

---

## ⭐ Star This Repo!

If you find this project useful, please consider giving it a star! It helps others discover this work.

---

**Built with ❤️ using Red Hat technologies, open-source AI, and a passion for reliable infrastructure.**
