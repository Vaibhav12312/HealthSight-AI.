import uuid

from django.db import transaction
from django.db.models import Q

from apps.audit.services import AuditService
from common.exceptions import DomainValidationError
from common.permissions import RoleCodes, get_user_role_code

from .models import Patient


class PatientService:
    @staticmethod
    def generate_mrn() -> str:
        return f"MRN-{uuid.uuid4().hex[:8].upper()}"

    @staticmethod
    def scoped_queryset_for_user(user):
        qs = Patient.objects.select_related("department", "primary_physician").prefetch_related(
            "assigned_nurses"
        )
        role = get_user_role_code(user)
        if role in {
            RoleCodes.SUPER_ADMIN,
            RoleCodes.HOSPITAL_ADMIN,
            RoleCodes.RECEPTIONIST,
            RoleCodes.CLINICAL_ANALYST,
        }:
            return qs
        if role == RoleCodes.DOCTOR:
            query = Q(primary_physician=user)
            if getattr(user, "department_id", None):
                query |= Q(department_id=user.department_id)
            return qs.filter(query).distinct()
        if role == RoleCodes.NURSE:
            query = Q(assigned_nurses=user)
            if getattr(user, "department_id", None):
                query |= Q(department_id=user.department_id)
            return qs.filter(query).distinct()
        return qs.none()

    @classmethod
    @transaction.atomic
    def create_patient(cls, *, validated_data: dict, user, request=None) -> Patient:
        assigned_nurses = validated_data.pop("assigned_nurses", [])
        if not validated_data.get("mrn"):
            validated_data["mrn"] = cls.generate_mrn()
        if Patient.objects.filter(
            first_name__iexact=validated_data["first_name"],
            last_name__iexact=validated_data["last_name"],
            date_of_birth=validated_data["date_of_birth"],
        ).exists():
            raise DomainValidationError(
                "Potential duplicate patient detected with matching name and date of birth."
            )
        patient = Patient.objects.create(**validated_data)
        if assigned_nurses:
            patient.assigned_nurses.set(assigned_nurses)
        AuditService.log(
            action="PATIENT_CREATE",
            resource_type="Patient",
            resource_id=str(patient.id),
            user=user,
            request=request,
            metadata={"mrn": patient.mrn},
        )
        return patient

    @classmethod
    @transaction.atomic
    def update_patient(cls, *, instance: Patient, validated_data: dict, user, request=None) -> Patient:
        assigned_nurses = validated_data.pop("assigned_nurses", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if assigned_nurses is not None:
            instance.assigned_nurses.set(assigned_nurses)
        AuditService.log(
            action="PATIENT_UPDATE",
            resource_type="Patient",
            resource_id=str(instance.id),
            user=user,
            request=request,
            metadata={"mrn": instance.mrn},
        )
        return instance

    @classmethod
    @transaction.atomic
    def soft_delete_patient(cls, *, instance: Patient, user, request=None) -> None:
        instance.soft_delete()
        AuditService.log(
            action="PATIENT_SOFT_DELETE",
            resource_type="Patient",
            resource_id=str(instance.id),
            user=user,
            request=request,
            metadata={"mrn": instance.mrn},
        )
