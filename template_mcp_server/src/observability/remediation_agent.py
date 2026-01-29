"""AI-powered remediation agent for vLLM and model infrastructure.

This module monitors Prometheus metrics for vLLM GPU cache usage, request success rates,
and TrustyAI drift detection. When issues are detected, it uses Llama 3.2 to generate
intelligent Ansible playbooks for automated remediation.
"""

import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional

import requests
from prometheus_api_client import PrometheusConnect

from template_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()


class IssueType(Enum):
    """Types of issues that can be detected."""

    GPU_CACHE_HIGH = "gpu_cache_high"
    REQUEST_LATENCY_SPIKE = "request_latency_spike"
    REQUEST_FAILURE = "request_failure"
    TRUSTYAI_DRIFT = "trustyai_drift"
    COMBINED = "combined"


class Severity(Enum):
    """Issue severity levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class DetectedIssue:
    """Represents a detected infrastructure issue."""

    issue_type: IssueType
    severity: Severity
    metric_name: str
    current_value: float
    threshold: float
    timestamp: datetime
    description: str
    additional_context: Dict = None

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "issue_type": self.issue_type.value,
            "severity": self.severity.value,
            "metric_name": self.metric_name,
            "current_value": self.current_value,
            "threshold": self.threshold,
            "timestamp": self.timestamp.isoformat(),
            "description": self.description,
            "additional_context": self.additional_context or {},
        }


@dataclass
class RemediationPlan:
    """AI-generated remediation plan."""

    issue: DetectedIssue
    reasoning: str
    ansible_playbook: str
    playbook_description: str
    estimated_impact: str
    rollback_plan: str
    generated_at: datetime

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "issue": self.issue.to_dict(),
            "reasoning": self.reasoning,
            "ansible_playbook": self.ansible_playbook,
            "playbook_description": self.playbook_description,
            "estimated_impact": self.estimated_impact,
            "rollback_plan": self.rollback_plan,
            "generated_at": self.generated_at.isoformat(),
        }


class PrometheusMonitor:
    """Monitor Prometheus metrics for vLLM and TrustyAI."""

    def __init__(self, prometheus_url: str = "http://localhost:9090"):
        """Initialize Prometheus monitor.

        Args:
            prometheus_url: URL of Prometheus server
        """
        self.prom = PrometheusConnect(url=prometheus_url, disable_ssl=True)
        self.thresholds = {
            "gpu_cache_usage_perc": 90.0,
            "request_latency_p99": 5.0,  # seconds
            "request_failure_rate": 0.05,  # 5%
            "trustyai_drift_score": 0.3,
        }
        logger.info(f"Prometheus monitor initialized for {prometheus_url}")

    async def check_gpu_cache_usage(self) -> Optional[DetectedIssue]:
        """Check vLLM GPU cache usage.

        Returns:
            DetectedIssue if threshold exceeded, None otherwise
        """
        try:
            query = 'vllm:gpu_cache_usage_perc{job="vllm"}'
            result = self.prom.custom_query(query=query)

            if result:
                current_value = float(result[0]["value"][1])
                threshold = self.thresholds["gpu_cache_usage_perc"]

                if current_value >= threshold:
                    severity = (
                        Severity.CRITICAL
                        if current_value >= 95
                        else Severity.HIGH if current_value >= 92 else Severity.MEDIUM
                    )

                    return DetectedIssue(
                        issue_type=IssueType.GPU_CACHE_HIGH,
                        severity=severity,
                        metric_name="vllm:gpu_cache_usage_perc",
                        current_value=current_value,
                        threshold=threshold,
                        timestamp=datetime.utcnow(),
                        description=f"GPU cache usage at {current_value:.1f}% (threshold: {threshold}%)",
                        additional_context={
                            "pod": result[0].get("metric", {}).get("pod", "unknown"),
                            "namespace": result[0]
                            .get("metric", {})
                            .get("namespace", "unknown"),
                        },
                    )
            return None
        except Exception as e:
            logger.error(f"Error checking GPU cache usage: {e}")
            return None

    async def check_request_success_rate(self) -> Optional[DetectedIssue]:
        """Check vLLM request success rate.

        Returns:
            DetectedIssue if failure rate too high, None otherwise
        """
        try:
            # Calculate failure rate over last 5 minutes
            query = 'rate(vllm:request_success_total{job="vllm"}[5m])'
            success_result = self.prom.custom_query(query=query)

            query_total = 'rate(vllm:request_total{job="vllm"}[5m])'
            total_result = self.prom.custom_query(query=query_total)

            if success_result and total_result:
                success_rate = float(success_result[0]["value"][1])
                total_rate = float(total_result[0]["value"][1])

                if total_rate > 0:
                    failure_rate = 1 - (success_rate / total_rate)
                    threshold = self.thresholds["request_failure_rate"]

                    if failure_rate >= threshold:
                        severity = (
                            Severity.CRITICAL
                            if failure_rate >= 0.1
                            else Severity.HIGH
                            if failure_rate >= 0.08
                            else Severity.MEDIUM
                        )

                        return DetectedIssue(
                            issue_type=IssueType.REQUEST_FAILURE,
                            severity=severity,
                            metric_name="vllm:request_success_total",
                            current_value=failure_rate * 100,
                            threshold=threshold * 100,
                            timestamp=datetime.utcnow(),
                            description=f"Request failure rate at {failure_rate*100:.1f}% (threshold: {threshold*100}%)",
                            additional_context={
                                "success_rate": success_rate,
                                "total_rate": total_rate,
                            },
                        )
            return None
        except Exception as e:
            logger.error(f"Error checking request success rate: {e}")
            return None

    async def check_trustyai_drift(self) -> Optional[DetectedIssue]:
        """Check TrustyAI model drift detection.

        Returns:
            DetectedIssue if drift detected, None otherwise
        """
        try:
            query = 'trustyai:model_drift_score{job="trustyai"}'
            result = self.prom.custom_query(query=query)

            if result:
                drift_score = float(result[0]["value"][1])
                threshold = self.thresholds["trustyai_drift_score"]

                if drift_score >= threshold:
                    severity = (
                        Severity.CRITICAL
                        if drift_score >= 0.7
                        else Severity.HIGH if drift_score >= 0.5 else Severity.MEDIUM
                    )

                    model_version = (
                        result[0].get("metric", {}).get("model_version", "unknown")
                    )

                    return DetectedIssue(
                        issue_type=IssueType.TRUSTYAI_DRIFT,
                        severity=severity,
                        metric_name="trustyai:model_drift_score",
                        current_value=drift_score,
                        threshold=threshold,
                        timestamp=datetime.utcnow(),
                        description=f"Model drift detected: score {drift_score:.2f} (threshold: {threshold})",
                        additional_context={
                            "model_version": model_version,
                            "recommended_action": "fallback_to_stable",
                        },
                    )
            return None
        except Exception as e:
            logger.error(f"Error checking TrustyAI drift: {e}")
            return None

    async def check_all_metrics(self) -> List[DetectedIssue]:
        """Check all monitored metrics.

        Returns:
            List of detected issues
        """
        issues = []

        # Check GPU cache
        gpu_issue = await self.check_gpu_cache_usage()
        if gpu_issue:
            issues.append(gpu_issue)

        # Check request success rate
        request_issue = await self.check_request_success_rate()
        if request_issue:
            issues.append(request_issue)

        # Check TrustyAI drift
        drift_issue = await self.check_trustyai_drift()
        if drift_issue:
            issues.append(drift_issue)

        logger.info(f"Detected {len(issues)} issues")
        return issues


class LlamaRemediationGenerator:
    """Generate remediation playbooks using local Llama 3.2 model."""

    def __init__(self, llama_endpoint: str = "http://localhost:11434"):
        """Initialize Llama generator.

        Args:
            llama_endpoint: URL of local Llama server (Ollama)
        """
        self.endpoint = llama_endpoint
        self.model = "llama3.2"
        logger.info(f"Llama remediation generator initialized: {llama_endpoint}")

    async def generate_remediation(self, issue: DetectedIssue) -> RemediationPlan:
        """Generate AI-powered remediation plan.

        Args:
            issue: The detected issue

        Returns:
            Complete remediation plan with Ansible playbook
        """
        # Build context-aware prompt
        prompt = self._build_prompt(issue)

        # Call Llama model
        try:
            response = requests.post(
                f"{self.endpoint}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=60,
            )
            response.raise_for_status()
            llama_output = response.json()["response"]

            # Parse the AI response
            parsed = self._parse_llama_response(llama_output)

            return RemediationPlan(
                issue=issue,
                reasoning=parsed["reasoning"],
                ansible_playbook=parsed["playbook"],
                playbook_description=parsed["description"],
                estimated_impact=parsed["impact"],
                rollback_plan=parsed["rollback"],
                generated_at=datetime.utcnow(),
            )

        except Exception as e:
            logger.error(f"Error generating remediation with Llama: {e}")
            # Return fallback plan
            return self._generate_fallback_plan(issue)

    def _build_prompt(self, issue: DetectedIssue) -> str:
        """Build contextual prompt for Llama."""
        if issue.issue_type == IssueType.GPU_CACHE_HIGH:
            return f"""You are an expert SRE working with vLLM on OpenShift/Kubernetes.

