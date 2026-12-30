from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.patients.services import PatientService
from common.permissions import IsClinicalStaff
from .models import TriageAssessment
from .serializers import TriageApproveSerializer, TriageAssessmentSerializer, TriageCreateSerializer
from .services.triage_service import TriageService

class TriageAssessView(APIView):
    permission_classes = [IsClinicalStaff]
    def post(self, request):
        s = TriageCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        patient = get_object_or_404(PatientService.scoped_queryset_for_user(request.user), id=d["patient_id"])
        t = TriageService.create_triage(patient=patient, chief_complaint=d["chief_complaint"], symptoms=d.get("symptoms", []), vitals=d.get("vitals", {}), clinical_observations=d.get("clinical_observations", ""), user=request.user, request=request)
        return Response({"success": True, "triage": TriageAssessmentSerializer(t).data}, status=status.HTTP_201_CREATED)

class TriageApproveView(APIView):
    permission_classes = [IsClinicalStaff]
    def post(self, request, pk):
        s = TriageApproveSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        t = get_object_or_404(TriageAssessment.objects.filter(patient__in=PatientService.scoped_queryset_for_user(request.user)), id=pk)
        updated = TriageService.approve_triage(triage=t, approved_level=s.validated_data["clinician_approved_level"], user=request.user, request=request)
        return Response({"success": True, "triage": TriageAssessmentSerializer(updated).data})

class TriageHistoryView(generics.ListAPIView):
    serializer_class = TriageAssessmentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["patient", "algorithmic_suggestion", "escalation_required"]
    def get_queryset(self):
        return TriageAssessment.objects.select_related("patient").filter(patient__in=PatientService.scoped_queryset_for_user(self.request.user))
