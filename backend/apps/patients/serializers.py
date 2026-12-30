from rest_framework import serializers
from .models import Patient

class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    bmi = serializers.ReadOnlyField()
    department_name = serializers.CharField(source="department.name", read_only=True, default="")
    primary_physician_name = serializers.SerializerMethodField()
    latest_risk_category = serializers.SerializerMethodField()

    class Meta:
        model = Patient
        fields = [
            "id", "mrn", "first_name", "last_name", "full_name", "date_of_birth", "age", "gender",
            "blood_group", "phone_number", "email", "address", "emergency_contact_name",
            "emergency_contact_phone", "primary_diagnosis_category", "status", "department",
            "department_name", "primary_physician", "primary_physician_name", "assigned_nurses",
            "smoking_status", "height_cm", "weight_kg", "bmi", "latest_risk_category",
            "is_synthetic", "created_at", "updated_at",
        ]
        extra_kwargs = {"mrn": {"required": False}}

    def get_primary_physician_name(self, obj):
        return (obj.primary_physician.get_full_name() or obj.primary_physician.email) if obj.primary_physician else "Unassigned"

    def get_latest_risk_category(self, obj):
        latest = obj.risk_assessments.order_by("-created_at").first()
        return latest.risk_category if latest else None
