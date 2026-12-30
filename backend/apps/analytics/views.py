from datetime import date

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import RoleCodes, get_user_role_code

from .services.analytics_service import AnalyticsService
from .services.data_quality_service import DataQualityEngine


def _parse_iso_date(raw: str | None, param_name: str) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Invalid {param_name}; expected YYYY-MM-DD.") from exc


class DashboardAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        raw_days = request.query_params.get("days", "30")
        try:
            days = max(1, min(int(raw_days), 365))
        except (TypeError, ValueError):
            return Response(
                {"success": False, "error": {"message": "Invalid 'days' query parameter; must be an integer."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"success": True, **AnalyticsService.get_dashboard_summary(days=days)})


class PopulationTrendsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            start_date = _parse_iso_date(request.query_params.get("start_date"), "start_date")
            end_date = _parse_iso_date(request.query_params.get("end_date"), "end_date")
        except ValueError as exc:
            return Response(
                {"success": False, "error": {"message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {
                "success": True,
                **AnalyticsService.get_population_trends(start_date=start_date, end_date=end_date),
            }
        )


class RiskDistributionView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "success": True,
                "risk_distribution": AnalyticsService.get_dashboard_summary()["risk_distribution"],
            }
        )


class DepartmentStatisticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "success": True,
                "department_statistics": AnalyticsService.get_dashboard_summary()["department_statistics"],
            }
        )


class DataQualityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        role = get_user_role_code(request.user)
        if role not in {
            RoleCodes.SUPER_ADMIN,
            RoleCodes.HOSPITAL_ADMIN,
            RoleCodes.CLINICAL_ANALYST,
            RoleCodes.DOCTOR,
            RoleCodes.AUDITOR,
        }:
            return Response(
                {"success": False, "error": {"message": "Insufficient permissions for data quality audit."}},
                status=status.HTTP_403_FORBIDDEN,
            )
        return Response({"success": True, **DataQualityEngine.run_django_audit()})
