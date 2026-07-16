"""Download PhysioNet motor-imagery runs for subjects 1 through 5."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_HOME = ROOT / "data" / "mne-config"
CONFIG_HOME.mkdir(parents=True, exist_ok=True)
os.environ["_MNE_FAKE_HOME_DIR"] = str(CONFIG_HOME)
sys.path.insert(0, str(ROOT / "backend"))

from app.real_data import download_subject  # noqa: E402


if __name__ == "__main__":
    for subject in range(1, 6):
        print(f"Downloading subject {subject}...")
        paths = download_subject(subject=subject)
        print(f"Subject {subject}: {len(paths)} files ready")

