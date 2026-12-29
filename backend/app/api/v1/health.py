"""Health check endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.app.schemas.common import HealthResponse
from backend.app.services.container import ServiceContainer, get_container

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Liveness check")
async def health_check(container: ServiceContainer = Depends(get_container)) -> HealthResponse:
    """Return service liveness metadata without probing heavy ML models."""
    s = container.settings
    return HealthResponse(
        status="ok",
        app_name=s.app_name,
        version=s.app_version,
        environment=s.app_env,
    )
