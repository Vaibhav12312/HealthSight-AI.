from rest_framework import serializers
from .models import AuditLog

class AuditLogSerializer(serializers.ModelSerializer):
    user_full_name = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = ["id", "user", "user_email", "user_full_name", "action", "resource_type", "resource_id", "timestamp", "request_id", "ip_address", "outcome", "metadata"]
        read_only_fields = fields

    def get_user_full_name(self, obj):
        return (obj.user.get_full_name() or obj.user.email) if obj.user else (obj.user_email or "System")
