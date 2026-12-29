"""PDF and scanned image loader for laboratory reports using PyMuPDF and Pillow."""

from __future__ import annotations

import io
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, UnidentifiedImageError


class DocumentLoadError(ValueError):
    """Raised when a PDF or image lab report cannot be decoded or exceeds page limits."""


@dataclass(frozen=True)
class LoadedLabDocument:
    """Normalized representation of an uploaded laboratory report."""

    document_format: str  # "pdf" | "png" | "jpeg"
    page_count: int
    embedded_text: str
    page_images: list[np.ndarray] = field(default_factory=list)  # RGB uint8 arrays


def load_lab_document(
    raw_bytes: bytes,
    detected_kind: str,
    *,
    max_pages: int = 20,
    render_dpi: int = 200,
    render_pdf_pages: bool = True,
) -> LoadedLabDocument:
    """Load a PDF (extracting embedded text + optional rasterization) or JPG/PNG image."""
    if not raw_bytes:
        raise DocumentLoadError("Uploaded document is empty.")

    if detected_kind == "pdf":
        return _load_pdf(
            raw_bytes,
            max_pages=max_pages,
            render_dpi=render_dpi,
            render_pdf_pages=render_pdf_pages,
        )

    if detected_kind in {"png", "jpeg"}:
        return _load_image(raw_bytes, detected_kind)

    raise DocumentLoadError(f"Unsupported laboratory report format: '{detected_kind}'.")


def _load_pdf(
    raw_bytes: bytes,
    *,
    max_pages: int,
    render_dpi: int,
    render_pdf_pages: bool,
) -> LoadedLabDocument:
    import fitz  # PyMuPDF

    try:
        doc = fitz.open(stream=raw_bytes, filetype="pdf")
    except Exception as exc:
        raise DocumentLoadError("Uploaded file is not a valid readable PDF document.") from exc

    try:
        page_count = doc.page_count
        if page_count == 0:
            raise DocumentLoadError("PDF document contains no pages.")
        if page_count > max_pages:
            raise DocumentLoadError(
                f"PDF contains {page_count} pages, exceeding the limit of {max_pages} pages."
            )

        texts: list[str] = []
        images: list[np.ndarray] = []

        for page in doc:
            page_text = page.get_text("text", sort=True) or ""
            if page_text.strip():
                texts.append(page_text.strip())

            if render_pdf_pages:
                pix = page.get_pixmap(dpi=render_dpi, alpha=False)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                images.append(np.asarray(img, dtype=np.uint8))

        return LoadedLabDocument(
            document_format="pdf",
            page_count=page_count,
            embedded_text="\n\n".join(texts).strip(),
            page_images=images,
        )
    finally:
        doc.close()


def _load_image(raw_bytes: bytes, detected_kind: str) -> LoadedLabDocument:
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            rgb = img.convert("RGB")
            array = np.asarray(rgb, dtype=np.uint8)
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise DocumentLoadError("Uploaded image could not be decoded.") from exc

    return LoadedLabDocument(
        document_format=detected_kind,
        page_count=1,
        embedded_text="",
        page_images=[array],
    )
