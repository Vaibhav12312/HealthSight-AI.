import hashlib
import math
import os
import threading
from typing import Sequence

class EmbeddingService:
    _lock = threading.Lock()
    _instance = None

    def __init__(self, provider: str | None = None, model_name: str | None = None):
        self.provider = (provider or os.environ.get("EMBEDDING_PROVIDER", "sentence_transformers")).lower()
        self.model_name = model_name or os.environ.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        self._model = None

    @classmethod
    def get_instance(cls) -> "EmbeddingService":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    try:
                        from django.conf import settings
                        cls._instance = cls(provider=settings.EMBEDDING_PROVIDER, model_name=settings.EMBEDDING_MODEL)
                    except Exception:
                        cls._instance = cls()
        return cls._instance

    @staticmethod
    def _mock_embed_single(text: str, dim: int = 384) -> list[float]:
        vec = [0.0] * dim
        strip_chars = ".,!?;:()[]{}\"'"
        for tok in [t.strip(strip_chars).lower() for t in (text or "").split()]:
            if not tok:
                continue
            d = hashlib.sha256(tok.encode("utf-8")).digest()
            vec[int.from_bytes(d[:4], "big") % dim] += 1.0 if d[4] % 2 == 0 else -1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [round(v / norm, 6) for v in vec]

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        if self.provider == "mock":
            return [self._mock_embed_single(t) for t in texts]
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return [v.tolist() for v in self._model.encode(list(texts), normalize_embeddings=True)]

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]
