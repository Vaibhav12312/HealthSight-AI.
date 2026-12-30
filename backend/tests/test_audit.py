import pytest
from django.core.exceptions import PermissionDenied
from apps.audit.models import AuditLog


@pytest.mark.django_db
@pytest.mark.security
class TestAuditLogs:
    def test_audit_immutability_and_access_control(self, api_client, doctor_user, auditor_user):
        log = AuditLog.objects.create(action="TEST_EVENT", resource_type="System")
        with pytest.raises(PermissionDenied):
            log.action = "MODIFIED"
            log.save()
        with pytest.raises(PermissionDenied):
            log.delete()

        api_client.force_authenticate(user=doctor_user)
        assert api_client.get("/api/v1/audit/logs/").status_code == 403
        api_client.force_authenticate(user=auditor_user)
        assert api_client.get("/api/v1/audit/logs/").status_code == 200
