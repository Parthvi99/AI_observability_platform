# 🤖 AI-Powered Agentic Remediation System

## Overview

An intelligent remediation system that monitors vLLM and TrustyAI metrics via Prometheus, uses **Llama 3.2** to generate context-aware Ansible playbooks, and executes them on **OpenShift** for automated infrastructure recovery.

Built for the **Red Hat Hackathon** using production-ready technologies.

## 🎯 Features

### 1. Intelligent Monitoring
- **vLLM Metrics**:
  - `vllm:gpu_cache_usage_perc` - GPU memory cache utilization
  - `vllm:request_success_total` - Request success rates
  - `vllm:request_latency` - Request latency tracking

- **TrustyAI Integration**:
  - `trustyai:model_drift_score` - Model drift detection
  - Automatic fallback to validated stable versions

### 2. AI-Powered Remediation
- **Local Llama 3.2 Model**: Generates intelligent Ansible playbooks
- **Context-Aware**: Understands issue type, severity, and affected resources
- **Production-Ready**: Includes rollback plans and impact assessments

### 3. Automated Execution
- **OpenShift Integration**: Executes playbooks via Kubernetes Jobs
- **RBAC Support**: Proper service accounts and permissions
- **Job Tracking**: Monitor execution status and logs in real-time

### 4. Red Hat Styled UI
- **Streamlit Dashboard**: Professional Red Hat design system
- **Agentic Fix Tab**: Dedicated interface for remediation
- **Real-time Monitoring**: Live issue detection and status updates

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Prometheus Server                       │
│  (vLLM + TrustyAI Metrics)                              │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│            Remediation Agent (Python)                    │
│  • PrometheusMonitor: Query & detect issues             │
│  • LlamaRemediationGenerator: AI playbook generation    │
└───────────────────┬─────────────────────────────────────┘
                    │
        ┌───────────┴────────────┐
        │                        │
        ▼                        ▼
┌──────────────┐        ┌──────────────┐
│  Llama 3.2   │        │  Streamlit   │
│   (Ollama)   │        │  Dashboard   │
│              │        │              │
│ Generate     │        │ Agentic Fix  │
│ Playbooks    │        │     Tab      │
└──────┬───────┘        └──────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│           OpenShift Executor (Python)                    │
│  • Create Kubernetes Jobs                               │
│  • Execute Ansible playbooks                            │
│  • Track status & collect logs                          │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│               OpenShift Cluster                          │
│  • Ansible Runner Jobs                                  │
│  • VPA Updates                                          │
│  • vLLM Cache Management                                │
│  • Model Serving Updates                                │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

1. **Prometheus** with vLLM and TrustyAI exporters
2. **Ollama** with Llama 3.2 model
3. **OpenShift** cluster access with admin permissions
4. **Python 3.12+**

### Installation

```bash
# 1. Install Python dependencies
cd /Users/parthvi/template-mcp-server
uv venv && source .venv/bin/activate
uv pip install -e .

# 2. Install Streamlit app dependencies
cd streamlit_app
pip install -r requirements.txt

# 3. Install Ollama and pull Llama 3.2
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.2

# 4. Set up OpenShift RBAC
kubectl apply -f rbac_setup.yaml
```

### Configuration

Create `.env` file:

```bash
# Prometheus
PROMETHEUS_URL=http://prometheus-server:9090

# Llama Model
LLAMA_ENDPOINT=http://localhost:11434

# OpenShift
OPENSHIFT_NAMESPACE=ai-observability
USE_IN_CLUSTER_CONFIG=false

# Thresholds
GPU_CACHE_THRESHOLD=90
DRIFT_SCORE_THRESHOLD=0.3
REQUEST_FAILURE_THRESHOLD=0.05
```

### Run the Dashboard

```bash
streamlit run streamlit_app/app.py
```

Access at: **http://localhost:8501**

## 📊 Usage

### 1. Scan for Issues

Click **"🔍 Scan Infrastructure"** in the Agentic Fix tab to:
- Query Prometheus for current metrics
- Detect threshold breaches
- Check TrustyAI drift scores
- Generate AI remediation plans

### 2. Review AI Analysis

For each detected issue, you'll see:
- **Issue Card** (Red): Current metric values and severity
- **AI Reasoning** (Orange): Llama 3.2's analysis and approach
- **Generated Playbook**: Complete Ansible YAML
- **Impact Assessment**: Expected effects and risks
- **Rollback Plan**: How to undo changes

