# Model Checkpoints Directory (Git-Ignored)

Trained model weights (`*.pt`, `*.pth`, `*.ckpt`, `*.onnx`) are excluded from version control.

Place a trained DenseNet121 multi-label checkpoint here and set `XRAY_MODEL_CHECKPOINT_PATH` in `.env`, for example:

```env
XRAY_MODEL_CHECKPOINT_PATH=models/densenet121_chestxray14.pt
```

See [docs/MODULES.md](../docs/MODULES.md) for the expected checkpoint dictionary format (`state_dict`, `class_names`, optional `thresholds`).
