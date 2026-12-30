from datetime import timedelta

from django.conf import settings
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.accounts.models import Department
from apps.assessments.models import ClinicalAssessment, RiskAssessment
from apps.audit.models import AuditLog
from apps.patients.models import Patient
from apps.triage.models import TriageAssessment

from .data_quality_service import DataQualityEngine


def apply_k_anonymity_suppression(rows: list[dict], count_key: str = "count") -> list[dict]:
    min_size = getattr(settings, "ANALYTICS_MIN_GROUP_SIZE", 5)
    out = []
    for row in rows:
        item = dict(row)
        cnt = item.get(count_key, 0)
        if 0 < cnt < min_size:
            item[count_key] = None
            item["suppressed"] = True
            item["suppression_note"] = f"Suppressed (< {min_size})"
        else:
            item["suppressed"] = False
        out.append(item)
    return out


class AnalyticsService:
    @staticmethod
    def get_dashboard_summary(days: int = 30) -> dict:
        since = timezone.now() - timedelta(days=days)
        admissions = list(
            Patient.objects.annotate(month=TruncMonth("created_at"))
            .values("month")
            .annotate(registrations=Count("id"), admitted=Count("id", filter=Q(status="ADMITTED")))
            .order_by("month")
        )
        return {
            "kpis": {
                "total_patients": Patient.objects.count(),
                "active_patients": Patient.objects.filter(
                    status__in=["ACTIVE", "ADMITTED", "CRITICAL"]
                ).count(),
                "new_registrations": Patient.objects.filter(created_at__gte=since).count(),
                "high_risk_patients": RiskAssessment.objects.filter(
                    risk_category__in=["HIGH", "CRITICAL"]
                )
                .values("patient_id")
                .distinct()
                .count(),
                "pending_assessments": ClinicalAssessment.objects.filter(status="PENDING").count(),
                "emergency_cases": TriageAssessment.objects.filter(
                    escalation_required=True, created_at__gte=since
                ).count(),
            },
            "admission_trends": [
                {
                    "period": r["month"].strftime("%Y-%m") if r["month"] else "Unknown",
                    "registrations": r["registrations"],
                    "admitted": r["admitted"],
                }
                for r in admissions
            ],
            "risk_distribution": list(
                RiskAssessment.objects.values("risk_category")
                .annotate(count=Count("id"))
                .order_by("risk_category")
            ),
            "department_statistics": list(
                Department.objects.annotate(
                    patient_count=Count(
                        "patients", filter=Q(patients__is_deleted=False), distinct=True
                    ),
                    critical_count=Count(
                        "patients",
                        filter=Q(patients__is_deleted=False, patients__status="CRITICAL"),
                        distinct=True,
                    ),
                )
                .values("id", "code", "name", "patient_count", "critical_count")
                .order_by("-patient_count")
            ),
            "recent_activities": list(
                AuditLog.objects.values(
                    "id", "action", "resource_type", "user_email", "outcome", "timestamp"
                )[:10]
            ),
        }

    @staticmethod
    def get_population_trends(start_date=None, end_date=None) -> dict:
        qs = Patient.objects.all()
        if start_date:
            qs = qs.filter(created_at__date__gte=start_date)
        if end_date:
            qs = qs.filter(created_at__date__lte=end_date)
        buckets = {"0-17": 0, "18-34": 0, "35-49": 0, "50-64": 0, "65+": 0}
        for p in qs.only("date_of_birth"):
            age = p.age
            if age < 18:
                key = "0-17"
            elif age < 35:
                key = "18-34"
            elif age < 50:
                key = "35-49"
            elif age < 65:
                key = "50-64"
            else:
                key = "65+"
            buckets[key] += 1
        return {
            "privacy_safeguard": {"min_group_size": getattr(settings, "ANALYTICS_MIN_GROUP_SIZE", 5)},
            "age_distribution": apply_k_anonymity_suppression(
                [{"age_group": k, "count": v} for k, v in buckets.items()]
            ),
            "gender_distribution": apply_k_anonymity_suppression(
                list(qs.values("gender").annotate(count=Count("id")).order_by("gender"))
            ),
            "disease_category_trends": list(
                qs.values("primary_diagnosis_category")
                .annotate(count=Count("id"))
                .order_by("-count")[:12]
            ),
            "data_quality": DataQualityEngine.run_django_audit(),
        }
