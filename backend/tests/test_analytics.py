import pytest


@pytest.mark.django_db
@pytest.mark.integration
class TestAnalyticsAndDataQuality:
    def test_dashboard_population_and_quality_endpoints(self, api_client, doctor_user, synthetic_patient):
        api_client.force_authenticate(user=doctor_user)
        dash = api_client.get("/api/v1/analytics/dashboard/")
        assert dash.status_code == 200 and dash.data["kpis"]["total_patients"] >= 1
        pop = api_client.get("/api/v1/analytics/population/trends/")
        assert pop.status_code == 200 and "privacy_safeguard" in pop.data
        dq = api_client.get("/api/v1/analytics/data-quality/")
        assert dq.status_code == 200 and "completeness_percentage" in dq.data["summary"]
