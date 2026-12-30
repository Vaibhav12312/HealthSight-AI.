from django.urls import path
from .views import AnalyticsReportView, CSVExportView, EmergencyReportView, PatientSummaryReportView, ReportDownloadView, ReportListView, RiskReportView
urlpatterns = [
    path("patient-summary/", PatientSummaryReportView.as_view(), name="report-patient-summary"),
    path("risk-report/", RiskReportView.as_view(), name="report-risk"),
    path("emergency-report/", EmergencyReportView.as_view(), name="report-emergency"),
    path("analytics-report/", AnalyticsReportView.as_view(), name="report-analytics"),
    path("export-csv/", CSVExportView.as_view(), name="report-export-csv"),
    path("", ReportListView.as_view(), name="report-list"),
    path("<uuid:pk>/download/", ReportDownloadView.as_view(), name="report-download"),
]
