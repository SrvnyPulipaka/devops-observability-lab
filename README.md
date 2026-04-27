# End-to-End Observability Lab

This repo now includes an SRE layer on top of the original observability lab:

- alert rules
- an SLO dashboard
- incident runbooks
- Kubernetes deployment manifests
- CI smoke checks
- simple chaos exercises

This project is a local DevOps learning lab for understanding the three core observability signals:

- Logs: structured event records that tell you what happened.
- Metrics: numeric time-series that show system health and trends.
- Traces: request journeys that show where time was spent across services.

It uses two small Python services and a full open source observability stack:

- `store-api`: receives checkout requests.
- `inventory-api`: simulates a downstream dependency.
- OpenTelemetry Collector: receives traces from both services.
- Tempo: stores traces.
- Prometheus: scrapes metrics.
- Loki + Promtail: collects and stores logs.
- Grafana: one UI to explore all three signals.

## Architecture

```mermaid
flowchart LR
    U["User or Load Generator"] --> S["store-api"]
    S --> I["inventory-api"]
    S -. "metrics" .-> P["Prometheus"]
    I -. "metrics" .-> P
    S -. "JSON logs" .-> PT["Promtail"]
    I -. "JSON logs" .-> PT
    PT --> L["Loki"]
    S -. "OTLP traces" .-> O["OpenTelemetry Collector"]
    I -. "OTLP traces" .-> O
    O --> T["Tempo"]
    P --> G["Grafana"]
    L --> G
    T --> G
```

## Why This Is Useful

One request to `store-api` produces:

- A log line when checkout starts and another when it completes or fails.
- Prometheus counters and latency histograms.
- A trace that includes spans from `store-api` and `inventory-api`.

That makes it easy to compare:

- Logs answer: "What exactly happened for this request?"
- Metrics answer: "Is this getting worse over time?"
- Traces answer: "Which step was slow or failed?"

## Quick Start

1. Make sure Docker Desktop is running.
2. Start the stack:

```bash
make up
```

