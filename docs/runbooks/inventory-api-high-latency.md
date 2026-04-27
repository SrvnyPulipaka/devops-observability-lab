# Inventory API High Latency

## Trigger

- Prometheus alert: `InventoryApiHighLatencyP95`

## Symptoms

- Inventory p95 latency exceeds 250ms
- Checkout traces spend most time in `db-query`
- Store latency rises shortly after inventory latency rises

## Triage

1. Open the SRE Overview dashboard.
2. Compare:
   - `histogram_quantile(0.95, sum(rate(inventory_lookup_duration_seconds_bucket[5m])) by (le))`
   - `histogram_quantile(0.95, sum(rate(store_checkout_duration_seconds_bucket[5m])) by (le))`
3. In Tempo, inspect slow traces from `inventory-api`.
4. In Loki, check:
   - `{service="inventory-api"}`

## Likely Causes

- Simulated downstream delay in `db-query`
- Resource starvation in the inventory container
- Intentional chaos from a local test

## Mitigation

1. Reduce background load if needed:
   - `make stop-traffic`
2. Restart the affected service:
   - `docker compose restart inventory-api`
3. Re-enable traffic after recovery:
   - `make traffic`

## Validation

- Inventory p95 drops below threshold
- Checkout latency follows
- Tempo shows shorter `db-query` spans
