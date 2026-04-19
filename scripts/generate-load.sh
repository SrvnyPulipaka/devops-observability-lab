#!/bin/sh
set -eu

while true; do
  second="$(date +%S)"
  quantity="$((10#$second % 4 + 1))"

  case "$((10#$second % 3))" in
    0) sku="keyboard" ;;
    1) sku="mouse" ;;
    *) sku="monitor" ;;
  esac

  if [ "$((10#$second % 7))" -eq 0 ]; then
    fail_stage="payment"
  elif [ "$((10#$second % 5))" -eq 0 ]; then
    fail_stage="inventory"
  else
    fail_stage="none"
  fi

  curl -sS "http://store-api:8000/api/checkout?sku=${sku}&quantity=${quantity}&fail_stage=${fail_stage}" >/dev/null || true
  sleep 2
done
