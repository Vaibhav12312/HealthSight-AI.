from rest_framework import serializers
from .models import MedicalDocument

class MedicalDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.SerializerMethodField()
    class Meta:
        model = MedicalDocument
        fields = ["id", "title", "description", "category", "file_type", "file_size_bytes", "sha256_hash", "version", "is_educational_demo", "ingestion_status", "chunk_count", "error_message", "uploaded_by", "uploaded_by_name", "created_at", "updated_at"]
    def get_uploaded_by_name(self, obj):
        return obj.uploaded_by.get_full_name() if obj.uploaded_by else "System"

class MedicalDocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    title = serializers.CharField(max_length=255)
    category = serializers.CharField(max_length=100, required=False, default="General Clinical Reference")
    description = serializers.CharField(required=False, allow_blank=True, default="")
    version = serializers.CharField(max_length=32, required=False, default="1.0")
