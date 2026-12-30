from datetime import date, timedelta
import hashlib
import os
from pathlib import Path
import random

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Department, Permission, Role, User
from apps.assessments.services.assessment_service import AssessmentService
from apps.audit.services import AuditService
from apps.documents.models import MedicalDocument
from apps.medical_records.models import Allergy, Medication, PatientMedicalRecord, VitalSign
from apps.patients.models import Patient
from apps.rag.services.document_ingestion import DocumentIngestionService
from apps.triage.services.triage_service import TriageService

PERMISSIONS_CATALOG = [
    ("patients.view", "View Patients", "patients"),
    ("patients.create", "Register Patients", "patients"),
    ("patients.update", "Update Patients", "patients"),
    ("patients.delete", "Archive Patients", "patients"),
    ("records.view", "View Medical Records", "medical_records"),
    ("records.write", "Create/Update Medical Records & Vitals", "medical_records"),
    ("assessments.run", "Run Clinical Risk Assessments", "assessments"),
    ("triage.manage", "Perform & Approve Triage", "triage"),
    ("analytics.view", "View Population & Quality Analytics", "analytics"),
    ("rag.query", "Query Medical AI Assistant", "rag"),
    ("documents.manage", "Upload & Re-index Medical Documents", "documents"),
    ("reports.generate", "Generate PDF & CSV Reports", "reports"),
    ("audit.view", "View Immutable Audit Logs", "audit"),
    ("admin.manage", "Manage Users, Roles & Departments", "accounts"),
]

ROLE_DEFINITIONS = {
    "SUPER_ADMIN": ("Super Administrator", [p[0] for p in PERMISSIONS_CATALOG]),
    "HOSPITAL_ADMIN": ("Hospital Administrator", [p[0] for p in PERMISSIONS_CATALOG]),
    "DOCTOR": (
        "Doctor",
        [
            "patients.view",
            "patients.create",
            "patients.update",
            "records.view",
            "records.write",
            "assessments.run",
            "triage.manage",
            "analytics.view",
            "rag.query",
            "documents.manage",
            "reports.generate",
        ],
    ),
    "NURSE": (
        "Nurse",
        [
            "patients.view",
            "records.view",
            "records.write",
            "triage.manage",
            "rag.query",
            "reports.generate",
        ],
    ),
    "CLINICAL_ANALYST": (
        "Clinical Analyst",
        ["patients.view", "analytics.view", "rag.query", "reports.generate"],
    ),
    "RECEPTIONIST": (
        "Receptionist",
        ["patients.view", "patients.create", "patients.update"],
    ),
    "AUDITOR": (
        "Read-Only Auditor",
        ["audit.view", "analytics.view", "reports.generate"],
    ),
}

DEPTS = [
    ("CARD", "Cardiology", "East Wing Floor 3"),
    ("EMER", "Emergency Medicine", "Ground Floor Trauma Center"),
    ("ENDO", "Endocrinology", "North Pavilion Floor 2"),
    ("PULM", "Pulmonology", "East Wing Floor 4"),
    ("INTM", "Internal Medicine", "Main Tower Floor 2"),
]

ALLERGENS = [
    ("Penicillin", "Rash / Urticaria", "MODERATE"),
    ("Sulfa Drugs", "Hives", "MODERATE"),
    ("Latex", "Contact dermatitis", "MILD"),
    ("Peanuts", "Anaphylaxis risk", "SEVERE"),
]

MEDICATIONS = [
    ("Lisinopril", "10 mg", "Once daily"),
    ("Metformin", "500 mg", "Twice daily"),
    ("Atorvastatin", "20 mg", "At bedtime"),
    ("Amlodipine", "5 mg", "Once daily"),
    ("Albuterol Inhaler", "90 mcg", "As needed"),
]


