---
name: kubectl-ops
description: Use when user needs Kubernetes/OpenShift operations including readonly queries, pod restart, force delete, node taint management, and deployment updates. Trigger keywords: "get pods", "describe pod", "check logs", "restart pod", "force delete", "cordon node", "drain node", "update image", "rollback", "scale deployment", "taint", "kubectl", "oc". This skill provides safe kubectl/oc commands with dry-run mode by default.
license: Apache-2.0
metadata:
  author: paagent-team
  version: "1.0"
---

# kubectl-ops: Kubernetes Operations

## Overview

Comprehensive Kubernetes/OpenShift operations skill covering readonly queries, pod management, node taint, and deployment updates.

## 1. Readonly Operations

### Resource Queries

```bash
kubectl get pods -n <namespace> [-o wide|yaml|json]
kubectl get deployments -n <namespace>
kubectl get svc -n <namespace>
kubectl get nodes -o wide
kubectl get events -n <namespace> --sort-by='.lastTimestamp'
```

### Describe/Logs

```bash
kubectl describe pod <name> -n <namespace>
kubectl describe node <node>
kubectl logs <pod> -n <namespace> [--previous] [--tail=100]
```

### OpenShift

```bash
oc get all -n <namespace>
oc status -n <namespace>
```

## 2. Pod Restart

### Deployment (Recommended)

```bash
kubectl rollout restart deployment/<name> -n <namespace>
```

### Standalone Pod

```bash
kubectl delete pod <name> -n <namespace> --grace-period=30
```

### OpenShift

```bash
oc rollout latest dc/<name> -n <namespace>
```

## 3. Force Delete Pod

### Grace Period Zero

```bash
kubectl delete pod <name> -n <namespace> --grace-period=0
```

### Clear Finalizers

```bash
kubectl patch pod <name> -n <namespace> -p '{"metadata":{"finalizers":null}}' --type=merge
kubectl delete pod <name> -n <namespace> --grace-period=0 --force
```

### Batch Clean Terminating

```bash
kubectl get pods -n <namespace> --field-selector=status.phase=Terminating -o name | \
  xargs -I {} kubectl patch {} -n <namespace> -p '{"metadata":{"finalizers":null}}' --type=merge
```

## 4. Node Taint

### Add Taint

```bash
kubectl taint nodes <node> <key>=<value>:<effect>
```

Common taints:
- `kubectl taint nodes <node> maintenance=true:NoSchedule`
- `kubectl taint nodes <node> node-problem=true:NoExecute`
- `kubectl taint nodes <node> dedicated=gpu:NoSchedule`

### Remove Taint

```bash
kubectl taint nodes <node> <key>-
```

### Cordon/Uncordon

```bash
kubectl cordon <node>
kubectl uncordon <node>
```

### Drain Node

```bash
kubectl drain <node> --ignore-daemonsets --delete-emptydir-data
```

### OpenShift

```bash
oc adm cordon <node>
oc adm uncordon <node>
oc adm drain <node> --ignore-daemonsets --delete-local-data
```

## 5. Deployment Update

### Image Update

```bash
kubectl set image deployment/<name> <container>=<image> -n <namespace>
```

### Environment Variables

```bash
kubectl set env deployment/<name> KEY=VALUE -n <namespace>
```

### Resources

```bash
kubectl set resources deployment/<name> --limits=cpu=500m,memory=512Mi -n <namespace>
```

### Scale

```bash
kubectl scale deployment/<name> --replicas=5 -n <namespace>
```

### Rollback

```bash
kubectl rollout undo deployment/<name> -n <namespace>
kubectl rollout history deployment/<name> -n <namespace>
```

### Pause/Resume

```bash
kubectl rollout pause deployment/<name> -n <namespace>
kubectl rollout resume deployment/<name> -n <namespace>
```

### Monitor

```bash
kubectl rollout status deployment/<name> -n <namespace>
```

### OpenShift

```bash
oc set image dc/<name> <container>=<image> -n <namespace>
oc rollout latest dc/<name> -n <namespace>
oc rollback dc/<name> -n <namespace>
```

## Safety Mechanisms

| Operation | Risk | Behavior |
|-----------|------|----------|
| Readonly | Low | Safe, non-destructive |
| Pod Restart | Medium | Confirm affected pods |
| Force Delete | High | Clear finalizers, warn data loss |
| Taint/Drain | High | Warn about evictions |
| Scale/Delete | High | Dry-run by default |

## Usage Patterns

### Pattern 1: Diagnose → Restart

```
1. kubectl describe pod <name> -n <ns>
2. kubectl logs <name> -n <ns> --previous
3. kubectl rollout restart deployment/<name> -n <ns>
```

### Pattern 2: Isolate → Drain → Maintain

```
1. kubectl cordon <node>
2. kubectl drain <node> --ignore-daemonsets --delete-emptydir-data
3. kubectl uncordon <node>
```

### Pattern 3: Update → Monitor → Rollback

```
1. kubectl set image deployment/<name> nginx=<new-image> -n <ns>
2. kubectl rollout status deployment/<name> -n <ns>
3. kubectl rollout undo deployment/<name> -n <ns> (if failed)
```

## Error Handling

| Error | Action |
|-------|--------|
| `NotFound` | Verify namespace/resource name |
| `Unauthorized` | Check RBAC permissions |
| `Timeout` | Retry with longer timeout |
| `Conflict` | Wait for previous operation |
| `ImagePullBackOff` | Verify image name/registry |

## Best Practices

1. **Always use dry-run preview** for destructive operations
2. **Specify namespace** to avoid accidental changes
3. **Monitor rollout status** after updates
4. **Check events** when troubleshooting
5. **Document changes** for audit trail
