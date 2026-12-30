from rest_framework import generics
from common.permissions import IsAuditorOrAdmin
from .models import AuditLog
from .serializers import AuditLogSerializer

class AuditLogListView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuditorOrAdmin]
    filterset_fields = ["action", "resource_type", "outcome", "user"]
    search_fields = ["action", "resource_type", "resource_id", "user_email", "request_id"]
    ordering_fields = ["timestamp", "action", "outcome"]

    def get_queryset(self):
        return AuditLog.objects.select_related("user").all()
