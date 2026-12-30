import csv
from pathlib import Path
from typing import Any
from .chunking_service import ChunkingService
from .chroma_service import ChromaService
from .embedding_service import EmbeddingService

class DocumentExtractor:
    @staticmethod
    def extract_pages(file_path: str | Path, file_type: str) -> list[tuple[int | None, str]]:
        path, ftype = Path(file_path), file_type.lower().lstrip(".")
        if ftype == "txt":
            return [(1, path.read_text(encoding="utf-8", errors="replace"))]
        if ftype == "csv":
            rows = []
            with path.open("r", encoding="utf-8", errors="replace", newline="") as fh:
                for idx, row in enumerate(csv.DictReader(fh), start=1):
                    parts = [f"{k}: {v}" for k, v in row.items() if v]
                    if parts:
                        rows.append(f"Row {idx} - " + " | ".join(parts))
            return [(1, "\n\n".join(rows))]
        if ftype == "pdf":
            from pypdf import PdfReader
            return [(i, p.extract_text() or "") for i, p in enumerate(PdfReader(str(path)).pages, start=1) if (p.extract_text() or "").strip()]
        if ftype == "docx":
            from docx import Document
            return [(1, "\n\n".join(p.text.strip() for p in Document(str(path)).paragraphs if p.text and p.text.strip()))]
        raise ValueError(f"Unsupported file type: {file_type}")

class DocumentIngestionService:
    def __init__(self, *, chunking_service=None, embedding_service=None, chroma_service=None):
        self.chunking_service = chunking_service or ChunkingService()
        self.embedding_service = embedding_service or EmbeddingService.get_instance()
        self.chroma_service = chroma_service or ChromaService.get_instance()

    def ingest_file(self, *, document_id: str, file_path, file_type: str, source_title: str, version="1.0", uploaded_at="", extra_metadata=None) -> dict[str, Any]:
        pages = DocumentExtractor.extract_pages(file_path, file_type)
        chunks = []
        for pnum, text in pages:
            chunks.extend(self.chunking_service.chunk_document(document_id=document_id, text=text, source_title=source_title, source_type=file_type, version=version, uploaded_at=uploaded_at, page_number=pnum, extra_metadata=extra_metadata))
        if not chunks:
            raise ValueError("No extractable text found.")
        self.chroma_service.delete_by_document_id(document_id)
        texts = [c.text for c in chunks]
        indexed = self.chroma_service.upsert_chunks(ids=[c.chunk_id for c in chunks], documents=texts, embeddings=self.embedding_service.embed_texts(texts), metadatas=[c.metadata for c in chunks])
        return {"document_id": document_id, "pages_extracted": len(pages), "chunks_indexed": indexed}
