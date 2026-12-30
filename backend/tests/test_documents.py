import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.rag.services.chroma_service import ChromaService


@pytest.mark.django_db
@pytest.mark.integration
class TestDocumentIngestionAndLifecycle:
    def test_upload_dedup_reindex_and_delete(self, api_client, admin_user):
        ChromaService.reset_instance()
        api_client.force_authenticate(user=admin_user)
        f1 = SimpleUploadedFile("guide.txt", b"Section 1: Clinical Monitoring\nTrack blood pressure accurately.", content_type="text/plain")
        up = api_client.post("/api/v1/documents/upload/", {"file": f1, "title": "Monitoring Guide"}, format="multipart")
        assert up.status_code == 201 and up.data["document"]["ingestion_status"] == "INDEXED"
        doc_id = up.data["document"]["id"]

        # Duplicate upload rejected via SHA-256
        f2 = SimpleUploadedFile("guide_dup.txt", b"Section 1: Clinical Monitoring\nTrack blood pressure accurately.", content_type="text/plain")
        assert api_client.post("/api/v1/documents/upload/", {"file": f2, "title": "Dup"}, format="multipart").status_code == 400

        assert api_client.post(f"/api/v1/documents/{doc_id}/reindex/").status_code == 200
        assert api_client.delete(f"/api/v1/documents/{doc_id}/").status_code == 204
