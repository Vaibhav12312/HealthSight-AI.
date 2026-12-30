from django.urls import path
from .views import SystemHealthView, SystemStatusView
urlpatterns = [path("health/", SystemHealthView.as_view(), name="system-health"), path("status/", SystemStatusView.as_view(), name="system-status")]
