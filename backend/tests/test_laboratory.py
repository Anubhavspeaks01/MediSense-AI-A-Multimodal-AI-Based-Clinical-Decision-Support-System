"""Unit tests for Module 2: Lab report extraction, reference ranges, and CER/WER."""

from __future__ import annotations

import fitz
import pytest
from modules.lab_reports.evaluation.metrics import (
    character_error_rate,
    field_extraction_accuracy,
    word_error_rate,
)
from modules.lab_reports.extraction.parser import parse_lab_report_text
from modules.lab_reports.extraction.reference_range import (
    classify_value_against_range,
    parse_reference_range,
)
from modules.lab_reports.ingestion.document_loader import DocumentLoadError, load_lab_document
from modules.lab_reports.validation.validator import validate_extracted_parameters


def _build_digital_pdf(lines: list[str]) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    y = 72
    for line in lines:
        page.insert_text((50, y), line, fontsize=11)
        y += 20
    data = doc.tobytes()
    doc.close()
    return data


@pytest.mark.parametrize(
    ("raw", "expected_low", "expected_high"),
    [
        ("13.0 - 17.0", 13.0, 17.0),
        ("13.0–17.0", 13.0, 17.0),
        ("70 to 100", 70.0, 100.0),
        ("< 200", None, 200.0),
        ("Up to 45", None, 45.0),
        (">= 40", 40.0, None),
    ],
)
def test_parse_reference_range_variants(
    raw: str, expected_low: float | None, expected_high: float | None
) -> None:
    cleaned = raw.replace("–", "-")
    parsed = parse_reference_range(cleaned)
    assert parsed is not None
    assert parsed.low == expected_low
    assert parsed.high == expected_high


def test_classify_value_low_normal_high_indeterminate() -> None:
    between = parse_reference_range("13.0 - 17.0")
    assert classify_value_against_range(12.5, between)[0] == "low"
    assert classify_value_against_range(15.0, between)[0] == "normal"
    assert classify_value_against_range(17.8, between)[0] == "high"
    assert classify_value_against_range(12.5, None)[0] == "indeterminate"
    assert classify_value_against_range(0.5, between, raw_value="< 0.5")[0] == "indeterminate"


def test_parse_mixed_lab_report_lines() -> None:
    sample_text = "\n".join(
        [
            "Patient Name: Redacted Demo",
            "Hemoglobin    12.5 g/dL    13.0–17.0",
            "Fasting Glucose    92.0 mg/dL    70 - 100",
            "Total Cholesterol    245 mg/dL    < 200",
            "Serum Potassium    4.1 mEq/L",
            "Urine Glucose: Negative Negative",
            "pH    7.40    7.35 - 7.45",
        ]
    )
    rows = parse_lab_report_text(sample_text)
    validated, warnings = validate_extracted_parameters(rows)
    by_name = {r.test_name.lower(): r for r in validated}

    assert by_name["hemoglobin"].measured_value == "12.5"
    assert by_name["hemoglobin"].unit == "g/dL"
    assert by_name["hemoglobin"].status == "low"

    assert by_name["fasting glucose"].status == "normal"
    assert by_name["total cholesterol"].status == "high"
    assert by_name["serum potassium"].status == "indeterminate"
    assert by_name["urine glucose"].status == "normal"
    assert by_name["ph"].status == "normal"
    assert any("lacked a printed reference" in w for w in warnings)


def test_load_digital_pdf_extracts_text() -> None:
    pdf_bytes = _build_digital_pdf(
        [
            "Hemoglobin   12.5 g/dL   13.0 - 17.0",
            "WBC Count    7.2 10^3/uL   4.0 - 11.0",
        ]
    )
    doc = load_lab_document(pdf_bytes, "pdf", render_pdf_pages=False)
    assert doc.document_format == "pdf"
    assert doc.page_count == 1
    assert "Hemoglobin" in doc.embedded_text
    assert doc.page_images == []


def test_load_invalid_pdf_raises() -> None:
    with pytest.raises(DocumentLoadError):
        load_lab_document(b"%PDF-corrupt-data", "pdf")


def test_cer_wer_and_field_accuracy() -> None:
    assert character_error_rate("Hemoglobin 12.5", "Hemoglobin 12.5") == 0.0
    assert character_error_rate("abcd", "abxd") == pytest.approx(0.25)
    assert word_error_rate("one two three four", "one two five four") == pytest.approx(0.25)

    expected = [
        {
            "test_name": "Hemoglobin",
            "measured_value": "12.5",
            "unit": "g/dL",
            "reference_range_raw": "13.0-17.0",
            "status": "low",
        }
    ]
    predicted = [
        {
            "test_name": "Hemoglobin",
            "measured_value": "12.5",
            "unit": "g/dL",
            "reference_range_raw": "13.0-17.0",
            "status": "low",
        }
    ]
    acc = field_extraction_accuracy(expected, predicted)
    assert acc["overall"] == 1.0
