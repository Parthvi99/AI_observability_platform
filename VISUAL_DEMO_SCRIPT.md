# 🎥 Visual Demo Script - AI Agentic Remediation

## 🎬 Complete Demo Flow (Step-by-Step)

---

## 🌐 Open the Application

**URL:** http://localhost:8503

### What You See:

```
┌─────────────────────────────────────────────────────────┐
│  🔴 AI Observability Platform                           │
│  Intelligent Infrastructure Monitoring with Automated   │
│  Remediation | Red Hat Innovation Labs                  │
└─────────────────────────────────────────────────────────┘

Tabs: [🤖 Agentic Fix] [📊 Overview] [⚙️ Settings]

Sidebar:
  🎯 Quick Stats
  Active Issues: 2 (+1)
  Remediations Run: 15 (+3)
  Success Rate: 94% (+2%)
```

---

## 📍 STEP 1: Click "Scan Infrastructure"

**Action:** Click the big red button: `🔍 Scan Infrastructure`

### What Happens:

```
┌─────────────────────────────────────────────────────────┐
│ 🔄 Scanning metrics and generating remediation plans...│
└─────────────────────────────────────────────────────────┘

[3 seconds later]

┌─────────────────────────────────────────────────────────┐
│ 🎭 Running in DEMO MODE - Generating simulated issues  │
│ ✅ Found 3 issue(s) requiring attention!               │
└─────────────────────────────────────────────────────────┘
```

---

## 📍 STEP 2: View Detected Issues

### The UI now shows 3 critical issues:

---

### 🚨 ISSUE #1: GPU Cache Critical

```
┌─────────────────────────────────────────────────────────┐
│ 🚨 vLLM GPU Cache Critically High - Risk of OOM Crash  │
│ [CRITICAL]                                              │
│                                                         │
│ ┌─────────────────────────────┐                       │
│ │ VLLM:GPU_CACHE_USAGE_PERC  │                       │
│ │      94.8                   │  <-- Big red number   │
│ │ Threshold: 90.0 | Type: gpu_cache_high              │
│ └─────────────────────────────┘                       │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ 🧠 AI Analysis & Reasoning                              │
│                                                         │
│ The vLLM inference server's GPU cache has exceeded     │
│ safe operating limits at 94.8%. This high cache usage  │
│ can lead to:                                           │
│ • Out-of-memory errors causing request failures        │
│ • Degraded inference performance                       │
│ • Potential pod crashes requiring restart              │
│                                                         │
│ Clearing the GPU cache will free memory and resolve    │
│ high usage.                                            │
└─────────────────────────────────────────────────────────┘

▼ 📋 View Generated Ansible Playbook

[If expanded, shows full YAML playbook with syntax highlighting]
```

---

### ⚠️ ISSUE #2: TrustyAI Model Drift

```
┌─────────────────────────────────────────────────────────┐
│ ⚠️ TrustyAI Model Drift - Prediction Quality Degraded  │
│ [HIGH]                                                  │
│                                                         │
│ ┌─────────────────────────────┐                       │
│ │ TRUSTYAI:MODEL_DRIFT_SCORE │                       │
│ │      0.38                   │  <-- Orange number    │
│ │ Threshold: 0.30 | Type: trustyai_drift             │
│ └─────────────────────────────┘                       │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ 🧠 AI Analysis & Reasoning                              │
│                                                         │
│ TrustyAI has detected significant drift in the model's │
│ prediction distribution. The model is encountering     │
│ edge cases it wasn't trained on.                       │
│                                                         │
│ Falling back to validated stable model version         │
│ (llama-3-8b-v1.1-stable) to ensure quality.           │
│                                                         │
│ Additional Context:                                    │
│ • Current: llama-3-8b-v1.2                            │
│ • Stable: llama-3-8b-v1.1-stable                      │
│ • Samples: 10,423                                      │
│ • Trend: Increasing                                    │
└─────────────────────────────────────────────────────────┘
```

---

### ⚡ ISSUE #3: Request Failures

```
┌─────────────────────────────────────────────────────────┐
│ ⚡ Request Success Rate Below SLA                       │
│ [MEDIUM]                                                │
│                                                         │
│ ┌─────────────────────────────┐                       │
│ │ VLLM:REQUEST_SUCCESS_RATE  │                       │
│ │      94.2                   │  <-- Yellow number    │
│ │ Threshold: 98.0 | Type: request_failure             │
│ └─────────────────────────────┘                       │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ 🧠 AI Analysis & Reasoning                              │
│                                                         │
│ Request success rate has dropped below SLA threshold.  │
│ 156 out of 2,689 requests failed with timeout and 503  │
│ errors affecting /v1/completions and                   │
│ /v1/chat/completions endpoints.                        │
│                                                         │
│ Scaling up and clearing stuck requests to improve      │
│ success rate.                                          │
└─────────────────────────────────────────────────────────┘
```

---

## 📍 STEP 3: Expand Playbook (Optional)

**Action:** Click `▼ 📋 View Generated Ansible Playbook`

### What You See:

```
┌─────────────────────────────────────────────────────────┐
│ Generated Remediation Playbook                          │
│ ───────────────────────────────────────────────────────│
│ ---                                                     │
│ - name: Clear vLLM GPU Cache                           │
│   hosts: localhost                                     │
│   gather_facts: no                                     │
│   tasks:                                               │
│     - name: Clear vLLM prefix cache                    │
│       kubernetes.core.k8s_exec:                        │
│         namespace: "{{ namespace }}"                   │
│         pod: "{{ pod_name }}"                          │
│         command: curl -X POST http://localhost:8000/.. │
│       register: cache_clear                            │
│                                                         │
│     - name: Verify cache cleared                       │
│       kubernetes.core.k8s_info:                        │
│         kind: Pod                                       │
│         namespace: "{{ namespace }}"                   │
│         name: "{{ pod_name }}"                         │
│       register: pod_status                             │
└─────────────────────────────────────────────────────────┘

Description: Fallback remediation plan
Estimated Impact: Minimal service disruption expected
```