ISSUE DETECTED:
- Type: GPU Cache Usage High
- Current Value: {issue.current_value:.1f}%
- Threshold: {issue.threshold}%
- Severity: {issue.severity.value}
- Pod: {issue.additional_context.get('pod', 'unknown')}
- Namespace: {issue.additional_context.get('namespace', 'default')}

TASK: Generate a production-ready Ansible playbook that will:
1. Clear the vLLM prefix cache to free GPU memory
2. If usage is >95%, trigger a Vertical Pod Autoscaler update to increase GPU memory
3. Add proper error handling and rollback steps

FORMAT YOUR RESPONSE EXACTLY AS:

REASONING:
[Explain why this remediation approach is appropriate and what it will accomplish]

PLAYBOOK:
```yaml
[Complete Ansible playbook in YAML format]
```

DESCRIPTION:
[Brief description of what the playbook does]

IMPACT:
[Expected impact on system performance and availability]

ROLLBACK:
[How to rollback if something goes wrong]
"""

        elif issue.issue_type == IssueType.TRUSTYAI_DRIFT:
            return f"""You are an expert MLOps engineer working with TrustyAI and model serving.

ISSUE DETECTED:
- Type: Model Drift Detected
- Drift Score: {issue.current_value:.2f}
- Threshold: {issue.threshold}
- Severity: {issue.severity.value}
- Current Model: {issue.additional_context.get('model_version', 'unknown')}

