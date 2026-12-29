"""Thin service wrapper exposing Module 1 (Chest X-ray) to FastAPI routers."""

from __future__ import annotations

from modules.xray.inference.predictor import XrayPredictor
from modules.xray.preprocessing.image_processor import InvalidRadiographError

from backend.app.core.config import Settings
from backend.app.core.exceptions import FileValidationError
from backend.app.schemas.common import MEDICAL_DISCLAIMER
from backend.app.schemas.system import ModuleStatus
from backend.app.schemas.xray import (
    ClassPrediction,
    GradCAMArtifact,
    ImageMetadata,
    XrayAnalysisResponse,
)


class XrayService:
    """Dependency-injected service managing the Chest X-ray predictor."""

    def __init__(self, settings: Settings) -> None:
        self._predictor = XrayPredictor(
            settings.xray_checkpoint_path,
            image_size=settings.xray_image_size,
            min_dimension=settings.min_image_dimension,
            max_dimension=settings.max_image_dimension,
            device=settings.xray_device,
            default_threshold=settings.xray_default_threshold,
        )

    def get_status(self) -> ModuleStatus:
        status, capabilities, missing = self._predictor.status_snapshot()
        summary = (
            "DenseNet121 checkpoint and Grad-CAM are configured and ready for inference."
            if status == "ready"
            else (
                "Image validation and preprocessing ready; "
                "trained DenseNet121 checkpoint not configured."
            )
        )
        return ModuleStatus(
            name="Chest X-ray Analysis",
            status=status,  # type: ignore[arg-type]
            summary=summary,
            capabilities=capabilities,
            missing_requirements=missing,
        )

    def analyze_image(self, raw_bytes: bytes) -> XrayAnalysisResponse:
        try:
            result = self._predictor.analyze(raw_bytes)
        except InvalidRadiographError as exc:
            raise FileValidationError(str(exc)) from exc

        prep = result.preprocessed
        gradcam = (
            GradCAMArtifact(
                target_label=result.gradcam.target_label,
                overlay_png_base64=result.gradcam.overlay_png_base64,
                heatmap_png_base64=result.gradcam.heatmap_png_base64,
            )
            if result.gradcam is not None
            else None
        )
        return XrayAnalysisResponse(
            status=result.status,  # type: ignore[arg-type]
            message=result.message,
            image_metadata=ImageMetadata(
                format=prep.source_format,
                width=prep.source_width,
                height=prep.source_height,
                color_mode=prep.source_mode,
                resized_to=prep.target_size,
            ),
            model_configured=result.model_configured,
            predictions=[
                ClassPrediction(
                    label=item.label,
                    probability=item.probability,
                    above_threshold=item.above_threshold,
                    threshold=item.threshold,
                )
                for item in result.predictions
            ],
            gradcam=gradcam,
            setup_instructions=result.setup_instructions,
            disclaimer=MEDICAL_DISCLAIMER,
        )
