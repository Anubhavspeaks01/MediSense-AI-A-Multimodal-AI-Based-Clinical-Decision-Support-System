"""Reproducible DenseNet121 training loop with early stopping and checkpointing."""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from modules.xray.evaluation.metrics import compute_multilabel_metrics
from modules.xray.models.densenet import save_checkpoint
from modules.xray.training.losses import build_weighted_bce_loss


@dataclass(frozen=True)
class TrainingConfig:
    """Serializable hyperparameters for a chest X-ray training run."""

    epochs: int = 15
    batch_size: int = 16
    learning_rate: float = 1e-4
    weight_decay: float = 1e-5
    early_stopping_patience: int = 4
    seed: int = 42
    image_size: int = 224
    use_pos_weights: bool = True
    max_pos_weight: float = 25.0
    device: str = "auto"


def set_reproducible_seed(seed: int) -> None:
    """Seed Python, NumPy, and PyTorch RNGs for reproducible experiments."""
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def train_model(
    model: Any,
    train_loader: Any,
    val_loader: Any,
    class_names: list[str] | tuple[str, ...],
    output_dir: Path,
    config: TrainingConfig,
    *,
    pos_weights: np.ndarray | None = None,
) -> dict[str, Any]:
    """Run supervised multi-label training with early stopping and checkpoint saving.

    Writes ``best_model.pt`` and ``training_history.json`` into ``output_dir``.
    """
    import torch

    from modules.xray.models.densenet import resolve_device

    set_reproducible_seed(config.seed)
    device = resolve_device(config.device)
    model.to(device)

    criterion = build_weighted_bce_loss(
        pos_weights if config.use_pos_weights else None,
        device=device,
        max_weight=config.max_pos_weight,
    )
    optimizer = torch.optim.AdamW(
        (p for p in model.parameters() if p.requires_grad),
        lr=config.learning_rate,
        weight_decay=config.weight_decay,
    )
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=2
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    best_checkpoint_path = output_dir / "best_model.pt"
    history: list[dict[str, Any]] = []
    best_val_auc = -1.0
    epochs_without_improvement = 0

    for epoch in range(1, config.epochs + 1):
        model.train()
        running_loss = 0.0
        batch_count = 0

        for images, targets in train_loader:
            images = images.to(device)
            targets = targets.to(device)

            optimizer.zero_grad(set_to_none=True)
            logits = model(images)
            loss = criterion(logits, targets)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
            optimizer.step()

            running_loss += float(loss.item())
            batch_count += 1

        avg_train_loss = running_loss / max(batch_count, 1)

        model.eval()
        val_loss_sum = 0.0
        val_batches = 0
        all_targets: list[np.ndarray] = []
        all_probs: list[np.ndarray] = []

        with torch.no_grad():
            for images, targets in val_loader:
                images = images.to(device)
                targets = targets.to(device)
                logits = model(images)
                loss = criterion(logits, targets)
                probs = torch.sigmoid(logits)

                val_loss_sum += float(loss.item())
                val_batches += 1
                all_targets.append(targets.cpu().numpy())
                all_probs.append(probs.cpu().numpy())

        y_true = np.concatenate(all_targets, axis=0)
        y_prob = np.concatenate(all_probs, axis=0)
        metrics = compute_multilabel_metrics(y_true, y_prob, list(class_names))
        macro_auc = metrics["macro"]["roc_auc"]
        monitor_score = macro_auc if macro_auc is not None else -val_loss_sum / max(val_batches, 1)

        scheduler.step(monitor_score)

        record = {
            "epoch": epoch,
            "train_loss": round(avg_train_loss, 6),
            "val_loss": round(val_loss_sum / max(val_batches, 1), 6),
            "val_macro_roc_auc": macro_auc,
            "val_macro_f1": metrics["macro"]["f1"],
            "learning_rate": optimizer.param_groups[0]["lr"],
        }
        history.append(record)

        if monitor_score > best_val_auc:
            best_val_auc = monitor_score
            epochs_without_improvement = 0
            save_checkpoint(
                best_checkpoint_path,
                model,
                class_names,
                epoch=epoch,
                best_val_auc=macro_auc,
                metadata={"config": asdict(config)},
            )
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= config.early_stopping_patience:
                break

    summary = {
        "config": asdict(config),
        "device": device,
        "best_monitor_score": round(best_val_auc, 6),
        "epochs_completed": len(history),
        "history": history,
    }
    (output_dir / "training_history.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    return summary
