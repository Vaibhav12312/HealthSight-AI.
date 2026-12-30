import pytest


@pytest.mark.django_db
@pytest.mark.integration
class TestExplainableRiskAssessments:
    def test_run_and_retrieve_risk_assessment(self, api_client, doctor_user, synthetic_patient):
        api_client.force_authenticate(user=doctor_user)
        resp = api_client.post("/api/v1/assessments/risk/", {
            "patient_id": str(synthetic_patient.id), "chief_complaint": "Elevated BP",
            "systolic_bp": 185, "oxygen_saturation": 89.0, "heart_rate": 132,
        }, format="json")
        assert resp.status_code == 201
        a = resp.data["assessment"]
        assert a["is_validated_clinical_tool"] is False
        assert a["risk_category"] in {"HIGH", "CRITICAL"}
        assert len(a["contributing_factors"]) >= 3
        assert api_client.get(f"/api/v1/assessments/{a['id']}/").status_code == 200
