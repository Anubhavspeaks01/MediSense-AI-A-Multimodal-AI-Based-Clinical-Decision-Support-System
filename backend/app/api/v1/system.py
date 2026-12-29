"""System status and module readiness inspection endpoint."""

from __future__ import annotations

import platform

from fastapi import APIRouter, Depends

from backend.app.schemas.common import MEDICAL_DISCLAIMER
from backend.app.schemas.system import SystemStatusResponse, UploadLimits
from backend.app.services.container import ServiceContainer, get_container

router = APIRouter(prefix="/system", tags=["System"])


@router.get(
    "/status",
    response_model=SystemStatusResponse,
    summary="Inspect readiness of all AI modules",
)
async def system_status(
    container: ServiceContainer = Depends(get_container),
) -> SystemStatusResponse:
    """Report actual availability of dependencies, weights, indices, and limits."""
    s = container.settings
    return SystemStatusResponse(
        app_name=s.app_name,
        version=s.app_version,
        environment=s.app_env,
        python_version=platform.python_version(),
        upload_limits=UploadLimits(
            max_upload_size_mb=s.max_upload_size_mb,
            max_image_dimension=s.max_image_dimension,
            min_image_dimension=s.min_image_dimension,
            max_pdf_pages=s.max_pdf_pages,
        ),
        modules={
            "xray": container.xray.get_status(),
            "laboratory": container.laboratory.get_status(),
            "chatbot": container.chatbot.get_status(),
        },
        disclaimer=MEDICAL_DISCLAIMER,
    )
