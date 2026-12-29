"""Pydantic schemas for Module 2: Laboratory Report Intelligence."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

AbnormalityStatus = Literal["low", "normal", "high", "indeterminate"]


class LabParameterResult(BaseModel):
    """Structured laboratory test entry preserving original printed values and units."""

    test_name: str
    measured_value: str
    numeric_value: float | None = None
    unit: str | None = None
    reference_range_raw: str | None = None
    reference_low: float | None = None
    reference_high: float | None = None
    status: AbnormalityStatus
    status_explanation: str
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    raw_line: str
    warnings: list[str] = Field(default_factory=list)


class LabSummaryCounts(BaseModel):
    """Aggregate counts across extracted laboratory rows."""

    total: int
    low: int
    normal: int
    high: int
    indeterminate: int


class LabAnalysisResponse(BaseModel):
    """Structured response returned by ``POST /api/v1/laboratory/analyze``."""

    status: Literal["completed", "ocr_not_configured", "no_text_extracted"]
    message: str
    document_format: str
    page_count: int
    extraction_method: str
    ocr_engine_requested: str
    ocr_text: str
    parameters: list[LabParameterResult] = Field(default_factory=list)
    summary: LabSummaryCounts
    warnings: list[str] = Field(default_factory=list)
    setup_instructions: list[str] = Field(default_factory=list)
    disclaimer: str
