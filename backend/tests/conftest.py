from datetime import date
import pytest
from rest_framework.test import APIClient
from apps.accounts.models import Department, Role, User
from apps.patients.models import Patient
from common.permissions import RoleCodes


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def roles_and_departments(db):
    dept_card = Department.objects.create(code="CARD", name="Cardiology", location="East 3")
    dept_emer = Department.objects.create(code="EMER", name="Emergency", location="Ground 1")
    roles = {}
    for code in [
        RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN, RoleCodes.DOCTOR,
        RoleCodes.NURSE, RoleCodes.CLINICAL_ANALYST, RoleCodes.RECEPTIONIST, RoleCodes.AUDITOR,
    ]:
        roles[code] = Role.objects.create(code=code, name=code.replace("_", " ").title())
    return roles, dept_card, dept_emer


@pytest.fixture
def admin_user(roles_and_departments):
    roles, dept_card, _ = roles_and_departments
    return User.objects.create_user(
        email="admin.test@healthsight.local", password="StrongPassword!2026",
        first_name="Admin", last_name="User", role=roles[RoleCodes.HOSPITAL_ADMIN], department=dept_card, is_staff=True,
    )


@pytest.fixture
def doctor_user(roles_and_departments):
    roles, dept_card, _ = roles_and_departments
    return User.objects.create_user(
        email="doctor.test@healthsight.local", password="StrongPassword!2026",
        first_name="Ananya", last_name="Doctor", role=roles[RoleCodes.DOCTOR], department=dept_card,
    )


@pytest.fixture
def other_doctor_user(roles_and_departments):
    roles, _, dept_emer = roles_and_departments
    return User.objects.create_user(
        email="doctor.other@healthsight.local", password="StrongPassword!2026",
        first_name="Other", last_name="Doctor", role=roles[RoleCodes.DOCTOR], department=dept_emer,
    )


@pytest.fixture
def nurse_user(roles_and_departments):
    roles, dept_card, _ = roles_and_departments
    return User.objects.create_user(
        email="nurse.test@healthsight.local", password="StrongPassword!2026",
        first_name="Marcus", last_name="Nurse", role=roles[RoleCodes.NURSE], department=dept_card,
    )


@pytest.fixture
def receptionist_user(roles_and_departments):
    roles, dept_card, _ = roles_and_departments
    return User.objects.create_user(
        email="reception.test@healthsight.local", password="StrongPassword!2026",
        first_name="Sofia", last_name="Reception", role=roles[RoleCodes.RECEPTIONIST], department=dept_card,
    )


@pytest.fixture
def auditor_user(roles_and_departments):
    roles, dept_card, _ = roles_and_departments
    return User.objects.create_user(
        email="auditor.test@healthsight.local", password="StrongPassword!2026",
        first_name="David", last_name="Auditor", role=roles[RoleCodes.AUDITOR], department=dept_card,
    )


@pytest.fixture
def synthetic_patient(roles_and_departments, doctor_user, nurse_user):
    _, dept_card, _ = roles_and_departments
    p = Patient.objects.create(
        mrn="MRN-TEST-0001", first_name="Synthetic", last_name="Patient",
        date_of_birth=date(1960, 4, 12), gender="FEMALE", phone_number="+1-555-0101",
        primary_diagnosis_category="Hypertension", status="ACTIVE",
        department=dept_card, primary_physician=doctor_user, smoking_status="CURRENT",
        height_cm=165.0, weight_kg=86.0, is_synthetic=True,
    )
    p.assigned_nurses.add(nurse_user)
    return p
