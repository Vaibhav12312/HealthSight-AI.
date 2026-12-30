# Troubleshooting Guide

- **`django.db.utils.OperationalError` on startup:** Ensure PostgreSQL is running and `.env` matches `POSTGRES_HOST`, `POSTGRES_USER`, `POSTGRES_PASSWORD`. In Docker, `depends_on: condition: service_healthy` handles readiness automatically.
- **ChromaDB connection error:** For local dev without Docker, set `CHROMA_MODE=persistent` in `.env`. Inside Docker Compose, use `CHROMA_MODE=http` and `CHROMA_HOST=chromadb`.
- **Frontend CORS error:** Add your frontend origin (e.g., `http://localhost:5173`) to `CORS_ALLOWED_ORIGINS` in `.env` and restart Django.
- **Pytest coverage gate fails locally when running a single file:** Override with `pytest tests/test_auth.py --no-cov`.
- **LLM API key missing:** Keep `LLM_PROVIDER=mock` in `.env` for zero-cost local development and automated testing.
