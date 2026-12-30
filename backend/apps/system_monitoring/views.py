from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .services import HealthCheckService

class SystemHealthView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        data = HealthCheckService.liveness()
        return Response(data, status=status.HTTP_200_OK if data["status"] == "HEALTHY" else status.HTTP_503_SERVICE_UNAVAILABLE)

class SystemStatusView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        return Response({"success": True, **HealthCheckService.full_status()})
