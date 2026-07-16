"""Reproducible EEGNet training, evaluation, and checkpoint management."""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from app.dataset import DatasetConfig, make_motor_imagery_dataset
from app.eegnet import EEGNet


@dataclass(frozen=True)
class TrainingConfig:
    epochs: int = 30
    batch_size: int = 16
    learning_rate: float = 0.003
    weight_decay: float = 0.0001
    patience: int = 7
    seed: int = 42


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)


def prepare_data(seed: int = 42) -> tuple[TensorDataset, TensorDataset, TensorDataset]:
    data, labels, _ = make_motor_imagery_dataset(DatasetConfig(seed=seed))
    numeric_labels = np.where(labels == "left_hand", 0, 1).astype(np.int64)
    rng = np.random.default_rng(seed)
    indices = np.arange(len(labels))
    rng.shuffle(indices)
    data, numeric_labels = data[indices], numeric_labels[indices]
    # Per-trial, per-channel normalization along the time axis.
    mean = data.mean(axis=2, keepdims=True)
    std = data.std(axis=2, keepdims=True)
    data = ((data - mean) / (std + 1e-8))[:, None, :, :].astype(np.float32)
    train_end, validation_end = 48, 64

    def dataset(start: int, end: int) -> TensorDataset:
        return TensorDataset(torch.from_numpy(data[start:end]), torch.from_numpy(numeric_labels[start:end]))

    return dataset(0, train_end), dataset(train_end, validation_end), dataset(validation_end, len(data))


def evaluate(model: nn.Module, loader: DataLoader, criterion: nn.Module) -> tuple[float, float]:
    model.eval()
    total_loss = 0.0
    correct = 0
    count = 0
    with torch.no_grad():
        for features, labels in loader:
            logits = model(features)
            total_loss += float(criterion(logits, labels)) * len(labels)
            correct += int((logits.argmax(dim=1) == labels).sum())
            count += len(labels)
    return total_loss / count, correct / count


def train_eegnet(
    config: TrainingConfig = TrainingConfig(),
    output_dir: Path | None = None,
) -> dict[str, object]:
    set_seed(config.seed)
    train_set, validation_set, test_set = prepare_data(config.seed)
    generator = torch.Generator().manual_seed(config.seed)
    train_loader = DataLoader(train_set, batch_size=config.batch_size, shuffle=True, generator=generator)
    validation_loader = DataLoader(validation_set, batch_size=config.batch_size)
    test_loader = DataLoader(test_set, batch_size=config.batch_size)
    model = EEGNet()
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config.learning_rate,
        weight_decay=config.weight_decay,
    )
    history: list[dict[str, float | int]] = []
    best_state: dict[str, torch.Tensor] | None = None
    best_validation_loss = float("inf")
    epochs_without_improvement = 0

    for epoch in range(1, config.epochs + 1):
        model.train()
        total_loss = 0.0
        correct = 0
        count = 0
        for features, labels in train_loader:
            optimizer.zero_grad()
            logits = model(features)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.detach()) * len(labels)
            correct += int((logits.argmax(dim=1) == labels).sum())
            count += len(labels)
        validation_loss, validation_accuracy = evaluate(model, validation_loader, criterion)
        history.append({
            "epoch": epoch,
            "train_loss": round(total_loss / count, 6),
            "train_accuracy": round(correct / count, 4),
            "validation_loss": round(validation_loss, 6),
            "validation_accuracy": round(validation_accuracy, 4),
        })
        if validation_loss < best_validation_loss - 1e-5:
            best_validation_loss = validation_loss
            best_state = {key: value.detach().clone() for key, value in model.state_dict().items()}
            epochs_without_improvement = 0
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= config.patience:
                break

    if best_state is None:
        raise RuntimeError("training did not produce a checkpoint")
    model.load_state_dict(best_state)
    test_loss, test_accuracy = evaluate(model, test_loader, criterion)
    parameter_count = sum(parameter.numel() for parameter in model.parameters())
    result: dict[str, object] = {
        "model": "EEGNet",
        "config": asdict(config),
        "epochs_ran": len(history),
        "parameter_count": parameter_count,
        "test_loss": round(test_loss, 6),
        "test_accuracy": round(test_accuracy, 4),
        "history": history,
    }
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        torch.save({"model_state": best_state, "config": asdict(config)}, output_dir / "eegnet_best.pt")
        (output_dir / "eegnet_history.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