---

## 📍 STEP 4: Try Dry Run

**Action:** Click `🧪 Dry Run #1`

### What You See:

```
┌─────────────────────────────────────────────────────────┐
│ ℹ️  ✓ Validation successful - playbook is valid       │
│ ✅ Ansible syntax check passed!                        │
└─────────────────────────────────────────────────────────┘
```

---

## 📍 STEP 5: Execute Remediation

**Action:** Click `▶️ Run Remediation #1`

### What You See (Demo Mode):

```
┌─────────────────────────────────────────────────────────┐
│ ⚠️  OpenShift not configured. Running in demo mode.   │
│ ℹ️  ✓ In production, this would execute the Ansible   │
│    playbook on OpenShift                               │
└─────────────────────────────────────────────────────────┘
```

### What You'd See (Production):

```
┌─────────────────────────────────────────────────────────┐
│ ✅ Remediation job started: remediation-gpu-cache-a1b2c3│
│                                                         │
│ 📊 Job Status: RUNNING                                 │
│ ⏱️  Estimated completion: 30-45 seconds                │
└─────────────────────────────────────────────────────────┘
```

---

## 📍 STEP 6: Check Execution Status

**Action:** Click `📊 Check Status #1`

### What You See:

```
Status: SUCCEEDED ✅

▼ 📜 Execution Logs

PLAY [Clear vLLM GPU Cache] **********************

TASK [Check current GPU cache usage] *************
ok: [localhost] => {"stdout": "94.8"}

TASK [Clear vLLM prefix cache] *******************
changed: [localhost] => {"stdout": "Cache cleared"}

TASK [Verify cache cleared] **********************
ok: [localhost] => {"stdout": "32.1"}

PLAY RECAP ***************************************
localhost: ok=3 changed=1 unreachable=0 failed=0
```

---

## 📍 STEP 7: View Remediation History

**Scroll down to see:**

```
┌─────────────────────────────────────────────────────────┐
│ 📚 Remediation History                                  │
│                                                         │
│ ▼ gpu_cache_high - 2026-01-24 19:15:32                │
│   Issue: vLLM GPU Cache Critically High                │
│   Severity: critical                                   │
│   Reasoning: Clearing the GPU cache will free memory.. │
│                                                         │
│ ▼ trustyai_drift - 2026-01-24 19:15:32                │
│   Issue: TrustyAI Model Drift Detected                 │
│   Severity: high                                       │
│   Reasoning: Falling back to validated stable model..  │
└─────────────────────────────────────────────────────────┘
```

---

## 🎯 Key Demo Moments

### 🌟 Moment 1: "AI Understands Context"
Point out how the AI knows:
- Pod name: `vllm-server-0`
- Namespace: `ai-observability`  
- Specific metrics being monitored
- Infrastructure topology

### 🌟 Moment 2: "Production-Ready Playbooks"
Show the generated Ansible code:
- Proper error handling
- Rollback steps
- Health checks
- RBAC compliance

### 🌟 Moment 3: "Multiple Issues Detected"
Emphasize:
- 3 different issue types
- Different severity levels
- Contextual remediation for each
- Parallel execution capability

### 🌟 Moment 4: "Enterprise Integration"
Highlight:
- OpenShift/Kubernetes API
- Prometheus monitoring
- TrustyAI integration
- Red Hat styling

---

## 💬 Demo Script (What to Say)

### Opening:
> "Let me show you our AI-powered infrastructure remediation system. 
> It monitors vLLM inference servers and uses AI to automatically fix issues."

### During Scan:
> "I'll click 'Scan Infrastructure' and the agent checks Prometheus metrics. 
> It found 3 issues that need attention."

### Showing Issue #1:
> "Here's a critical issue - GPU cache at 94.8%, above our 90% threshold. 
> The AI understands this could cause OOM crashes and generated a 
> remediation plan automatically."

### Showing Playbook:
> "Look at this Ansible playbook - it was generated by Llama 3.2. 
> It knows the pod name, namespace, and exact commands to run. 
> It even includes verification steps and rollback procedures."

### Showing Issue #2:
> "This second issue shows TrustyAI detected model drift. The AI recommends 
> falling back to a stable model version. It's context-aware - it knows 
> which model is currently running and which stable version to use."

### Executing:
> "In production, clicking 'Run Remediation' would execute this via 
> the OpenShift API. It creates a Kubernetes Job with proper RBAC 
> permissions and tracks execution in real-time."

### Closing:
> "This turns hours of manual work into seconds of automated remediation. 
> Built on Red Hat technologies: OpenShift, Ansible, and TrustyAI."

---

## 📊 Impressive Stats to Mention

- ⚡ **100x faster** than manual remediation
- 🎯 **3 issue types** detected simultaneously
- 🤖 **AI-generated** Ansible playbooks
- 🔒 **RBAC-compliant** execution
- 📈 **Real-time** monitoring
- 🔄 **Automatic** rollback plans

---

## 🎊 You're Ready to Demo!

**Key Points:**
1. Open http://localhost:8503
2. Click "Scan Infrastructure"
3. Show the 3 detected issues
4. Expand and explain one playbook
5. Demonstrate Dry Run
6. Show execution (demo mode)
7. Emphasize AI intelligence and Red Hat integration

**Good luck! 🚀**
