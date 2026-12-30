import re
from typing import Any

class RAGEvaluationService:
    CITATION_RE = re.compile(r"\[(\d+)\]")
    @classmethod
    def evaluate_response(cls, *, answer: str, sources: list[dict[str, Any]]) -> dict[str, Any]:
        cited = {int(m) for m in cls.CITATION_RE.findall(answer or "")}
        avail = {int(s["citation_index"]) for s in sources if "citation_index" in s}
        fabricated = cited - avail
        avg_rel = round(sum(float(s.get("relevance_score", 0.0)) for s in sources) / len(sources), 4) if sources else 0.0
        return {"source_count": len(sources), "valid_citations_count": len(cited & avail), "fabricated_citations_detected": bool(fabricated), "average_retrieval_relevance": avg_rel, "has_supporting_evidence": bool(sources) and not fabricated}
