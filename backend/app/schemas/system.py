"""Pydantic schemas for system readiness and module capability inspection."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

ModuleAvailability = Literal["ready", "partial", "not_configured"]


class ModuleStatus(BaseModel):
    """Readiness snapshot for one AI module."""

    name: str
    status: ModuleAvailability
    summary: str
    capabilities: dict[str, bool] = Field(default_factory=dict)
    missing_requirements: list[str] = Field(default_factory=list)


class UploadLimits(BaseModel):
    """Active upload validation constraints exposed to the frontend."""

    max_upload_size_mb: int
    max_image_dimension: int
    min_image_dimension: int
    max_pdf_pages: int


class SystemStatusResponse(BaseModel):
    """Aggregated backend readiness, module availability, and privacy controls."""

    app_name: str
    version: str
    environment: str
    python_version: str
    upload_limits: UploadLimits
    privacy_mode: str = "stateless_ephemeral_processing"
    modules: dict[str, ModuleStatus]
    disclaimer: str
