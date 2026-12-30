import logging

from celery import shared_task

from .models import MedicalDocument

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=15, name="documents.ingest_document")
def ingest_document_task(self, document_id: str):
    from apps.rag.services.document_ingestion import DocumentIngestionService

    doc = MedicalDocument.objects.filter(id=document_id, is_deleted=False).first()
    if not doc:
        return {"status": "NOT_FOUND"}
    doc.ingestion_status = "PROCESSING"
    doc.error_message = ""
    doc.save(update_fields=["ingestion_status", "error_message", "updated_at"])
    try:
        stats = DocumentIngestionService().ingest_file(
            document_id=str(doc.id),
            file_path=doc.file.path,
            file_type=doc.file_type,
            source_title=doc.title,
            version=doc.version,
            uploaded_at=doc.created_at.isoformat(),
            extra_metadata={"category": doc.category},
        )
        doc.ingestion_status = "INDEXED"
        doc.chunk_count = stats["chunks_indexed"]
        doc.save(update_fields=["ingestion_status", "chunk_count", "updated_at"])
        return {"status": "INDEXED", **stats}
    except Exception as exc:
        logger.exception("Document ingestion failed for %s", document_id)
        doc.ingestion_status = "FAILED"
        doc.error_message = str(exc)[:500]
        doc.save(update_fields=["ingestion_status", "error_message", "updated_at"])
        raise