3. Open Grafana at [http://localhost:3000](http://localhost:3000)
4. Log in with `admin` / `admin`
5. Start background traffic:

```bash
make traffic
```

6. Open the APIs if you want to test manually:

- Store API: [http://localhost:8000](http://localhost:8000)
- Inventory API: [http://localhost:8001/health](http://localhost:8001/health)
- Prometheus: [http://localhost:9090](http://localhost:9090)
- Tempo API: [http://localhost:3200](http://localhost:3200)
- Loki API: [http://localhost:3100/ready](http://localhost:3100/ready)

To stop everything and remove data:

```bash
make down
```

## Generate Specific Scenarios

Successful checkout:

```bash
curl "http://localhost:8000/api/checkout?sku=keyboard&quantity=2"
```

Inventory failure:

```bash
curl "http://localhost:8000/api/checkout?sku=monitor&quantity=1&fail_stage=inventory"
```

Payment failure:

```bash
curl "http://localhost:8000/api/checkout?sku=mouse&quantity=1&fail_stage=payment"
```

## Explore Logs

In Grafana, go to `Explore` and switch to the `Loki` data source.

Try these LogQL queries:

```logql
{service="store-api"}
```

```logql
{service="store-api"} |= "checkout"
```

```logql
{service="inventory-api"} |= "timed out"
```

What to notice:

- Each line is structured JSON instead of plain text.
- Logs include `trace_id` and `span_id`.
- You can filter by `service`, `level`, or message content.

## Explore Metrics

In Grafana, switch to the `Prometheus` data source.

Try these PromQL queries:

```promql
sum(rate(http_requests_total[1m])) by (handler, method, status)
```

```promql
sum(rate(store_checkout_total[1m])) by (status)
```

```promql
sum(rate(inventory_lookup_total[1m])) by (status)
```

```promql
histogram_quantile(0.95, sum(rate(store_checkout_duration_seconds_bucket[5m])) by (le))
```

What to notice:

- Metrics compress lots of requests into trend lines.
- Counters show error rate and throughput.
- Histograms show latency percentiles over time.

## Explore Traces

In Grafana, switch to the `Tempo` data source.

Things to try:

1. Search for traces from `store-api`.
2. Open a trace and inspect spans such as `validate-cart`, `reserve-inventory`, `db-query`, and `charge-card`.
3. Compare a successful trace with a failed one.

What to notice:

- One trace represents one request.
- Spans tell you which step consumed time.
- Failed traces show where the error happened in the flow.

## Correlate All Three Signals

This is the real learning goal of the project.

1. Trigger an inventory failure.
2. Open the matching `store-api` log entry in Loki and copy the `trace_id`.
3. Open Tempo and search for that trace.
4. Compare the trace timing with the Prometheus error metrics.

You should see:

- Logs provide the exact error message.
- Metrics show that failures increased during that window.
- Traces show the failing downstream call and its latency.

## Project Layout

```text
.
├── docker-compose.yml
├── Makefile
├── README.md
├── observability/
│   ├── grafana/
│   ├── loki/
│   ├── otel-collector-config.yaml
│   ├── prometheus/
│   ├── promtail/
│   └── tempo/
├── scripts/
│   └── generate-load.sh
└── services/
    ├── Dockerfile
    ├── common/observability.py
    ├── inventory_api/app/main.py
    ├── requirements.txt
    └── store_api/app/main.py
```

## What Each Service Teaches

`store-api`:

- Entry point for user requests.
- Emits business metrics like `store_checkout_total`.
- Creates spans for cart validation, inventory reservation, and payment.

`inventory-api`:

- Simulates a downstream dependency.
- Adds another service boundary to the trace.
- Produces its own logs and metrics.

## Troubleshooting

If `make up` says it cannot connect to the Docker daemon:

- Start Docker Desktop, wait until it is fully running, then rerun `make up`.

If Grafana opens but you see no data:

- Start the traffic generator with `make traffic`.
- Send a few manual `curl` requests.
- Wait 10 to 20 seconds and refresh Explore.

If traces appear but logs do not:

- Check `make logs`
- Confirm `promtail` is running.
- Confirm the app containers are writing files under `/logs`.

## Suggested Learning Path

1. Run one successful request and inspect its logs.
2. Watch the matching counters increase in Prometheus.
3. Open the trace and identify the slowest span.
4. Trigger an inventory failure and compare how the three signals differ.
5. Trigger a payment failure and compare that failure mode with the inventory failure.

## SRE Mode

This project can now be used like a small SRE training environment.

### Alert Rules

Prometheus alert rules live in:

- `observability/prometheus/alerts.yml`

They currently model:

- high checkout error rate
- high inventory latency
- fast SLO burn for checkout availability

### SLO Dashboard

Grafana provisions an `SRE Overview` dashboard automatically.

It includes:

- checkout availability
- checkout p95 latency
- throughput
- error breakdown by outcome
- recent checkout logs

### Runbooks

Incident runbooks live in:

- `docs/runbooks/store-api-high-error-rate.md`
- `docs/runbooks/inventory-api-high-latency.md`

SLO definitions live in:

- `docs/slo.md`

### Chaos Exercises

Simulate an outage:

```bash
make chaos-inventory-outage
```

Recover:

```bash
make chaos-stop
```

What to look for:

- `StoreApiHighErrorRate` should become relevant
- Loki should show `inventory service failed`
- Tempo traces should show failing dependency spans
- the SRE dashboard should show availability drop

### CI Checks

GitHub Actions smoke checks live in:

- `.github/workflows/ci.yml`

They verify:

- Python sources compile
- Docker Compose config is valid
- alert rules and runbooks are present

### Kubernetes Path

Minimal Kubernetes manifests live in:

- `k8s/namespace.yaml`
- `k8s/store-api.yaml`
- `k8s/inventory-api.yaml`
- `k8s/otel-collector.yaml`

They are intentionally focused on the application and tracing path so you can learn the deployment model without needing a full platform stack on day one.
