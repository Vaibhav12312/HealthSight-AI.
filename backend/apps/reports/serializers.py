from rest_framework import serializers
from .models import Report

class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ["id", "report_type", "title", "file_format", "patient", "generated_by", "status", "parameters", "download_count", "created_at"]

class PatientReportRequestSerializer(serializers.Serializer):
    patient_id = serializers.UUIDField()
