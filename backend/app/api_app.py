"""FastAPI application for benchmark APIs and pluggable EEG streaming."""

from __future__ import annotations

import asyncio
import json
import os
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parents[2]
VUE_DIST = ROOT / "frontend-vue" / "dist"
CONFIG_HOME = ROOT / "data" / "mne-config"
MPL_HOME = ROOT / "data" / "matplotlib-config"
CONFIG_HOME.mkdir(parents=True, exist_ok=True)
MPL_HOME.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("_MNE_FAKE_HOME_DIR", str(CONFIG_HOME))
os.environ.setdefault("MPLCONFIGDIR", str(MPL_HOME))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from mne.decoding import CSP  # noqa: E402
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402

from app.eeg_sources import create_source, list_sources  # noqa: E402
from app.real_data import load_cross_run_split  # noqa: E402


app = FastAPI(title="NeuroFlow API", version="3.0.0")
app.mount("/static", StaticFiles(directory=ROOT / "frontend"), name="static")
if (VUE_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=VUE_DIST / "assets"), name="vue-assets")


@lru_cache(maxsize=1)
def streaming_context() -> dict[str, object]:
    train_data, train_labels, test_data, test_labels, metadata = load_cross_run_split(1)
    model = Pipeline([
        ("csp", CSP(n_components=6, reg="ledoit_wolf", log=True, norm_trace=False)),
        ("lda", LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")),
    ])
    model.fit(train_data, train_labels)
    channels = list(metadata["channels"])
    display_names = ["C3", "Cz", "C4"]
    display_indices = [channels.index(name) for name in display_names]
    return {
        "model": model,
        "test_data": test_data,
        "test_labels": test_labels,
        "metadata": metadata,
        "display_names": display_names,
        "display_indices": display_indices,
    }


@app.get("/")
def home() -> FileResponse:
    vue_index = VUE_DIST / "index.html"
    if vue_index.exists():
        return FileResponse(vue_index)
    return FileResponse(ROOT / "frontend" / "stream.html")


@app.get("/api/health")
def health() -> dict[str, object]:
    return {"status": "ok", "service": "neuroflow", "version": "3.0.0"}


@app.get("/api/sources")
def sources() -> dict[str, object]:
    return {"default": "physionet_replay", "items": list_sources()}


@app.get("/api/benchmark")
def benchmark() -> dict[str, object]:
    path = ROOT / "outputs" / "multi_subject_benchmark.json"
    if not path.exists():
        return {"status": "missing", "message": "Run scripts/run_multi_benchmark.py"}
    return json.loads(path.read_text(encoding="utf-8"))


async def _stream_live_eeg(websocket: WebSocket, source: object) -> None:
    """Forward live packets without pretending the PhysioNet model is calibrated."""

    await asyncio.to_thread(source.connect)
    sampling_rate = int(source.sampling_rate)
    all_channels = list(source.channel_names)
    display_count = min(3, len(all_channels))
    display_indices = list(range(display_count))
    display_names = all_channels[:display_count]
    chunk_size = max(1, sampling_rate // 10)
    sequence = 0

    device = source.device_status(sampling_rate, display_names)
    device.update({
        "model_channel_count": 0,
        "model_window_seconds": 4.0,
        "model_status": "not_calibrated",
        "prediction_available": False,
    })
    await websocket.send_json(device)
    await websocket.send_json({
        "type": "status",
        "state": "running",
        "source_id": source.descriptor.id,
        "sampling_rate": sampling_rate,
        "chunk_size": chunk_size,
        "channels": display_names,
        "message": "实时 EEG 已连接；当前仅显示和记录，尚未启用 Cyton 专用模型。",
    })

    try:
        while True:
            packet = await asyncio.to_thread(
                source.read_packet,
                display_indices,
                display_names,
                chunk_size,
                sequence,
            )
            if packet is None:
                await asyncio.sleep(0.02)
                continue
            await websocket.send_json(packet)
            sequence += 1
    finally:
        await asyncio.to_thread(source.close)


@app.websocket("/ws/stream")
async def stream_eeg(websocket: WebSocket) -> None:
    await websocket.accept()
    source_id = websocket.query_params.get("source", "physionet_replay")
    try:
        source = create_source(source_id)
    except ValueError as error:
        await websocket.send_json({"type": "error", "message": str(error)})
        await websocket.close(code=1008)
        return

    try:
        if source.live:
            await websocket.send_json({
                "type": "status",
                "state": "loading",
                "message": f"正在连接 {source.descriptor.name}",
            })
            await _stream_live_eeg(websocket, source)
            return

        await websocket.send_json({
            "type": "status",
            "state": "loading",
            "message": f"Loading {source.descriptor.name} and CSP model",
        })
        context = await asyncio.to_thread(streaming_context)
        data = context["test_data"]
        labels = context["test_labels"]
        model = context["model"]
        indices = context["display_indices"]
        names = context["display_names"]
        metadata = context["metadata"]
        sampling_rate = int(metadata["sampling_rate"])
        chunk_size = max(1, sampling_rate // 10)
        sequence = 0

        device = source.device_status(sampling_rate, names)
        device["model_channel_count"] = len(metadata["channels"])
        device["model_window_seconds"] = 4.0
        await websocket.send_json(device)
        await websocket.send_json({
            "type": "status",
            "state": "running",
            "source_id": source_id,
            "sampling_rate": sampling_rate,
            "chunk_size": chunk_size,
            "channels": names,
        })

        for trial_index in range(min(5, len(data))):
            epoch = data[trial_index]
            for start in range(0, epoch.shape[1], chunk_size):
                packet = source.packet(
                    epoch,
                    indices,
                    names,
                    start,
                    chunk_size,
                    sequence,
                    trial_index,
                    sampling_rate,
                )
                await websocket.send_json(packet)
                sequence += 1
                await asyncio.sleep((chunk_size / sampling_rate) * source.replay_speed)

            started = perf_counter()
            prediction = str(model.predict(epoch[None])[0])
            latency_ms = (perf_counter() - started) * 1000
            actual = str(labels[trial_index])
            await websocket.send_json({
                "type": "prediction",
                "source_id": source_id,
                "sequence": sequence,
                "trial": trial_index,
                "actual": actual,
                "predicted": prediction,
                "correct": actual == prediction,
                "latency_ms": round(latency_ms, 3),
            })
            sequence += 1
            await asyncio.sleep(0.35)

        await websocket.send_json({
            "type": "status",
            "state": "completed",
            "source_id": source_id,
            "message": "Stream completed",
        })
    except WebSocketDisconnect:
        return
    except Exception as error:
        try:
            await websocket.send_json({"type": "error", "message": str(error)})
            await websocket.close(code=1011)
        except Exception:
            return

