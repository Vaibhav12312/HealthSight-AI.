from django.db import transaction
from django.utils import timezone
from apps.audit.services import AuditService
from apps.notifications.services import NotificationService
from apps.patients.models import Patient
from common.exceptions import DomainValidationError
from common.validators import validate_vital_values
from ..models import TriageAssessment
from .protocol_engine import ConfigurableTriageEngine

class TriageService:
    @classmethod
    @transaction.atomic
    def create_triage(cls, *, patient: Patient, chief_complaint: str, symptoms: list[str], vitals: dict, clinical_observations: str, user, request=None) -> TriageAssessment:
        errors = validate_vital_values(vitals or {})
        if errors:
            raise DomainValidationError("; ".join(errors))
        sugg = ConfigurableTriageEngine.evaluate(symptoms=symptoms, vitals=vitals or {})
        t = TriageAssessment.objects.create(
            patient=patient, created_by=user, chief_complaint=chief_complaint, symptoms=symptoms or [],
            vitals_snapshot=vitals or {}, clinical_observations=clinical_observations or "",
            protocol_name=sugg.protocol_name, protocol_version=sugg.protocol_version,
            algorithmic_suggestion=sugg.algorithmic_suggestion, escalation_required=sugg.escalation_required,
            escalation_warnings=sugg.escalation_warnings, risk_indicators=sugg.risk_indicators, explanation=sugg.explanation,
        )
        if sugg.escalation_required and patient.primary_physician:
            NotificationService.notify_user(recipient=patient.primary_physician, title=f"TRIAGE ESCALATION: {patient.mrn}", message=f"Algorithmic triage flagged {sugg.algorithmic_suggestion}.", severity="CRITICAL", category="TRIAGE", resource_type="TriageAssessment", resource_id=str(t.id))
        AuditService.log(action="TRIAGE_ASSESSMENT_CREATE", resource_type="TriageAssessment", resource_id=str(t.id), user=user, request=request)
        return t

    @classmethod
    @transaction.atomic
    def approve_triage(cls, *, triage: TriageAssessment, approved_level: str, user, request=None) -> TriageAssessment:
        triage.clinician_approved_level = approved_level
        triage.clinician_reviewer = user
        triage.clinician_approved_at = timezone.now()
        triage.save(update_fields=["clinician_approved_level", "clinician_reviewer", "clinician_approved_at", "updated_at"])
        AuditService.log(action="TRIAGE_CLINICIAN_APPROVAL", resource_type="TriageAssessment", resource_id=str(triage.id), user=user, request=request)
        return triage
