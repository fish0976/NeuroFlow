"""Pluggable EEG packet sources used by the WebSocket streaming layer.

Replay sources are deterministic and safe for development. The optional
BrainFlow adapter is only activated when the user explicitly configures a
Cyton serial port; it does not change the existing model or UI contracts.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import importlib.util
import os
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
    mode: str = "replay"

    def as_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "transport": self.transport,
            "ready": self.ready,
            "simulated": self.simulated,
            "mode": self.mode,
        }


class EEGPacketSource(ABC):
    """Transport-neutral interface shared by replay and hardware sources."""

    descriptor: SourceDescriptor
    device_id: str
    connection: str
    replay_speed: float = 0.5
    live: bool = False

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
        description="使用公开 EEG 信号模拟设备数据包、时间戳和连接状态。",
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
        packet = super().packet(
            epoch,
            display_indices,
            display_names,
            start,
            chunk_size,
            sequence,
            trial,
            sampling_rate,
        )
        packet.update({
            "source_id": self.descriptor.id,
            "device_id": self.device_id,
            "transport_sequence": sequence,
            "signal_quality": "good",
        })
        return packet


CYTON_SOURCE_ID = "openbci_cyton"


def _cyton_channel_names() -> list[str]:
    configured = os.getenv("NEUROFLOW_CYTON_CHANNELS", "").strip()
    if configured:
        names = [item.strip() for item in configured.split(",") if item.strip()]
        if len(names) == 8:
            return names
    return [f"CH{index}" for index in range(1, 9)]


def _cyton_descriptor() -> SourceDescriptor:
    brainflow_installed = importlib.util.find_spec("brainflow") is not None
    serial_configured = bool(os.getenv("NEUROFLOW_CYTON_SERIAL_PORT", "").strip())
    ready = brainflow_installed and serial_configured
    if ready:
        description = "OpenBCI Cyton 8 通道实时 EEG；通过 BrainFlow 读取串口数据。"
    elif not brainflow_installed:
        description = "需要安装可选 BrainFlow 依赖；当前仍未启用真实设备。"
    else:
        description = "已安装 BrainFlow，但尚未配置 NEUROFLOW_CYTON_SERIAL_PORT。"
    return SourceDescriptor(
        id=CYTON_SOURCE_ID,
        name="OpenBCI Cyton 实时设备",
        description=description,
        transport="BrainFlow / serial",
        ready=ready,
        simulated=False,
        mode="live",
    )


class BrainFlowCytonSource(EEGPacketSource):
    """Optional OpenBCI Cyton adapter.

    BrainFlow is imported only after connect() is called, so replay and demo
    installations do not need the optional package. Data is passed through in
    microvolts; model calibration is intentionally handled elsewhere.
    """

    descriptor = _cyton_descriptor()
    device_id = "OPENBCI-CYTON"
    connection = "BrainFlow / serial"
    live = True
    replay_speed = 0.0

    def __init__(self) -> None:
        self.descriptor = _cyton_descriptor()
        self.serial_port = os.getenv("NEUROFLOW_CYTON_SERIAL_PORT", "").strip()
        self.channel_names = _cyton_channel_names()
        self._board = None
        self._eeg_channels: list[int] = []
        self._pending = np.empty((8, 0), dtype=np.float64)
        self._sample_start = 0
        self.sampling_rate = 250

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
        raise RuntimeError("BrainFlowCytonSource uses read_packet(), not replay packet().")

    def connect(self) -> None:
        if not self.serial_port:
            raise RuntimeError(
                "未配置 OpenBCI 串口。请先设置 NEUROFLOW_CYTON_SERIAL_PORT，例如 COM3。"
            )
        if importlib.util.find_spec("brainflow") is None:
            raise RuntimeError(
                "未安装 BrainFlow。请运行 pip install -r requirements-hardware.txt。"
            )

        from brainflow.board_shim import BoardIds, BoardShim, BrainFlowInputParams

        params = BrainFlowInputParams()
        params.serial_port = self.serial_port
        board = BoardShim(BoardIds.CYTON_BOARD, params)
        try:
            board.prepare_session()
            board.start_stream()
        except Exception:
            try:
                board.release_session()
            except Exception:
                pass
            raise

        self._board = board
        self._eeg_channels = list(BoardShim.get_eeg_channels(BoardIds.CYTON_BOARD))
        self.sampling_rate = int(BoardShim.get_sampling_rate(BoardIds.CYTON_BOARD))
        self._pending = np.empty((len(self._eeg_channels), 0), dtype=np.float64)

    def read_packet(
        self,
        display_indices: list[int],
        display_names: list[str],
        chunk_size: int,
        sequence: int,
    ) -> dict[str, object] | None:
        if self._board is None:
            raise RuntimeError("OpenBCI Cyton 尚未连接。")

        incoming = self._board.get_board_data()
        if incoming.size:
            eeg = np.asarray(incoming[self._eeg_channels], dtype=np.float64)
            self._pending = np.concatenate((self._pending, eeg), axis=1)

        if self._pending.shape[1] < chunk_size:
            return None

        chunk = self._pending[:, :chunk_size]
        self._pending = self._pending[:, chunk_size:]
        pairs = [
            (position, index)
            for position, index in enumerate(display_indices)
            if 0 <= index < chunk.shape[0]
        ]
        values = chunk[[index for _, index in pairs]]
        names = [display_names[position] for position, _ in pairs]
        packet = {
            "type": "signal",
            "source_id": self.descriptor.id,
            "device_id": self.device_id,
            "sequence": sequence,
            "transport_sequence": sequence,
            "sample_start": self._sample_start,
            "timestamp_ms": round(time() * 1000, 3),
            "sampling_rate": self.sampling_rate,
            "channels": names,
            "values_uv": np.round(values, 3).tolist(),
            "signal_quality": "good" if np.isfinite(values).all() else "invalid",
        }
        self._sample_start += chunk_size
        return packet

    def device_status(self, sampling_rate: int, channels: list[str]) -> dict[str, object]:
        status = super().device_status(sampling_rate, channels)
        status.update({
            "total_channel_count": len(self.channel_names),
            "model_status": "not_calibrated",
            "prediction_available": False,
        })
        return status

    def close(self) -> None:
        if self._board is None:
            return
        try:
            self._board.stop_stream()
        finally:
            self._board.release_session()
            self._board = None


AVAILABLE_SOURCES: dict[str, type[EEGPacketSource]] = {
    PhysioNetReplaySource.descriptor.id: PhysioNetReplaySource,
    MockHardwareSource.descriptor.id: MockHardwareSource,
    CYTON_SOURCE_ID: BrainFlowCytonSource,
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
    sources = []
    for source_type in AVAILABLE_SOURCES.values():
        descriptor = (
            _cyton_descriptor()
            if source_type is BrainFlowCytonSource
            else source_type.descriptor
        )
        sources.append(descriptor.as_dict())
    return sources + [source.as_dict() for source in PLANNED_SOURCES]


def create_source(source_id: str) -> EEGPacketSource:
    source_type = AVAILABLE_SOURCES.get(source_id)
    if source_type is None:
        raise ValueError(f"unsupported or unavailable EEG source: {source_id}")
    return source_type()

