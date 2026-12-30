import pytest


@pytest.mark.django_db
@pytest.mark.integration
class TestSystemHealthMonitoring:
    def test_public_health_and_authenticated_status(self, api_client, admin_user):
        h = api_client.get("/api/v1/system/health/")
        assert h.status_code == 200 and h.data["status"] == "HEALTHY"
        assert api_client.get("/api/v1/system/status/").status_code == 401
        api_client.force_authenticate(user=admin_user)
        s = api_client.get("/api/v1/system/status/")
        assert s.status_code == 200 and "postgresql" in s.data["components"] and "chromadb" in s.data["components"]
