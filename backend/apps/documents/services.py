import hashlib
import logging

from django.conf import settings
from django.db import transaction

from apps.audit.services import AuditService
from apps.rag.services.chroma_service import ChromaService
from common.exceptions import DomainValidationError
from common.validators import validate_uploaded_document

from .models import MedicalDocument
from .tasks import ingest_document_task

logger = logging.getLogger(__name__)


class DocumentService:
    @staticmethod
    def _sha256(uploaded_file) -> str:
        hasher = hashlib.sha256()
        for ch in uploaded_file.chunks():
            hasher.update(ch)
        uploaded_file.seek(0)
        return hasher.hexdigest()

    @classmethod
    @transaction.atomic
    def upload_and_queue(
        cls, *, uploaded_file, title, category, description, version, user, request=None
    ) -> MedicalDocument:
        try:
            ftype, fsize = validate_uploaded_document(
                uploaded_file, max_size_mb=getattr(settings, "MAX_UPLOAD_FILE_SIZE_MB", 20)
            )
        except ValueError as exc:
            raise DomainValidationError(str(exc)) from exc
        sha = cls._sha256(uploaded_file)
        if MedicalDocument.objects.filter(sha256_hash=sha, is_deleted=False).exists():
            raise DomainValidationError("Duplicate document detected (matching SHA-256 hash).")
        doc = MedicalDocument.objects.create(
            title=title.strip(),
            description=description or "",
            category=category or "General",
            file=uploaded_file,
            file_type=ftype,
            file_size_bytes=fsize,
            sha256_hash=sha,
            version=version or "1.0",
            uploaded_by=user,
        )
        AuditService.log(
            action="DOCUMENT_UPLOAD",
            resource_type="MedicalDocument",
            resource_id=str(doc.id),
            user=user,
            request=request,
        )
        transaction.on_commit(lambda: ingest_document_task.delay(str(doc.id)))
        return doc

    @classmethod
    def reindex_document(cls, *, doc: MedicalDocument, user, request=None) -> MedicalDocument:
        doc.ingestion_status = "PENDING"
        doc.error_message = ""
        doc.save(update_fields=["ingestion_status", "error_message", "updated_at"])
        ingest_document_task.delay(str(doc.id))
        AuditService.log(
            action="DOCUMENT_REINDEX",
            resource_type="MedicalDocument",
            resource_id=str(doc.id),
            user=user,
            request=request,
        )
        return doc

    @classmethod
    @transaction.atomic
    def delete_document(cls, *, doc: MedicalDocument, user, request=None) -> None:
        try:
            ChromaService.get_instance().delete_by_document_id(str(doc.id))
        except Exception as exc:
            logger.warning("ChromaDB cleanup warning for document %s: %s", doc.id, type(exc).__name__)
        doc.soft_delete()
        AuditService.log(
            action="DOCUMENT_DELETE",
            resource_type="MedicalDocument",
            resource_id=str(doc.id),
            user=user,
            request=request,
        )
