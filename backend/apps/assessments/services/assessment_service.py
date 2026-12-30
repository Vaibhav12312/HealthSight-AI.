from django.db import transaction
from apps.audit.services import AuditService
from apps.notifications.services import NotificationService
from apps.patients.models import Patient
from ..models import ClinicalAssessment, RiskAssessment, RiskHistory
from .risk_engine import ExplainableRiskEngine

class AssessmentService:
    @classmethod
    @transaction.atomic
    def run_risk_assessment(cls, *, patient: Patient, custom_inputs: dict, chief_complaint: str, user, request=None) -> RiskAssessment:
        latest_vital = patient.vital_signs.order_by("-recorded_at").first()
        merged = {
            "age": patient.age, "bmi": patient.bmi, "smoking_status": patient.smoking_status,
            "systolic_bp": getattr(latest_vital, "systolic_bp", None),
            "diastolic_bp": getattr(latest_vital, "diastolic_bp", None),
            "heart_rate": getattr(latest_vital, "heart_rate", None),
            "oxygen_saturation": getattr(latest_vital, "oxygen_saturation", None),
            "temperature_c": getattr(latest_vital, "temperature_c", None),
            "blood_glucose_mg_dl": getattr(latest_vital, "blood_glucose_mg_dl", None),
            "chronic_conditions_count": patient.medical_records.count(),
        }
        for k, v in (custom_inputs or {}).items():
            if v is not None and v != "":
                merged[k] = v
        ca = ClinicalAssessment.objects.create(patient=patient, assessor=user, chief_complaint=chief_complaint or "Risk Evaluation", structured_inputs=merged, status="COMPLETED")
        res = ExplainableRiskEngine.evaluate(merged)
        prev = patient.risk_history.order_by("-created_at").first()
        delta = round(res.risk_score - prev.risk_score, 1) if prev else None
        ra = RiskAssessment.objects.create(
            patient=patient, clinical_assessment=ca, assessed_by=user, model_name=res.model_name,
            model_version=res.model_version, is_validated_clinical_tool=False, risk_score=res.risk_score,
            risk_category=res.risk_category, data_completeness_ratio=res.data_completeness_ratio,
            uncertainty_note=res.uncertainty_note, contributing_factors=res.contributing_factors,
            missing_data_indicators=res.missing_data_indicators, explanation=res.explanation,
            limitations=res.limitations, evidence_references=res.evidence_references, input_snapshot=merged,
        )
        RiskHistory.objects.create(patient=patient, risk_assessment=ra, risk_score=res.risk_score, risk_category=res.risk_category, delta_from_previous=delta)
        if res.risk_category in {"HIGH", "CRITICAL"} and patient.primary_physician:
            NotificationService.notify_user(
                recipient=patient.primary_physician, title=f"{res.risk_category} Simulated Risk: {patient.mrn}",
                message=f"Simulated risk scored {res.risk_score}/100 ({res.risk_category}). Clinician review required.",
                severity="CRITICAL" if res.risk_category == "CRITICAL" else "WARNING",
                category="RISK_ASSESSMENT", resource_type="RiskAssessment", resource_id=str(ra.id),
            )
        AuditService.log(action="RISK_ASSESSMENT_CREATE", resource_type="RiskAssessment", resource_id=str(ra.id), user=user, request=request, metadata={"risk_category": ra.risk_category})
        return ra
