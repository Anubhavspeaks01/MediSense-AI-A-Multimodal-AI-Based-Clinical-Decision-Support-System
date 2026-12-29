"""Abstract OCR engine interface enabling interchangeable engine benchmarking."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class OCRLine:
    """Single recognized line of text with optional confidence score."""

    text: str
    confidence: float | None = None


@dataclass(frozen=True)
class OCRResult:
    """Normalized output returned by any OCR engine implementation."""

    engine_name: str
    full_text: str
    lines: list[OCRLine] = field(default_factory=list)


class OCREngineUnavailableError(RuntimeError):
    """Raised when an OCR backend is not installed in the current environment."""


class OCREngine(ABC):
    """Interface implemented by PaddleOCR and EasyOCR adapters."""

    name: str

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if underlying OCR dependencies can be imported."""

    @abstractmethod
    def extract_text(self, page_images: list[np.ndarray]) -> OCRResult:
        """Extract ordered lines of text from one or more RGB page images."""
