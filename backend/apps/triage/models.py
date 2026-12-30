from django.conf import settings
from django.db import models
from apps.patients.models import Patient
from common.models import UUIDSoftDeleteModel

class TriageAssessment(UUIDSoftDeleteModel):
    TRIAGE_LEVEL_CHOICES = (
        ("LEVEL_1_IMMEDIATE", "Level 1 - Immediate Resuscitation Alert"),
        ("LEVEL_2_EMERGENT", "Level 2 - Emergent / High Acuity"),
        ("LEVEL_3_URGENT", "Level 3 - Urgent"),
        ("LEVEL_4_LESS_URGENT", "Level 4 - Less Urgent"),
        ("LEVEL_5_NON_URGENT", "Level 5 - Non-Urgent"),
    )
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="triage_assessments")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="created_triages")
    chief_complaint = models.CharField(max_length=255)
    symptoms = models.JSONField(default=list)
    vitals_snapshot = models.JSONField(default=dict)
    clinical_observations = models.TextField(blank=True, default="")
    protocol_name = models.CharField(max_length=120, default="Configurable 5-Tier Triage Template (Demo)")
    protocol_version = models.CharField(max_length=40, default="1.0-configurable")
    algorithmic_suggestion = models.CharField(max_length=30, choices=TRIAGE_LEVEL_CHOICES, db_index=True)
    clinician_approved_level = models.CharField(max_length=30, choices=TRIAGE_LEVEL_CHOICES, blank=True, default="", db_index=True)
    clinician_reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_triages")
    clinician_approved_at = models.DateTimeField(null=True, blank=True)
    escalation_required = models.BooleanField(default=False, db_index=True)
    escalation_warnings = models.JSONField(default=list)
    risk_indicators = models.JSONField(default=list)
    explanation = models.TextField()
    class Meta:
        ordering = ["-created_at"]
