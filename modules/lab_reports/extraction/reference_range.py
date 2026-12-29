"""Deterministic printed reference interval parsing and status classification."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

AbnormalityStatus = Literal["low", "normal", "high", "indeterminate"]

_RANGE_BETWEEN_RE = re.compile(
    r"^\s*(?:normal\s*[:\-]?\s*)?(?P<low>-?\d+(?:\.\d+)?)\s*(?:-|to)\s*(?P<high>-?\d+(?:\.\d+)?)\s*$",
    re.IGNORECASE,
)
_RANGE_UPPER_RE = re.compile(
    r"^\s*(?:<|<=|up\s*to|less\s*than|below)\s*(?P<high>-?\d+(?:\.\d+)?)\s*$",
    re.IGNORECASE,
)
_RANGE_LOWER_RE = re.compile(
    r"^\s*(?:>|>=|greater\s*than|more\s*than|above|at\s*least)\s*(?P<low>-?\d+(?:\.\d+)?)\s*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ParsedReferenceRange:
    """Parsed bounds from a printed laboratory reference interval."""

    raw: str
    low: float | None = None
    high: float | None = None
    low_inclusive: bool = True
    high_inclusive: bool = True


def parse_reference_range(raw_range: str | None) -> ParsedReferenceRange | None:
    """Parse common laboratory reference interval formats without inventing defaults."""
    if not raw_range:
        return None

    cleaned = raw_range.strip()
    # Strip trailing measurement units (must contain a letter or '%') so bare numbers stay intact.
    cleaned = re.sub(
        r"\s+(?=[a-zA-Z%]*[a-zA-Z%])[a-zA-Z0-9%^]+(?:/[a-zA-Z0-9]+)?$",
        "",
        cleaned,
    ).strip()

    match_between = _RANGE_BETWEEN_RE.match(cleaned)
    if match_between:
        low = float(match_between.group("low"))
        high = float(match_between.group("high"))
        if low <= high:
            return ParsedReferenceRange(
                raw=raw_range.strip(),
                low=low,
                high=high,
                low_inclusive=True,
                high_inclusive=True,
            )

    match_upper = _RANGE_UPPER_RE.match(cleaned)
    if match_upper:
        token = cleaned.lower()
        inclusive = "<=" in token or "up to" in token
        return ParsedReferenceRange(
            raw=raw_range.strip(),
            low=None,
            high=float(match_upper.group("high")),
            high_inclusive=inclusive,
        )

    match_lower = _RANGE_LOWER_RE.match(cleaned)
    if match_lower:
        token = cleaned.lower()
        inclusive = ">=" in token or "at least" in token
        return ParsedReferenceRange(
            raw=raw_range.strip(),
            low=float(match_lower.group("low")),
            high=None,
            low_inclusive=inclusive,
        )

    return None


def classify_value_against_range(
    numeric_value: float | None,
    parsed_range: ParsedReferenceRange | None,
    *,
    raw_value: str | None = None,
) -> tuple[AbnormalityStatus, str]:
    """Compare a measured numeric value strictly against its printed reference range."""
    if numeric_value is None:
        return (
            "indeterminate",
            "Measured value is non-numeric or could not be parsed cleanly.",
        )

    # Preserve ambiguity for inequality readings like "< 0.5".
    if raw_value and raw_value.strip().startswith(("<", ">")):
        return (
            "indeterminate",
            "Inequality measurement requires manual review against the printed interval.",
        )

    if parsed_range is None:
        return (
            "indeterminate",
            "No printed reference interval could be extracted for comparison.",
        )

    if parsed_range.low is not None:
        too_low = (
            numeric_value < parsed_range.low
            if parsed_range.low_inclusive
            else numeric_value <= parsed_range.low
        )
        if too_low:
            return "low", "Below the printed reference interval."

    if parsed_range.high is not None:
        too_high = (
            numeric_value > parsed_range.high
            if parsed_range.high_inclusive
            else numeric_value >= parsed_range.high
        )
        if too_high:
            return "high", "Above the printed reference interval."

    return "normal", "Within the printed reference interval."
