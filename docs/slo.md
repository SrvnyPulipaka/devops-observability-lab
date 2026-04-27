# SLOs For This Lab

## Service

- `store-api`

## SLI 1: Checkout Availability

- Good event: `store_checkout_total{status="success"}`
- Valid event: `store_checkout_total`
- Objective: `95%` over 30 days

PromQL:

```promql
sum(rate(store_checkout_total{status="success"}[5m]))
/
clamp_min(sum(rate(store_checkout_total[5m])), 0.001)
```

## SLI 2: Checkout Latency

- Indicator: p95 latency of `/api/checkout`
- Objective: p95 below `400ms`

PromQL:

```promql
histogram_quantile(0.95, sum(rate(store_checkout_duration_seconds_bucket[5m])) by (le))
```

## Error Budget Thinking

For the `95%` availability SLO:

- Allowed bad events: `5%`
- If error rate rises above that budget for sustained periods, feature work should pause and reliability work should take priority.

This lab uses a deliberately relaxed target so you can trigger and study alerts without needing huge traffic volumes.
