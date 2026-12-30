from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.audit.models import AuditLog
from apps.audit.serializers import AuditLogSerializer
from apps.audit.services import AuditService
from common.permissions import IsPatientAuthorized, RoleCodes, get_user_role_code
from .serializers import PatientSerializer
from .services import PatientService


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated, IsPatientAuthorized]
    filterset_fields = ["status", "gender", "department", "primary_diagnosis_category", "blood_group"]
    search_fields = ["mrn", "first_name", "last_name", "email", "phone_number", "primary_diagnosis_category"]
    ordering_fields = ["created_at", "last_name", "date_of_birth", "status"]

    def get_queryset(self):
        return PatientService.scoped_queryset_for_user(self.request.user)

    def create(self, request, *args, **kwargs):
        if get_user_role_code(request.user) not in {RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN, RoleCodes.DOCTOR, RoleCodes.RECEPTIONIST}:
            return Response({"success": False, "error": {"message": "Permission denied."}}, status=403)
        s = self.get_serializer(data=request.data)
        s.is_valid(raise_exception=True)
        patient = PatientService.create_patient(validated_data=s.validated_data, user=request.user, request=request)
        return Response(self.get_serializer(patient).data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        AuditService.log(action="PATIENT_VIEW", resource_type="Patient", resource_id=str(instance.id), user=request.user, request=request, metadata={"mrn": instance.mrn})
        return Response(self.get_serializer(instance).data)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        s = self.get_serializer(instance, data=request.data, partial=partial)
        s.is_valid(raise_exception=True)
        patient = PatientService.update_patient(instance=instance, validated_data=s.validated_data, user=request.user, request=request)
        return Response(self.get_serializer(patient).data)

    def destroy(self, request, *args, **kwargs):
        if get_user_role_code(request.user) not in {RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN}:
            return Response({"success": False, "error": {"message": "Only administrators can archive patients."}}, status=403)
        PatientService.soft_delete_patient(instance=self.get_object(), user=request.user, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"], url_path="activity")
    def activity(self, request, pk=None):
        patient = self.get_object()
        logs = AuditLog.objects.filter(resource_id=str(patient.id)).order_by("-timestamp")[:50]
        return Response({"success": True, "results": AuditLogSerializer(logs, many=True).data})
