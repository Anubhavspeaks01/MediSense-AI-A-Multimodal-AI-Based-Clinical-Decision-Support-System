"""Laboratory report intelligence REST API router."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, File, Form, UploadFile

from backend.app.schemas.laboratory import LabAnalysisResponse
from backend.app.services.container import ServiceContainer, get_container
from backend.app.utils.file_validation import (
    ALLOWED_LAB_MIMES,
    LAB_EXTENSIONS,
    read_and_validate_upload,
)

router = APIRouter(prefix="/laboratory", tags=["Laboratory Report Intelligence"])


@router.post(
    "/analyze",
    response_model=LabAnalysisResponse,
    summary="Extract structured clinical parameters from a PDF or scanned lab report",
)
async def analyze_laboratory_report(
    file: UploadFile = File(..., description="Laboratory report (PDF, PNG, or JPEG)."),
    ocr_engine: Literal["auto", "paddleocr", "easyocr", "pymupdf_only"] | None = Form(
        default=None,
        description="Optional OCR engine override for benchmarking.",
    ),
    container: ServiceContainer = Depends(get_container),
) -> LabAnalysisResponse:
    """Validate an uploaded lab report and delegate extraction to LaboratoryService."""
    raw_bytes, kind = await read_and_validate_upload(
        file,
        max_bytes=container.settings.max_upload_bytes,
        allowed_extensions=LAB_EXTENSIONS,
        allowed_mimes=ALLOWED_LAB_MIMES,
        allow_pdf=True,
    )
    return container.laboratory.analyze_document(
        raw_bytes,
        kind,
        ocr_engine_override=ocr_engine,
    )
