"""Download the minimum real EEG files used by NeuroFlow."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.real_data import download_subject  # noqa: E402


if __name__ == "__main__":
    paths = download_subject(subject=1)
    print("Downloaded real EEG files:")
    for path in paths:
        print(" -", path)

