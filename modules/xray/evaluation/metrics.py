"""Scikit-learn evaluation metrics for multi-label chest X-ray classification."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_multilabel_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    class_names: list[str] | tuple[str, ...],
    *,
    thresholds: list[float] | float = 0.5,
) -> dict[str, Any]:
    """Compute per-class and aggregate multi-label metrics with safe single-class guards.

    Returns ``None`` for ROC-AUC of any class that lacks both positive and negative
    samples rather than raising or fabricating a score.
    """
    y_true_arr = np.asarray(y_true, dtype=np.int32)
    y_prob_arr = np.asarray(y_prob, dtype=np.float64)

    if y_true_arr.shape != y_prob_arr.shape:
        raise ValueError(f"Shape mismatch: y_true {y_true_arr.shape} vs y_prob {y_prob_arr.shape}.")
    if y_true_arr.shape[1] != len(class_names):
        raise ValueError(f"Expected {len(class_names)} classes, got {y_true_arr.shape[1]}.")

    if isinstance(thresholds, int | float):
        thresh_vec = np.full(len(class_names), float(thresholds), dtype=np.float64)
    else:
        thresh_vec = np.asarray(thresholds, dtype=np.float64)

    y_pred = (y_prob_arr >= thresh_vec[None, :]).astype(np.int32)

    per_class: dict[str, dict[str, Any]] = {}
    valid_aucs: list[float] = []

    for idx, label in enumerate(class_names):
        col_true = y_true_arr[:, idx]
        col_pred = y_pred[:, idx]
        col_prob = y_prob_arr[:, idx]

        has_both = len(np.unique(col_true)) == 2
        auc: float | None = round(float(roc_auc_score(col_true, col_prob)), 6) if has_both else None
        if auc is not None:
            valid_aucs.append(auc)

        cm = confusion_matrix(col_true, col_pred, labels=[0, 1])
        tn, fp, fn, tp = (int(v) for v in cm.ravel())

        per_class[label] = {
            "threshold": round(float(thresh_vec[idx]), 4),
            "support_positive": int(col_true.sum()),
            "precision": round(float(precision_score(col_true, col_pred, zero_division=0)), 6),
            "recall": round(float(recall_score(col_true, col_pred, zero_division=0)), 6),
            "f1": round(float(f1_score(col_true, col_pred, zero_division=0)), 6),
            "roc_auc": auc,
            "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        }

    macro_auc = round(float(np.mean(valid_aucs)), 6) if valid_aucs else None

    return {
        "macro": {
            "precision": round(
                float(precision_score(y_true_arr, y_pred, average="macro", zero_division=0)), 6
            ),
            "recall": round(
                float(recall_score(y_true_arr, y_pred, average="macro", zero_division=0)), 6
            ),
            "f1": round(float(f1_score(y_true_arr, y_pred, average="macro", zero_division=0)), 6),
            "roc_auc": macro_auc,
        },
        "micro": {
            "precision": round(
                float(precision_score(y_true_arr, y_pred, average="micro", zero_division=0)), 6
            ),
            "recall": round(
                float(recall_score(y_true_arr, y_pred, average="micro", zero_division=0)), 6
            ),
            "f1": round(float(f1_score(y_true_arr, y_pred, average="micro", zero_division=0)), 6),
        },
        "per_class": per_class,
    }
