from pathlib import Path

from django.conf import settings
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assessments.models import RiskAssessment
from apps.audit.models import AuditLog
from apps.audit.services import AuditService
from apps.patients.services import PatientService
from common.permissions import RoleCodes, get_user_role_code

from .models import Report
from .serializers import PatientReportRequestSerializer, ReportSerializer
from .services.report_service import ReportService


class PatientSummaryReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PatientReportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        patient = get_object_or_404(
            PatientService.scoped_queryset_for_user(request.user),
            id=serializer.validated_data["patient_id"],
        )
        report = ReportService.generate_patient_summary_pdf(
            patient=patient, user=request.user, request=request
        )
        return Response({"success": True, "report": ReportSerializer(report).data}, status=status.HTTP_201_CREATED)


class RiskReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PatientReportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        patient = get_object_or_404(
            PatientService.scoped_queryset_for_user(request.user),
            id=serializer.validated_data["patient_id"],
        )
        report = ReportService.generate_risk_report_pdf(
            patient=patient, user=request.user, request=request
        )
        return Response({"success": True, "report": ReportSerializer(report).data}, status=status.HTTP_201_CREATED)


class EmergencyReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PatientReportRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        patient = get_object_or_404(
            PatientService.scoped_queryset_for_user(request.user),
            id=serializer.validated_data["patient_id"],
        )
        report = ReportService.generate_emergency_triage_pdf(
            patient=patient, user=request.user, request=request
        )
        return Response({"success": True, "report": ReportSerializer(report).data}, status=status.HTTP_201_CREATED)


class AnalyticsReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        report = ReportService.generate_analytics_pdf(user=request.user, request=request)
        return Response({"success": True, "report": ReportSerializer(report).data}, status=status.HTTP_201_CREATED)


class CSVExportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        export_type = str(request.data.get("export_type", "patients")).lower()
        role = get_user_role_code(request.user)
        if export_type == "patients":
            rows = list(
                PatientService.scoped_queryset_for_user(request.user).values(
                    "mrn", "first_name", "last_name", "gender", "status", "primary_diagnosis_category"
                )
            )
        elif export_type == "assessments":
            rows = list(
                RiskAssessment.objects.filter(
                    patient__in=PatientService.scoped_queryset_for_user(request.user)
                ).values("id", "patient__mrn", "risk_score", "risk_category")
            )
        elif export_type == "audit":
            if role not in {RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN, RoleCodes.AUDITOR}:
                return Response(
                    {"success": False, "error": {"message": "Audit export requires Auditor/Admin role."}},
                    status=status.HTTP_403_FORBIDDEN,
                )
            rows = list(
                AuditLog.objects.values("timestamp", "user_email", "action", "resource_type", "outcome")[:1000]
            )
        else:
            return Response(
                {"success": False, "error": {"message": "Unsupported export_type."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        report = ReportService.generate_csv_export(
            export_type=export_type, rows=rows, user=request.user, request=request
        )
        return Response({"success": True, "report": ReportSerializer(report).data}, status=status.HTTP_201_CREATED)


class ReportListView(generics.ListAPIView):
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        role = get_user_role_code(self.request.user)
        qs = Report.objects.all()
        if role in {RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN, RoleCodes.AUDITOR}:
            return qs
        return qs.filter(generated_by=self.request.user)


class ReportDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        report = get_object_or_404(Report, id=pk)
        role = get_user_role_code(request.user)
        if report.generated_by_id != request.user.id and role not in {
            RoleCodes.SUPER_ADMIN,
            RoleCodes.HOSPITAL_ADMIN,
            RoleCodes.AUDITOR,
        }:
            return Response(
                {"success": False, "error": {"message": "Not authorized."}},
                status=status.HTTP_403_FORBIDDEN,
            )

        reports_root = (Path(settings.MEDIA_ROOT) / "reports").resolve()
        file_path = Path(report.file_path).resolve()
        if not file_path.is_relative_to(reports_root) or not file_path.exists():
            return Response(
                {"success": False, "error": {"message": "Report file unavailable."}},
                status=status.HTTP_404_NOT_FOUND,
            )

        report.download_count += 1
        report.save(update_fields=["download_count"])
        AuditService.log(
            action="REPORT_DOWNLOAD",
            resource_type="Report",
            resource_id=str(report.id),
            user=request.user,
            request=request,
        )
        content_type = "application/pdf" if report.file_format == "PDF" else "text/csv"
        return FileResponse(
            file_path.open("rb"),
            as_attachment=True,
            filename=file_path.name,
            content_type=content_type,
        )
