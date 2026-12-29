"""Shared backend utilities for safe file handling and validation."""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path

from fastapi import UploadFile

from backend.app.core.exceptions import (
    FileValidationError,
    PayloadTooLargeError,
    UnsupportedMediaError,
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
PDF_MAGIC = b"%PDF-"

IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg"})
LAB_EXTENSIONS = frozenset({".pdf", ".png", ".jpg", ".jpeg"})

ALLOWED_IMAGE_MIMES = frozenset({"image/png", "image/jpeg", "image/jpg"})
ALLOWED_LAB_MIMES = ALLOWED_IMAGE_MIMES | frozenset({"application/pdf"})


def detect_file_kind(header: bytes) -> str | None:
    """Detect supported file format from magic bytes."""
    if header.startswith(PNG_MAGIC):
        return "png"
    if header.startswith(JPEG_MAGIC):
        return "jpeg"
    if header.startswith(PDF_MAGIC):
        return "pdf"
    return None


async def read_and_validate_upload(
    upload: UploadFile,
    *,
    max_bytes: int,
    allowed_extensions: frozenset[str],
    allowed_mimes: frozenset[str],
    allow_pdf: bool = False,
) -> tuple[bytes, str]:
    """Read an uploaded file with strict extension, MIME, size, and magic-byte checks.

    Returns a tuple of ``(raw_bytes, detected_kind)`` where ``detected_kind`` is
    one of ``"png"``, ``"jpeg"``, or ``"pdf"``.
    """
    filename = Path(upload.filename or "").name
    if not filename:
        raise FileValidationError("Uploaded file must include a filename.")

    ext = Path(filename).suffix.lower()
    if ext not in allowed_extensions:
        raise UnsupportedMediaError(
            f"Unsupported file extension '{ext or '(none)'}'. "
            f"Allowed: {', '.join(sorted(allowed_extensions))}.",
            details={"allowed_extensions": sorted(allowed_extensions)},
        )

    content_type = (upload.content_type or "").lower().split(";")[0].strip()
    if (
        content_type
        and content_type not in allowed_mimes
        and content_type != "application/octet-stream"
    ):
        raise UnsupportedMediaError(
            f"Unsupported MIME type '{content_type}'.",
            details={"allowed_mime_types": sorted(allowed_mimes)},
        )

    # Read up to max_bytes + 1 so oversized payloads fail without unbounded buffering.
    raw = await upload.read(max_bytes + 1)
    if not raw:
        raise FileValidationError("Uploaded file is empty.")
    if len(raw) > max_bytes:
        max_mb = max_bytes / (1024 * 1024)
        raise PayloadTooLargeError(
            f"Uploaded file exceeds maximum allowed size of {max_mb:.1f} MB.",
            details={"max_bytes": max_bytes},
        )

    kind = detect_file_kind(raw[:16])
    if kind is None:
        raise UnsupportedMediaError(
            "File content does not match a valid PNG, JPEG, or PDF signature."
        )
    if kind == "pdf" and not allow_pdf:
        raise UnsupportedMediaError(
            "PDF files are not supported on this endpoint; upload PNG or JPEG."
        )

    return raw, kind


@contextmanager
def temporary_file(content: bytes, suffix: str) -> Iterator[Path]:
    """Write bytes to a restricted temporary file and guarantee cleanup on exit."""
    fd, raw_path = tempfile.mkstemp(prefix="medisense_", suffix=suffix)
    path = Path(raw_path)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(content)
        yield path
    finally:
        with suppress(OSError):
            path.unlink(missing_ok=True)
