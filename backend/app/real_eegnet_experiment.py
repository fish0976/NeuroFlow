"""EEGNet cross-run experiment on real PhysioNet motor-imagery EEG."""

from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from app.eegnet import EEGNet
from app.evaluation import classification_metrics
from app.real_data import ROOT, load_cross_run_split


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def to_dataset(data: np.ndarray, labels: np.ndarray) -> TensorDataset:
    normalized = (data - data.mean(axis=2, keepdims=True)) / (data.std(axis=2, keepdims=True) + 1e-8)
    features = torch.from_numpy(normalized[:, None].astype(np.float32))
    targets = torch.from_numpy(np.where(labels == "left_hand", 0, 1).astype(np.int64))
    return TensorDataset(features, targets)


def evaluate(model: nn.Module, loader: DataLoader, criterion: nn.Module) -> tuple[float, list[int]]:
    model.eval()
    total_loss = 0.0
    predictions: list[int] = []
    with torch.no_grad():
        for features, labels in loader:
            logits = model(features)
            total_loss += float(criterion(logits, labels)) * len(labels)
            predictions.extend(logits.argmax(dim=1).tolist())
    return total_loss / len(loader.dataset), predictions


def run_real_eegnet(
    subject: int = 1,
    epochs: int = 50,
    patience: int = 8,
    seed: int = 42,
    output_dir: Path | None = None,
) -> dict[str, object]:
    set_seed(seed)
    train_data, train_labels, test_data, test_labels, metadata = load_cross_run_split(subject)
    # Hold out the final 20% of training runs for model selection.
    validation_count = max(6, int(len(train_data) * 0.2))
    fit_data, validation_data = train_data[:-validation_count], train_data[-validation_count:]
    fit_labels, validation_labels = train_labels[:-validation_count], train_labels[-validation_count:]
    fit_loader = DataLoader(to_dataset(fit_data, fit_labels), batch_size=8, shuffle=True)
    validation_loader = DataLoader(to_dataset(validation_data, validation_labels), batch_size=8)
    test_loader = DataLoader(to_dataset(test_data, test_labels), batch_size=8)
    model = EEGNet(n_channels=train_data.shape[1], dropout=0.5)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.001)
    best_state = None
    best_loss = float("inf")
    stale_epochs = 0
    history: list[dict[str, float | int]] = []

    for epoch in range(1, epochs + 1):
        model.train()
        train_loss = 0.0
        correct = 0
        for features, labels in fit_loader:
            optimizer.zero_grad()
            logits = model(features)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()
            train_loss += float(loss.detach()) * len(labels)
            correct += int((logits.argmax(dim=1) == labels).sum())
        validation_loss, validation_predictions = evaluate(model, validation_loader, criterion)
        validation_actual = [int(value) for value in validation_loader.dataset.tensors[1].tolist()]
        history.append({
            "epoch": epoch,
            "train_loss": round(train_loss / len(fit_loader.dataset), 6),
            "train_accuracy": round(correct / len(fit_loader.dataset), 4),
            "validation_loss": round(validation_loss, 6),
            "validation_accuracy": round(float(np.mean(np.array(validation_predictions) == validation_actual)), 4),
        })
        if validation_loss < best_loss - 1e-5:
            best_loss = validation_loss
            best_state = {key: value.detach().clone() for key, value in model.state_dict().items()}
            stale_epochs = 0
        else:
            stale_epochs += 1
            if stale_epochs >= patience:
                break

    if best_state is None:
        raise RuntimeError("No valid checkpoint was produced")
    model.load_state_dict(best_state)
    test_loss, numeric_predictions = evaluate(model, test_loader, criterion)
    names = np.array(["left_hand", "right_hand"])
    predictions = names[numeric_predictions].tolist()
    metrics = classification_metrics(test_labels, predictions, ("left_hand", "right_hand"))
    result: dict[str, object] = {
        **metadata,
        **metrics,
        "model": "EEGNet",
        "epochs_ran": len(history),
        "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
        "fit_trials": len(fit_data),
        "validation_trials": len(validation_data),
        "test_loss": round(test_loss, 6),
        "history": history,
        "actual": test_labels.tolist(),
        "predicted": predictions,
    }
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        torch.save({"model_state": best_state, "subject": subject}, output_dir / f"real_eegnet_subject_{subject}.pt")
        (output_dir / f"real_eegnet_subject_{subject}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

