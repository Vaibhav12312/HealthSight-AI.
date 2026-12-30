"""Dedicated ChromaDB-only Vector Store Service (FAISS strictly excluded)."""
import logging
import os
import threading
from typing import Any

try:
    from common.exceptions import VectorStoreUnavailableError
except ImportError:
    class VectorStoreUnavailableError(RuntimeError):
        pass

logger = logging.getLogger(__name__)


class ChromaService:
    _lock = threading.Lock()
    _instance = None

    def __init__(self, *, mode="persistent", host="localhost", port=8001, persist_directory="./chroma_data", collection_name="healthsight_medical_knowledge", embedding_model="all-MiniLM-L6-v2", auth_token=""):
        self.mode, self.host, self.port = mode, host, port
        self.persist_directory, self.collection_name, self.embedding_model, self.auth_token = persist_directory, collection_name, embedding_model, auth_token
        self._client = None

    @classmethod
    def get_instance(cls) -> "ChromaService":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    try:
                        from django.conf import settings
                        cls._instance = cls(
                            mode=settings.CHROMA_MODE, host=settings.CHROMA_HOST, port=int(settings.CHROMA_PORT),
                            persist_directory=settings.CHROMA_PERSIST_DIRECTORY, collection_name=settings.CHROMA_COLLECTION,
                            embedding_model=settings.EMBEDDING_MODEL, auth_token=settings.CHROMA_AUTH_TOKEN,
                        )
                    except Exception:
                        cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls):
        with cls._lock:
            cls._instance = None

    def _get_client(self):
        if self._client is not None:
            return self._client
        try:
            import chromadb
            from chromadb.config import Settings as ChromaSettings
            cs = ChromaSettings(anonymized_telemetry=False)
            if self.mode == "http":
                headers = {"Authorization": f"Bearer {self.auth_token}"} if self.auth_token else None
                self._client = chromadb.HttpClient(host=self.host, port=self.port, headers=headers, settings=cs)
            else:
                os.makedirs(self.persist_directory, exist_ok=True)
                self._client = chromadb.PersistentClient(path=self.persist_directory, settings=cs)
            return self._client
        except Exception as exc:
            raise VectorStoreUnavailableError(f"ChromaDB unavailable: {type(exc).__name__}") from exc

    def get_or_create_collection(self, name: str | None = None):
        return self._get_client().get_or_create_collection(
            name=name or self.collection_name,
            metadata={"hnsw:space": "cosine", "embedding_model": self.embedding_model, "platform": "HealthSight-AI"},
        )

    def upsert_chunks(self, *, ids, documents, embeddings, metadatas, collection_name=None) -> int:
        if not ids:
            return 0
        self.get_or_create_collection(collection_name).upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)
        return len(ids)

    def delete_by_document_id(self, document_id: str, collection_name=None) -> None:
        self.get_or_create_collection(collection_name).delete(where={"document_id": str(document_id)})

    def query_similar(self, *, query_embedding, top_k=5, where=None, collection_name=None) -> list[dict[str, Any]]:
        col = self.get_or_create_collection(collection_name)
        total = col.count()
        if total == 0:
            return []
        kwargs = {"query_embeddings": [query_embedding], "n_results": min(max(1, top_k), total), "include": ["documents", "metadatas", "distances"]}
        if where:
            kwargs["where"] = where
        raw = col.query(**kwargs)
        results = []
        for cid, doc, meta, dist in zip((raw.get("ids") or [[]])[0], (raw.get("documents") or [[]])[0], (raw.get("metadatas") or [[]])[0], (raw.get("distances") or [[]])[0]):
            results.append({"chunk_id": cid, "text": doc, "metadata": meta or {}, "distance": round(float(dist), 4), "relevance_score": round(max(0.0, min(1.0, 1.0 - float(dist))), 4)})
        return results

    def collection_stats(self, collection_name=None) -> dict[str, Any]:
        col = self.get_or_create_collection(collection_name)
        return {"collection_name": col.name, "vector_count": col.count(), "embedding_model": self.embedding_model, "mode": self.mode}

    def health_check(self) -> dict[str, Any]:
        try:
            hb = self._get_client().heartbeat()
            stats = self.collection_stats()
            return {"status": "HEALTHY", "mode": self.mode, "heartbeat": hb, "collection": stats["collection_name"], "indexed_chunks": stats["vector_count"]}
        except Exception as exc:
            return {"status": "DEGRADED", "mode": self.mode, "error": type(exc).__name__}
