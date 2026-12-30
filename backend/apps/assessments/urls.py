from django.urls import path
from .views import AssessmentDetailView, AssessmentListView, RunRiskAssessmentView
urlpatterns = [
    path("risk/", RunRiskAssessmentView.as_view(), name="assessments-run-risk"),
    path("", AssessmentListView.as_view(), name="assessments-list"),
    path("<uuid:pk>/", AssessmentDetailView.as_view(), name="assessments-detail"),
]
