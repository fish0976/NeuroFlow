"""Run real-data CSP with an MNE config directory inside the project."""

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

from app.real_csp_experiment import run_real_csp  # noqa: E402


if __name__ == "__main__":
    output = ROOT / "outputs" / "real_csp_subject_1.json"
    result = run_real_csp(subject=1, output_path=output)
    print(json.dumps(result, ensure_ascii=False, indent=2))

