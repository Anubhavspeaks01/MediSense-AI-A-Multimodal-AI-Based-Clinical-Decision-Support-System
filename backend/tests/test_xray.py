"""Unit tests for Module 1: Chest X-ray preprocessing, Grad-CAM, splits, and metrics."""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
import pytest
from modules.xray.evaluation.metrics import compute_multilabel_metrics
from modules.xray.explainability.gradcam import create_overlay_from_cam, encode_rgb_to_base64_png
from modules.xray.preprocessing.image_processor import (
    InvalidRadiographError,
    load_and_preprocess_xray,
)
from modules.xray.training.dataset import (
    RadiographRecord,
    compute_pos_weights,
    patient_level_split,
)
from PIL import Image


def _make_image_bytes(
    size: tuple[int, int] = (256, 256), mode: str = "L", fmt: str = "PNG"
) -> bytes:
    arr = np.linspace(0, 255, size[0] * size[1], dtype=np.uint8).reshape(size[1], size[0])
    if mode == "RGB":
        arr = np.stack([arr, arr, arr], axis=-1)
    img = Image.fromarray(arr, mode=mode)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def test_preprocess_grayscale_png_to_rgb_chw() -> None:
    raw = _make_image_bytes(size=(300, 240), mode="L", fmt="PNG")
    result = load_and_preprocess_xray(raw, target_size=224)

    assert result.source_format == "PNG"
    assert result.source_width == 300
    assert result.source_height == 240
    assert result.source_mode == "L"
    assert result.original_rgb.shape == (224, 224, 3)
    assert result.normalized_chw.shape == (3, 224, 224)
    assert result.normalized_chw.dtype == np.float32


def test_preprocess_jpeg_rgb() -> None:
    raw = _make_image_bytes(size=(128, 128), mode="RGB", fmt="JPEG")
    result = load_and_preprocess_xray(raw, target_size=128)
    assert result.source_format == "JPEG"
    assert result.normalized_chw.shape == (3, 128, 128)


def test_preprocess_rejects_too_small_image() -> None:
    raw = _make_image_bytes(size=(32, 32), mode="L", fmt="PNG")
    with pytest.raises(InvalidRadiographError, match="smaller than"):
        load_and_preprocess_xray(raw, min_dimension=64)


def test_preprocess_rejects_corrupt_bytes() -> None:
    with pytest.raises(InvalidRadiographError):
        load_and_preprocess_xray(b"not-an-image-at-all")


def test_gradcam_overlay_and_encoding() -> None:
    cam = np.array([[0.0, 0.2], [0.6, 1.0]], dtype=np.float32)
    original = np.full((64, 64, 3), 120, dtype=np.uint8)
    heat_u8, heat_rgb, overlay = create_overlay_from_cam(cam, original, alpha=0.4)

    assert heat_u8.shape == (64, 64)
    assert heat_rgb.shape == (64, 64, 3)
    assert overlay.shape == (64, 64, 3)
    encoded = encode_rgb_to_base64_png(overlay)
    assert len(encoded) > 50


def test_patient_level_split_prevents_leakage() -> None:
    records = [
        RadiographRecord(
            Path(f"img_{i}.png"),
            patient_id=f"P{i % 10}",
            labels=np.array([i % 2, 0], dtype=np.float32),
        )
        for i in range(40)
    ]
    train, val, test = patient_level_split(records, val_size=0.2, test_size=0.2, random_state=42)

    train_p = {r.patient_id for r in train}
    val_p = {r.patient_id for r in val}
    test_p = {r.patient_id for r in test}

    assert train_p.isdisjoint(val_p)
    assert train_p.isdisjoint(test_p)
    assert val_p.isdisjoint(test_p)
    assert len(train) + len(val) + len(test) == len(records)


def test_compute_pos_weights_handles_zero_positive_class() -> None:
    records = [
        RadiographRecord(Path("a.png"), "P1", np.array([1.0, 0.0], dtype=np.float32)),
        RadiographRecord(Path("b.png"), "P2", np.array([0.0, 0.0], dtype=np.float32)),
        RadiographRecord(Path("c.png"), "P3", np.array([0.0, 0.0], dtype=np.float32)),
    ]
    weights = compute_pos_weights(records)
    assert weights[0] == pytest.approx(2.0)
    assert weights[1] == pytest.approx(3.0)


def test_multilabel_metrics_with_single_class_column() -> None:
    y_true = np.array([[1, 0], [0, 0], [1, 0], [0, 0]])
    y_prob = np.array([[0.9, 0.1], [0.2, 0.2], [0.8, 0.1], [0.1, 0.3]])
    result = compute_multilabel_metrics(y_true, y_prob, ["Pneumonia", "Hernia"])

    assert result["per_class"]["Pneumonia"]["roc_auc"] == 1.0
    assert result["per_class"]["Pneumonia"]["f1"] == 1.0
    assert result["per_class"]["Hernia"]["roc_auc"] is None
    assert result["macro"]["roc_auc"] == 1.0
