from django.conf import settings
from django.db import models
from apps.patients.models import Patient
from common.models import TimeStampedModel, UUIDSoftDeleteModel

class ClinicalAssessment(UUIDSoftDeleteModel):
    STATUS_CHOICES = (("PENDING", "Pending Review"), ("COMPLETED", "Completed"), ("REVIEWED", "Clinician Reviewed"))
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="clinical_assessments")
    assessor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="clinical_assessments")
    chief_complaint = models.CharField(max_length=255)
    clinical_summary = models.TextField(blank=True, default="")
    structured_inputs = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING", db_index=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_assessments")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        ordering = ["-created_at"]

class RiskAssessment(UUIDSoftDeleteModel):
    RISK_CATEGORY_CHOICES = (("LOW", "Low Risk"), ("MODERATE", "Moderate Risk"), ("HIGH", "High Risk"), ("CRITICAL", "Critical Risk"))
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="risk_assessments")
    clinical_assessment = models.ForeignKey(ClinicalAssessment, on_delete=models.SET_NULL, null=True, blank=True, related_name="risk_assessments")
    assessed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="risk_assessments")
    model_name = models.CharField(max_length=150, default="HealthSight-Educational-Risk-Model")
    model_version = models.CharField(max_length=40, default="1.0.0-simulated")
    is_validated_clinical_tool = models.BooleanField(default=False)
    risk_score = models.FloatField()
    risk_category = models.CharField(max_length=20, choices=RISK_CATEGORY_CHOICES, db_index=True)
    data_completeness_ratio = models.FloatField(default=1.0)
    uncertainty_note = models.TextField(default="")
    contributing_factors = models.JSONField(default=list)
    missing_data_indicators = models.JSONField(default=list)
    explanation = models.TextField()
    limitations = models.TextField()
    evidence_references = models.JSONField(default=list)
    input_snapshot = models.JSONField(default=dict)
    class Meta:
        ordering = ["-created_at"]

class RiskHistory(TimeStampedModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="risk_history")
    risk_assessment = models.ForeignKey(RiskAssessment, on_delete=models.CASCADE, related_name="history_entries")
    risk_score = models.FloatField()
    risk_category = models.CharField(max_length=20, db_index=True)
    delta_from_previous = models.FloatField(null=True, blank=True)
    class Meta:
        ordering = ["-created_at"]
