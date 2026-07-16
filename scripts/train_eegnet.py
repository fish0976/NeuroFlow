"""Train EEGNet and save the best checkpoint."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.eegnet_training import train_eegnet  # noqa: E402


if __name__ == "__main__":
    result = train_eegnet(output_dir=ROOT / "models")
    print("Model:", result["model"])
    print("Epochs:", result["epochs_ran"])
    print("Parameters:", result["parameter_count"])
    print("Test accuracy:", result["test_accuracy"])
    print("Saved to:", ROOT / "models" / "eegnet_best.pt")

