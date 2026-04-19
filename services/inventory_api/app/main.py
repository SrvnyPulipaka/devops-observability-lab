import os
import random
import time

from fastapi import FastAPI, HTTPException, Query
from opentelemetry import trace
from prometheus_client import Counter, Histogram
from prometheus_fastapi_instrumentator import Instrumentator

from services.common.observability import configure_logging, instrument_app

SERVICE_NAME = "inventory-api"
LOG_PATH = os.getenv("LOG_PATH", "/logs/inventory-api.log")

app = FastAPI(title="Inventory API", version="1.0.0")
logger = configure_logging(SERVICE_NAME, LOG_PATH)
instrument_app(app, SERVICE_NAME)
tracer = trace.get_tracer(SERVICE_NAME)

inventory_checks = Counter(
    "inventory_lookup_total",
    "Number of inventory lookups grouped by outcome.",
    labelnames=("status",),
)
inventory_latency = Histogram(
    "inventory_lookup_duration_seconds",
    "How long inventory checks take.",
)

Instrumentator().instrument(app).expose(app)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/inventory/{sku}")
def inventory_lookup(sku: str, quantity: int = Query(default=1), fail: bool = Query(default=False)) -> dict:
    start = time.perf_counter()
    with tracer.start_as_current_span("db-query"):
        simulated_db_ms = random.uniform(40, 180)
        time.sleep(simulated_db_ms / 1000)

    if fail:
        inventory_checks.labels(status="error").inc()
        logger.error("inventory backend timed out", extra={"sku": sku, "quantity": quantity})
        raise HTTPException(status_code=503, detail="Inventory backend timeout")

    remaining = random.randint(quantity, quantity + 25)
    duration = time.perf_counter() - start
    inventory_latency.observe(duration)
    inventory_checks.labels(status="success").inc()
    logger.info(
        "inventory checked",
        extra={
            "sku": sku,
            "requested_quantity": quantity,
            "remaining_stock": remaining,
            "duration_seconds": duration,
        },
    )
    return {
        "sku": sku,
        "requested_quantity": quantity,
        "remaining_stock": remaining,
        "warehouse": random.choice(["dfw-1", "chi-2", "atl-1"]),
    }
