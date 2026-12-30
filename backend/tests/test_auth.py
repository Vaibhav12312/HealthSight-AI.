from datetime import timedelta
import pytest
from rest_framework_simplejwt.tokens import AccessToken


@pytest.mark.django_db
@pytest.mark.security
class TestAuthenticationAndAuthorization:
    def test_user_registration_prevents_admin_escalation(self, api_client, roles_and_departments):
        resp = api_client.post("/api/v1/auth/register/", {
            "email": "new.staff@healthsight.local",
            "password": "ComplexPassword!2026",
            "first_name": "New", "last_name": "Staff", "role_code": "SUPER_ADMIN",
        }, format="json")
        assert resp.status_code == 201
        assert resp.data["user"]["role_detail"]["code"] == "RECEPTIONIST"

    def test_weak_password_rejected(self, api_client, roles_and_departments):
        resp = api_client.post("/api/v1/auth/register/", {
            "email": "weak@healthsight.local", "password": "123",
            "first_name": "Weak", "last_name": "Pass",
        }, format="json")
        assert resp.status_code == 400

    def test_login_jwt_validation_and_logout(self, api_client, doctor_user):
        login = api_client.post("/api/v1/auth/login/", {
            "email": doctor_user.email, "password": "StrongPassword!2026",
        }, format="json")
        assert login.status_code == 200
        access, refresh = login.data["access"], login.data["refresh"]
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        assert api_client.get("/api/v1/auth/me/").status_code == 200
        assert api_client.post("/api/v1/auth/logout/", {"refresh": refresh}, format="json").status_code == 200

    def test_invalid_credentials_rejected(self, api_client, doctor_user):
        resp = api_client.post("/api/v1/auth/login/", {
            "email": doctor_user.email, "password": "WrongPassword!999",
        }, format="json")
        assert resp.status_code == 400

    def test_expired_jwt_rejected(self, api_client, doctor_user):
        token = AccessToken.for_user(doctor_user)
        token.set_exp(lifetime=timedelta(seconds=-10))
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(token)}")
        assert api_client.get("/api/v1/auth/me/").status_code == 401

    def test_unauthenticated_access_blocked(self, api_client):
        assert api_client.get("/api/v1/patients/").status_code == 401
