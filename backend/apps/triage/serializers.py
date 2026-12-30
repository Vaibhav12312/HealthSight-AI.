from rest_framework import serializers
from .models import TriageAssessment

class TriageCreateSerializer(serializers.Serializer):
    patient_id = serializers.UUIDField()
    chief_complaint = serializers.CharField(max_length=255)
    symptoms = serializers.ListField(child=serializers.CharField(max_length=120), required=False, default=list)
    vitals = serializers.DictField(required=False, default=dict)
    clinical_observations = serializers.CharField(required=False, allow_blank=True, default="")

class TriageApproveSerializer(serializers.Serializer):
    clinician_approved_level = serializers.ChoiceField(choices=TriageAssessment.TRIAGE_LEVEL_CHOICES)

class TriageAssessmentSerializer(serializers.ModelSerializer):
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    class Meta:
        model = TriageAssessment
        fields = [
            "id", "patient", "patient_mrn", "patient_name", "chief_complaint", "symptoms", "vitals_snapshot",
            "clinical_observations", "protocol_name", "protocol_version", "algorithmic_suggestion",
            "clinician_approved_level", "clinician_approved_at", "escalation_required",
            "escalation_warnings", "risk_indicators", "explanation", "created_at",
        ]
