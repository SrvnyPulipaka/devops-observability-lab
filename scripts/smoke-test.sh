#!/bin/sh
set -eu

python3 -m compileall services
docker compose config >/tmp/devops-observability-compose.txt
test -s /tmp/devops-observability-compose.txt
echo "Smoke checks passed."
