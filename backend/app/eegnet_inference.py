"""Load the best EEGNet checkpoint and run measured CPU inference."""

from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from app.dataset import make_motor_imagery_dataset
from app.eegnet import EEGNet


ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "eegnet_best.pt"
HISTORY_PATH = ROOT / "models" / "eegnet_history.json"


def load_model() -> EEGNet:
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Run scripts/train_eegnet.py first")
    checkpoint = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
    model = EEGNet()
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    return model


def predict_trial(trial_index: int) -> dict[str, object]:
    data, labels, channels = make_motor_imagery_dataset()
    if not 0 <= trial_index < len(data):
        raise ValueError(f"trial must be between 0 and {len(data) - 1}")
    trial = data[trial_index : trial_index + 1]
    trial = (trial - trial.mean(axis=2, keepdims=True)) / (trial.std(axis=2, keepdims=True) + 1e-8)
    tensor = torch.from_numpy(trial[:, None].astype(np.float32))
    model = load_model()
    # Warm up once so measured latency better represents steady-state inference.
    with torch.no_grad():
        model(tensor)
        started = perf_counter()
        logits = model(tensor)
        latency_ms = (perf_counter() - started) * 1000
        probabilities = torch.softmax(logits, dim=1)[0].numpy()
    names = ("left_hand", "right_hand")
    predicted = names[int(probabilities.argmax())]
    return {
        "trial": trial_index,
        "actual": str(labels[trial_index]),
        "predicted": predicted,
        "correct": predicted == labels[trial_index],
        "probabilities": {names[0]: round(float(probabilities[0]), 4), names[1]: round(float(probabilities[1]), 4)},
        "latency_ms": round(latency_ms, 3),
        "channels": channels,
    }


def training_summary() -> dict[str, object]:
    if not HISTORY_PATH.exists():
        raise FileNotFoundError("Training history is missing")
    return json.loads(HISTORY_PATH.read_text(encoding="utf-8"))

