from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.patients.services import PatientService
from common.permissions import IsClinicalStaff
from .models import RiskAssessment
from .serializers import RiskAssessmentInputSerializer, RiskAssessmentSerializer
from .services.assessment_service import AssessmentService

class RunRiskAssessmentView(APIView):
    permission_classes = [IsClinicalStaff]
    def post(self, request):
        s = RiskAssessmentInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data
        patient = get_object_or_404(PatientService.scoped_queryset_for_user(request.user), id=data.pop("patient_id"))
        cc = data.pop("chief_complaint", "Clinical Risk Evaluation")
        assessment = AssessmentService.run_risk_assessment(patient=patient, custom_inputs=data, chief_complaint=cc, user=request.user, request=request)
        return Response({"success": True, "assessment": RiskAssessmentSerializer(assessment).data}, status=status.HTTP_201_CREATED)

class AssessmentListView(generics.ListAPIView):
    serializer_class = RiskAssessmentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["patient", "risk_category"]
    def get_queryset(self):
        return RiskAssessment.objects.select_related("patient", "assessed_by").filter(patient__in=PatientService.scoped_queryset_for_user(self.request.user))

class AssessmentDetailView(generics.RetrieveAPIView):
    serializer_class = RiskAssessmentSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return RiskAssessment.objects.select_related("patient", "assessed_by").filter(patient__in=PatientService.scoped_queryset_for_user(self.request.user))
