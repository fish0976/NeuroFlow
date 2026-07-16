"""Compact EEGNet-style network for motor-imagery EEG classification."""

from __future__ import annotations

import torch
from torch import nn


class EEGNet(nn.Module):
    """Small convolutional network operating on (batch, 1, channels, time)."""

    def __init__(self, n_channels: int = 3, n_classes: int = 2, dropout: float = 0.35) -> None:
        super().__init__()
        temporal_filters = 8
        depth_multiplier = 2
        spatial_filters = temporal_filters * depth_multiplier
        self.features = nn.Sequential(
            nn.Conv2d(1, temporal_filters, kernel_size=(1, 63), padding=(0, 31), bias=False),
            nn.BatchNorm2d(temporal_filters),
            nn.Conv2d(
                temporal_filters,
                spatial_filters,
                kernel_size=(n_channels, 1),
                groups=temporal_filters,
                bias=False,
            ),
            nn.BatchNorm2d(spatial_filters),
            nn.ELU(),
            nn.AvgPool2d(kernel_size=(1, 4)),
            nn.Dropout(dropout),
            nn.Conv2d(
                spatial_filters,
                spatial_filters,
                kernel_size=(1, 15),
                padding=(0, 7),
                groups=spatial_filters,
                bias=False,
            ),
            nn.Conv2d(spatial_filters, spatial_filters, kernel_size=(1, 1), bias=False),
            nn.BatchNorm2d(spatial_filters),
            nn.ELU(),
            nn.AvgPool2d(kernel_size=(1, 8)),
            nn.Dropout(dropout),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.classifier = nn.Linear(spatial_filters, n_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        features = self.features(x)
        return self.classifier(features.flatten(start_dim=1))

