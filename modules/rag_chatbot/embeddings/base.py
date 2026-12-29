"""Abstract embedding provider interface for multilingual dense retrieval."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class EmbeddingUnavailableError(RuntimeError):
    """Raised when embedding model dependencies are not installed."""


class EmbeddingProvider(ABC):
    """Produces L2-normalized float32 embeddings for queries and documents."""

    model_name: str

    @abstractmethod
    def is_available(self) -> bool:
        """Return True when underlying embedding library is installed."""

    @abstractmethod
    def embed_texts(self, texts: list[str]) -> np.ndarray:
        """Return a 2D float32 array of shape ``(len(texts), dim)``."""
