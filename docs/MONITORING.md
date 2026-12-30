# Monitoring & Structured Logging

- **Liveness Probe:** `GET /api/v1/system/health/` (public, minimal JSON, no secrets exposed).
- **Readiness Diagnostics:** `GET /api/v1/system/status/` (authenticated; verifies Django, PostgreSQL latency, ChromaDB heartbeat & vector count, Redis ping, Celery, Embedding model, LLM provider).
- **Structured Logs:** JSON-formatted application logs with correlation `X-Request-ID` headers; Docker `json-file` log rotation (`max-size: 25m`, `max-file: 5`) in `docker-compose.prod.yml`.
- **Optional Metrics Stack:** Start Prometheus, Grafana, cAdvisor, and Node Exporter via:
```bash
docker compose -f infrastructure/monitoring/docker-compose.monitoring.yml up -d
```
