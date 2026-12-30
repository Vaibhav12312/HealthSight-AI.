from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.patients.services import PatientService
from common.permissions import IsClinicalStaff
from .models import Allergy, Medication, PatientMedicalRecord, VitalSign
from .serializers import AllergySerializer, MedicationSerializer, PatientMedicalRecordSerializer, VitalSignSerializer
from .services import MedicalRecordService

class PatientMedicalRecordViewSet(viewsets.ModelViewSet):
    serializer_class = PatientMedicalRecordSerializer
    filterset_fields = ["patient", "record_type"]
    search_fields = ["diagnosis_summary", "diagnosis_code", "clinical_notes"]
    def get_queryset(self):
        return PatientMedicalRecord.objects.select_related("patient", "recorded_by").filter(patient__in=PatientService.scoped_queryset_for_user(self.request.user))
    def get_permissions(self):
        return [IsClinicalStaff()] if self.action in ("create", "update", "partial_update", "destroy") else [IsAuthenticated()]
    def create(self, request, *args, **kwargs):
        s = self.get_serializer(data=request.data)
        s.is_valid(raise_exception=True)
        return Response(self.get_serializer(MedicalRecordService.create_record(validated_data=s.validated_data, user=request.user, request=request)).data, status=201)
    def perform_destroy(self, instance):
        instance.soft_delete()

class AllergyViewSet(viewsets.ModelViewSet):
    serializer_class = AllergySerializer
    filterset_fields = ["patient", "severity", "is_active"]
    def get_permissions(self):
        return [IsClinicalStaff()] if self.action in ("create", "update", "partial_update", "destroy") else [IsAuthenticated()]
    def get_queryset(self):
        return Allergy.objects.filter(patient__in=PatientService.scoped_queryset_for_user(self.request.user))
    def perform_destroy(self, instance):
        instance.soft_delete()

class MedicationViewSet(viewsets.ModelViewSet):
    serializer_class = MedicationSerializer
    filterset_fields = ["patient", "is_active"]
    def get_permissions(self):
        return [IsClinicalStaff()] if self.action in ("create", "update", "partial_update", "destroy") else [IsAuthenticated()]
    def get_queryset(self):
        return Medication.objects.filter(patient__in=PatientService.scoped_queryset_for_user(self.request.user))
    def perform_destroy(self, instance):
        instance.soft_delete()

class VitalSignViewSet(viewsets.ModelViewSet):
    serializer_class = VitalSignSerializer
    filterset_fields = ["patient"]
    def get_permissions(self):
        return [IsClinicalStaff()] if self.action in ("create", "update", "partial_update", "destroy") else [IsAuthenticated()]
    def get_queryset(self):
        return VitalSign.objects.select_related("recorded_by").filter(patient__in=PatientService.scoped_queryset_for_user(self.request.user))
    def create(self, request, *args, **kwargs):
        s = self.get_serializer(data=request.data)
        s.is_valid(raise_exception=True)
        return Response(self.get_serializer(MedicalRecordService.record_vitals(validated_data=s.validated_data, user=request.user, request=request)).data, status=201)
    def perform_destroy(self, instance):
        instance.soft_delete()
