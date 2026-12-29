"""Pydantic schemas for Module 1: Chest X-ray Analysis."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ClassPrediction(BaseModel):
    """Probability score for a single thoracic abnormality label."""

    label: str
    probability: float = Field(..., ge=0.0, le=1.0)
    above_threshold: bool
    threshold: float = Field(..., ge=0.0, le=1.0)


class ImageMetadata(BaseModel):
    """Validated input radiograph metadata."""

    format: str
    width: int
    height: int
    color_mode: str
    resized_to: int


class GradCAMArtifact(BaseModel):
    """Base64-encoded approximate visual explanation artifact."""

    target_label: str
    method: str = "Grad-CAM"
    overlay_png_base64: str
    heatmap_png_base64: str
    note: str = (
        "Grad-CAM provides a coarse, approximate visual attribution of model attention and "
        "is NOT proof of disease location."
    )


class XrayAnalysisResponse(BaseModel):
    """Structured response returned by ``POST /api/v1/xray/analyze``."""

    status: Literal["completed", "model_not_configured"]
    message: str
    image_metadata: ImageMetadata
    architecture: str = "DenseNet121"
    model_configured: bool
    predictions: list[ClassPrediction] = Field(default_factory=list)
    gradcam: GradCAMArtifact | None = None
    setup_instructions: list[str] = Field(default_factory=list)
    disclaimer: str
