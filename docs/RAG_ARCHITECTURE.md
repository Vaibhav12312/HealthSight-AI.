# Grounded RAG & ChromaDB Architecture
- **Vector Store:** ChromaDB exclusively (`hnsw:space: cosine`). No patient PHI is stored in medical knowledge collections.
- **Ingestion:** File validation -> SHA-256 duplicate check -> Text extraction (`pypdf`, `python-docx`, `csv`, `txt`) -> Sentence/paragraph-aware chunking with overlap -> Sentence Transformers (`all-MiniLM-L6-v2`) embeddings -> ChromaDB upsert via Celery task.
- **Query Pipeline:** Prompt injection blocker -> PHI/PII regex masking -> Emergency & anti-prescribing safety detectors -> ChromaDB Top-K semantic retrieval + threshold & dedup filtering -> Context builder -> Configurable LLM adapter -> Citation verification (`RAGEvaluationService`) -> `RAGQueryHistory` + `AuditLog`.
