import pytest


@pytest.mark.django_db
@pytest.mark.integration
class TestEmergencyTriage:
    def test_triage_suggestion_and_clinician_approval(self, api_client, doctor_user, synthetic_patient):
        api_client.force_authenticate(user=doctor_user)
        resp = api_client.post("/api/v1/triage/assess/", {
            "patient_id": str(synthetic_patient.id), "chief_complaint": "Chest pain",
            "symptoms": ["chest pain", "severe shortness of breath"],
            "vitals": {"systolic_bp": 184, "diastolic_bp": 102, "oxygen_saturation": 89.5},
        }, format="json")
        assert resp.status_code == 201
        tid = resp.data["triage"]["id"]
        assert resp.data["triage"]["escalation_required"] is True
        assert resp.data["triage"]["clinician_approved_level"] == ""

        approve = api_client.post(f"/api/v1/triage/{tid}/approve/", {
            "clinician_approved_level": "LEVEL_2_EMERGENT",
        }, format="json")
        assert approve.status_code == 200
        assert approve.data["triage"]["clinician_approved_level"] == "LEVEL_2_EMERGENT"
        assert api_client.get("/api/v1/triage/history/").status_code == 200
