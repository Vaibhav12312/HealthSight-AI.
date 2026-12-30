from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AllergyViewSet, MedicationViewSet, PatientMedicalRecordViewSet, VitalSignViewSet
router = DefaultRouter()
router.register("allergies", AllergyViewSet, basename="allergies")
router.register("medications", MedicationViewSet, basename="medications")
router.register("vitals", VitalSignViewSet, basename="vitals")
router.register("", PatientMedicalRecordViewSet, basename="medical-records")
urlpatterns = [path("", include(router.urls))]
