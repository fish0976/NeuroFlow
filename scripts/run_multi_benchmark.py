"""Run the 5-subject real EEG benchmark."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_HOME = ROOT / "data" / "mne-config"
MPL_HOME = ROOT / "data" / "matplotlib-config"
CONFIG_HOME.mkdir(parents=True, exist_ok=True)
MPL_HOME.mkdir(parents=True, exist_ok=True)
os.environ["_MNE_FAKE_HOME_DIR"] = str(CONFIG_HOME)
os.environ["MPLCONFIGDIR"] = str(MPL_HOME)
sys.path.insert(0, str(ROOT / "backend"))

from app.multi_subject_benchmark import run_benchmark  # noqa: E402


if __name__ == "__main__":
    result = run_benchmark(
        output_path=ROOT / "outputs" / "multi_subject_benchmark.json",
        model_dir=ROOT / "models" / "multi_subject",
    )
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))

