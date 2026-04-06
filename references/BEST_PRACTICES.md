# kubectl-ops Best Practices

## 1. Safe kubectl Usage

### Always Use Read-Only Commands for Inspection
```bash
kubectl get pods -n <namespace>
kubectl describe pod <name> -n <namespace>
kubectl logs <name> -n <namespace> --previous
```

### Namespace Scoping
```bash
kubectl get pods -n production
kubectl get pods -n <namespace> -l app=<name>
```

## 2. Restart Strategies

### Deployment (Recommended)
```bash
kubectl rollout restart deployment/<name> -n <namespace>
```
- Rolling update ensures zero downtime
- Respects update strategy
- Automatic rollback on failure

### Standalone Pod
```bash
kubectl delete pod <name> -n <namespace> --grace-period=30
```
- Only for pods NOT managed by controller

## 3. Force Delete Levels

| Level | Command | Risk |
|-------|---------|------|
| 1 | `--grace-period=0` | Medium |
| 2 | `--force` | High |
| 3 | Clear finalizers | Critical |

## 4. Taint Effects

| Effect | Description |
|--------|-------------|
| `NoSchedule` | Don't schedule new pods |
| `PreferNoSchedule` | Try to avoid scheduling |
| `NoExecute` | Evict existing pods |

## 5. Drain Checklist

Before drain:
- [ ] Check service impact
- [ ] Verify replica count
- [ ] Review PDBs
- [ ] Plan maintenance window

After drain:
- [ ] Verify pods moved
- [ ] Check services health
- [ ] Monitor alerts

## 6. Update Safety

| Operation | Risk | Required Actions |
|-----------|------|------------------|
| Image Update | Medium | Dry-run, monitor |
| Scale to 0 | Critical | Notify, schedule |
| Rollback | Medium | Verify revision |

## 7. OpenShift Commands

| K8s | OpenShift |
|-----|-----------|
| `kubectl rollout restart` | `oc rollout latest dc` |
| `kubectl cordon` | `oc adm cordon` |
| `kubectl get events` | `oc status` |
| `kubectl set image` | `oc set image dc` |

## 8. Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| Missing namespace | Always specify `-n <namespace>` |
| Wrong context | Check `kubectl config current-context` |
| Permission denied | Verify RBAC |
| Too much output | Use filters and formatters |
