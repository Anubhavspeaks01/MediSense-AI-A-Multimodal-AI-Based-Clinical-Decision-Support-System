"""Regex and heuristic NLP extractor for structured laboratory report rows."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from modules.lab_reports.extraction.cleaner import split_clean_lines
from modules.lab_reports.extraction.reference_range import (
    AbnormalityStatus,
    classify_value_against_range,
    parse_reference_range,
)

# Common headers/metadata lines to skip so patient demographics are not mistaken for lab tests.
_HEADER_SKIP_RE = re.compile(
    r"^(?:patient|name|age|sex|gender|date|report|hospital|lab|doctor|dr\.|referred|"
    r"sample|specimen|id|mrn|uhid|phone|address|test\s+name|investigation|parameter|"
    r"result|observed|reference|biological|page\s+\d+|end\s+of\s+report)\b",
    re.IGNORECASE,
)

# Reusable unit pattern covering common hematology, biochemistry, and hormone units.
_UNIT_PATTERN = (
    r"(?:g/dL|g/L|mg/dL|mg/L|ug/dL|ug/L|ng/mL|ng/dL|pg/mL|pg|fL|mmol/L|umol/L|"
    r"mEq/L|IU/L|U/L|mIU/L|uIU/mL|cells/mcL|cells/uL|/cumm|/uL|thou/uL|mill/uL|"
    r"10\^3/uL|10\^6/uL|x10\^9/L|x10\^12/L|mm/hr|sec|seconds|%|ratio)"
)

_RANGE_INLINE_PATTERN = (
    r"(?P<range>(?:\d+(?:\.\d+)?\s*(?:-|to)\s*\d+(?:\.\d+)?)"
    r"|(?:(?:<|<=|>|>=|up\s*to|less\s*than|above|below)\s*\d+(?:\.\d+)?))"
)

# Pattern 1: "Hemoglobin   12.5   g/dL   13.0 - 17.0" (tabular or pipe-separated)
_ROW_WITH_UNIT_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s\-()/.,']{{1,48}}?)"
    rf"(?:\s{{1,}}|\s*[:|]\s*)"
    rf"(?P<value>[<>]=?\s*-?\d+(?:\.\d+)?|-?\d+(?:\.\d+)?)"
    rf"(?:\s*[HL]\b)?"
    rf"\s*(?P<unit>{_UNIT_PATTERN})"
    rf"(?:\s+|\s*[:|]\s*|\s*\(\s*(?:ref\.?\s*)?)?"
    rf"(?:{_RANGE_INLINE_PATTERN})?",
    re.IGNORECASE,
)

# Pattern 2: "pH   7.40   7.35 - 7.45" (unitless numeric row WITH explicit reference range)
_ROW_UNITLESS_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s\-()/.,']{{1,48}}?)"
    rf"(?:\s{{1,}}|\s*[:|]\s*)"
    rf"(?P<value>-?\d+(?:\.\d+)?)"
    rf"(?:\s*[HL]\b)?"
    rf"(?:\s+|\s*[:|]\s*|\s*\(\s*)"
    rf"{_RANGE_INLINE_PATTERN}",
    re.IGNORECASE,
)

# Pattern 3: Qualitative values like "HIV: Negative" or "Glucose (Urine)  Absent"
_ROW_QUALITATIVE_RE = re.compile(
    r"^(?P<name>[A-Za-z][A-Za-z0-9\s\-()/.,']{1,48}?)"
    r"(?:\s{2,}|\s*[:|]\s*)"
    r"(?P<value>negative|positive|reactive|non-reactive|absent|present|trace|normal|abnormal)\b"
    r"(?:\s+(?P<range>negative|non-reactive|absent|normal))?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ExtractedLabParameter:
    """Structured row preserving raw OCR text alongside parsed clinical fields."""

    test_name: str
    measured_value: str
    numeric_value: float | None
    unit: str | None
    reference_range_raw: str | None
    reference_low: float | None
    reference_high: float | None
    status: AbnormalityStatus
    status_explanation: str
    confidence: float | None
    raw_line: str
    warnings: list[str] = field(default_factory=list)


def _clean_test_name(raw_name: str) -> str:
    cleaned = re.sub(r"[\s:|\-]+$", "", raw_name).strip()
    return re.sub(r"\s+", " ", cleaned)


def _parse_numeric(value_str: str) -> float | None:
    cleaned = value_str.strip()
    num_match = re.match(r"^(?:[<>]=?\s*)?(-?\d+(?:\.\d+)?)$", cleaned)
    if not num_match:
        return None
    try:
        return float(num_match.group(1))
    except ValueError:
        return None


def parse_lab_report_text(
    full_text: str,
    *,
    line_confidences: dict[str, float] | None = None,
) -> list[ExtractedLabParameter]:
    """Extract structured laboratory parameters from cleaned OCR or PDF text."""
    results: list[ExtractedLabParameter] = []

    for line in split_clean_lines(full_text):
        if _HEADER_SKIP_RE.match(line):
            continue

        row_conf = line_confidences.get(line) if line_confidences else None
        parsed = _parse_single_line(line, confidence=row_conf)
        if parsed is not None:
            results.append(parsed)

    return results


def _parse_single_line(
    line: str,
    *,
    confidence: float | None,
) -> ExtractedLabParameter | None:
    match_unit = _ROW_WITH_UNIT_RE.match(line)
    if match_unit:
        name = _clean_test_name(match_unit.group("name"))
        raw_value = match_unit.group("value").strip()
        unit = match_unit.group("unit").strip()
        raw_range = match_unit.group("range")
        raw_range = raw_range.strip() if raw_range else None

        numeric_value = _parse_numeric(raw_value)
        parsed_range = parse_reference_range(raw_range)
        status, explanation = classify_value_against_range(
            numeric_value, parsed_range, raw_value=raw_value
        )

        warnings: list[str] = []
        if raw_range is None:
            warnings.append("No printed reference range detected on this line.")
        if confidence is not None and confidence < 0.7:
            warnings.append("Low OCR confidence; verify measurement against original report.")

        return ExtractedLabParameter(
            test_name=name,
            measured_value=raw_value,
            numeric_value=numeric_value,
            unit=unit,
            reference_range_raw=raw_range,
            reference_low=parsed_range.low if parsed_range else None,
            reference_high=parsed_range.high if parsed_range else None,
            status=status,
            status_explanation=explanation,
            confidence=confidence,
            raw_line=line,
            warnings=warnings,
        )

    match_unitless = _ROW_UNITLESS_RE.match(line)
    if match_unitless:
        name = _clean_test_name(match_unitless.group("name"))
        raw_value = match_unitless.group("value").strip()
        raw_range = match_unitless.group("range").strip()
        numeric_value = _parse_numeric(raw_value)
        parsed_range = parse_reference_range(raw_range)
        status, explanation = classify_value_against_range(
            numeric_value, parsed_range, raw_value=raw_value
        )

        return ExtractedLabParameter(
            test_name=name,
            measured_value=raw_value,
            numeric_value=numeric_value,
            unit=None,
            reference_range_raw=raw_range,
            reference_low=parsed_range.low if parsed_range else None,
            reference_high=parsed_range.high if parsed_range else None,
            status=status,
            status_explanation=explanation,
            confidence=confidence,
            raw_line=line,
            warnings=["No measurement unit detected on this line."],
        )

    match_qual = _ROW_QUALITATIVE_RE.match(line)
    if match_qual:
        name = _clean_test_name(match_qual.group("name"))
        raw_value = match_qual.group("value").strip()
        raw_range = match_qual.group("range")
        raw_range = raw_range.strip() if raw_range else None

        if raw_range and raw_value.lower() == raw_range.lower():
            status: AbnormalityStatus = "normal"
            explanation = "Matches the printed qualitative reference value."
        elif raw_range:
            status = "high"
            explanation = "Differs from the printed qualitative reference value; review manually."
        else:
            status = "indeterminate"
            explanation = "Qualitative result without a printed reference value."

        return ExtractedLabParameter(
            test_name=name,
            measured_value=raw_value,
            numeric_value=None,
            unit=None,
            reference_range_raw=raw_range,
            reference_low=None,
            reference_high=None,
            status=status,
            status_explanation=explanation,
            confidence=confidence,
            raw_line=line,
            warnings=[],
        )

    return None
