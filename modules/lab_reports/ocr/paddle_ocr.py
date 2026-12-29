"""PaddleOCR adapter (primary OCR engine for scanned laboratory reports)."""

from __future__ import annotations

import importlib.util
from typing import Any

import numpy as np

from modules.lab_reports.ocr.base import OCREngine, OCREngineUnavailableError, OCRLine, OCRResult


class PaddleOCREngine(OCREngine):
    """Lazy-initialized PaddleOCR implementation."""

    name = "paddleocr"

    def __init__(self, *, languages: list[str] | None = None) -> None:
        self._lang = (languages or ["en"])[0]
        self._client: Any | None = None

    def is_available(self) -> bool:
        return (
            importlib.util.find_spec("paddleocr") is not None
            and importlib.util.find_spec("paddle") is not None
        )

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        if not self.is_available():
            raise OCREngineUnavailableError(
                "PaddleOCR is not installed. Install optional dependencies via "
                "`pip install -r requirements-ml.txt`."
            )
        from paddleocr import PaddleOCR

        self._client = PaddleOCR(use_angle_cls=True, lang=self._lang, show_log=False)
        return self._client

    def extract_text(self, page_images: list[np.ndarray]) -> OCRResult:
        client = self._get_client()
        lines: list[OCRLine] = []

        for page_img in page_images:
            raw_result = client.ocr(page_img, cls=True)
            if not raw_result:
                continue
            for page_block in raw_result:
                if not page_block:
                    continue
                # Sort top-to-bottom then left-to-right by bounding-box origin.
                sorted_items = sorted(
                    page_block,
                    key=lambda entry: (round(entry[0][0][1] / 12), entry[0][0][0]),
                )
                for item in sorted_items:
                    text_part, conf = item[1]
                    cleaned = str(text_part).strip()
                    if cleaned:
                        lines.append(OCRLine(text=cleaned, confidence=round(float(conf), 4)))

        return OCRResult(
            engine_name=self.name,
            full_text="\n".join(line.text for line in lines),
            lines=lines,
        )
