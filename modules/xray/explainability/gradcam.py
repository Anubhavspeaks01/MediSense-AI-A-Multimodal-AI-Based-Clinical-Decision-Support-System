"""Grad-CAM explainability module for DenseNet121 chest X-ray predictions."""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from typing import Any

import numpy as np
from PIL import Image


@dataclass(frozen=True)
class GradCAMOutput:
    """Computed Grad-CAM heatmap and blended RGB overlay."""

    target_index: int
    heatmap_uint8: np.ndarray  # H x W float normalized mapped to 0..255
    heatmap_rgb: np.ndarray  # H x W x 3 uint8
    overlay_rgb: np.ndarray  # H x W x 3 uint8


def _colorize_heatmap(normalized_cam: np.ndarray) -> np.ndarray:
    """Map a normalized [0, 1] 2D array to an RGB jet-like heatmap."""
    cam_uint8 = np.clip(normalized_cam * 255.0, 0, 255).astype(np.uint8)
    try:
        import cv2

        bgr = cv2.applyColorMap(cam_uint8, cv2.COLORMAP_JET)
        return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    except ImportError:
        # Lightweight pure-NumPy fallback colormap (blue -> cyan -> yellow -> red)
        t = normalized_cam.astype(np.float32)
        r = np.clip(1.5 - np.abs(4.0 * t - 3.0), 0.0, 1.0)
        g = np.clip(1.5 - np.abs(4.0 * t - 2.0), 0.0, 1.0)
        b = np.clip(1.5 - np.abs(4.0 * t - 1.0), 0.0, 1.0)
        return (np.stack([r, g, b], axis=-1) * 255.0).astype(np.uint8)


def create_overlay_from_cam(
    cam_2d: np.ndarray,
    original_rgb: np.ndarray,
    *,
    alpha: float = 0.4,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Resize a 2D activation map to match the display image and blend an overlay."""
    height, width = original_rgb.shape[:2]
    cam = np.maximum(cam_2d.astype(np.float32), 0.0)
    cam_max = float(cam.max())
    cam_norm = cam / cam_max if cam_max > 1e-8 else np.zeros_like(cam, dtype=np.float32)

    cam_img = Image.fromarray((np.clip(cam_norm, 0.0, 1.0) * 255.0).astype(np.uint8))
    cam_resized = np.asarray(cam_img.resize((width, height), Image.Resampling.BILINEAR)) / 255.0

    heatmap_rgb = _colorize_heatmap(cam_resized)
    blended = (1.0 - alpha) * original_rgb.astype(np.float32) + alpha * heatmap_rgb.astype(
        np.float32
    )
    overlay_rgb = np.clip(blended, 0, 255).astype(np.uint8)
    heatmap_uint8 = np.clip(cam_resized * 255.0, 0, 255).astype(np.uint8)
    return heatmap_uint8, heatmap_rgb, overlay_rgb


def encode_rgb_to_base64_png(rgb_image: np.ndarray) -> str:
    """Encode an HxWx3 uint8 RGB NumPy array as a base64 PNG string."""
    buffer = io.BytesIO()
    Image.fromarray(rgb_image).save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def generate_gradcam(
    model: Any,
    input_tensor: Any,
    original_rgb: np.ndarray,
    target_index: int,
    *,
    target_layer: Any | None = None,
    alpha: float = 0.4,
) -> GradCAMOutput:
    """Compute a Grad-CAM visual attribution map for a target class logit.

    Grad-CAM produces an approximate spatial activation map showing image regions
    that contributed positively to the target logit. It is intended for qualitative
    model debugging and interpretability—not clinical localization proof.
    """
    import torch
    import torch.nn.functional as F

    layer = target_layer if target_layer is not None else model.features.norm5
    activations: list[Any] = []
    gradients: list[Any] = []

    def _forward_hook(_module: Any, _inputs: Any, output: Any) -> None:
        activations.append(output.detach())

    def _backward_hook(_module: Any, _grad_input: Any, grad_output: Any) -> None:
        gradients.append(grad_output[0].detach())

    handle_fwd = layer.register_forward_hook(_forward_hook)
    handle_bwd = layer.register_full_backward_hook(_backward_hook)

    try:
        model.zero_grad(set_to_none=True)
        with torch.enable_grad():
            inp = input_tensor.detach().clone().requires_grad_(True)
            logits = model(inp)
            score = logits[0, target_index]
            score.backward()

        if not activations or not gradients:
            raise RuntimeError("Grad-CAM hooks did not capture layer activations or gradients.")

        act = activations[0]  # (1, C, h, w)
        grad = gradients[0]  # (1, C, h, w)
        weights = grad.mean(dim=(2, 3), keepdim=True)
        cam = (weights * act).sum(dim=1, keepdim=True)
        cam = F.relu(cam).squeeze(0).squeeze(0).cpu().numpy()
    finally:
        handle_fwd.remove()
        handle_bwd.remove()

    heatmap_uint8, heatmap_rgb, overlay_rgb = create_overlay_from_cam(
        cam, original_rgb, alpha=alpha
    )
    return GradCAMOutput(
        target_index=target_index,
        heatmap_uint8=heatmap_uint8,
        heatmap_rgb=heatmap_rgb,
        overlay_rgb=overlay_rgb,
    )
