from rest_framework import serializers
from .models import RiskAssessment, RiskHistory

class RiskAssessmentInputSerializer(serializers.Serializer):
    patient_id = serializers.UUIDField()
    chief_complaint = serializers.CharField(max_length=255, required=False, default="Clinical Risk Evaluation")
    systolic_bp = serializers.FloatField(required=False, allow_null=True)
    diastolic_bp = serializers.FloatField(required=False, allow_null=True)
    heart_rate = serializers.FloatField(required=False, allow_null=True)
    oxygen_saturation = serializers.FloatField(required=False, allow_null=True)
    temperature_c = serializers.FloatField(required=False, allow_null=True)
    blood_glucose_mg_dl = serializers.FloatField(required=False, allow_null=True)
    bmi = serializers.FloatField(required=False, allow_null=True)
    smoking_status = serializers.CharField(required=False, allow_blank=True)
    chronic_conditions_count = serializers.IntegerField(required=False, allow_null=True, min_value=0)

class RiskHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskHistory
        fields = ["id", "risk_assessment", "risk_score", "risk_category", "delta_from_previous", "created_at"]

class RiskAssessmentSerializer(serializers.ModelSerializer):
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    assessed_by_name = serializers.SerializerMethodField()
    historical_comparison = serializers.SerializerMethodField()
    class Meta:
        model = RiskAssessment
        fields = [
            "id", "patient", "patient_mrn", "patient_name", "clinical_assessment", "assessed_by",
            "assessed_by_name", "model_name", "model_version", "is_validated_clinical_tool",
            "risk_score", "risk_category", "data_completeness_ratio", "uncertainty_note",
            "contributing_factors", "missing_data_indicators", "explanation", "limitations",
            "evidence_references", "input_snapshot", "historical_comparison", "created_at",
        ]
    def get_assessed_by_name(self, obj):
        return obj.assessed_by.get_full_name() if obj.assessed_by else "System"
    def get_historical_comparison(self, obj):
        return RiskHistorySerializer(obj.patient.risk_history.order_by("-created_at")[:6], many=True).data
