"""kubectl-ops helper utilities for Kubernetes operations."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional
import subprocess


class OutputFormat(str, Enum):
    TABLE = "wide"
    YAML = "yaml"
    JSON = "json"
    NAME = "name"


@dataclass
class OperationResult:
    success: bool
    message: str
    warnings: list[str]


def run_kubectl(
    args: list[str],
    namespace: Optional[str] = None,
    kubeconfig: Optional[str] = None,
    context: Optional[str] = None,
    check: bool = True,
) -> subprocess.CompletedProcess:
    cmd = ["kubectl"]
    if kubeconfig:
        cmd.extend(["--kubeconfig", kubeconfig])
    if context:
        cmd.extend(["--context", context])
    if namespace:
        cmd.extend(["-n", namespace])
    cmd.extend(args)
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def run_oc(
    args: list[str],
    namespace: Optional[str] = None,
    kubeconfig: Optional[str] = None,
    context: Optional[str] = None,
    check: bool = True,
) -> subprocess.CompletedProcess:
    cmd = ["oc"]
    if kubeconfig:
        cmd.extend(["--kubeconfig", kubeconfig])
    if context:
        cmd.extend(["--context", context])
    if namespace:
        cmd.extend(["-n", namespace])
    cmd.extend(args)
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def get_pods(namespace: str, label: Optional[str] = None) -> subprocess.CompletedProcess:
    args = ["get", "pods", "-o", "wide"]
    if label:
        args.extend(["-l", label])
    return run_kubectl(args, namespace=namespace)


def describe_pod(name: str, namespace: str) -> subprocess.CompletedProcess:
    return run_kubectl(["describe", "pod", name], namespace=namespace)


def get_pod_logs(name: str, namespace: str, previous: bool = False, tail: int = 100) -> subprocess.CompletedProcess:
    args = ["logs", name, "--tail", str(tail)]
    if previous:
        args.append("--previous")
    return run_kubectl(args, namespace=namespace)


def get_events(namespace: str) -> subprocess.CompletedProcess:
    return run_kubectl(["get", "events", "--sort-by='.lastTimestamp'"], namespace=namespace)


def restart_deployment(name: str, namespace: str, resource_type: str = "deployment") -> subprocess.CompletedProcess:
    return run_kubectl(["rollout", "restart", f"{resource_type}/{name}"], namespace=namespace)


def delete_pod(name: str, namespace: str, grace_period: int = 30) -> subprocess.CompletedProcess:
    return run_kubectl(["delete", "pod", name, "--grace-period", str(grace_period)], namespace=namespace)


def force_delete_pod(name: str, namespace: str) -> subprocess.CompletedProcess:
    run_kubectl(["patch", "pod", name, "-p", '{"metadata":{"finalizers":null}}', "--type=merge"], namespace=namespace)
    return run_kubectl(["delete", "pod", name, "--grace-period=0", "--force"], namespace=namespace)


def add_taint(node: str, key: str, value: str, effect: str = "NoSchedule") -> subprocess.CompletedProcess:
    return run_kubectl(["taint", "nodes", node, f"{key}={value}:{effect}"])


def remove_taint(node: str, key: str) -> subprocess.CompletedProcess:
    return run_kubectl(["taint", "nodes", node, f"{key}-"])


def cordon_node(node: str) -> subprocess.CompletedProcess:
    return run_kubectl(["cordon", node])


def uncordon_node(node: str) -> subprocess.CompletedProcess:
    return run_kubectl(["uncordon", node])


def drain_node(node: str) -> subprocess.CompletedProcess:
    return run_kubectl(["drain", node, "--ignore-daemonsets", "--delete-emptydir-data"])


def set_image(deployment: str, container: str, image: str, namespace: str, resource_type: str = "deployment") -> subprocess.CompletedProcess:
    return run_kubectl(["set", "image", f"{resource_type}/{deployment}", f"{container}={image}"], namespace=namespace)


def scale_deployment(name: str, replicas: int, namespace: str, resource_type: str = "deployment") -> OperationResult:
    result = run_kubectl(["scale", f"{resource_type}/{name}", "--replicas", str(replicas)], namespace=namespace)
    warnings = ["Scaling to zero will cause service downtime"] if replicas == 0 else []
    return OperationResult(success=result.returncode == 0, message=result.stdout, warnings=warnings)


def rollout_undo(name: str, namespace: str, resource_type: str = "deployment") -> subprocess.CompletedProcess:
    return run_kubectl(["rollout", "undo", f"{resource_type}/{name}"], namespace=namespace)


def rollout_status(name: str, namespace: str, resource_type: str = "deployment", timeout: str = "10m") -> subprocess.CompletedProcess:
    return run_kubectl(["rollout", "status", f"{resource_type}/{name}", f"--timeout={timeout}"], namespace=namespace)


def rollout_pause(name: str, namespace: str, resource_type: str = "deployment") -> subprocess.CompletedProcess:
    return run_kubectl(["rollout", "pause", f"{resource_type}/{name}"], namespace=namespace)


def rollout_resume(name: str, namespace: str, resource_type: str = "deployment") -> subprocess.CompletedProcess:
    return run_kubectl(["rollout", "resume", f"{resource_type}/{name}"], namespace=namespace)
