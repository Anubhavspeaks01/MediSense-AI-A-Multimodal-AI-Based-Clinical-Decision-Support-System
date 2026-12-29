"""Curated document ingestion loader with provenance metadata for RAG."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class KnowledgeDocument:
    """Loaded source document ready for chunking and indexing."""

    doc_id: str
    content: str
    source_org: str
    document_title: str
    url: str | None = None
    language: str = "en"
    section: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


def _parse_frontmatter(raw_text: str) -> tuple[dict[str, str], str]:
    """Parse lightweight key: value YAML-like frontmatter from markdown files."""
    if not raw_text.startswith("---\n"):
        return {}, raw_text
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw_text, re.DOTALL)
    if not match:
        return {}, raw_text

    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip().lower()] = val.strip().strip('"').strip("'")
    return meta, match.group(2).strip()


def load_documents_from_dir(documents_dir: Path) -> list[KnowledgeDocument]:
    """Load `.md`, `.txt`, and `.json` documents with provenance metadata."""
    if not documents_dir.exists():
        return []

    documents: list[KnowledgeDocument] = []
    for path in sorted(documents_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() in {".md", ".txt"}:
            raw = path.read_text(encoding="utf-8").strip()
            if not raw:
                continue
            meta, body = _parse_frontmatter(raw)
            documents.append(
                KnowledgeDocument(
                    doc_id=path.stem,
                    content=body,
                    source_org=meta.get("source_org", "Unknown"),
                    document_title=meta.get("title", path.stem.replace("_", " ").title()),
                    url=meta.get("url") or None,
                    language=meta.get("language", "en"),
                    section=meta.get("section") or None,
                    metadata=meta,
                )
            )
        elif path.suffix.lower() == ".json":
            payload = json.loads(path.read_text(encoding="utf-8"))
            items = payload if isinstance(payload, list) else [payload]
            for idx, item in enumerate(items):
                if not isinstance(item, dict) or not item.get("content"):
                    continue
                documents.append(
                    KnowledgeDocument(
                        doc_id=str(item.get("doc_id") or f"{path.stem}_{idx}"),
                        content=str(item["content"]).strip(),
                        source_org=str(item.get("source_org", "Unknown")),
                        document_title=str(item.get("document_title", path.stem)),
                        url=item.get("url"),
                        language=str(item.get("language", "en")),
                        section=item.get("section"),
                    )
                )
    return documents
