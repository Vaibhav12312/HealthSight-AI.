import pytest


@pytest.mark.django_db
@pytest.mark.integration
class TestMedicalRecordsAndVitals:
    def test_create_record_vitals_allergy_medication(self, api_client, doctor_user, synthetic_patient):
        api_client.force_authenticate(user=doctor_user)
        mr = api_client.post("/api/v1/medical-records/", {
            "patient": str(synthetic_patient.id), "record_type": "CONSULTATION",
            "encounter_date": "2026-12-20T09:00:00Z", "diagnosis_summary": "Routine Cardiology Check",
        }, format="json")
        assert mr.status_code == 201

        vital = api_client.post("/api/v1/medical-records/vitals/", {
            "patient": str(synthetic_patient.id), "recorded_at": "2026-12-20T09:10:00Z",
            "systolic_bp": 148, "diastolic_bp": 92, "heart_rate": 84, "oxygen_saturation": 97.5,
        }, format="json")
        assert vital.status_code == 201

        bad_vital = api_client.post("/api/v1/medical-records/vitals/", {
            "patient": str(synthetic_patient.id), "recorded_at": "2026-12-20T09:15:00Z",
            "systolic_bp": 80, "diastolic_bp": 110,
        }, format="json")
        assert bad_vital.status_code == 400

    def test_receptionist_cannot_write_clinical_records(self, api_client, receptionist_user, synthetic_patient):
        api_client.force_authenticate(user=receptionist_user)
        resp = api_client.post("/api/v1/medical-records/", {
            "patient": str(synthetic_patient.id), "record_type": "CONSULTATION",
            "encounter_date": "2026-12-20T09:00:00Z", "diagnosis_summary": "Unauthorized Attempt",
        }, format="json")
        assert resp.status_code == 403
