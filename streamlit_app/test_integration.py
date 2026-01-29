#!/usr/bin/env python3
"""Integration test for AI Agentic Remediation System.

This script tests the complete flow:
1. Prometheus monitoring
2. Llama 3.2 playbook generation
3. OpenShift job creation (dry run)
"""

import asyncio
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, "../")

from template_mcp_server.src.observability.openshift_executor import OpenShiftExecutor
from template_mcp_server.src.observability.remediation_agent import (
    DetectedIssue,
    IssueType,
    LlamaRemediationGenerator,
    PrometheusMonitor,
    RemediationAgent,
    Severity,
)


def print_section(title: str):
    """Print section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60 + "\n")


async def test_prometheus_monitoring():
    """Test Prometheus metric monitoring."""
    print_section("TEST 1: Prometheus Monitoring")

    try:
        monitor = PrometheusMonitor(prometheus_url="http://localhost:9090")
        print("✓ Connected to Prometheus")

        # Check GPU cache
        print("\nChecking GPU cache usage...")
        gpu_issue = await monitor.check_gpu_cache_usage()

        if gpu_issue:
            print(f"✓ Issue detected: {gpu_issue.description}")
            print(f"  Severity: {gpu_issue.severity.value}")
            print(f"  Current: {gpu_issue.current_value:.1f}%")
            print(f"  Threshold: {gpu_issue.threshold}%")
        else:
            print("✓ No GPU cache issues")

        # Check request success
        print("\nChecking request success rate...")
        request_issue = await monitor.check_request_success_rate()

        if request_issue:
            print(f"✓ Issue detected: {request_issue.description}")
        else:
            print("✓ Request success rate normal")

        # Check TrustyAI drift
        print("\nChecking TrustyAI drift...")
        drift_issue = await monitor.check_trustyai_drift()

        if drift_issue:
            print(f"✓ Issue detected: {drift_issue.description}")
        else:
            print("✓ No model drift detected")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        return False


async def test_llama_generation():
    """Test Llama 3.2 playbook generation."""
    print_section("TEST 2: Llama 3.2 Playbook Generation")

    try:
        generator = LlamaRemediationGenerator(llama_endpoint="http://localhost:11434")
        print("✓ Connected to Ollama")

        # Create test issue
        issue = DetectedIssue(
            issue_type=IssueType.GPU_CACHE_HIGH,
            severity=Severity.HIGH,
            metric_name="vllm:gpu_cache_usage_perc",
            current_value=92.0,
            threshold=90.0,
            timestamp=datetime.utcnow(),
            description="GPU cache at 92% (threshold: 90%)",
            additional_context={
                "pod": "vllm-0",
                "namespace": "ai-observability",
            },
        )

        print("\nGenerating remediation plan...")
        print(f"  Issue: {issue.description}")

        plan = await generator.generate_remediation(issue)

        print("\n✓ Remediation plan generated:")
        print(f"\n  Reasoning:\n  {plan.reasoning[:200]}...")
        print(
            f"\n  Playbook (first 300 chars):\n  {plan.ansible_playbook[:300]}..."
        )
        print(f"\n  Description: {plan.playbook_description}")
        print(f"  Impact: {plan.estimated_impact}")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nNote: Make sure Ollama is running with llama3.2 model:")
        print("  ollama pull llama3.2")
        print("  ollama serve")
        return False


async def test_openshift_executor():
    """Test OpenShift executor (dry run)."""
    print_section("TEST 3: OpenShift Executor (Dry Run)")

    try:
        executor = OpenShiftExecutor(namespace="ai-observability")
        print("✓ Connected to Kubernetes/OpenShift")

        # Create test issue
        issue = DetectedIssue(
            issue_type=IssueType.GPU_CACHE_HIGH,
            severity=Severity.HIGH,
            metric_name="vllm:gpu_cache_usage_perc",
            current_value=92.0,
            threshold=90.0,
            timestamp=datetime.utcnow(),
            description="GPU cache at 92% (test)",
            additional_context={
                "pod": "vllm-0",
                "namespace": "ai-observability",
            },
        )

        # Generate plan
        generator = LlamaRemediationGenerator()
        plan = await generator.generate_remediation(issue)

        print("\nExecuting dry run...")
        result = await executor.execute_remediation(plan, dry_run=True)

        print(f"\n✓ Dry run successful:")
        print(f"  Job name: {result.job_name}")
        print(f"  Status: {result.status.value}")
        print(f"  Namespace: {result.namespace}")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nNote: Make sure kubectl is configured and RBAC is set up:")
        print("  kubectl apply -f rbac_setup.yaml")
        return False


async def test_full_integration():
    """Test complete integration."""
    print_section("TEST 4: Full Integration")

    try:
        agent = RemediationAgent(
            prometheus_url="http://localhost:9090",
            llama_endpoint="http://localhost:11434",
        )
        print("✓ Remediation agent initialized")

        print("\nScanning for issues...")
        plans = await agent.scan_and_generate()

        print(f"\n✓ Scan complete: {len(plans)} remediation plan(s) generated")

        for i, plan in enumerate(plans, 1):
            print(f"\n  Plan {i}:")
            print(f"    Issue: {plan.issue.description}")
            print(f"    Severity: {plan.issue.severity.value}")
            print(f"    Reasoning: {plan.reasoning[:100]}...")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        return False


async def main():
    """Run all tests."""
    print("\n🤖 AI Agentic Remediation - Integration Test")
    print("=" * 60)

    results = []

    # Test 1: Prometheus
    results.append(await test_prometheus_monitoring())

    # Test 2: Llama
    results.append(await test_llama_generation())

    # Test 3: OpenShift
    results.append(await test_openshift_executor())

    # Test 4: Full integration
    results.append(await test_full_integration())

    # Summary
    print_section("TEST SUMMARY")

    passed = sum(results)
    total = len(results)

    print(f"Tests passed: {passed}/{total}")

    if passed == total:
        print("\n✅ All tests passed! System is ready for demo.\n")
        return 0
    else:
        print(
            "\n⚠️  Some tests failed. Check the output above for details.\n"
        )
        print("Common issues:")
        print("  - Prometheus not running: docker run -p 9090:9090 prom/prometheus")
        print("  - Ollama not running: ollama serve")
        print("  - Llama model missing: ollama pull llama3.2")
        print("  - kubectl not configured: check ~/.kube/config")
        print("  - RBAC not set up: kubectl apply -f rbac_setup.yaml\n")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
