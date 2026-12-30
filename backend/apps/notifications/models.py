from django.conf import settings
from django.db import models
from common.models import TimeStampedModel

class Notification(TimeStampedModel):
    SEVERITY_CHOICES = (("INFO", "Info"), ("WARNING", "Warning"), ("CRITICAL", "Critical"))
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="INFO", db_index=True)
    category = models.CharField(max_length=50, default="SYSTEM", db_index=True)
    is_read = models.BooleanField(default=False, db_index=True)
    resource_type = models.CharField(max_length=60, blank=True, default="")
    resource_id = models.CharField(max_length=128, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
