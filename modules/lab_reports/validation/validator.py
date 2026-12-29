"""Validation helpers ensuring extracted lab rows are complete and uncorrupted."""

from __future__ import annotations

from dataclasses import replace

from modules.lab_reports.extraction.parser import ExtractedLabParameter


def validate_extracted_parameters(
    rows: list[ExtractedLabParameter],
) -> tuple[list[ExtractedLabParameter], list[str]]:
    """Audit extracted rows without silently modifying values or units."""
    validated: list[ExtractedLabParameter] = []
    global_warnings: list[str] = []
    seen_names: dict[str, int] = {}

    for row in rows:
        if len(row.test_name) < 2:
            continue

        warnings = list(row.warnings)
        if row.numeric_value is not None and row.numeric_value < 0:
            warnings.append("Negative numeric reading detected; verify OCR accuracy.")

        key = row.test_name.lower()
        seen_names[key] = seen_names.get(key, 0) + 1
        if seen_names[key] > 1:
            warnings.append("Duplicate test name detected across report lines.")

        validated.append(replace(row, warnings=warnings))

    if not validated:
        global_warnings.append(
            "No structured laboratory parameters matched extraction patterns. "
            "Inspect the raw OCR text output directly."
        )
    elif any(row.status == "indeterminate" for row in validated):
        global_warnings.append(
            "One or more rows lacked a printed reference interval or could not be compared "
            "automatically."
        )

    return validated, global_warnings
