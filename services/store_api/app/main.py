import os
import random
import time

import requests
from fastapi import FastAPI, HTTPException, Query
from opentelemetry import trace
from prometheus_client import Counter, Histogram
from prometheus_fastapi_instrumentator import Instrumentator

from services.common.observability import configure_logging, instrument_app

SERVICE_NAME = "store-api"
LOG_PATH = os.getenv("LOG_PATH", "/logs/store-api.log")
INVENTORY_URL = os.getenv("INVENTORY_URL", "http://inventory-api:8000")

app = FastAPI(title="Store API", version="1.0.0")
logger = configure_logging(SERVICE_NAME, LOG_PATH)
instrument_app(app, SERVICE_NAME)
tracer = trace.get_tracer(SERVICE_NAME)

checkout_counter = Counter(
    "store_checkout_total",
    "Total checkout attempts grouped by outcome.",
    labelnames=("status",),
)
checkout_latency = Histogram(
    "store_checkout_duration_seconds",
    "How long checkout requests take.",
)

Instrumentator().instrument(app).expose(app)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def home() -> dict[str, str]:
    logger.info("home endpoint reached")
    return {"service": SERVICE_NAME, "message": "Use /api/checkout to generate telemetry"}


@app.get("/api/checkout")
def checkout(
    sku: str = Query(default="keyboard"),
    quantity: int = Query(default=1, ge=1, le=10),
    fail_stage: str = Query(default="none", pattern="^(none|inventory|payment)$"),
) -> dict:
    start = time.perf_counter()
    logger.info(
        "checkout started",
        extra={"sku": sku, "quantity": quantity, "fail_stage": fail_stage},
    )

    with tracer.start_as_current_span("validate-cart"):
        time.sleep(random.uniform(0.03, 0.12))

    with tracer.start_as_current_span("reserve-inventory"):
        response = requests.get(
            f"{INVENTORY_URL}/inventory/{sku}",
            params={"quantity": quantity, "fail": str(fail_stage == 'inventory').lower()},
            timeout=3,
        )

    if response.status_code >= 500:
        checkout_counter.labels(status="inventory_error").inc()
        logger.error("inventory service failed", extra={"status_code": response.status_code})
        raise HTTPException(status_code=502, detail="Inventory service failed")

    inventory = response.json()

    with tracer.start_as_current_span("charge-card"):
        time.sleep(random.uniform(0.04, 0.2))
        if fail_stage == "payment":
            checkout_counter.labels(status="payment_declined").inc()
            logger.warning("payment declined", extra={"sku": sku, "quantity": quantity})
            raise HTTPException(status_code=402, detail="Payment declined for demo purposes")

    duration = time.perf_counter() - start
    checkout_latency.observe(duration)
    checkout_counter.labels(status="success").inc()
    order_id = f"ord-{random.randint(1000, 9999)}"
    logger.info(
        "checkout completed",
        extra={"order_id": order_id, "sku": sku, "quantity": quantity, "duration_seconds": duration},
    )
    return {
        "order_id": order_id,
        "sku": sku,
        "quantity": quantity,
        "inventory": inventory,
        "duration_seconds": round(duration, 3),
    }
