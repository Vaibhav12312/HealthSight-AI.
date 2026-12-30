from django.urls import path
from .views import DashboardAnalyticsView, DataQualityView, DepartmentStatisticsView, PopulationTrendsView, RiskDistributionView
urlpatterns = [
    path("dashboard/", DashboardAnalyticsView.as_view(), name="analytics-dashboard"),
    path("population/trends/", PopulationTrendsView.as_view(), name="analytics-population-trends"),
    path("risk-distribution/", RiskDistributionView.as_view(), name="analytics-risk-distribution"),
    path("department-statistics/", DepartmentStatisticsView.as_view(), name="analytics-department-stats"),
    path("data-quality/", DataQualityView.as_view(), name="analytics-data-quality"),
]
