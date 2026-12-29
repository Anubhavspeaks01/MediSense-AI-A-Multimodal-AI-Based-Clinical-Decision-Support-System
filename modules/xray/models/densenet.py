"""DenseNet121 transfer-learning architecture and checkpoint utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any

# Standard 14 thoracic pathology labels from NIH ChestX-ray14 (Wang et al., 2017).
DEFAULT_CHESTXRAY14_LABELS: tuple[str, ...] = (
    "Atelectasis",
    "Cardiomegaly",
    "Effusion",
    "Infiltration",
    "Mass",
    "Nodule",
    "Pneumonia",
    "Pneumothorax",
    "Consolidation",
    "Edema",
    "Emphysema",
    "Fibrosis",
    "Pleural_Thickening",
    "Hernia",
)


class XrayDependencyError(RuntimeError):
    """Raised when optional PyTorch / Torchvision dependencies are missing."""


class ModelCheckpointNotFoundError(FileNotFoundError):
    """Raised when no trained checkpoint file is configured or found."""


def is_torch_available() -> bool:
    """Return True if both torch and torchvision can be imported."""
    try:
        import torch  # noqa: F401
        import torchvision  # noqa: F401

        return True
    except ImportError:
        return False


def resolve_device(preferred: str = "auto") -> str:
    """Select an available PyTorch compute device."""
    import torch

    if preferred != "auto":
        return preferred
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def build_densenet121(
    num_classes: int = len(DEFAULT_CHESTXRAY14_LABELS),
    *,
    pretrained: bool = True,
    freeze_backbone: bool = False,
    dropout: float = 0.2,
) -> Any:
    """Construct a DenseNet121 model configured for multi-label logit output.

    Uses sigmoid activation at inference/evaluation time and ``BCEWithLogitsLoss``
    during training for numerical stability.
    """
    if not is_torch_available():
        raise XrayDependencyError(
            "PyTorch and Torchvision are required for DenseNet121. "
            "Install optional ML dependencies via `pip install -r requirements-ml.txt`."
        )

    import torch.nn as nn
    from torchvision.models import DenseNet121_Weights, densenet121

    weights = DenseNet121_Weights.DEFAULT if pretrained else None
    model = densenet121(weights=weights)

    if freeze_backbone:
        for param in model.features.parameters():
            param.requires_grad = False

    in_features = model.classifier.in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=dropout),
        nn.Linear(in_features, num_classes),
    )
    return model


def save_checkpoint(
    path: Path,
    model: Any,
    class_names: list[str] | tuple[str, ...],
    *,
    thresholds: list[float] | None = None,
    epoch: int | None = None,
    best_val_auc: float | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Persist model weights and class metadata into a portable checkpoint file."""
    import torch

    path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "architecture": "densenet121",
        "state_dict": model.state_dict(),
        "class_names": list(class_names),
        "thresholds": thresholds,
        "epoch": epoch,
        "best_val_auc": best_val_auc,
        "metadata": metadata or {},
    }
    torch.save(payload, path)


def load_trained_densenet121(
    checkpoint_path: Path,
    *,
    device: str = "auto",
) -> tuple[Any, list[str], list[float], str]:
    """Load a trained DenseNet121 checkpoint with strict class metadata extraction."""
    if not is_torch_available():
        raise XrayDependencyError(
            "PyTorch and Torchvision are required to load the X-ray model checkpoint."
        )
    if not checkpoint_path.exists():
        raise ModelCheckpointNotFoundError(
            f"Configured X-ray checkpoint not found at '{checkpoint_path}'."
        )

    import torch

    resolved_device = resolve_device(device)
    checkpoint = torch.load(checkpoint_path, map_location=resolved_device, weights_only=True)

    if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
        state_dict = checkpoint["state_dict"]
        class_names = list(checkpoint.get("class_names") or DEFAULT_CHESTXRAY14_LABELS)
        raw_thresholds = checkpoint.get("thresholds")
    else:
        raise ValueError(
            "Invalid checkpoint structure. Expected a dict containing 'state_dict' and "
            "'class_names' saved by `save_checkpoint`."
        )

    thresholds = (
        [float(t) for t in raw_thresholds]
        if raw_thresholds and len(raw_thresholds) == len(class_names)
        else [0.5] * len(class_names)
    )

    model = build_densenet121(num_classes=len(class_names), pretrained=False)
    model.load_state_dict(state_dict)
    model.to(resolved_device)
    model.eval()
    return model, class_names, thresholds, resolved_device
