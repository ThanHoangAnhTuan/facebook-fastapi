.PHONY: help up down restart logs clean status ps

help:
	@echo "Observability Stack Management"
	@echo "=============================="
	@echo "make up          - Start all observability services"
	@echo "make down        - Stop all observability services"
	@echo "make restart     - Restart all observability services"
	@echo "make logs        - Show logs from all services"
	@echo "make ps          - Show running containers"
	@echo "make clean       - Remove all containers, networks, and volumes"
	@echo ""
	@echo "Services:"
	@echo "  - Elasticsearch: http://localhost:9200"
	@echo "  - Kibana:        http://localhost:5601"
	@echo "  - Prometheus:    http://localhost:9090"
	@echo "  - Grafana:       http://localhost:3000 (admin/admin)"
	@echo "  - Jaeger UI:     http://localhost:16686"
	@echo "  - OTEL Collector: grpc://localhost:4317"

up:
	docker-compose -f dev/docker-compose.yaml build --no-cache && docker-compose -f dev/docker-compose.yaml up -d

down:
	docker-compose -f dev/docker-compose.yaml down

restart:
	docker-compose -f dev/docker-compose.yaml restart

logs:
	docker-compose -f dev/docker-compose.yaml logs -f

ps:
	docker-compose -f dev/docker-compose.yaml ps

clean:
	docker-compose -f dev/docker-compose.yaml down --volumes --rmi all --remove-orphans
	@echo "All containers, networks, and volumes removed"
