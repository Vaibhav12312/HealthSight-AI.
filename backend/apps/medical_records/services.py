from django.db import transaction
from django.utils import timezone
from apps.audit.services import AuditService
from common.exceptions import DomainValidationError
from common.validators import validate_vital_values
from .models import PatientMedicalRecord, VitalSign

class MedicalRecordService:
    @staticmethod
    @transaction.atomic
    def create_record(*, validated_data: dict, user, request=None) -> PatientMedicalRecord:
        record = PatientMedicalRecord.objects.create(recorded_by=user, **validated_data)
        AuditService.log(action="MEDICAL_RECORD_CREATE", resource_type="PatientMedicalRecord", resource_id=str(record.id), user=user, request=request)
        return record

    @staticmethod
    @transaction.atomic
    def record_vitals(*, validated_data: dict, user, request=None) -> VitalSign:
        errors = validate_vital_values(validated_data)
        if errors:
            raise DomainValidationError("; ".join(errors))
        validated_data.setdefault("recorded_at", timezone.now())
        vital = VitalSign.objects.create(recorded_by=user, **validated_data)
        AuditService.log(action="VITAL_SIGN_RECORD", resource_type="VitalSign", resource_id=str(vital.id), user=user, request=request)
        return vital
