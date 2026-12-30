from django.conf import settings
from django.db import models
from common.models import UUIDSoftDeleteModel

class MedicalDocument(UUIDSoftDeleteModel):
    STATUS_CHOICES = (("PENDING", "Pending"), ("PROCESSING", "Processing"), ("INDEXED", "Indexed"), ("FAILED", "Failed"))
    title = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True, default="")
    category = models.CharField(max_length=100, default="General Clinical Reference", db_index=True)
    file = models.FileField(upload_to="uploads/medical_documents/%Y/%m/")
    file_type = models.CharField(max_length=16, db_index=True)
    file_size_bytes = models.BigIntegerField(default=0)
    sha256_hash = models.CharField(max_length=64, db_index=True)
    version = models.CharField(max_length=32, default="1.0")
    is_educational_demo = models.BooleanField(default=True)
    ingestion_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING", db_index=True)
    chunk_count = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True, default="")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="uploaded_documents")
    class Meta:
        ordering = ["-created_at"]
