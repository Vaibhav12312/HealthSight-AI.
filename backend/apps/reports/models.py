from django.conf import settings
from django.db import models
from apps.patients.models import Patient
from common.models import UUIDSoftDeleteModel

class Report(UUIDSoftDeleteModel):
    REPORT_TYPE_CHOICES = (("PATIENT_SUMMARY", "Patient Summary"), ("CLINICAL_ASSESSMENT", "Clinical Assessment"), ("RISK_ASSESSMENT", "Risk Assessment"), ("EMERGENCY_TRIAGE", "Emergency Triage"), ("POPULATION_ANALYTICS", "Population Analytics"), ("DATA_QUALITY", "Data Quality"), ("CSV_EXPORT", "CSV Export"))
    report_type = models.CharField(max_length=40, choices=REPORT_TYPE_CHOICES, db_index=True)
    title = models.CharField(max_length=255)
    file_format = models.CharField(max_length=10, default="PDF")
    patient = models.ForeignKey(Patient, on_delete=models.SET_NULL, null=True, blank=True, related_name="reports")
    generated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="generated_reports")
    file_path = models.CharField(max_length=500, blank=True, default="")
    status = models.CharField(max_length=20, default="READY")
    parameters = models.JSONField(default=dict, blank=True)
    download_count = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ["-created_at"]
