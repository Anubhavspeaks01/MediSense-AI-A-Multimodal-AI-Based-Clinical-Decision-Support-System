"""Shared Pydantic response envelopes and safety metadata."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

MEDICAL_DISCLAIMER = (
    "MediSense AI is an academic research prototype developed for educational purposes only. "
    "It is NOT a certified medical device and must NOT be used for clinical diagnosis, treatment, "
    "or emergency decision-making. Always consult a qualified healthcare professional."
)


class ErrorDetail(BaseModel):
    """Structured error body returned by all exception handlers."""

    code: str = Field(..., description="Stable machine-readable error code.")
    message: str = Field(..., description="Human-readable explanation safe for clients.")
    details: dict[str, Any] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    """Top-level error response envelope."""

    error: ErrorDetail
    request_id: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class HealthResponse(BaseModel):
    """Liveness check response."""

    status: str = "ok"
    app_name: str
    version: str
    environment: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
