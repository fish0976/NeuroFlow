"""Pluggable EEG packet sources used by the WebSocket streaming layer.

The mock adapter deliberately reuses a real PhysioNet epoch.  It simulates the
transport envelope of a device, not a new biological recording.  A vendor or
LSL adapter can implement ``EEGPacketSource`` without changing the model or UI.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from time import time

import numpy as np


@dataclass(frozen=True)
class SourceDescriptor:
    id: str
    name: str
    description: str
    transport: str
    ready: bool
    simulated: bool

    def as_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "transport": self.transport,
            "ready": self.ready,
            "simulated": self.simulated,
        }


class EEGPacketSource(ABC):
    """Interface that future USB, Bluetooth, TCP, or LSL adapters implement."""

    descriptor: SourceDescriptor
    device_id: str
    connection: str
    replay_speed: float = 0.5

    def device_status(self, sampling_rate: int, channels: list[str]) -> dict[str, object]:
        return {
            "type": "device",
            "source": self.descriptor.as_dict(),
            "device_id": self.device_id,
            "connection": self.connection,
            "sampling_rate": sampling_rate,
            "channels": channels,
            "channel_count": len(channels),
            "packet_loss_percent": 0.0,
            "battery_percent": None,
        }

    @abstractmethod
    def packet(
        self,
        epoch: np.ndarray,
        display_indices: list[int],
        display_names: list[str],
        start: int,
        chunk_size: int,
        sequence: int,
        trial: int,
        sampling_rate: int,
    ) -> dict[str, object]:
        """Create one transport-neutral EEG packet."""


class PhysioNetReplaySource(EEGPacketSource):
    descriptor = SourceDescriptor(
        id="physionet_replay",
        name="PhysioNet 真实数据回放",
        description="Subject 1 · Run 12；离线公开 EEG 按数据块伪实时发送。",
        transport="EDF replay",
        ready=True,
        simulated=False,
    )
    device_id = "PHYSIONET-S001-R12"
    connection = "local EDF file"

    def packet(self, epoch: np.ndarray, display_indices: list[int], display_names: list[str], start: int, chunk_size: int, sequence: int, trial: int, sampling_rate: int) -> dict[str, object]:
        chunk = epoch[display_indices, start : start + chunk_size] * 1_000_000
        return {
            "type": "signal",
            "source_id": self.descriptor.id,
            "sequence": sequence,
            "trial": trial,
            "sample_start": start,
            "timestamp_ms": round(time() * 1000, 3),
            "channels": display_names,
            "values_uv": np.round(chunk, 3).tolist(),
        }


class MockHardwareSource(PhysioNetReplaySource):
    descriptor = SourceDescriptor(
        id="mock_hardware",
        name="模拟脑电设备",
        description="使用真实 EEG 信号模拟设备数据包、时间戳和连接状态。",
        transport="simulated USB",
        ready=True,
        simulated=True,
    )
    device_id = "NEUROFLOW-MOCK-001"
    connection = "USB protocol simulator"
    replay_speed = 1.0

    def device_status(self, sampling_rate: int, channels: list[str]) -> dict[str, object]:
        status = super().device_status(sampling_rate, channels)
        status["battery_percent"] = 96
        status["packet_loss_percent"] = 0.0
        return status

    def packet(self, epoch: np.ndarray, display_indices: list[int], display_names: list[str], start: int, chunk_size: int, sequence: int, trial: int, sampling_rate: int) -> dict[str, object]:
        packet = super().packet(epoch, display_indices, display_names, start, chunk_size, sequence, trial, sampling_rate)
        packet.update({
            "source_id": self.descriptor.id,
            "device_id": self.device_id,
            "transport_sequence": sequence,
            "signal_quality": "good",
        })
        return packet


AVAILABLE_SOURCES: dict[str, type[EEGPacketSource]] = {
    PhysioNetReplaySource.descriptor.id: PhysioNetReplaySource,
    MockHardwareSource.descriptor.id: MockHardwareSource,
}

PLANNED_SOURCES = [
    SourceDescriptor(
        id="lsl_hardware",
        name="LSL / 真实硬件",
        description="预留给支持 Lab Streaming Layer 或厂商 SDK 的脑电设备。",
        transport="LSL or vendor SDK",
        ready=False,
        simulated=False,
    )
]


def list_sources() -> list[dict[str, object]]:
    ready = [source.descriptor.as_dict() for source in AVAILABLE_SOURCES.values()]
    return ready + [source.as_dict() for source in PLANNED_SOURCES]


def create_source(source_id: str) -> EEGPacketSource:
    source_type = AVAILABLE_SOURCES.get(source_id)
    if source_type is None:
        raise ValueError(f"unsupported or unavailable EEG source: {source_id}")
    return source_type()
