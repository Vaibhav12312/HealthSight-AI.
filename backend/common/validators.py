import os
import re
from pathlib import Path

ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".txt", ".csv", ".docx"}

VITAL_SIGN_BOUNDS = {
    "systolic_bp": (40, 300),
    "diastolic_bp": (20, 200),
    "heart_rate": (20, 250),
    "respiratory_rate": (4, 80),
    "temperature_c": (30.0, 44.0),
    "oxygen_saturation": (40.0, 100.0),
    "blood_glucose_mg_dl": (15.0, 1200.0),
}

SENSITIVE_PATTERNS = [
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[REDACTED-ID]"),
    (re.compile(r"\bMRN-[A-Z0-9-]+\b", re.IGNORECASE), "[REDACTED-MRN]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED-EMAIL]"),
    (re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"), "[REDACTED-PHONE]"),
]


def validate_uploaded_document(uploaded_file, max_size_mb: int = 20) -> tuple[str, int]:
    filename = os.path.basename(getattr(uploaded_file, "name", "") or "")
    if not filename or ".." in filename or "/" in filename or "\\" in filename:
        raise ValueError("Invalid or unsafe file name.")
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_DOCUMENT_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_DOCUMENT_EXTENSIONS))}."
        )
    size = getattr(uploaded_file, "size", 0) or 0
    if size <= 0:
        raise ValueError("Uploaded file is empty.")
    if size > max_size_mb * 1024 * 1024:
        raise ValueError(f"File exceeds maximum allowed size of {max_size_mb} MB.")
    return ext.lstrip("."), size


def validate_vital_values(vitals: dict) -> list[str]:
    errors = []
    for field, (low, high) in VITAL_SIGN_BOUNDS.items():
        val = vitals.get(field)
        if val is not None:
            try:
                num = float(val)
                if num < low or num > high:
                    errors.append(f"{field} value {num} is outside plausible range [{low}, {high}].")
            except (TypeError, ValueError):
                errors.append(f"{field} must be numeric.")
    sys_bp = vitals.get("systolic_bp")
    dia_bp = vitals.get("diastolic_bp")
    if sys_bp is not None and dia_bp is not None:
        try:
            if float(sys_bp) <= float(dia_bp):
                errors.append("systolic_bp must be greater than diastolic_bp.")
        except (TypeError, ValueError):
            pass
    return errors


def mask_sensitive_text(text: str) -> str:
    if not text:
        return ""
    masked = text
    for pattern, replacement in SENSITIVE_PATTERNS:
        masked = pattern.sub(replacement, masked)
    return masked