TASK: Generate a production-ready Ansible playbook that will:
1. Switch the model serving to a validated stable version
2. Update the serving runtime configuration
3. Preserve the current model as backup
4. Add health checks to verify the fallback

FORMAT YOUR RESPONSE EXACTLY AS:

REASONING:
[Explain the fallback strategy and why it's necessary]

PLAYBOOK:
```yaml
[Complete Ansible playbook in YAML format]
```

DESCRIPTION:
[Brief description of the fallback procedure]

IMPACT:
[Expected impact on model performance and user experience]

ROLLBACK:
[How to restore the original model if needed]
"""

        elif issue.issue_type == IssueType.REQUEST_FAILURE:
            return f"""You are an expert SRE managing vLLM inference services.

ISSUE DETECTED:
- Type: High Request Failure Rate
- Failure Rate: {issue.current_value:.1f}%
- Threshold: {issue.threshold}%
- Severity: {issue.severity.value}

TASK: Generate a production-ready Ansible playbook that will:
1. Restart the vLLM pods with proper graceful shutdown
2. Scale up replicas if needed for load distribution
3. Clear any stuck requests or cache issues
4. Verify service health after remediation

FORMAT YOUR RESPONSE EXACTLY AS:

REASONING:
[Explain the remediation approach and expected outcomes]

PLAYBOOK:
```yaml
[Complete Ansible playbook in YAML format]
```

DESCRIPTION:
[Brief description of the remediation steps]

IMPACT:
[Expected impact on availability and performance]

ROLLBACK:
[How to rollback changes if needed]
"""

        else:
            return self._build_generic_prompt(issue)

    def _build_generic_prompt(self, issue: DetectedIssue) -> str:
        """Build generic prompt for any issue type."""
        return f"""You are an expert SRE working with Kubernetes/OpenShift infrastructure.

ISSUE DETECTED:
- Type: {issue.issue_type.value}
- Metric: {issue.metric_name}
- Current Value: {issue.current_value}
- Threshold: {issue.threshold}
- Severity: {issue.severity.value}

Generate an appropriate Ansible playbook for remediation.

FORMAT YOUR RESPONSE EXACTLY AS:

REASONING:
[Explain your approach]

PLAYBOOK:
```yaml
[Complete Ansible playbook]
```

DESCRIPTION:
[What the playbook does]

IMPACT:
[Expected impact]

ROLLBACK:
[Rollback procedure]
"""

    def _parse_llama_response(self, response: str) -> Dict[str, str]:
        """Parse structured response from Llama."""
        sections = {
            "reasoning": "",
            "playbook": "",
            "description": "",
            "impact": "",
            "rollback": "",
        }

        # Extract sections
        parts = response.split("REASONING:")
        if len(parts) > 1:
            remaining = parts[1]

            # Extract reasoning
            playbook_split = remaining.split("PLAYBOOK:")
            sections["reasoning"] = playbook_split[0].strip()

            if len(playbook_split) > 1:
                remaining = playbook_split[1]

                # Extract playbook (YAML block)
                if "```yaml" in remaining:
                    yaml_parts = remaining.split("```yaml")
                    if len(yaml_parts) > 1:
                        yaml_end = yaml_parts[1].split("```")
                        sections["playbook"] = yaml_end[0].strip()
                        remaining = yaml_end[1] if len(yaml_end) > 1 else ""

                # Extract description
                desc_split = remaining.split("DESCRIPTION:")
                if len(desc_split) > 1:
                    impact_split = desc_split[1].split("IMPACT:")
                    sections["description"] = impact_split[0].strip()

                    if len(impact_split) > 1:
                        rollback_split = impact_split[1].split("ROLLBACK:")
                        sections["impact"] = rollback_split[0].strip()

                        if len(rollback_split) > 1:
                            sections["rollback"] = rollback_split[1].strip()

        return sections

    def _generate_fallback_plan(self, issue: DetectedIssue) -> RemediationPlan:
        """Generate fallback plan when AI generation fails."""
        if issue.issue_type == IssueType.GPU_CACHE_HIGH:
            playbook = """---
- name: Clear vLLM GPU Cache
  hosts: localhost
  gather_facts: no
  tasks:
    - name: Clear vLLM prefix cache
      kubernetes.core.k8s_exec:
        namespace: "{{ namespace }}"
        pod: "{{ pod_name }}"
        command: curl -X POST http://localhost:8000/clear_cache
      register: cache_clear

    - name: Verify cache cleared
      kubernetes.core.k8s_info:
        kind: Pod
        namespace: "{{ namespace }}"
        name: "{{ pod_name }}"
      register: pod_status
"""
            reasoning = "Clearing the GPU cache will free memory and resolve high usage."

        elif issue.issue_type == IssueType.TRUSTYAI_DRIFT:
            playbook = """---
- name: Fallback to Stable Model
  hosts: localhost
  gather_facts: no
  tasks:
    - name: Update ServingRuntime to stable model
      kubernetes.core.k8s:
        state: present
        definition:
          apiVersion: serving.kserve.io/v1beta1
          kind: InferenceService
          metadata:
            name: vllm-model
            namespace: "{{ namespace }}"
          spec:
            predictor:
              model:
                modelFormat:
                  name: vllm
                storageUri: "s3://models/stable-version"
"""
            reasoning = "Falling back to validated stable model version to ensure quality."

        elif issue.issue_type == IssueType.REQUEST_FAILURE:
            playbook = """---
- name: Remediate vLLM Request Failures
  hosts: localhost
  gather_facts: no
  tasks:
    - name: Scale up vLLM replicas
      kubernetes.core.k8s_scale:
        api_version: apps/v1
        kind: Deployment
        name: vllm-server
        namespace: "{{ namespace }}"
        replicas: 3
        wait: yes
        
    - name: Clear stuck requests
      kubernetes.core.k8s_exec:
        namespace: "{{ namespace }}"
        pod: "{{ pod_name }}"
        command: curl -X POST http://localhost:8000/clear_queue
        
    - name: Rolling restart of pods
      kubernetes.core.k8s:
        state: present
        kind: Deployment
        name: vllm-server
        namespace: "{{ namespace }}"
        definition:
          spec:
            template:
              metadata:
                annotations:
                  kubectl.kubernetes.io/restartedAt: "{{ ansible_date_time.iso8601 }}"
"""
            reasoning = "Scaling up and clearing stuck requests to improve success rate."

        else:
            playbook = "# Fallback playbook generation failed"
            reasoning = "Could not generate specific remediation plan"

        return RemediationPlan(
            issue=issue,
            reasoning=reasoning,
            ansible_playbook=playbook,
            playbook_description="Fallback remediation plan",
            estimated_impact="Minimal service disruption expected",
            rollback_plan="Revert configuration changes if needed",
            generated_at=datetime.utcnow(),
        )


class RemediationAgent:
    """Main remediation agent coordinating monitoring and remediation."""

    def __init__(
        self,
        prometheus_url: str = "http://localhost:9090",
        llama_endpoint: str = "http://localhost:11434",
    ):
        """Initialize remediation agent.

        Args:
            prometheus_url: Prometheus server URL
            llama_endpoint: Llama model endpoint
        """
        self.monitor = PrometheusMonitor(prometheus_url)
        self.generator = LlamaRemediationGenerator(llama_endpoint)
        self.remediation_history: List[RemediationPlan] = []
        logger.info("Remediation agent initialized")

    async def scan_and_generate(self) -> List[RemediationPlan]:
        """Scan for issues and generate remediation plans.

        Returns:
            List of remediation plans for detected issues
        """
        # Check all metrics
        issues = await self.monitor.check_all_metrics()

        if not issues:
            logger.info("No issues detected")
            return []

        # Generate remediation plans
        plans = []
        for issue in issues:
            logger.info(f"Generating remediation for: {issue.description}")
            plan = await self.generator.generate_remediation(issue)
            plans.append(plan)
            self.remediation_history.append(plan)

        return plans

    def get_remediation_history(self, limit: int = 10) -> List[RemediationPlan]:
        """Get recent remediation history.

        Args:
            limit: Maximum number of records to return

        Returns:
            Recent remediation plans
        """
        return self.remediation_history[-limit:]
