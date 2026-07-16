"""Run EEGNet on the same real-data split as CSP + LDA."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_HOME = ROOT / "data" / "mne-config"
CONFIG_HOME.mkdir(parents=True, exist_ok=True)
os.environ["_MNE_FAKE_HOME_DIR"] = str(CONFIG_HOME)
sys.path.insert(0, str(ROOT / "backend"))

from app.real_eegnet_experiment import run_real_eegnet  # noqa: E402


if __name__ == "__main__":
    result = run_real_eegnet(subject=1, output_dir=ROOT / "models")
    summary = {key: result[key] for key in ("model", "epochs_ran", "parameter_count", "accuracy", "f1_macro", "confusion_matrix")}
    print(json.dumps(summary, ensure_ascii=False, indent=2))

