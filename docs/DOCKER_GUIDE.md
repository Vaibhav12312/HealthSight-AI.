# Docker & Containerization Guide

## Services Overview
| Service | Image / Build | Persistence / Network |
| :--- | :--- | :--- |
| `postgres` | `postgres:16-alpine` | Named volume `postgres_data`, `internal_net` only |
| `chromadb` | `chromadb/chroma:0.5.20` | Named volume `chroma_data`, `internal_net` only |
| `redis` | `redis:7-alpine` | Named volume `redis_data`, `internal_net` only |
| `backend` | `backend/Dockerfile` (multi-stage, non-root `appuser`) | `media_data`, `static_data`, waits on DB/Redis/Chroma health |
| `celery_worker` & `celery_beat` | `backend/Dockerfile` | Connects to Redis broker on `internal_net` |
| `frontend` | `frontend/Dockerfile` (Node 20 build -> Nginx unprivileged port 8080) | `web_net` |
| `nginx` | `nginx:1.27-alpine` | Public HTTP/HTTPS reverse proxy routing `/` -> frontend and `/api/` -> backend |

## Essential Docker Compose Commands
```bash
docker compose build       # Build multi-stage backend & frontend images
docker compose up -d       # Start all 8 services in detached mode
docker compose ps          # Inspect container statuses and healthchecks
docker compose logs -f     # Tail live structured logs across all containers
docker compose down        # Stop and remove containers/networks (PRESERVES data volumes)
docker compose down -v     # DESTRUCTIVE: stops containers AND DELETES persistent volumes!
```
> **Warning:** `docker compose down` safely stops services while preserving PostgreSQL and ChromaDB volumes. `docker compose down -v` permanently deletes `postgres_data`, `chroma_data`, `redis_data`, and `media_data`—NEVER run `-v` in staging or production!
