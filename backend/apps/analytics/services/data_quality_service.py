from collections import Counter
from datetime import date
from common.validators import validate_vital_values

class DataQualityEngine:
    REQUIRED_PATIENT_FIELDS = ["mrn", "first_name", "last_name", "date_of_birth", "gender", "phone_number"]

    @classmethod
    def evaluate_records(cls, *, patients: list[dict], vitals: list[dict], assessments: list[dict]) -> dict:
        total_p = len(patients)
        issues, filled, total_slots = [], 0, total_p * len(cls.REQUIRED_PATIENT_FIELDS)
        seen_mrns, seen_id, today, inv_p = Counter(), Counter(), date.today(), 0
        for p in patients:
            mrn = (p.get("mrn") or "").strip()
            if mrn:
                seen_mrns[mrn] += 1
            ikey = ((p.get("first_name") or "").strip().lower(), (p.get("last_name") or "").strip().lower(), str(p.get("date_of_birth") or ""))
            if all(ikey):
                seen_id[ikey] += 1
            missing = []
            for f in cls.REQUIRED_PATIENT_FIELDS:
                val = p.get(f)
                if val is not None and str(val).strip() != "" and str(val).upper() != "UNKNOWN":
                    filled += 1
                else:
                    missing.append(f)
            if missing:
                issues.append({"category": "MISSING_FIELDS", "entity": "Patient", "reference": mrn, "detail": f"Missing: {', '.join(missing)}"})
            dob = p.get("date_of_birth")
            if isinstance(dob, date) and (dob > today or dob.year < 1900):
                inv_p += 1
                issues.append({"category": "INVALID_DATE", "entity": "Patient", "reference": mrn, "detail": f"Implausible DOB: {dob}"})
        dup_mrns = [m for m, c in seen_mrns.items() if c > 1]
        dup_ids = [k for k, c in seen_id.items() if c > 1]
        for d in dup_mrns:
            issues.append({"category": "DUPLICATE_RECORD", "entity": "Patient", "reference": d, "detail": "Duplicate MRN"})
        inv_v = 0
        for v in vitals:
            errs = validate_vital_values(v)
            if errs:
                inv_v += 1
                issues.append({"category": "INVALID_VITAL_SIGN", "entity": "VitalSign", "reference": str(v.get("id", "")), "detail": "; ".join(errs)})
        inc_a = sum(1 for a in assessments if len(a.get("missing_data_indicators") or []) >= 3)
        comp = round((filled / total_slots) * 100, 1) if total_slots else 100.0
        checked = max(total_p + len(vitals), 1)
        valid = round(((checked - (inv_p + inv_v)) / checked) * 100, 1)
        return {
            "summary": {
                "total_patients_audited": total_p, "total_vitals_audited": len(vitals),
                "total_assessments_audited": len(assessments), "completeness_percentage": comp,
                "validity_percentage": max(valid, 0.0), "duplicate_records_count": len(dup_mrns) + len(dup_ids),
                "validation_errors_count": len(issues), "incomplete_assessments_count": inc_a,
            },
            "issues": issues[:100],
            "note": "Read-only data quality audit. Clinical records are never silently modified.",
        }

    @classmethod
    def run_django_audit(cls) -> dict:
        from apps.assessments.models import RiskAssessment
        from apps.medical_records.models import VitalSign
        from apps.patients.models import Patient
        return cls.evaluate_records(
            patients=list(Patient.objects.values("id", "mrn", "first_name", "last_name", "date_of_birth", "gender", "phone_number")),
            vitals=list(VitalSign.objects.values("id", "systolic_bp", "diastolic_bp", "heart_rate", "respiratory_rate", "temperature_c", "oxygen_saturation", "blood_glucose_mg_dl")),
            assessments=list(RiskAssessment.objects.values("id", "missing_data_indicators")),
        )
