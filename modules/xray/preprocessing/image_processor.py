"""Image validation and preprocessing pipeline for chest radiographs."""

from __future__ import annotations

import io
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


class InvalidRadiographError(ValueError):
    """Raised when an uploaded image fails format, integrity, or dimension checks."""


@dataclass(frozen=True)
class PreprocessedRadiograph:
    """Output of chest X-ray validation and preprocessing."""

    original_rgb: np.ndarray  # H x W x 3 uint8 (resized for display/Grad-CAM)
    normalized_chw: np.ndarray  # 3 x H x W float32 normalized with ImageNet stats
    source_format: str
    source_width: int
    source_height: int
    source_mode: str
    target_size: int


def _apply_optional_clahe(rgb_image: np.ndarray) -> np.ndarray:
    """Apply subtle CLAHE contrast enhancement if OpenCV is installed."""
    try:
        import cv2
    except ImportError:
        return rgb_image

    gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2RGB)


def load_and_preprocess_xray(
    raw_bytes: bytes,
    *,
    target_size: int = 224,
    min_dimension: int = 64,
    max_dimension: int = 4096,
    apply_clahe: bool = False,
) -> PreprocessedRadiograph:
    """Decode, validate, resize, and normalize a chest X-ray image.

    Supports PNG and JPEG inputs. Converts grayscale radiographs cleanly to
    3-channel RGB so pretrained DenseNet121 ImageNet weights work as expected.
    """
    if not raw_bytes:
        raise InvalidRadiographError("Image payload is empty.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(io.BytesIO(raw_bytes)) as img:
            source_format = (img.format or "UNKNOWN").upper()
            if source_format not in {"PNG", "JPEG"}:
                raise InvalidRadiographError(
                    f"Unsupported image format '{source_format}'. Expected PNG or JPEG."
                )
            source_mode = img.mode
            img = ImageOps.exif_transpose(img)
            source_width, source_height = img.size

            if source_width < min_dimension or source_height < min_dimension:
                raise InvalidRadiographError(
                    f"Image dimensions ({source_width}x{source_height}) are smaller than "
                    f"the minimum allowed size ({min_dimension}px)."
                )
            if source_width > max_dimension or source_height > max_dimension:
                raise InvalidRadiographError(
                    f"Image dimensions ({source_width}x{source_height}) exceed "
                    f"the maximum allowed size ({max_dimension}px)."
                )

            rgb = img.convert("RGB")
            resized = rgb.resize((target_size, target_size), Image.Resampling.BILINEAR)
            display_array = np.asarray(resized, dtype=np.uint8)
    except InvalidRadiographError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise InvalidRadiographError(
            "Uploaded file could not be decoded as a valid image."
        ) from exc

    processed_rgb = _apply_optional_clahe(display_array) if apply_clahe else display_array
    scaled = processed_rgb.astype(np.float32) / 255.0
    normalized = (scaled - IMAGENET_MEAN) / IMAGENET_STD
    normalized_chw = np.transpose(normalized, (2, 0, 1)).astype(np.float32)

    return PreprocessedRadiograph(
        original_rgb=display_array,
        normalized_chw=normalized_chw,
        source_format=source_format,
        source_width=source_width,
        source_height=source_height,
        source_mode=source_mode,
        target_size=target_size,
    )
