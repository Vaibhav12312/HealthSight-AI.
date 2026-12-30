from dataclasses import dataclass
import re
from typing import Any


@dataclass
class TextChunk:
    chunk_id: str
    text: str
    metadata: dict[str, Any]


class ChunkingService:
    SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 100):
        if chunk_size < 100 or chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("Invalid chunking configuration.")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    @staticmethod
    def clean_text(raw_text: str) -> str:
        text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        return re.sub(r"\n{3,}", "\n\n", text).strip()

    def _split_long_paragraph(self, paragraph: str) -> list[str]:
        segments: list[str] = []
        current = ""
        for sentence in self.SENTENCE_SPLIT_RE.split(paragraph.strip()):
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(current) + len(sentence) + 1 <= self.chunk_size:
                current = f"{current} {sentence}".strip()
            else:
                if current:
                    segments.append(current)
                if len(sentence) <= self.chunk_size:
                    current = sentence
                else:
                    current = ""
                    step = self.chunk_size - self.chunk_overlap
                    segments.extend(
                        sentence[i : i + self.chunk_size].strip()
                        for i in range(0, len(sentence), step)
                    )
        if current:
            segments.append(current)
        return segments

    def chunk_document(
        self,
        *,
        document_id: str,
        text: str,
        source_title: str,
        source_type: str,
        version: str = "1.0",
        uploaded_at: str = "",
        page_number: int | None = None,
        extra_metadata: dict[str, Any] | None = None,
    ) -> list[TextChunk]:
        cleaned = self.clean_text(text)
        if not cleaned:
            return []
        raw_units: list[tuple[str, str]] = []
        current_section = "General"
        for para in [p.strip() for p in cleaned.split("\n\n") if p.strip()]:
            first = para.splitlines()[0].strip()
            if (
                first.lower().startswith("section ")
                or first.startswith("#")
                or (len(first) < 80 and first.endswith(":"))
            ):
                current_section = first.lstrip("# ").rstrip(":")
            units = [para] if len(para) <= self.chunk_size else self._split_long_paragraph(para)
            raw_units.extend((current_section, u) for u in units)

        chunks: list[TextChunk] = []
        buf = ""
        buf_sec = "General"
        idx = 0

        def flush(txt: str, sec: str, cidx: int) -> None:
            meta: dict[str, Any] = {
                "document_id": str(document_id),
                "source_title": source_title,
                "source_type": source_type,
                "section": sec,
                "version": str(version),
                "uploaded_at": uploaded_at,
                "chunk_index": cidx,
            }
            if page_number is not None:
                meta["page_number"] = int(page_number)
            for k, v in (extra_metadata or {}).items():
                if v is not None:
                    meta[k] = v if isinstance(v, (int, float, bool, str)) else str(v)
            chunks.append(
                TextChunk(
                    chunk_id=f"{document_id}_p{page_number or 0}_c{cidx}",
                    text=txt.strip(),
                    metadata=meta,
                )
            )

        for sec, unit in raw_units:
            if not buf:
                buf = unit
                buf_sec = sec
            elif len(buf) + len(unit) + 2 <= self.chunk_size:
                buf = f"{buf}\n\n{unit}"
            else:
                flush(buf, buf_sec, idx)
                idx += 1
                overlap = buf[-self.chunk_overlap :] if self.chunk_overlap else ""
                buf = f"{overlap} {unit}".strip()
                buf_sec = sec

        if buf:
            flush(buf, buf_sec, idx)
        return chunks
