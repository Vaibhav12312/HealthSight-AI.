from django.db import models
from common.models import TimeStampedModel

class SystemEvent(TimeStampedModel):
    service_name = models.CharField(max_length=80, db_index=True)
    status = models.CharField(max_length=20, db_index=True)
    latency_ms = models.FloatField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    class Meta:
        ordering = ["-created_at"]
