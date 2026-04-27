up:
	docker compose up --build -d

down:
	docker compose down -v

logs:
	docker compose logs -f store-api inventory-api otel-collector promtail

traffic:
	docker compose up -d traffic-generator

stop-traffic:
	docker compose stop traffic-generator

chaos-inventory-outage:
	sh ./scripts/chaos-inventory-outage.sh

chaos-stop:
	sh ./scripts/chaos-recover.sh

smoke:
	sh ./scripts/smoke-test.sh
