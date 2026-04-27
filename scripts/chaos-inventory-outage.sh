#!/bin/sh
set -eu

echo "Stopping inventory-api to simulate a dependency outage..."
docker compose stop inventory-api
echo "inventory-api stopped. Traffic should now create checkout failures."
echo "Recover with: docker compose start inventory-api"