### 3. Execute Remediation

Three execution options:
- **▶️ Run Remediation**: Execute on OpenShift cluster
- **🧪 Dry Run**: Validate without execution
- **📊 Check Status**: Monitor job progress

### 4. Monitor Execution

- Real-time status updates
- Live log streaming
- Success/failure notifications

## 🔧 Remediation Types

### 1. GPU Cache High (>90%)

**AI-Generated Actions:**
- Clear vLLM prefix cache
- If >95%, trigger Vertical Pod Autoscaler
- Increase GPU memory allocation
- Restart pods if needed

**Example Playbook:**
```yaml
---
- name: Clear vLLM GPU Cache Emergency
  hosts: localhost
  tasks:
    - name: Clear prefix cache via API
      uri:
        url: "http://{{ vllm_service }}:8000/clear_cache"
        method: POST
      
    - name: Update VPA for GPU memory
      kubernetes.core.k8s:
        state: present
        definition:
          apiVersion: autoscaling.k8s.io/v1
          kind: VerticalPodAutoscaler
          spec:
            targetRef:
              name: vllm-deployment
            updatePolicy:
              updateMode: "Auto"
            resourcePolicy:
              containerPolicies:
                - containerName: vllm
                  minAllowed:
                    nvidia.com/gpu: 2
```

### 2. TrustyAI Drift Detected (>0.3)

**AI-Generated Actions:**
- Identify stable model version
- Update InferenceService configuration
- Preserve current model as backup
- Validate fallback health

**Example Playbook:**
```yaml
---
- name: Fallback to Validated Stable Model
  hosts: localhost
  tasks:
    - name: Backup current model config
      kubernetes.core.k8s_info:
        kind: InferenceService
        name: vllm-model
      register: current_model
      
    - name: Update to stable version
      kubernetes.core.k8s:
        state: present
        definition:
          apiVersion: serving.kserve.io/v1beta1
          kind: InferenceService
          metadata:
            name: vllm-model
          spec:
            predictor:
              model:
                storageUri: "s3://models/stable-v2.1"
                
    - name: Wait for model load
      kubernetes.core.k8s_info:
        kind: Pod
        label_selectors:
          - serving.kserve.io/inferenceservice=vllm-model
      register: pods
      until: pods.resources[0].status.phase == "Running"
      retries: 10
      delay: 30
```

### 3. Request Failure Spike (>5%)

**AI-Generated Actions:**
- Gracefully restart affected pods
- Scale up replicas for load distribution
- Clear stuck requests
- Verify health checks

## 🔐 OpenShift RBAC Setup

Deploy the service account and permissions:

```bash
kubectl apply -f - <<EOF
apiVersion: v1
kind: ServiceAccount
metadata:
  name: remediation-runner
  namespace: ai-observability

---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: remediation-runner-role
  namespace: ai-observability
rules:
  - apiGroups: [""]
    resources: ["pods", "pods/exec", "pods/log"]
    verbs: ["get", "list", "create", "delete"]
  - apiGroups: ["apps"]
    resources: ["deployments", "statefulsets"]
    verbs: ["get", "list", "patch", "update"]
  - apiGroups: ["serving.kserve.io"]
    resources: ["inferenceservices"]
    verbs: ["get", "list", "patch", "update"]
  - apiGroups: ["autoscaling.k8s.io"]
    resources: ["verticalpodautoscalers"]
    verbs: ["get", "list", "create", "patch", "update"]

---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: remediation-runner-binding
  namespace: ai-observability
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: remediation-runner-role
subjects:
  - kind: ServiceAccount
    name: remediation-runner
    namespace: ai-observability
EOF
```

## 🧪 Testing

### 1. Test with Mock Metrics

```bash
# Simulate high GPU cache
curl -X POST http://localhost:9090/api/v1/admin/tsdb/delete_series \
  -d 'match[]=vllm:gpu_cache_usage_perc{job="vllm"}'

# Push test metric
echo 'vllm:gpu_cache_usage_perc{job="vllm",pod="vllm-0"} 92' | \
  curl --data-binary @- http://localhost:9091/metrics/job/vllm
```

### 2. Test Llama Generation

