"""Text normalization helpers preserving original clinical measurements."""

from __future__ import annotations

import re

# Normalize typographic dashes to ASCII hyphen while keeping decimal points intact.
_DASH_TRANSLATION = str.maketrans(
    {
        "\u2013": "-",  # en dash
        "\u2014": "-",  # em dash
        "\u2212": "-",  # minus sign
        "\u00a0": " ",  # non-breaking space
        "\u00b5": "u",  # micro sign -> u for consistent matching only in range checks
    }
)


def clean_ocr_line(raw: str) -> str:
    """Normalize whitespace and dashes in a single OCR line without altering numbers."""
    text = raw.translate(_DASH_TRANSLATION)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_clean_lines(full_text: str) -> list[str]:
    """Split extracted report text into non-empty cleaned lines."""
    lines: list[str] = []
    for raw_line in full_text.splitlines():
        cleaned = clean_ocr_line(raw_line)
        if cleaned:
            lines.append(cleaned)
    return lines
