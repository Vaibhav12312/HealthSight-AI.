from dataclasses import dataclass, field
from typing import Any

DEFAULT_PROTOCOL_CONFIG = {
    "protocol_name": "Institutional Configurable 5-Tier Triage Template (Educational Demo)",
    "protocol_version": "1.0-configurable-nonvalidated",
    "immediate_red_flag_symptoms": [
        "unresponsive",
        "cardiac arrest",
        "airway obstruction",
        "severe respiratory distress",
        "active seizure",
        "uncontrolled hemorrhage",
    ],
    "emergent_red_flag_symptoms": [
        "chest pain",
        "acute stroke symptoms",
        "facial droop",
        "slurred speech",
        "altered mental status",
        "severe shortness of breath",
        "anaphylaxis",
    ],
    "vital_triggers": {
        "immediate_spo2_below": 88.0,
        "emergent_spo2_below": 92.0,
        "immediate_sbp_below": 85.0,
        "emergent_sbp_above": 180.0,
        "emergent_hr_above": 130.0,
        "emergent_hr_below": 45.0,
        "urgent_temp_above": 38.5,
        "urgent_rr_above": 24.0,
    },
}


@dataclass
class TriageSuggestion:
    protocol_name: str
    protocol_version: str
    algorithmic_suggestion: str
    escalation_required: bool
    escalation_warnings: list[str] = field(default_factory=list)
    risk_indicators: list[str] = field(default_factory=list)
    explanation: str = ""


class ConfigurableTriageEngine:
    @classmethod
    def evaluate(
        cls,
        *,
        symptoms: list[str],
        vitals: dict[str, Any],
        protocol_config: dict | None = None,
    ) -> TriageSuggestion:
        cfg = protocol_config or DEFAULT_PROTOCOL_CONFIG
        vt = cfg["vital_triggers"]
        norm = [s.strip().lower() for s in (symptoms or []) if s]
        warnings: list[str] = []
        indicators: list[str] = []
        rank = 5

        for sym in norm:
            if any(rf in sym for rf in cfg["immediate_red_flag_symptoms"]):
                rank = min(rank, 1)
                warnings.append(f"IMMEDIATE ESCALATION: '{sym}'")
                indicators.append(f"Red-flag: {sym}")
            elif any(rf in sym for rf in cfg["emergent_red_flag_symptoms"]):
                rank = min(rank, 2)
                warnings.append(f"EMERGENT ESCALATION: '{sym}'")
                indicators.append(f"High-acuity: {sym}")

        spo2 = vitals.get("oxygen_saturation")
        if spo2 is not None:
            spo2_val = float(spo2)
            if spo2_val < vt["immediate_spo2_below"]:
                rank = min(rank, 1)
                warnings.append(f"Critical hypoxemia (SpO2 {spo2_val}%)")
                indicators.append(f"SpO2={spo2_val}%")
            elif spo2_val < vt["emergent_spo2_below"]:
                rank = min(rank, 2)
                warnings.append(f"Reduced SpO2 ({spo2_val}%)")
                indicators.append(f"SpO2={spo2_val}%")

        sbp = vitals.get("systolic_bp")
        if sbp is not None:
            sbp_val = float(sbp)
            if sbp_val < vt["immediate_sbp_below"]:
                rank = min(rank, 1)
                warnings.append(f"Hypotension flag (SBP {sbp_val})")
                indicators.append(f"SBP={sbp_val}")
            elif sbp_val > vt["emergent_sbp_above"]:
                rank = min(rank, 2)
                warnings.append(f"Severe BP elevation (SBP {sbp_val})")
                indicators.append(f"SBP={sbp_val}")

        hr = vitals.get("heart_rate")
        if hr is not None:
            hr_val = float(hr)
            if hr_val > vt["emergent_hr_above"] or hr_val < vt["emergent_hr_below"]:
                rank = min(rank, 2)
                warnings.append(f"Marked HR abnormality ({hr_val} bpm)")
                indicators.append(f"HR={hr_val}")

        temp = vitals.get("temperature_c")
        if temp is not None and float(temp) >= vt["urgent_temp_above"]:
            rank = min(rank, 3)
            indicators.append(f"Temp={temp}C")

        rr = vitals.get("respiratory_rate")
        if rr is not None and float(rr) > vt["urgent_rr_above"]:
            rank = min(rank, 3)
            indicators.append(f"RR={rr}/min")

        if rank == 5 and norm:
            rank = 4
            indicators.append(f"{len(norm)} symptom(s)")

        levels = {
            1: "LEVEL_1_IMMEDIATE",
            2: "LEVEL_2_EMERGENT",
            3: "LEVEL_3_URGENT",
            4: "LEVEL_4_LESS_URGENT",
            5: "LEVEL_5_NON_URGENT",
        }
        code = levels[rank]
        return TriageSuggestion(
            protocol_name=cfg["protocol_name"],
            protocol_version=cfg["protocol_version"],
            algorithmic_suggestion=code,
            escalation_required=rank <= 2,
            escalation_warnings=warnings,
            risk_indicators=indicators,
            explanation=(
                f"ALGORITHMIC SUGGESTION ONLY ({code}). "
                f"Indicators: {', '.join(indicators) or 'None'}. Requires licensed clinician approval."
            ),
        )
