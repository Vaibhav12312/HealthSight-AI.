import pytest


@pytest.mark.django_db
@pytest.mark.integration
class TestPatientManagement:
    def test_patient_crud_search_filter_pagination(self, api_client, admin_user, roles_and_departments):
        _, dept_card, _ = roles_and_departments
        api_client.force_authenticate(user=admin_user)
        create = api_client.post("/api/v1/patients/", {
            "first_name": "Aarav", "last_name": "Demo", "date_of_birth": "1982-06-15",
            "gender": "MALE", "department": str(dept_card.id), "primary_diagnosis_category": "Diabetes",
        }, format="json")
        assert create.status_code == 201
        pid = create.data["id"]

        assert api_client.get(f"/api/v1/patients/{pid}/").status_code == 200
        patch = api_client.patch(f"/api/v1/patients/{pid}/", {"status": "ADMITTED"}, format="json")
        assert patch.status_code == 200 and patch.data["status"] == "ADMITTED"

        listing = api_client.get("/api/v1/patients/?search=Aarav&status=ADMITTED&page=1")
        assert listing.status_code == 200 and listing.data["count"] == 1

        # Duplicate detection
        dup = api_client.post("/api/v1/patients/", {
            "first_name": "Aarav", "last_name": "Demo", "date_of_birth": "1982-06-15", "gender": "MALE",
        }, format="json")
        assert dup.status_code == 400

        # Soft delete
        assert api_client.delete(f"/api/v1/patients/{pid}/").status_code == 204
        assert api_client.get(f"/api/v1/patients/{pid}/").status_code == 404

    @pytest.mark.security
    def test_object_level_patient_isolation_and_sqli_safety(self, api_client, other_doctor_user, synthetic_patient):
        api_client.force_authenticate(user=other_doctor_user)
        # Other doctor in different department cannot see cardiology patient
        assert api_client.get(f"/api/v1/patients/{synthetic_patient.id}/").status_code == 404
        # SQL injection attempt safely parameterized by ORM
        sqli = api_client.get("/api/v1/patients/?search=' OR '1'='1")
        assert sqli.status_code == 200
        assert sqli.data["count"] == 0
