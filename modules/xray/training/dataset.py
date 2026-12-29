"""Patient-level dataset splitting and PyTorch dataset loader for chest X-rays."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.model_selection import GroupShuffleSplit

from modules.xray.preprocessing.image_processor import load_and_preprocess_xray


@dataclass(frozen=True)
class RadiographRecord:
    """Single row in a chest radiograph metadata manifest."""

    image_path: Path
    patient_id: str
    labels: np.ndarray  # binary multi-label vector (float32)


def load_manifest_csv(
    csv_path: Path,
    images_dir: Path,
    class_names: list[str] | tuple[str, ...],
    *,
    image_col: str = "Image Index",
    patient_col: str = "Patient ID",
    labels_col: str = "Finding Labels",
    separator: str = "|",
) -> list[RadiographRecord]:
    """Load NIH ChestX-ray14-style CSV manifest into multi-label records."""
    class_to_idx = {name: i for i, name in enumerate(class_names)}
    records: list[RadiographRecord] = []

    with csv_path.open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            img_name = row[image_col].strip()
            patient_id = str(row[patient_col]).strip()
            raw_labels = row.get(labels_col, "").strip()

            target = np.zeros(len(class_names), dtype=np.float32)
            if raw_labels and raw_labels.lower() != "no finding":
                for label in raw_labels.split(separator):
                    idx = class_to_idx.get(label.strip())
                    if idx is not None:
                        target[idx] = 1.0

            records.append(
                RadiographRecord(
                    image_path=images_dir / img_name,
                    patient_id=patient_id,
                    labels=target,
                )
            )
    return records


def patient_level_split(
    records: list[RadiographRecord],
    *,
    val_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42,
) -> tuple[list[RadiographRecord], list[RadiographRecord], list[RadiographRecord]]:
    """Split records into train, validation, and test sets with zero patient overlap."""
    if not records:
        raise ValueError("Cannot split an empty list of radiograph records.")
    if val_size <= 0 or test_size <= 0 or val_size + test_size >= 1.0:
        raise ValueError("val_size and test_size must be positive and sum to less than 1.0.")

    indices = np.arange(len(records))
    groups = np.array([rec.patient_id for rec in records])

    unique_groups = len(set(groups.tolist()))
    if unique_groups < 3:
        raise ValueError("At least 3 unique patients are required for a 3-way patient-level split.")

    outer_splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=test_size,
        random_state=random_state,
    )
    train_val_idx, test_idx = next(outer_splitter.split(indices, groups=groups))

    adjusted_val = val_size / (1.0 - test_size)
    inner_splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=adjusted_val,
        random_state=random_state + 1,
    )
    rel_train_idx, rel_val_idx = next(
        inner_splitter.split(train_val_idx, groups=groups[train_val_idx])
    )
    train_idx = train_val_idx[rel_train_idx]
    val_idx = train_val_idx[rel_val_idx]

    train = [records[int(i)] for i in train_idx]
    val = [records[int(i)] for i in val_idx]
    test = [records[int(i)] for i in test_idx]
    return train, val, test


def compute_pos_weights(records: list[RadiographRecord]) -> np.ndarray:
    """Compute per-class positive weights (neg/pos) to handle label imbalance."""
    if not records:
        raise ValueError("Records cannot be empty.")
    labels = np.stack([rec.labels for rec in records], axis=0)
    positives = np.sum(labels, axis=0)
    negatives = labels.shape[0] - positives
    # Guard against division by zero if a class has zero positives in a split.
    safe_pos = np.where(positives > 0, positives, 1.0)
    return (negatives / safe_pos).astype(np.float32)


def build_torch_dataset(
    records: list[RadiographRecord],
    *,
    image_size: int = 224,
    transform: Any | None = None,
) -> Any:
    """Construct a PyTorch Dataset wrapping preprocessed radiograph records."""
    import torch
    from torch.utils.data import Dataset

    class ChestXrayTorchDataset(Dataset[tuple[Any, Any]]):
        def __len__(self) -> int:
            return len(records)

        def __getitem__(self, idx: int) -> tuple[Any, Any]:
            rec = records[idx]
            raw = rec.image_path.read_bytes()
            prep = load_and_preprocess_xray(raw, target_size=image_size)
            tensor = torch.from_numpy(prep.normalized_chw)
            if transform is not None:
                tensor = transform(tensor)
            label = torch.from_numpy(rec.labels)
            return tensor, label

    return ChestXrayTorchDataset()
