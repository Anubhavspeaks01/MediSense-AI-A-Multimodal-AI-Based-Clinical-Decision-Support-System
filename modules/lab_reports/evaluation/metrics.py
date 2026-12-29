"""OCR and field-level extraction evaluation metrics (CER, WER, accuracy)."""

from __future__ import annotations

from typing import Any


def _levenshtein_distance(seq_a: list[str] | str, seq_b: list[str] | str) -> int:
    """Compute exact Levenshtein edit distance using O(min(n, m)) memory."""
    n, m = len(seq_a), len(seq_b)
    if n == 0:
        return m
    if m == 0:
        return n

    previous = list(range(m + 1))
    for i in range(1, n + 1):
        current = [i] + [0] * m
        item_a = seq_a[i - 1]
        for j in range(1, m + 1):
            cost = 0 if item_a == seq_b[j - 1] else 1
            current[j] = min(
                previous[j] + 1,  # deletion
                current[j - 1] + 1,  # insertion
                previous[j - 1] + cost,  # substitution
            )
        previous = current
    return previous[m]


def character_error_rate(reference: str, hypothesis: str) -> float:
    """Compute Character Error Rate (CER) = edit_distance / len(reference)."""
    if not reference:
        return 0.0 if not hypothesis else 1.0
    dist = _levenshtein_distance(reference, hypothesis)
    return round(dist / len(reference), 6)


def word_error_rate(reference: str, hypothesis: str) -> float:
    """Compute Word Error Rate (WER) = word_edit_distance / len(reference_words)."""
    ref_words = reference.split()
    hyp_words = hypothesis.split()
    if not ref_words:
        return 0.0 if not hyp_words else 1.0
    dist = _levenshtein_distance(ref_words, hyp_words)
    return round(dist / len(ref_words), 6)


def field_extraction_accuracy(
    expected_rows: list[dict[str, Any]],
    predicted_rows: list[dict[str, Any]],
    *,
    fields: tuple[str, ...] = (
        "test_name",
        "measured_value",
        "unit",
        "reference_range_raw",
        "status",
    ),
) -> dict[str, float]:
    """Compute normalized field-level accuracy matched by lowercased ``test_name``."""
    if not expected_rows:
        return {field: 0.0 for field in fields} | {"overall": 0.0}

    pred_by_name = {str(row.get("test_name", "")).strip().lower(): row for row in predicted_rows}

    matches = {field: 0 for field in fields}
    for exp in expected_rows:
        key = str(exp.get("test_name", "")).strip().lower()
        pred = pred_by_name.get(key)
        if pred is None:
            continue
        for field in fields:
            exp_val = str(exp.get(field) or "").strip().lower()
            pred_val = str(pred.get(field) or "").strip().lower()
            if exp_val == pred_val:
                matches[field] += 1

    total = len(expected_rows)
    per_field = {field: round(matches[field] / total, 6) for field in fields}
    overall = round(sum(matches.values()) / (total * len(fields)), 6)
    return per_field | {"overall": overall}
