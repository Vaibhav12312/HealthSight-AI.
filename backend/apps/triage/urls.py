from django.urls import path
from .views import TriageApproveView, TriageAssessView, TriageHistoryView
urlpatterns = [
    path("assess/", TriageAssessView.as_view(), name="triage-assess"),
    path("<uuid:pk>/approve/", TriageApproveView.as_view(), name="triage-approve"),
    path("history/", TriageHistoryView.as_view(), name="triage-history"),
]
