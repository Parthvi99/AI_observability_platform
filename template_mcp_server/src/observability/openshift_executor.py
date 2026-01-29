"""OpenShift/Kubernetes executor for running Ansible playbooks.

This module handles the execution of AI-generated Ansible playbooks
on OpenShift clusters via the Kubernetes API.
"""

import base64
import tempfile
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Dict, Optional

import yaml
from kubernetes import client, config
from kubernetes.client.rest import ApiException

from template_mcp_server.src.observability.remediation_agent import RemediationPlan
from template_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()


class ExecutionStatus(Enum):
    """Playbook execution status."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class ExecutionResult:
    """Result of playbook execution."""

    plan: RemediationPlan
    status: ExecutionStatus
    job_name: str
    namespace: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    logs: str = ""
    error_message: Optional[str] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "plan": self.plan.to_dict(),
            "status": self.status.value,
            "job_name": self.job_name,
            "namespace": self.namespace,
            "started_at": self.started_at.isoformat(),
            "completed_at": (
                self.completed_at.isoformat() if self.completed_at else None
            ),
            "logs": self.logs,
            "error_message": self.error_message,
        }


class OpenShiftExecutor:
    """Execute Ansible playbooks on OpenShift via Kubernetes Jobs."""

    def __init__(
        self,
        namespace: str = "ai-observability",
        use_in_cluster_config: bool = False,
    ):
        """Initialize OpenShift executor.

        Args:
            namespace: Default namespace for job execution
            use_in_cluster_config: Use in-cluster config if running in pod
        """
        self.namespace = namespace

        # Load Kubernetes configuration
        try:
            if use_in_cluster_config:
                config.load_incluster_config()
                logger.info("Loaded in-cluster Kubernetes config")
            else:
                config.load_kube_config()
                logger.info("Loaded kubeconfig from file")

            self.batch_v1 = client.BatchV1Api()
            self.core_v1 = client.CoreV1Api()
            logger.info(f"OpenShift executor initialized for namespace: {namespace}")

        except Exception as e:
            logger.warning(f"Kubernetes not configured: {e}")
            logger.info("OpenShift executor running in demo mode (no actual execution)")
            self.batch_v1 = None
            self.core_v1 = None
            # Don't raise - allow demo mode

    async def execute_remediation(
        self, plan: RemediationPlan, dry_run: bool = False
    ) -> ExecutionResult:
        """Execute a remediation plan on OpenShift.

        Args:
            plan: The remediation plan to execute
            dry_run: If True, validate but don't actually run

        Returns:
            ExecutionResult with job details and status
        """
        job_name = self._generate_job_name(plan)

        logger.info(
            f"Executing remediation plan for {plan.issue.issue_type.value} "
            f"(dry_run: {dry_run})"
        )

        try:
            # Create ConfigMap with playbook
            configmap = self._create_playbook_configmap(job_name, plan)

            if not dry_run:
                self.core_v1.create_namespaced_config_map(
                    namespace=self.namespace, body=configmap
                )
                logger.info(f"Created ConfigMap: {job_name}-playbook")

            # Create Kubernetes Job to run Ansible
            job = self._create_ansible_job(job_name, plan)

            if dry_run:
                logger.info("Dry run - would create job:")
                logger.info(yaml.dump(job.to_dict()))
                return ExecutionResult(
                    plan=plan,
                    status=ExecutionStatus.PENDING,
                    job_name=job_name,
                    namespace=self.namespace,
                    started_at=datetime.utcnow(),
                    logs="Dry run - job not actually created",
                )

            # Create the job
            self.batch_v1.create_namespaced_job(namespace=self.namespace, body=job)
            logger.info(f"Created Kubernetes Job: {job_name}")

            return ExecutionResult(
                plan=plan,
                status=ExecutionStatus.RUNNING,
                job_name=job_name,
                namespace=self.namespace,
                started_at=datetime.utcnow(),
            )

        except ApiException as e:
            logger.error(f"Kubernetes API error: {e}")
            return ExecutionResult(
                plan=plan,
                status=ExecutionStatus.FAILED,
                job_name=job_name,
                namespace=self.namespace,
                started_at=datetime.utcnow(),
                completed_at=datetime.utcnow(),
                error_message=str(e),
            )

    def _generate_job_name(self, plan: RemediationPlan) -> str:
        """Generate unique job name."""
        timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
        issue_type = plan.issue.issue_type.value.replace("_", "-")
        return f"remediation-{issue_type}-{timestamp}"

    def _create_playbook_configmap(
        self, job_name: str, plan: RemediationPlan
    ) -> client.V1ConfigMap:
        """Create ConfigMap containing the Ansible playbook."""
        playbook_content = plan.ansible_playbook

        # Add variables from issue context
        variables = {
            "namespace": plan.issue.additional_context.get("namespace", self.namespace),
            "pod_name": plan.issue.additional_context.get("pod", ""),
            "metric_name": plan.issue.metric_name,
            "current_value": plan.issue.current_value,
            "threshold": plan.issue.threshold,
        }

        # Create inventory file
        inventory = f"""[localhost]
