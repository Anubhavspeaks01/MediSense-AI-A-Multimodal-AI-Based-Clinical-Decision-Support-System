"""FAISS vector store wrapper with metadata persistence and NumPy cosine fallback."""

from __future__ import annotations

import importlib.util
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from modules.rag_chatbot.chunking.chunker import DocumentChunk


@dataclass(frozen=True)
class RetrievedChunk:
    """Single chunk returned by semantic similarity search."""

    chunk: DocumentChunk
    similarity_score: float


def is_faiss_available() -> bool:
    """Return True if ``faiss`` can be imported without loading heavy runtime."""
    return importlib.util.find_spec("faiss") is not None


def _l2_normalize(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    safe_norms = np.where(norms > 1e-12, norms, 1.0)
    return (vectors / safe_norms).astype(np.float32)


class VectorIndexStore:
    """Persists normalized dense vectors and chunk metadata for cosine search.

    Uses ``faiss.IndexFlatIP`` when FAISS is installed. For lightweight local tests
    or CPU environments without FAISS, supports loading/searching saved NumPy vectors
    with identical cosine-similarity semantics.
    """

    def __init__(self, index_dir: Path) -> None:
        self.index_dir = index_dir
        self._faiss_index = None
        self._vectors: np.ndarray | None = None
        self._chunks: list[DocumentChunk] = []

    @property
    def is_built(self) -> bool:
        metadata_path = self.index_dir / "metadata.json"
        faiss_path = self.index_dir / "index.faiss"
        npy_path = self.index_dir / "vectors.npy"
        return metadata_path.exists() and (faiss_path.exists() or npy_path.exists())

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def build_and_save(self, chunks: list[DocumentChunk], vectors: np.ndarray) -> None:
        """Build and persist normalized index plus JSON chunk metadata."""
        if len(chunks) != vectors.shape[0]:
            raise ValueError("Number of chunks must match number of embedding rows.")
        if vectors.ndim != 2 or vectors.shape[0] == 0:
            raise ValueError("Embeddings array must be non-empty and 2-dimensional.")

        normed = _l2_normalize(vectors)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self._chunks = list(chunks)
        self._vectors = normed

        if is_faiss_available():
            import faiss

            index = faiss.IndexFlatIP(normed.shape[1])
            index.add(normed)
            faiss.write_index(index, str(self.index_dir / "index.faiss"))
            self._faiss_index = index
        else:
            np.save(self.index_dir / "vectors.npy", normed)

        metadata_payload = [asdict(chunk) for chunk in chunks]
        (self.index_dir / "metadata.json").write_text(
            json.dumps(metadata_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load(self) -> None:
        """Load persisted index and chunk metadata from disk."""
        metadata_path = self.index_dir / "metadata.json"
        if not metadata_path.exists():
            raise FileNotFoundError(f"RAG metadata not found at '{metadata_path}'.")

        raw_meta = json.loads(metadata_path.read_text(encoding="utf-8"))
        self._chunks = [DocumentChunk(**item) for item in raw_meta]

        faiss_path = self.index_dir / "index.faiss"
        npy_path = self.index_dir / "vectors.npy"
        if faiss_path.exists() and is_faiss_available():
            import faiss

            self._faiss_index = faiss.read_index(str(faiss_path))
            self._vectors = None
        elif npy_path.exists():
            self._vectors = np.load(npy_path).astype(np.float32)
            self._faiss_index = None
        else:
            raise FileNotFoundError(f"No compatible vector index found inside '{self.index_dir}'.")

    def search(
        self,
        query_vector: np.ndarray,
        *,
        top_k: int = 4,
        min_score: float = 0.0,
        language_filter: str | None = None,
    ) -> list[RetrievedChunk]:
        """Return top-k chunks ordered by descending cosine similarity."""
        if not self._chunks:
            return []

        q = query_vector.reshape(1, -1).astype(np.float32)
        q_norm = _l2_normalize(q)
        search_k = min(len(self._chunks), max(top_k * 3, top_k))

        if self._faiss_index is not None:
            scores_arr, indices_arr = self._faiss_index.search(q_norm, search_k)
            pairs = [
                (float(score), int(idx))
                for score, idx in zip(scores_arr[0], indices_arr[0], strict=True)
                if idx >= 0
            ]
        elif self._vectors is not None:
            scores = (self._vectors @ q_norm[0]).astype(float)
            ranked = np.argsort(-scores)[:search_k]
            pairs = [(float(scores[int(idx)]), int(idx)) for idx in ranked]
        else:
            return []

        results: list[RetrievedChunk] = []
        for score, idx in pairs:
            if score < min_score:
                continue
            chunk = self._chunks[idx]
            if language_filter and chunk.language.lower() != language_filter.lower():
                continue
            clipped = max(0.0, min(1.0, score))
            results.append(RetrievedChunk(chunk=chunk, similarity_score=round(clipped, 6)))
            if len(results) >= top_k:
                break

        return results
