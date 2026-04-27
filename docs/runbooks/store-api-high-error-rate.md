# Store API High Error Rate

## Trigger

- Prometheus alert: `StoreApiHighErrorRate`
- Prometheus alert: `StoreApiSLOBurnRateFast`

## Symptoms

- `store_checkout_total` error labels rise
- Grafana SRE dashboard availability drops
- Users see `502` or `402` from `/api/checkout`

## Triage

1. Open Grafana Explore and run:
   - Prometheus: `sum(rate(store_checkout_total[5m])) by (status)`
   - Loki: `{service="store-api"} |= "checkout"`
2. Check whether failures are mostly:
   - `inventory_error`
   - `payment_declined`
3. Open a matching trace in Tempo using the `trace_id` from Loki.

## Likely Causes

- `inventory-api` returning `503`
- A chaos test is intentionally injecting failures
- Upstream latency causing timeouts

## Mitigation

1. If a chaos workflow is running, stop it:
   - `make chaos-stop`
2. If the inventory service is unhealthy, restart the stack component:
   - `docker compose restart inventory-api`
3. Keep the traffic generator on so recovery is visible in metrics.

## Validation

- `sum(rate(store_checkout_total{status="success"}[5m]))` trends upward
- Error-rate alert clears
- New traces show successful `reserve-inventory` and `charge-card` spans

## Follow-up

- Add tighter timeout and retry policies
- Add a dashboard panel for top failure modes
- Tune alert thresholds once you understand normal traffic
