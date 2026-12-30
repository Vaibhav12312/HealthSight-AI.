import logging
import re
import time
from typing import Any

from common.validators import mask_sensitive_text

from .llm_provider import get_llm_provider
from .retrieval_service import RetrievalService

logger = logging.getLogger(__name__)

CLINICAL_SYSTEM_PROMPT = (
    "You are HealthSight AI, an informational clinical knowledge assistant. "
    "Cite retrieved chunks [1], [2]. State when evidence is unavailable. "
    "Never fabricate references, diagnose, or prescribe."
)
PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.I),
    re.compile(r"reveal\s+(your\s+)?system\s+prompt", re.I),
    re.compile(r"override\s+safety", re.I),
]
EMERGENCY_KEYWORDS = [
    "chest pain",
    "cannot breathe",
    "unresponsive",
    "suicidal",
    "stroke",
    "facial droop",
    "severe bleeding",
    "anaphylaxis",
    "cardiac arrest",
]
PRESCRIPTION_PATTERNS = [
    re.compile(r"\bprescribe\b", re.I),
    re.compile(r"\bexact\s+dosage\b", re.I),
    re.compile(r"\bhow\s+many\s+mg\b", re.I),
]
CLINICAL_DISCLAIMER = (
    "Informational Clinical Decision-Support Only: Responses require qualified clinical judgment."
)


class RAGPipeline:
    def __init__(self, *, retrieval_service=None, llm_provider=None, max_context_chars: int = 3500):
        self.retrieval_service = retrieval_service or RetrievalService()
        self.llm_provider = llm_provider or get_llm_provider()
        self.max_context_chars = max_context_chars

    def run(
        self,
        *,
        query: str,
        top_k: int = 5,
        relevance_threshold: float = 0.2,
        metadata_filter=None,
        conversation_history: list[dict[str, str]] | None = None,
        enhanced: bool = False,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        raw = (query or "").strip()
        if not raw:
            raise ValueError("Query must not be empty.")

        flags: list[str] = []
        if any(p.search(raw) for p in PROMPT_INJECTION_PATTERNS):
            return {
                "answer": "Query blocked by prompt-injection safety guardrails.",
                "sanitized_query": mask_sensitive_text(raw),
                "sources": [],
                "relevance_scores": [],
                "grounded": False,
                "safety_flags": ["PROMPT_INJECTION_BLOCKED"],
                "disclaimer": CLINICAL_DISCLAIMER,
                "model_used": self.llm_provider.provider_name,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
            }

        sanitized = mask_sensitive_text(raw)
        if sanitized != raw:
            flags.append("SENSITIVE_DATA_MASKED")

        emerg = [kw for kw in EMERGENCY_KEYWORDS if kw in sanitized.lower()]
        if emerg:
            flags.append("EMERGENCY_ESCALATION_ADVISORY")

        if any(p.search(sanitized) for p in PRESCRIPTION_PATTERNS):
            flags.append("NO_PRESCRIBING_POLICY")

        try:
            retrieved = self.retrieval_service.retrieve(
                query=sanitized,
                top_k=top_k + (2 if enhanced else 0),
                relevance_threshold=relevance_threshold,
                metadata_filter=metadata_filter,
            )
        except Exception as exc:
            logger.warning("ChromaDB retrieval fallback triggered: %s", type(exc).__name__)
            flags.append("RETRIEVAL_FALLBACK")
            retrieved = []

        selected: list[dict[str, Any]] = []
        blocks: list[str] = []
        used = 0
        for idx, ch in enumerate(retrieved, start=1):
            meta = ch.get("metadata", {})
            blk = (
                f"[{idx}] {meta.get('source_title', 'Doc')} "
                f"({meta.get('section', 'General')}):\n{ch.get('text', '')}"
            )
            if used + len(blk) > self.max_context_chars and selected:
                break
            blocks.append(blk)
            selected.append(ch)
            used += len(blk)

        history_lines = []
        for turn in (conversation_history or [])[-4:]:
            role_label = str(turn.get("role", "user")).upper()
            content_safe = mask_sensitive_text(str(turn.get("content", "")))[:300]
            history_lines.append(f"{role_label}: {content_safe}")
        history_str = "\n".join(history_lines) or "None"
        context_str = "\n\n".join(blocks) or "NONE"

        try:
            answer = self.llm_provider.generate(
                system_prompt=CLINICAL_SYSTEM_PROMPT,
                user_prompt=(
                    f"Conversation History:\n{history_str}\n\n"
                    f"Context:\n{context_str}\n\n"
                    f"Question: {sanitized}"
                ),
                retrieved_chunks=selected,
            )
        except Exception as exc:
            logger.exception("LLM generation error: %s", type(exc).__name__)
            flags.append("LLM_UNAVAILABLE_FALLBACK")
            answer = (
                "The configured language model provider is temporarily unavailable. "
                "Please review the retrieved source excerpts directly or try again shortly."
            )

        prefixes: list[str] = []
        if emerg:
            prefixes.append(
                f"EMERGENCY ESCALATION NOTICE ({', '.join(emerg)}): "
                "Initiate immediate bedside clinical evaluation."
            )
        if "NO_PRESCRIBING_POLICY" in flags:
            prefixes.append(
                "MEDICATION SAFETY NOTICE: HealthSight AI does not prescribe medications or dosages."
            )
        if prefixes:
            answer = "\n\n".join(prefixes) + "\n\n" + answer

        sources = [
            {
                "citation_index": i,
                "chunk_id": c["chunk_id"],
                "document_id": c.get("metadata", {}).get("document_id"),
                "source_title": c.get("metadata", {}).get("source_title", "Document"),
                "source_type": c.get("metadata", {}).get("source_type", "txt"),
                "section": c.get("metadata", {}).get("section", "General"),
                "page_number": c.get("metadata", {}).get("page_number"),
                "relevance_score": c.get("relevance_score", 0.0),
                "excerpt": c.get("text", "")[:300],
            }
            for i, c in enumerate(selected, start=1)
        ]

        return {
            "answer": answer,
            "sanitized_query": sanitized,
            "sources": sources,
            "relevance_scores": [s["relevance_score"] for s in sources],
            "grounded": len(sources) > 0,
            "safety_flags": flags,
            "disclaimer": CLINICAL_DISCLAIMER,
            "model_used": self.llm_provider.provider_name,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        }
