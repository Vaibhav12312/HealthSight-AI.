import logging
from .models import AuditLog

logger = logging.getLogger(__name__)
SENSITIVE_KEYS = {"password", "token", "access", "refresh", "secret", "api_key", "authorization", "ssn"}


def sanitize_metadata(metadata: dict | None) -> dict:
    if not metadata or not isinstance(metadata, dict):
        return {}
    cleaned = {}
    for k, v in metadata.items():
        if any(s in str(k).lower() for s in SENSITIVE_KEYS):
            cleaned[k] = "[REDACTED]"
        elif isinstance(v, dict):
            cleaned[k] = sanitize_metadata(v)
        else:
            cleaned[k] = v
    return cleaned


class AuditService:
    @staticmethod
    def _extract_ip(request):
        if not request:
            return None
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        return xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")

    @classmethod
    def log(cls, *, action: str, resource_type: str, resource_id: str = "", user=None, request=None, outcome: str = "SUCCESS", metadata: dict | None = None):
        actor = user
        if actor is None and request is not None:
            req_user = getattr(request, "user", None)
            if req_user and getattr(req_user, "is_authenticated", False):
                actor = req_user
        request_id = getattr(request, "request_id", "") if request else ""
        ip_address = cls._extract_ip(request)
        email = getattr(actor, "email", "") if actor else (metadata or {}).get("email", "")
        try:
            return AuditLog.objects.create(
                user=actor, user_email=email, action=action, resource_type=resource_type,
                resource_id=str(resource_id) if resource_id else "", request_id=request_id,
                ip_address=ip_address, outcome=outcome, metadata=sanitize_metadata(metadata),
            )
        except Exception:
            logger.exception("Failed to write AuditLog entry for action=%s", action)
            return None
