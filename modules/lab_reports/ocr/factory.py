"""OCR engine factory and capability discovery."""

from __future__ import annotations

from modules.lab_reports.ocr.base import OCREngine
from modules.lab_reports.ocr.easy_ocr import EasyOCREngine
from modules.lab_reports.ocr.paddle_ocr import PaddleOCREngine


def available_ocr_engines(languages: list[str] | None = None) -> dict[str, bool]:
    """Check installed OCR backends without importing heavy runtimes."""
    paddle = PaddleOCREngine(languages=languages)
    easy = EasyOCREngine(languages=languages)
    return {
        "pymupdf_embedded_text": True,
        "paddleocr": paddle.is_available(),
        "easyocr": easy.is_available(),
    }


def select_ocr_engine(
    preference: str = "auto",
    *,
    languages: list[str] | None = None,
) -> OCREngine | None:
    """Return an installed OCR engine matching preference, or ``None`` if unavailable."""
    normalized = preference.lower().strip()
    if normalized == "pymupdf_only":
        return None
    if normalized == "paddleocr":
        engine = PaddleOCREngine(languages=languages)
        return engine if engine.is_available() else None
    if normalized == "easyocr":
        engine = EasyOCREngine(languages=languages)
        return engine if engine.is_available() else None

    # Default auto strategy: PaddleOCR primary, EasyOCR fallback.
    paddle = PaddleOCREngine(languages=languages)
    if paddle.is_available():
        return paddle
    easy = EasyOCREngine(languages=languages)
    if easy.is_available():
        return easy
    return None
