"""Independent Chest X-ray inference service (DenseNet121 + Grad-CAM)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from modules.xray.explainability.gradcam import encode_rgb_to_base64_png, generate_gradcam
from modules.xray.models.densenet import (
    is_torch_available,
    load_trained_densenet121,
)
from modules.xray.preprocessing.image_processor import (
    PreprocessedRadiograph,
    load_and_preprocess_xray,
)


@dataclass(frozen=True)
class XrayPredictionItem:
    label: str
    probability: float
    above_threshold: bool
    threshold: float


@dataclass(frozen=True)
class XrayGradCAMItem:
    target_label: str
    overlay_png_base64: str
    heatmap_png_base64: str


@dataclass(frozen=True)
class XrayInferenceResult:
    status: str  # "completed" | "model_not_configured"
    message: str
    preprocessed: PreprocessedRadiograph
    model_configured: bool
    predictions: list[XrayPredictionItem] = field(default_factory=list)
    gradcam: XrayGradCAMItem | None = None
    setup_instructions: list[str] = field(default_factory=list)


class XrayPredictor:
    """Stateless inference wrapper that strictly avoids fabricating predictions."""

    def __init__(
        self,
        checkpoint_path: Path | None,
        *,
        image_size: int = 224,
        min_dimension: int = 64,
        max_dimension: int = 4096,
        device: str = "auto",
        default_threshold: float = 0.5,
    ) -> None:
        self._checkpoint_path = checkpoint_path
        self._image_size = image_size
        self._min_dimension = min_dimension
        self._max_dimension = max_dimension
        self._device_preference = device
        self._default_threshold = default_threshold

        self._model = None
        self._class_names: list[str] = []
        self._thresholds: list[float] = []
        self._device: str = "cpu"

    def _missing_requirements(self) -> list[str]:
        missing: list[str] = []
        if not is_torch_available():
            missing.append(
                "PyTorch/Torchvision not installed (`pip install -r requirements-ml.txt`)."
            )
        if self._checkpoint_path is None:
            missing.append(
                "Set `XRAY_MODEL_CHECKPOINT_PATH` in `.env` pointing to a trained "
                "DenseNet121 checkpoint."
            )
        elif not self._checkpoint_path.exists():
            missing.append(f"Checkpoint file not found at '{self._checkpoint_path}'.")
        return missing

    def status_snapshot(self) -> tuple[str, dict[str, bool], list[str]]:
        """Report readiness without triggering heavy model loads."""
        missing = self._missing_requirements()
        capabilities = {
            "image_validation_and_preprocessing": True,
            "torch_installed": is_torch_available(),
            "checkpoint_configured": (
                self._checkpoint_path is not None and self._checkpoint_path.exists()
            ),
            "gradcam_ready": not missing,
        }
        status = "ready" if not missing else "not_configured"
        return status, capabilities, missing

    def _ensure_loaded(self) -> None:
        if self._model is not None:
            return
        assert self._checkpoint_path is not None
        self._model, self._class_names, self._thresholds, self._device = load_trained_densenet121(
            self._checkpoint_path,
            device=self._device_preference,
        )

    def analyze(self, raw_bytes: bytes) -> XrayInferenceResult:
        """Validate/preprocess an X-ray and run inference only if weights are configured."""
        preprocessed = load_and_preprocess_xray(
            raw_bytes,
            target_size=self._image_size,
            min_dimension=self._min_dimension,
            max_dimension=self._max_dimension,
        )

        missing = self._missing_requirements()
        if missing:
            return XrayInferenceResult(
                status="model_not_configured",
                message=(
                    "Radiograph validated and preprocessed successfully, but no trained "
                    "DenseNet121 checkpoint is configured. MediSense AI does not display "
                    "fabricated predictions."
                ),
                preprocessed=preprocessed,
                model_configured=False,
                setup_instructions=[
                    "1. Install ML dependencies: pip install -r requirements-ml.txt",
                    "2. Train or place a verified DenseNet121 checkpoint in models/",
                    "3. Set XRAY_MODEL_CHECKPOINT_PATH=models/<checkpoint>.pt in .env",
                    "4. Restart the FastAPI backend server.",
                ]
                + [f"Prerequisite: {item}" for item in missing],
            )

        self._ensure_loaded()
        import torch

        tensor = torch.from_numpy(preprocessed.normalized_chw).unsqueeze(0).to(self._device)
        with torch.no_grad():
            logits = self._model(tensor)
            probabilities = torch.sigmoid(logits).squeeze(0).cpu().tolist()

        predictions = [
            XrayPredictionItem(
                label=label,
                probability=round(float(prob), 6),
                above_threshold=float(prob) >= threshold,
                threshold=round(float(threshold), 4),
            )
            for label, prob, threshold in zip(
                self._class_names, probabilities, self._thresholds, strict=True
            )
        ]
        predictions.sort(key=lambda item: item.probability, reverse=True)

        top_label = predictions[0].label
        top_index = self._class_names.index(top_label)
        cam_out = generate_gradcam(
            self._model,
            tensor,
            preprocessed.original_rgb,
            top_index,
        )

        return XrayInferenceResult(
            status="completed",
            message=(
                "DenseNet121 multi-label inference and Grad-CAM explanation completed. "
                "Interpret outputs cautiously and consult a qualified clinician."
            ),
            preprocessed=preprocessed,
            model_configured=True,
            predictions=predictions,
            gradcam=XrayGradCAMItem(
                target_label=top_label,
                overlay_png_base64=encode_rgb_to_base64_png(cam_out.overlay_rgb),
                heatmap_png_base64=encode_rgb_to_base64_png(cam_out.heatmap_rgb),
            ),
        )
