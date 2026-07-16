"""Run the real-data CSP + LDA experiment and save JSON metrics."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.real_csp_experiment import run_real_csp  # noqa: E402


if __name__ == "__main__":
    output = ROOT / "outputs" / "real_csp_subject_1.json"
    result = run_real_csp(subject=1, output_path=output)
    print(json.dumps(result, ensure_ascii=False, indent=2))

