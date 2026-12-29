"""Unicode and Devanagari-aware recursive text chunking with provenance."""

from __future__ import annotations

import re
from dataclasses import dataclass

from modules.rag_chatbot.ingestion.loader import KnowledgeDocument

# Splits sentences on ASCII punctuation and Devanagari danda (। / ॥).
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?।॥])\s+")


@dataclass(frozen=True)
class DocumentChunk:
    """Single retrievable chunk carrying parent document citation metadata."""

    chunk_id: str
    doc_id: str
    text: str
    source_org: str
    document_title: str
    url: str | None
    language: str
    section: str | None


def detect_query_language(text: str) -> str:
    """Detect Hindi ('hi') vs English ('en') using Devanagari Unicode block ratio."""
    devanagari_chars = sum(1 for ch in text if "\u0900" <= ch <= "\u097f")
    alpha_chars = sum(1 for ch in text if ch.isalpha())
    if alpha_chars > 0 and (devanagari_chars / alpha_chars) >= 0.2:
        return "hi"
    return "en"


def chunk_document(
    document: KnowledgeDocument,
    *,
    chunk_size: int = 600,
    chunk_overlap: int = 100,
) -> list[DocumentChunk]:
    """Split a knowledge document into overlapping character-bounded chunks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and smaller than chunk_size.")

    normalized = re.sub(r"\n{3,}", "\n\n", document.content.strip())
    if not normalized:
        return []

    paragraphs = [p.strip() for p in normalized.split("\n\n") if p.strip()]
    units: list[str] = []
    for para in paragraphs:
        if len(para) <= chunk_size:
            units.append(para)
        else:
            units.extend(s.strip() for s in _SENTENCE_SPLIT_RE.split(para) if s.strip())

    raw_chunks: list[str] = []
    current = ""
    for unit in units:
        if len(unit) > chunk_size:
            # Hard-split extraordinarily long unbroken tokens cleanly.
            if current:
                raw_chunks.append(current)
                current = ""
            step = chunk_size - chunk_overlap
            for start in range(0, len(unit), step):
                piece = unit[start : start + chunk_size].strip()
                if piece:
                    raw_chunks.append(piece)
            continue

        candidate = f"{current}\n\n{unit}".strip() if current else unit
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                raw_chunks.append(current)
            tail = current[-chunk_overlap:].strip() if chunk_overlap > 0 else ""
            current = (
                f"{tail} {unit}".strip()
                if tail and len(tail) + len(unit) + 1 <= chunk_size
                else unit
            )

    if current:
        raw_chunks.append(current)

    return [
        DocumentChunk(
            chunk_id=f"{document.doc_id}::chunk_{idx}",
            doc_id=document.doc_id,
            text=text,
            source_org=document.source_org,
            document_title=document.document_title,
            url=document.url,
            language=document.language,
            section=document.section,
        )
        for idx, text in enumerate(raw_chunks)
    ]
