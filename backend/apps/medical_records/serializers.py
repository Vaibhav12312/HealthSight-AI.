from rest_framework import serializers
from .models import Allergy, Medication, PatientMedicalRecord, VitalSign

class PatientMedicalRecordSerializer(serializers.ModelSerializer):
    recorded_by_name = serializers.SerializerMethodField()
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    class Meta:
        model = PatientMedicalRecord
        fields = ["id", "patient", "patient_mrn", "recorded_by", "recorded_by_name", "record_type", "encounter_date", "diagnosis_code", "diagnosis_summary", "clinical_notes", "lab_metrics", "created_at", "updated_at"]
        read_only_fields = ["id", "recorded_by", "created_at", "updated_at"]
    def get_recorded_by_name(self, obj):
        return obj.recorded_by.get_full_name() if obj.recorded_by else "System"

class AllergySerializer(serializers.ModelSerializer):
    class Meta:
        model = Allergy
        fields = ["id", "patient", "allergen", "reaction", "severity", "is_active", "created_at"]

class MedicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medication
        fields = ["id", "patient", "name", "dosage", "frequency", "route", "start_date", "end_date", "prescribing_clinician", "is_active", "notes", "created_at"]

class VitalSignSerializer(serializers.ModelSerializer):
    recorded_by_name = serializers.SerializerMethodField()
    class Meta:
        model = VitalSign
        fields = ["id", "patient", "recorded_by", "recorded_by_name", "recorded_at", "systolic_bp", "diastolic_bp", "heart_rate", "respiratory_rate", "temperature_c", "oxygen_saturation", "blood_glucose_mg_dl", "pain_score", "notes", "created_at"]
        read_only_fields = ["id", "recorded_by", "created_at"]
    def get_recorded_by_name(self, obj):
        return obj.recorded_by.get_full_name() if obj.recorded_by else "System"
