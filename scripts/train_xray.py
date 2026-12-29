"""CLI entrypoint for reproducible DenseNet121 multi-label training."""

from __future__ import annotations

import argparse
from pathlib import Path

from modules.xray.models.densenet import DEFAULT_CHESTXRAY14_LABELS, build_densenet121
from modules.xray.training.dataset import (
    build_torch_dataset,
    compute_pos_weights,
    load_manifest_csv,
    patient_level_split,
)
from modules.xray.training.trainer import TrainingConfig, train_model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train DenseNet121 on chest X-ray dataset.")
    parser.add_argument("--csv", type=Path, required=True, help="Path to NIH-style manifest CSV.")
    parser.add_argument(
        "--images-dir", type=Path, required=True, help="Directory with X-ray images."
    )
    parser.add_argument("--output-dir", type=Path, default=Path("models/densenet121_run"))
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--freeze-backbone", action="store_true")
    args = parser.parse_args()

    from torch.utils.data import DataLoader

    records = load_manifest_csv(args.csv, args.images_dir, DEFAULT_CHESTXRAY14_LABELS)
    train_recs, val_recs, test_recs = patient_level_split(records, random_state=args.seed)
    print(
        f"Patient-level split: train={len(train_recs)}, val={len(val_recs)}, test={len(test_recs)}"
    )

    pos_weights = compute_pos_weights(train_recs)
    train_ds = build_torch_dataset(train_recs)
    val_ds = build_torch_dataset(val_recs)
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False, num_workers=2)

    model = build_densenet121(
        num_classes=len(DEFAULT_CHESTXRAY14_LABELS),
        pretrained=True,
        freeze_backbone=args.freeze_backbone,
    )
    config = TrainingConfig(
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        seed=args.seed,
    )
    summary = train_model(
        model,
        train_loader,
        val_loader,
        DEFAULT_CHESTXRAY14_LABELS,
        args.output_dir,
        config,
        pos_weights=pos_weights,
    )
    print(
        f"Training completed: epochs={summary['epochs_completed']}, "
        f"best_score={summary['best_monitor_score']}"
    )


if __name__ == "__main__":
    main()
