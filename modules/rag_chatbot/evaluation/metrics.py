"""Retrieval relevance, citation validity, and lexical faithfulness metrics."""

from __future__ import annotations

import re


def precision_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int) -> float:
    """Fraction of top-k retrieved chunk/doc IDs that are relevant."""
    if k <= 0:
        return 0.0
    top = retrieved_ids[:k]
    if not top:
        return 0.0
    hits = sum(1 for item in top if item in relevant_ids)
    return round(hits / len(top), 6)


def recall_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int) -> float:
    """Fraction of relevant IDs captured within the top-k retrieved items."""
    if not relevant_ids:
        return 0.0
    top = set(retrieved_ids[:k])
    hits = len(top & relevant_ids)
    return round(hits / len(relevant_ids), 6)


def mean_reciprocal_rank(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    """Reciprocal rank of the first relevant item in the ranked retrieval list."""
    for rank, item in enumerate(retrieved_ids, start=1):
        if item in relevant_ids:
            return round(1.0 / rank, 6)
    return 0.0


def citation_validity_rate(cited_ids: list[int], available_count: int) -> float:
    """Fraction of cited indices referring to real retrieved passages."""
    if not cited_ids:
        return 0.0
    valid = sum(1 for cid in cited_ids if 1 <= cid <= available_count)
    return round(valid / len(cited_ids), 6)


def lexical_context_overlap(answer: str, context_texts: list[str]) -> float:
    """Lightweight token-overlap proxy for groundedness (not a substitute for RAGAS)."""
    answer_tokens = {
        tok for tok in re.findall(r"[\w\u0900-\u097f]+", answer.lower()) if len(tok) > 2
    }
    if not answer_tokens:
        return 0.0
    context_tokens = set()
    for text in context_texts:
        context_tokens.update(
            tok for tok in re.findall(r"[\w\u0900-\u097f]+", text.lower()) if len(tok) > 2
        )
    if not context_tokens:
        return 0.0
    return round(len(answer_tokens & context_tokens) / len(answer_tokens), 6)
