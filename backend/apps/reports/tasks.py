from datetime import timedelta
from pathlib import Path

from celery import shared_task
from django.conf import settings
from django.utils import timezone

from .models import Report


@shared_task(name="reports.cleanup_expired_reports")
def cleanup_expired_reports_task(retention_days: int = 30):
    cutoff = timezone.now() - timedelta(days=retention_days)
    reports_root = (Path(settings.MEDIA_ROOT) / "reports").resolve()
    removed = 0
    for report in Report.objects.filter(created_at__lt=cutoff):
        if report.file_path:
            fp = Path(report.file_path).resolve()
            if fp.is_relative_to(reports_root) and fp.exists():
                fp.unlink(missing_ok=True)
        report.soft_delete()
        removed += 1
    return {"cleaned_reports": removed}
