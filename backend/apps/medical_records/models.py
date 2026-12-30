from django.conf import settings
from django.db import models
from apps.patients.models import Patient
from common.models import UUIDSoftDeleteModel

class PatientMedicalRecord(UUIDSoftDeleteModel):
    RECORD_TYPE_CHOICES = (("CONSULTATION", "Consultation"), ("LAB_RESULT", "Laboratory Result"), ("DISCHARGE_SUMMARY", "Discharge Summary"), ("IMAGING", "Imaging Report"), ("PROGRESS_NOTE", "Progress Note"))
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="medical_records")
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="recorded_medical_records")
    record_type = models.CharField(max_length=30, choices=RECORD_TYPE_CHOICES, default="CONSULTATION", db_index=True)
    encounter_date = models.DateTimeField(db_index=True)
    diagnosis_code = models.CharField(max_length=40, blank=True, default="")
    diagnosis_summary = models.CharField(max_length=255)
    clinical_notes = models.TextField(blank=True, default="")
    lab_metrics = models.JSONField(default=dict, blank=True)
    class Meta:
        ordering = ["-encounter_date"]

class Allergy(UUIDSoftDeleteModel):
    SEVERITY_CHOICES = (("MILD", "Mild"), ("MODERATE", "Moderate"), ("SEVERE", "Severe"), ("LIFE_THREATENING", "Life-Threatening"))
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="allergies")
    allergen = models.CharField(max_length=150)
    reaction = models.CharField(max_length=255)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default="MODERATE")
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)

class Medication(UUIDSoftDeleteModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="medications")
    name = models.CharField(max_length=150)
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    route = models.CharField(max_length=50, default="Oral")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    prescribing_clinician = models.CharField(max_length=150, blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True, default="")

class VitalSign(UUIDSoftDeleteModel):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="vital_signs")
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    recorded_at = models.DateTimeField(db_index=True)
    systolic_bp = models.PositiveSmallIntegerField(null=True, blank=True)
    diastolic_bp = models.PositiveSmallIntegerField(null=True, blank=True)
    heart_rate = models.PositiveSmallIntegerField(null=True, blank=True)
    respiratory_rate = models.PositiveSmallIntegerField(null=True, blank=True)
    temperature_c = models.FloatField(null=True, blank=True)
    oxygen_saturation = models.FloatField(null=True, blank=True)
    blood_glucose_mg_dl = models.FloatField(null=True, blank=True)
    pain_score = models.PositiveSmallIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")
    class Meta:
        ordering = ["-recorded_at"]
