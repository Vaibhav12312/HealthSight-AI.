from celery import shared_task

from .models import SystemEvent
from .services import HealthCheckService


@shared_task(name="system_monitoring.periodic_health_check")
def periodic_health_check_task():
    report = HealthCheckService.full_status()
    for name, detail in report["components"].items():
        SystemEvent.objects.create(
            service_name=name,
            status=detail.get("status", "DEGRADED"),
            latency_ms=detail.get("latency_ms"),
            details=detail,
        )
    return report["overall_status"]
