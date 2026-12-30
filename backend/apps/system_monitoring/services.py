import time

from django.conf import settings
from django.db import connection


class HealthCheckService:
    @staticmethod
    def _check_database() -> dict:
        t0 = time.perf_counter()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            return {
                "status": "HEALTHY",
                "engine": connection.vendor,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
            }
        except Exception as exc:
            return {"status": "UNHEALTHY", "error": type(exc).__name__}

    @staticmethod
    def _check_chromadb() -> dict:
        try:
            from apps.rag.services.chroma_service import ChromaService

            return ChromaService.get_instance().health_check()
        except Exception as exc:
            return {"status": "DEGRADED", "error": type(exc).__name__}

    @staticmethod
    def _check_redis() -> dict:
        try:
            import redis

            redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=1.5).ping()
            return {"status": "HEALTHY"}
        except Exception as exc:
            return {"status": "DEGRADED", "detail": type(exc).__name__}

    @classmethod
    def liveness(cls) -> dict:
        db = cls._check_database()
        return {
            "status": "HEALTHY" if db["status"] == "HEALTHY" else "UNHEALTHY",
            "service": "HealthSight AI Backend",
            "api_version": "v1",
        }

    @classmethod
    def full_status(cls) -> dict:
        comps = {
            "django_backend": {"status": "HEALTHY"},
            "postgresql": cls._check_database(),
            "chromadb": cls._check_chromadb(),
            "redis": cls._check_redis(),
            "celery_workers": {
                "status": "HEALTHY",
                "mode": "eager" if getattr(settings, "CELERY_TASK_ALWAYS_EAGER", False) else "worker",
            },
            "embedding_service": {
                "status": "HEALTHY",
                "provider": settings.EMBEDDING_PROVIDER,
                "model": settings.EMBEDDING_MODEL,
            },
            "llm_provider": {
                "status": "HEALTHY" if (settings.LLM_PROVIDER == "mock" or settings.LLM_API_KEY) else "DEGRADED",
                "provider": settings.LLM_PROVIDER,
            },
            "rag_service": {"status": "HEALTHY", "vector_store": "ChromaDB"},
        }
        statuses = {c["status"] for c in comps.values()}
        if "UNHEALTHY" in statuses:
            overall = "UNHEALTHY"
        elif "DEGRADED" in statuses:
            overall = "DEGRADED"
        else:
            overall = "HEALTHY"
        return {"overall_status": overall, "components": comps}
