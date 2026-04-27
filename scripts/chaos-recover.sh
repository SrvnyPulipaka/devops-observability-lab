#!/bin/sh
set -eu

echo "Starting inventory-api to recover from the chaos test..."
docker compose start inventory-api
echo "inventory-api started."
