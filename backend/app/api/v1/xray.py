"""Chest X-ray analysis REST API router."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile

from backend.app.schemas.xray import XrayAnalysisResponse
from backend.app.services.container import ServiceContainer, get_container
from backend.app.utils.file_validation import (
    ALLOWED_IMAGE_MIMES,
    IMAGE_EXTENSIONS,
    read_and_validate_upload,
)

router = APIRouter(prefix="/xray", tags=["Chest X-ray Analysis"])


@router.post(
    "/analyze",
    response_model=XrayAnalysisResponse,
    summary="Analyze a chest radiograph with DenseNet121 + Grad-CAM",
)
async def analyze_xray(
    file: UploadFile = File(..., description="Chest radiograph image (PNG or JPEG)."),
    container: ServiceContainer = Depends(get_container),
) -> XrayAnalysisResponse:
    """Validate an uploaded radiograph and invoke the X-ray inference service."""
    raw_bytes, _kind = await read_and_validate_upload(
        file,
        max_bytes=container.settings.max_upload_bytes,
        allowed_extensions=IMAGE_EXTENSIONS,
        allowed_mimes=ALLOWED_IMAGE_MIMES,
        allow_pdf=False,
    )
    return container.xray.analyze_image(raw_bytes)
