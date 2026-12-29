"""EasyOCR adapter (alternative engine for comparative benchmarking)."""

from __future__ import annotations

import importlib.util
from typing import Any

import numpy as np

from modules.lab_reports.ocr.base import OCREngine, OCREngineUnavailableError, OCRLine, OCRResult


class EasyOCREngine(OCREngine):
    """Lazy-initialized EasyOCR implementation."""

    name = "easyocr"

    def __init__(self, *, languages: list[str] | None = None) -> None:
        self._languages = languages or ["en"]
        self._reader: Any | None = None

    def is_available(self) -> bool:
        return importlib.util.find_spec("easyocr") is not None

    def _get_reader(self) -> Any:
        if self._reader is not None:
            return self._reader
        if not self.is_available():
            raise OCREngineUnavailableError(
                "EasyOCR is not installed. Install optional dependencies via "
                "`pip install -r requirements-ml.txt`."
            )
        import easyocr

        self._reader = easyocr.Reader(self._languages, gpu=False)
        return self._reader

    def extract_text(self, page_images: list[np.ndarray]) -> OCRResult:
        reader = self._get_reader()
        lines: list[OCRLine] = []

        for page_img in page_images:
            raw_result = reader.readtext(page_img, detail=1, paragraph=False)
            sorted_items = sorted(
                raw_result,
                key=lambda entry: (round(entry[0][0][1] / 12), entry[0][0][0]),
            )
            for _bbox, text, conf in sorted_items:
                cleaned = str(text).strip()
                if cleaned:
                    lines.append(OCRLine(text=cleaned, confidence=round(float(conf), 4)))

        return OCRResult(
            engine_name=self.name,
            full_text="\n".join(line.text for line in lines),
            lines=lines,
        )
