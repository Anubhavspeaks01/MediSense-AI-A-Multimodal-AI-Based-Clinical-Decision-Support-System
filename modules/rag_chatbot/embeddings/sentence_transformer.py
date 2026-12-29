"""Sentence Transformers / BGE multilingual embedding adapter."""

from __future__ import annotations

import importlib.util
from typing import Any

import numpy as np

from modules.rag_chatbot.embeddings.base import EmbeddingProvider, EmbeddingUnavailableError


class SentenceTransformerEmbeddings(EmbeddingProvider):
    """Lazy-loaded dense encoder supporting BGE-M3 and multilingual SBERT models."""

    def __init__(self, model_name: str = "BAAI/bge-m3") -> None:
        self.model_name = model_name
        self._model: Any | None = None

    def is_available(self) -> bool:
        return importlib.util.find_spec("sentence_transformers") is not None

    def _get_model(self) -> Any:
        if self._model is not None:
            return self._model
        if not self.is_available():
            raise EmbeddingUnavailableError(
                "sentence-transformers is not installed. Install optional dependencies via "
                "`pip install -r requirements-ml.txt`."
            )
        from sentence_transformers import SentenceTransformer

        self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 0), dtype=np.float32)
        model = self._get_model()
        vectors = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
        return np.asarray(vectors, dtype=np.float32)