class Command(BaseCommand):
    help = "Seed synthetic demonstration data for HealthSight AI."

    def add_arguments(self, parser):
        parser.add_argument("--patients", type=int, default=40)
        parser.add_argument("--skip-chroma", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        rng = random.Random(202612)
        pw = os.environ.get("DEMO_USER_DEFAULT_PASSWORD", "HealthSight!Demo2026")

        perm_map = {}
        for code, name, module in PERMISSIONS_CATALOG:
            perm, _ = Permission.objects.get_or_create(
                code=code, defaults={"name": name, "module": module}
            )
            perm_map[code] = perm

        roles = {}
        for code, (name, perm_codes) in ROLE_DEFINITIONS.items():
            role, _ = Role.objects.get_or_create(
                code=code, defaults={"name": name, "description": f"Enterprise {name} role"}
            )
            role.permissions.set([perm_map[c] for c in perm_codes])
            roles[code] = role

        depts = {
            c: Department.objects.get_or_create(code=c, defaults={"name": n, "location": loc})[0]
            for c, n, loc in DEPTS
        }

        users = {}
        demo_accounts = [
            ("superadmin@healthsight.local", "Elena", "Vance", "SUPER_ADMIN", "INTM", "ADM-001", True),
            ("admin@healthsight.local", "Rajesh", "Kulkarni", "HOSPITAL_ADMIN", "INTM", "ADM-002", False),
            ("doctor@healthsight.local", "Ananya", "Deshmukh", "DOCTOR", "CARD", "MD-88421", False),
            ("nurse@healthsight.local", "Marcus", "Brooks", "NURSE", "EMER", "RN-44210", False),
            ("analyst@healthsight.local", "Priya", "Nair", "CLINICAL_ANALYST", "INTM", "ANL-109", False),
            ("reception@healthsight.local", "Sofia", "Rivera", "RECEPTIONIST", "INTM", "REC-204", False),
            ("auditor@healthsight.local", "David", "Carter", "AUDITOR", "INTM", "AUD-771", False),
        ]
        for email, fn, ln, rc, dc, lic, su in demo_accounts:
            u, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": email,
                    "first_name": fn,
                    "last_name": ln,
                    "role": roles[rc],
                    "department": depts[dc],
                    "license_number": lic,
                    "is_superuser": su,
                    "is_staff": su or rc == "HOSPITAL_ADMIN",
                },
            )
            if created:
                u.set_password(pw)
                u.save()
            users[rc] = u

        fnames = ["Aarav", "Ananya", "Rohan", "Priya", "Elena", "Marcus", "Hannah", "David", "Sofia", "Lucas"]
        lnames = ["Sharma", "Patel", "Deshmukh", "Kulkarni", "Carter", "Rivera", "Nguyen", "Brooks", "Kim", "Okafor"]
        diags = ["Hypertension", "Type 2 Diabetes", "Coronary Risk", "Asthma / COPD", "Acute Respiratory"]
        dept_vals = list(depts.values())

        for i in range(1, options["patients"] + 1):
            mrn = f"MRN-SYN-{i:04d}"
            p, created = Patient.objects.get_or_create(
                mrn=mrn,
                defaults={
                    "first_name": rng.choice(fnames),
                    "last_name": f"{rng.choice(lnames)}-{i}",
                    "date_of_birth": date.today() - timedelta(days=rng.randint(20, 82) * 365),
                    "gender": rng.choice(["MALE", "FEMALE", "OTHER"]),
                    "blood_group": rng.choice(["A+", "O+", "B+", "AB+"]),
                    "phone_number": f"+1-555-01{i:02d}-4400",
                    "primary_diagnosis_category": rng.choice(diags),
                    "status": rng.choice(["ACTIVE", "ADMITTED", "CRITICAL", "DISCHARGED"]),
                    "department": rng.choice(dept_vals),
                    "primary_physician": users["DOCTOR"],
                    "smoking_status": rng.choice(["NEVER", "FORMER", "CURRENT"]),
                    "height_cm": 170.0,
                    "weight_kg": round(rng.uniform(58, 105), 1),
                    "is_synthetic": True,
                },
            )
            if created:
                p.assigned_nurses.add(users["NURSE"])
                PatientMedicalRecord.objects.create(
                    patient=p,
                    recorded_by=users["DOCTOR"],
                    encounter_date=timezone.now(),
                    diagnosis_summary=f"Synthetic {p.primary_diagnosis_category}",
                    clinical_notes="Synthetic demonstration encounter.",
                )
                if rng.random() < 0.5:
                    alg, rxn, sev = rng.choice(ALLERGENS)
                    Allergy.objects.create(
                        patient=p,
                        allergen=alg,
                        reaction=rxn,
                        severity=sev,
                        verified_by=users["NURSE"],
                    )
                med_name, dose, freq = rng.choice(MEDICATIONS)
                Medication.objects.create(
                    patient=p,
                    name=med_name,
                    dosage=dose,
                    frequency=freq,
                    start_date=date.today() - timedelta(days=rng.randint(15, 180)),
                    prescribing_clinician=users["DOCTOR"].get_full_name(),
                )
                VitalSign.objects.create(
                    patient=p,
                    recorded_by=users["NURSE"],
                    recorded_at=timezone.now(),
                    systolic_bp=rng.randint(112, 185),
                    diastolic_bp=rng.randint(70, 105),
                    heart_rate=rng.randint(64, 128),
                    oxygen_saturation=round(rng.uniform(90, 99), 1),
                    temperature_c=round(rng.uniform(36.4, 38.8), 1),
                    blood_glucose_mg_dl=round(rng.uniform(95, 230), 1),
                )
                AssessmentService.run_risk_assessment(
                    patient=p,
                    custom_inputs={},
                    chief_complaint="Synthetic seed assessment",
                    user=users["DOCTOR"],
                )
                if i <= 6:
                    TriageService.create_triage(
                        patient=p,
                        chief_complaint="Synthetic triage check",
                        symptoms=["chest pain"] if i <= 2 else ["fever"],
                        vitals={
                            "systolic_bp": 184 if i <= 2 else 130,
                            "oxygen_saturation": 90.0 if i <= 2 else 97.0,
                        },
                        clinical_observations="Synthetic demo.",
                        user=users["NURSE"],
                    )

        sample_dir = Path(settings.BASE_DIR) / "sample_data"
        if not options["skip_chroma"] and sample_dir.exists():
            ing = DocumentIngestionService()
            for sf in sorted(sample_dir.iterdir()):
                if sf.suffix.lower() not in {".txt", ".csv", ".pdf", ".docx"}:
                    continue
                sha = hashlib.sha256(sf.read_bytes()).hexdigest()
                if MedicalDocument.objects.filter(sha256_hash=sha).exists():
                    continue
                with sf.open("rb") as fh:
                    doc = MedicalDocument.objects.create(
                        title=sf.stem.replace("_", " ").title(),
                        file=File(fh, name=sf.name),
                        file_type=sf.suffix.lstrip("."),
                        file_size_bytes=sf.stat().st_size,
                        sha256_hash=sha,
                        uploaded_by=users["SUPER_ADMIN"],
                    )
                stats = ing.ingest_file(
                    document_id=str(doc.id),
                    file_path=doc.file.path,
                    file_type=doc.file_type,
                    source_title=doc.title,
                )
                doc.ingestion_status = "INDEXED"
                doc.chunk_count = stats["chunks_indexed"]
                doc.save(update_fields=["ingestion_status", "chunk_count"])

        AuditService.log(
            action="SYSTEM_SEED_COMPLETED",
            resource_type="System",
            user=users["SUPER_ADMIN"],
            metadata={"synthetic_patients": options["patients"]},
        )
        self.stdout.write(self.style.SUCCESS("Seeded HealthSight AI synthetic dataset successfully."))
