# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FastAPI-based Facebook clone with microservices architecture designed for billion-user scale.

**Tech Stack**: FastAPI, MongoDB (Motor/uMongo), Redis, Kafka (FastStream), TaskIQ, RabbitMQ, OpenTelemetry, Elasticsearch, Prometheus, Jaeger, Poetry, Pydantic v2

**Python Version**: 3.11

## Development Commands

### Setup
```bash
# Install dependencies (from root or service directory)
poetry install

# Install pre-commit hooks
poetry run pre-commit install
```

### Running Services
Each service has a `run_dev.py` file for local development:
```bash
# Run a specific service (from service directory)
python run_dev.py

# Example: Run auth service
cd services/auth_service
python run_dev.py
```

### Code Quality
```bash
# Format code (isort + black)
poetry run isort core/ services/
poetry run black core/ services/

# Lint code
poetry run ruff check core/ services/ --fix

# Type check
poetry run mypy core/ services/

# Run pre-commit on all files
poetry run pre-commit run --all-files
```

### Testing
```bash
# Run all tests with coverage
poetry run pytest

# Run specific test markers
poetry run pytest -m unit
poetry run pytest -m integration
poetry run pytest -m slow

# Run tests in parallel
poetry run pytest -n auto
```

### Observability Stack
```bash
# Start observability infrastructure
cd infrastructure/observability/dev
docker-compose up -d

# Access dashboards
# - Jaeger UI: http://localhost:16686
# - Kibana: http://localhost:5601
# - Prometheus: http://localhost:9090
# - Grafana: http://localhost:3000 (admin/admin)

# Stop observability stack
docker-compose down
```

## Architecture

### Project Structure
```
facebook-clone/
├── core/                    # Shared components across all services
│   ├── config/             # OpenTelemetry, service configs
│   ├── exceptions/         # ApiException (custom error handling)
│   ├── responses/          # ApiResponse (standardized responses)
│   ├── models/             # Base models
│   ├── utils/              # Common utilities
│   └── constant/           # Shared constants
├── services/               # Microservices (each self-contained)
│   └── {service_name}/
│       ├── src/
│       │   ├── main.py          # FastAPI app entry
│       │   ├── settings/        # Service-specific settings
│       │   ├── models/          # Database models
│       │   ├── schemas/         # Pydantic schemas (request/response)
│       │   ├── routers/         # API endpoints
│       │   └── tasks/           # Background tasks (TaskIQ)
│       ├── tests/
│       ├── run_dev.py           # Dev server launcher
│       └── pyproject.toml       # Service dependencies
└── infrastructure/
    └── observability/dev/       # Observability stack (docker-compose)
```

### Service IDs and Error Codes
Each service has a unique 2-digit ID used in error codes:
- 02: API Gateway
- 03: Auth Service
- 04: User Service
- 05: Post Service
- 06: Comment Service
- 07: Reaction Service
- 08: Friend Service
- 09: Chat Service
- 10: Media Service
- 11: Notification Service
- 12: Feed Service
- 13: Search Service

**Error Code Format**: `[HTTP_CODE][SERVICE_ID][ERROR_SEQ]`
- Example: `40103001` = 401 HTTP code, Service 03 (Auth), Error sequence 001

### Response Handling Patterns

**Success Response (ApiResponse)**:
```python
from core.responses import ApiResponse

return ApiResponse(
    error_code=0,           # 0 for success
    status_code=200,
    message="Success message",
    data={"key": "value"},
    total=100,              # Optional: for pagination
    page=1,                 # Optional: current page
    per_page=20             # Optional: items per page
)
```

**Error Response (ApiException)**:
```python
from core.exceptions import ApiException

raise ApiException(
    error_code=40103001,    # Format: [HTTP][ServiceID][Seq]
    message="Authentication failed",
    status_code=401,
    details={"reason": "Invalid credentials"}
)
```

### Development Patterns

**Service Initialization**:
Each service's `run_dev.py` modifies `sys.path` to allow importing `core` from parent directory:
```python
sys.path.append(str(current_path.parents[1]))
```

**Code Quality Configuration**:
- **Black**: Line length 88, skip string normalization, target Python 3.11
- **isort**: Black-compatible profile, known first-party packages: `core`, `app`
- **Ruff**: Linting with E, W, F, UP, C4, B, SIM, N, ERA, PL, RUF rules
- **mypy**: Strict type checking enabled for core and services (excluding tests)
- Files in `infrastructure/`, `docs/`, `scripts/` are excluded from linting

**Testing Configuration**:
- Coverage target: >90% for core and services
- Test markers: `unit`, `integration`, `slow`
- Coverage reports: terminal, HTML (htmlcov/), XML

**Observability**:
- OpenTelemetry integration via `core/config/opentelemetry.py`
- Traces sent to Jaeger via OTLP (port 4317)
- Metrics exported to Prometheus
- Logs shipped to Elasticsearch via OTLP Collector
- All services instrumented with OpenTelemetry FastAPI instrumentation

### Service Dependencies
- **Auth Service** → All other services (authentication required)
- **User Service** → Most services (user profile data)
- **Media Service** → Post, Chat, User services (file handling)

### Design Principles
- **SOLID**, **DRY**, **KISS** principles
- Clean Architecture with domain-driven design
- Event-driven architecture using Kafka
- CQRS pattern for read/write separation
- Repository pattern for data access
- Circuit breaker pattern for resilience

### Performance Requirements
- API latency: <100ms
- Database latency: <50ms
- Cache latency: <5ms
- Throughput: 100K+ RPS
- Availability: 99.9% uptime
