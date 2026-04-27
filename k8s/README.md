# Kubernetes Notes

These manifests are intentionally minimal and focus on the application path:

- `namespace.yaml`
- `store-api.yaml`
- `inventory-api.yaml`
- `otel-collector.yaml`

They are meant to teach the SRE deployment shape, not to fully replace the local Docker observability stack.

## Apply

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/otel-collector.yaml
kubectl apply -f k8s/inventory-api.yaml
kubectl apply -f k8s/store-api.yaml
```

## What To Add Next

- Helm charts for Prometheus, Loki, Tempo, and Grafana
- Ingress for external access
- HPA based on request or CPU metrics
- NetworkPolicies
- PodDisruptionBudgets
