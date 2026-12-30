import hashlib
from typing import Any
from .chroma_service import ChromaService
from .embedding_service import EmbeddingService

class RetrievalService:
    def __init__(self, *, chroma_service=None, embedding_service=None):
        self.chroma_service = chroma_service or ChromaService.get_instance()
        self.embedding_service = embedding_service or EmbeddingService.get_instance()

    def retrieve(self, *, query: str, top_k: int = 5, relevance_threshold: float = 0.2, metadata_filter: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        hits = self.chroma_service.query_similar(query_embedding=self.embedding_service.embed_query(query), top_k=max(top_k * 2, top_k), where=metadata_filter)
        seen, filtered = set(), []
        for h in hits:
            if h["relevance_score"] < relevance_threshold:
                continue
            digest = hashlib.sha256(h["text"].strip().lower().encode("utf-8")).hexdigest()
            if digest not in seen:
                seen.add(digest)
                filtered.append(h)
            if len(filtered) >= top_k:
                break
        return filtered