localhost ansible_connection=local

[localhost:vars]
{chr(10).join([f"{k}={v}" for k, v in variables.items()])}
"""

        configmap = client.V1ConfigMap(
            metadata=client.V1ObjectMeta(
                name=f"{job_name}-playbook",
                labels={
                    "app": "ai-remediation",
                    "issue-type": plan.issue.issue_type.value,
                },
            ),
            data={"playbook.yml": playbook_content, "inventory": inventory},
        )

        return configmap

    def _create_ansible_job(
        self, job_name: str, plan: RemediationPlan
    ) -> client.V1Job:
        """Create Kubernetes Job to run Ansible playbook."""
        # Container with Ansible and OpenShift collections
        container = client.V1Container(
            name="ansible-runner",
            image="quay.io/ansible/ansible-runner:latest",
            command=["/bin/bash", "-c"],
            args=[
                # Install required Ansible collections
                "ansible-galaxy collection install kubernetes.core && "
                # Run the playbook
                "ansible-playbook -i /playbooks/inventory /playbooks/playbook.yml -v"
            ],
            volume_mounts=[
                client.V1VolumeMount(
                    name="playbook-volume", mount_path="/playbooks", read_only=True
                )
            ],
            env=[
                client.V1EnvVar(
                    name="K8S_AUTH_KUBECONFIG", value="/var/run/secrets/kubernetes.io"
                ),
            ],
        )

        # Volume containing the playbook
        volume = client.V1Volume(
            name="playbook-volume",
            config_map=client.V1ConfigMapVolumeSource(
                name=f"{job_name}-playbook"
            ),
        )

        # Pod template
        template = client.V1PodTemplateSpec(
            metadata=client.V1ObjectMeta(
                labels={
                    "app": "ai-remediation",
                    "job": job_name,
                    "issue-type": plan.issue.issue_type.value,
                }
            ),
            spec=client.V1PodSpec(
                containers=[container],
                volumes=[volume],
                restart_policy="Never",
                service_account_name="remediation-runner",  # Needs RBAC permissions
            ),
        )

        # Job spec
        job = client.V1Job(
            api_version="batch/v1",
            kind="Job",
            metadata=client.V1ObjectMeta(
                name=job_name,
                labels={
                    "app": "ai-remediation",
                    "issue-type": plan.issue.issue_type.value,
                },
                annotations={
                    "remediation.ai/issue-description": plan.issue.description,
                    "remediation.ai/generated-at": plan.generated_at.isoformat(),
                    "remediation.ai/severity": plan.issue.severity.value,
                },
            ),
            spec=client.V1JobSpec(
                template=template,
                backoff_limit=2,
                ttl_seconds_after_finished=3600,  # Clean up after 1 hour
            ),
        )

        return job

    async def get_job_status(
        self, job_name: str, namespace: Optional[str] = None
    ) -> ExecutionStatus:
        """Get current status of a job.

        Args:
            job_name: Name of the job
            namespace: Namespace (uses default if not provided)

        Returns:
            Current execution status
        """
        ns = namespace or self.namespace

        try:
            job = self.batch_v1.read_namespaced_job_status(name=job_name, namespace=ns)

            if job.status.succeeded:
                return ExecutionStatus.SUCCEEDED
            elif job.status.failed:
                return ExecutionStatus.FAILED
            elif job.status.active:
                return ExecutionStatus.RUNNING
            else:
                return ExecutionStatus.PENDING

        except ApiException as e:
            if e.status == 404:
                logger.warning(f"Job not found: {job_name}")
                return ExecutionStatus.FAILED
            raise

    async def get_job_logs(
        self, job_name: str, namespace: Optional[str] = None
    ) -> str:
        """Get logs from a job.

        Args:
            job_name: Name of the job
            namespace: Namespace (uses default if not provided)

        Returns:
            Job logs as string
        """
        ns = namespace or self.namespace

        try:
            # Find pods for this job
            pods = self.core_v1.list_namespaced_pod(
                namespace=ns, label_selector=f"job-name={job_name}"
            )

            if not pods.items:
                return "No pods found for job"

            # Get logs from the first pod
            pod_name = pods.items[0].metadata.name
            logs = self.core_v1.read_namespaced_pod_log(name=pod_name, namespace=ns)

            return logs

        except ApiException as e:
            logger.error(f"Error getting job logs: {e}")
            return f"Error retrieving logs: {e}"

    async def cancel_job(
        self, job_name: str, namespace: Optional[str] = None
    ) -> bool:
        """Cancel a running job.

        Args:
            job_name: Name of the job to cancel
            namespace: Namespace (uses default if not provided)

        Returns:
            True if cancelled successfully
        """
        ns = namespace or self.namespace

        try:
            # Delete the job
            self.batch_v1.delete_namespaced_job(
                name=job_name,
                namespace=ns,
                body=client.V1DeleteOptions(propagation_policy="Background"),
            )
            logger.info(f"Cancelled job: {job_name}")
            return True

        except ApiException as e:
            logger.error(f"Error cancelling job: {e}")
            return False

    async def cleanup_old_jobs(self, age_hours: int = 24) -> int:
        """Clean up old completed jobs.

        Args:
            age_hours: Delete jobs older than this many hours

        Returns:
            Number of jobs deleted
        """
        try:
            jobs = self.batch_v1.list_namespaced_job(
                namespace=self.namespace, label_selector="app=ai-remediation"
            )

            deleted_count = 0
            cutoff_time = datetime.utcnow().timestamp() - (age_hours * 3600)

            for job in jobs.items:
                if job.status.completion_time:
                    completion_timestamp = job.status.completion_time.timestamp()

                    if completion_timestamp < cutoff_time:
                        job_name = job.metadata.name
                        self.batch_v1.delete_namespaced_job(
                            name=job_name,
                            namespace=self.namespace,
                            body=client.V1DeleteOptions(
                                propagation_policy="Background"
                            ),
                        )
                        deleted_count += 1
                        logger.info(f"Cleaned up old job: {job_name}")

            logger.info(f"Cleaned up {deleted_count} old jobs")
            return deleted_count

        except ApiException as e:
            logger.error(f"Error cleaning up jobs: {e}")
            return 0


def create_service_account_rbac() -> str:
    """Generate YAML for service account and RBAC permissions.

    Returns:
        YAML manifest for ServiceAccount, Role, and RoleBinding
    """
    return """---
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
  - apiGroups: [""]
    resources: ["configmaps", "secrets"]
    verbs: ["get", "list", "create", "update", "patch"]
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
"""
