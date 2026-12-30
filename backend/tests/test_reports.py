import pytest


@pytest.mark.django_db
@pytest.mark.integration
class TestReportingAndExports:
    def test_pdf_generation_download_and_csv_permissions(self, api_client, doctor_user, auditor_user, synthetic_patient):
        api_client.force_authenticate(user=doctor_user)
        pdf = api_client.post("/api/v1/reports/patient-summary/", {"patient_id": str(synthetic_patient.id)}, format="json")
        assert pdf.status_code == 201
        rid = pdf.data["report"]["id"]
        dl = api_client.get(f"/api/v1/reports/{rid}/download/")
        assert dl.status_code == 200 and dl["Content-Type"] == "application/pdf"

        # Doctor cannot export audit CSV; Auditor can
        assert api_client.post("/api/v1/reports/export-csv/", {"export_type": "audit"}, format="json").status_code == 403
        assert api_client.post("/api/v1/reports/export-csv/", {"export_type": "invalid_type"}, format="json").status_code == 400
        api_client.force_authenticate(user=auditor_user)
        assert api_client.post("/api/v1/reports/export-csv/", {"export_type": "audit"}, format="json").status_code == 201
