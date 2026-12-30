"""Simulated, non-validated educational explainable risk stratification engine."""
from dataclasses import dataclass, field
from typing import Any

MODEL_NAME = "HealthSight Multi-Factor Educational Risk Stratifier (Simulated)"
MODEL_VERSION = "1.0.0-educational-nonvalidated"
MODEL_LIMITATIONS = (
    "SIMULATED EDUCATIONAL MODEL: Transparent rule-based demonstration model, NOT prospectively "
    "clinically validated or regulatory-cleared. Data completeness is not a clinical confidence percentage."
)
EVIDENCE_REFERENCES = [
    {
        "title": "Educational Reference: Physiological Early Warning Indicators",
        "type": "Demonstration",
        "note": "Illustrative structured review.",
    },
    {
        "title": "HealthSight Explainability Governance v1.0",
        "type": "Platform Policy",
        "note": "Explicit factor attribution & missing-field disclosure.",
    },
]


@dataclass
class RiskEvaluationResult:
    model_name: str
    model_version: str
    is_validated_clinical_tool: bool
    risk_score: float
    risk_category: str
    data_completeness_ratio: float
    uncertainty_note: str
    contributing_factors: list[dict[str, Any]] = field(default_factory=list)
    missing_data_indicators: list[str] = field(default_factory=list)
    explanation: str = ""
    limitations: str = MODEL_LIMITATIONS
    evidence_references: list[dict[str, str]] = field(default_factory=lambda: list(EVIDENCE_REFERENCES))


class ExplainableRiskEngine:
    EXPECTED_FIELDS = [
        "age",
        "systolic_bp",
        "diastolic_bp",
        "heart_rate",
        "oxygen_saturation",
        "temperature_c",
        "blood_glucose_mg_dl",
        "bmi",
        "smoking_status",
        "chronic_conditions_count",
    ]

    @classmethod
    def evaluate(cls, inputs: dict[str, Any]) -> RiskEvaluationResult:
        score = 0.0
        factors: list[dict[str, Any]] = []
        missing = [
            k
            for k in cls.EXPECTED_FIELDS
            if inputs.get(k) is None
            or inputs.get(k) == ""
            or (k == "smoking_status" and str(inputs.get(k)).upper() == "UNKNOWN")
        ]

        age = inputs.get("age")
        if age is not None:
            age_val = float(age)
            if age_val >= 75:
                score += 18
                factors.append({"factor": "Age >= 75 years", "value": age_val, "points": 18, "impact": "HIGH"})
            elif age_val >= 60:
                score += 10
                factors.append({"factor": "Age 60-74 years", "value": age_val, "points": 10, "impact": "MODERATE"})
            elif age_val >= 45:
                score += 4
                factors.append({"factor": "Age 45-59 years", "value": age_val, "points": 4, "impact": "LOW"})

        sbp = inputs.get("systolic_bp")
        if sbp is not None:
            sbp_val = float(sbp)
            if sbp_val >= 180 or sbp_val < 90:
                score += 24
                factors.append({"factor": "Markedly abnormal systolic BP", "value": f"{sbp_val} mmHg", "points": 24, "impact": "CRITICAL"})
            elif sbp_val >= 140:
                score += 12
                factors.append({"factor": "Elevated systolic BP", "value": f"{sbp_val} mmHg", "points": 12, "impact": "MODERATE"})

        spo2 = inputs.get("oxygen_saturation")
        if spo2 is not None:
            spo2_val = float(spo2)
            if spo2_val < 90:
                score += 28
                factors.append({"factor": "Critically reduced SpO2 (< 90%)", "value": f"{spo2_val}%", "points": 28, "impact": "CRITICAL"})
            elif spo2_val < 94:
                score += 14
                factors.append({"factor": "Reduced SpO2 (90-93%)", "value": f"{spo2_val}%", "points": 14, "impact": "HIGH"})

        hr = inputs.get("heart_rate")
        if hr is not None:
            hr_val = float(hr)
            if hr_val >= 130 or hr_val < 45:
                score += 20
                factors.append({"factor": "Marked heart rate deviation", "value": f"{hr_val} bpm", "points": 20, "impact": "HIGH"})
            elif hr_val >= 100 or hr_val < 55:
                score += 8
                factors.append({"factor": "Mild-to-moderate HR deviation", "value": f"{hr_val} bpm", "points": 8, "impact": "MODERATE"})

        temp = inputs.get("temperature_c")
        if temp is not None:
            temp_val = float(temp)
            if temp_val >= 39.0 or temp_val < 35.5:
                score += 14
                factors.append({"factor": "Significant temperature abnormality", "value": f"{temp_val} C", "points": 14, "impact": "HIGH"})
            elif temp_val >= 38.0:
                score += 6
                factors.append({"factor": "Elevated temperature", "value": f"{temp_val} C", "points": 6, "impact": "MODERATE"})

        glucose = inputs.get("blood_glucose_mg_dl")
        if glucose is not None:
            glu_val = float(glucose)
            if glu_val >= 250 or glu_val < 65:
                score += 15
                factors.append({"factor": "Significant glycemic abnormality", "value": f"{glu_val} mg/dL", "points": 15, "impact": "HIGH"})
            elif glu_val >= 180:
                score += 7
                factors.append({"factor": "Elevated blood glucose", "value": f"{glu_val} mg/dL", "points": 7, "impact": "MODERATE"})

        if inputs.get("bmi") is not None and float(inputs["bmi"]) >= 30.0:
            bmi_val = float(inputs["bmi"])
            score += 6
            factors.append({"factor": "BMI >= 30.0", "value": bmi_val, "points": 6, "impact": "LOW"})

        if str(inputs.get("smoking_status", "")).upper() in {"CURRENT", "SMOKER", "ACTIVE"}:
            score += 8
            factors.append({"factor": "Active smoking history", "value": inputs.get("smoking_status"), "points": 8, "impact": "MODERATE"})

        cc = inputs.get("chronic_conditions_count")
        if cc is not None and int(cc) > 0:
            pts = min(int(cc) * 5, 15)
            score += pts
            factors.append({"factor": "Chronic conditions burden", "value": int(cc), "points": pts, "impact": "MODERATE" if pts >= 10 else "LOW"})

        bounded = round(min(score, 100.0), 1)
        if bounded >= 70:
            category = "CRITICAL"
        elif bounded >= 45:
            category = "HIGH"
        elif bounded >= 20:
            category = "MODERATE"
        else:
            category = "LOW"

        completeness = round((len(cls.EXPECTED_FIELDS) - len(missing)) / len(cls.EXPECTED_FIELDS), 2)
        if not missing:
            uncertainty = (
                "All expected inputs provided. Clinical uncertainty still remains because this is a "
                "non-validated educational model."
            )
        else:
            uncertainty = (
                f"Elevated uncertainty: {len(missing)}/{len(cls.EXPECTED_FIELDS)} expected fields "
                f"missing ({', '.join(missing)})."
            )
        top_names = (
            ", ".join(f["factor"] for f in sorted(factors, key=lambda x: -x["points"])[:3])
            or "No elevated thresholds triggered"
        )
        return RiskEvaluationResult(
            model_name=MODEL_NAME,
            model_version=MODEL_VERSION,
            is_validated_clinical_tool=False,
            risk_score=bounded,
            risk_category=category,
            data_completeness_ratio=completeness,
            uncertainty_note=uncertainty,
            contributing_factors=factors,
            missing_data_indicators=missing,
            explanation=(
                f"Simulated educational risk tier: {category} ({bounded}/100). "
                f"Primary drivers: {top_names}. Completeness: {int(completeness * 100)}%."
            ),
        )
