"""Loss functions supporting imbalanced multi-label chest X-ray training."""

from __future__ import annotations

from typing import Any

import numpy as np


def build_weighted_bce_loss(
    pos_weights: np.ndarray | None = None,
    *,
    device: str = "cpu",
    max_weight: float = 25.0,
) -> Any:
    """Build ``BCEWithLogitsLoss`` with optional clipped per-class ``pos_weight``."""
    import torch
    import torch.nn as nn

    if pos_weights is None:
        return nn.BCEWithLogitsLoss()

    clipped = np.clip(pos_weights, 1.0, max_weight).astype(np.float32)
    weight_tensor = torch.from_numpy(clipped).to(device)
    return nn.BCEWithLogitsLoss(pos_weight=weight_tensor)