```bash
# Test Llama endpoint
curl http://localhost:11434/api/generate -d '{
  "model": "llama3.2",
  "prompt": "Generate an Ansible playbook to clear vLLM cache",
  "stream": false
}'
```

### 3. Test OpenShift Executor

```python
import asyncio
from template_mcp_server.src.observability.remediation_agent import *
from template_mcp_server.src.observability.openshift_executor import *

# Create test issue
issue = DetectedIssue(
    issue_type=IssueType.GPU_CACHE_HIGH,
    severity=Severity.HIGH,
    metric_name="vllm:gpu_cache_usage_perc",
    current_value=92.0,
    threshold=90.0,
    timestamp=datetime.utcnow(),
    description="GPU cache at 92%",
    additional_context={"pod": "vllm-0", "namespace": "ai-observability"}
)

# Generate remediation
generator = LlamaRemediationGenerator()
plan = asyncio.run(generator.generate_remediation(issue))

# Execute (dry run)
executor = OpenShiftExecutor()
result = asyncio.run(executor.execute_remediation(plan, dry_run=True))
print(result.to_dict())
```

## 📈 Monitoring & Observability

### Grafana Dashboard

Import the included Grafana dashboard for:
- GPU cache usage trends
- Request success/failure rates
- TrustyAI drift scores
- Remediation execution history

### OpenTelemetry Integration

The agent exports traces for:
- Issue detection latency
- AI generation time
- Playbook execution duration
- Success/failure rates

## 🎨 Red Hat Styling

The UI follows Red Hat's design system:
- **Colors**: Red Hat Red (#EE0000), Orange (#EC7A08), Black (#151515)
- **Fonts**: Red Hat Display (headings), Red Hat Text (body)
- **Components**: Consistent spacing, shadows, and borders
- **Icons**: Material Design with Red Hat brand colors

## 🔍 Troubleshooting

### Issue: Prometheus connection failed

```bash
# Check Prometheus is accessible
curl http://localhost:9090/api/v1/status/config

# Verify vLLM metrics
curl http://localhost:9090/api/v1/query?query=vllm:gpu_cache_usage_perc
```

### Issue: Llama model not responding

```bash
# Check Ollama service
ollama list

# Test model
ollama run llama3.2 "Hello"

# Check logs
journalctl -u ollama -f
```

### Issue: OpenShift job fails

```bash
# Check service account permissions
kubectl auth can-i create jobs --as=system:serviceaccount:ai-observability:remediation-runner

# View job logs
kubectl logs -n ai-observability -l job-name=remediation-*

# Check RBAC
kubectl get rolebindings -n ai-observability
```

## 🏆 Hackathon Demo Script

### 1. Setup (Before Demo)
```bash
# Start services
ollama serve &
streamlit run streamlit_app/app.py &

# Inject test issue
# (simulate high GPU cache)
```

### 2. Demo Flow

**Minute 0-1: Introduction**
- "AI-powered autonomous remediation for vLLM infrastructure"
- "Uses Llama 3.2 to generate intelligent playbooks"

**Minute 1-3: Show Issue Detection**
- Click "Scan Infrastructure"
- Point out: GPU cache at 92%, exceeding 90% threshold
- Highlight TrustyAI drift detection

**Minute 3-5: AI Analysis**
- Show Llama 3.2's reasoning
- Explain the generated Ansible playbook
- Discuss impact and rollback plans

**Minute 5-7: Execute Remediation**
- Click "Run Remediation"
- Show Kubernetes Job creation
- Monitor real-time logs
- Celebrate success! 🎉

**Minute 7-8: Show Results**
- GPU cache back to normal
- Request success rate improved
- System health restored

### 3. Key Points to Emphasize
- **Fully Automated**: No human intervention needed
- **AI-Powered**: Llama 3.2 understands context
- **Production-Ready**: RBAC, rollback plans, monitoring
- **Red Hat Stack**: OpenShift, Ansible, Prometheus

## 📝 License

Apache 2.0 - Built for Red Hat Hackathon

## 🙏 Acknowledgments

- **Red Hat**: OpenShift, Ansible
- **vLLM Team**: High-performance inference
- **TrustyAI**: Model drift detection
- **Ollama**: Local Llama hosting
- **Streamlit**: Rapid UI development

---

**Built with ❤️ for Red Hat Hackathon 2024**
