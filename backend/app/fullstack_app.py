"""Full NeuroFlow application: streaming, quality control, and persistence."""

from __future__ import annotations

import asyncio
from functools import lru_cache

from fastapi.responses import FileResponse

from app.api_app import ROOT, app, streaming_context
from app.database import list_experiments, sync_benchmark
from app.observability import benchmark_predictor, runtime_info
from app.quality import quality_report


@app.get("/quality")
def quality_page() -> FileResponse:
    return FileResponse(ROOT / "frontend" / "quality.html")


@app.get("/system")
def system_page() -> FileResponse:
    return FileResponse(ROOT / "frontend" / "system.html")


@app.get("/api/subjects")
def subjects() -> dict[str, object]:
    return {"subjects": [1, 2, 3, 4, 5], "default": 1}


@app.get("/api/quality/{subject}")
async def subject_quality(subject: int) -> dict[str, object]:
    if subject not in range(1, 6):
        return {"error": "subject must be between 1 and 5"}
    return await asyncio.to_thread(quality_report, subject)


@app.get("/api/experiments")
def experiments() -> dict[str, object]:
    sync_benchmark()
    return {"items": list_experiments()}


@lru_cache(maxsize=1)
def _inference_metrics() -> dict[str, object]:
    context = streaming_context()
    metrics = benchmark_predictor(context["model"], context["test_data"][0])
    return {
        "service": "NeuroFlow",
        "version": "3.0.0",
        "runtime": runtime_info(),
        "inference": metrics,
        "notes": [
            "Latency is measured after five warm-up predictions.",
            "This is a local CPU benchmark, not a clinical performance claim.",
        ],
    }


@app.get("/api/system/metrics")
async def system_metrics() -> dict[str, object]:
    return await asyncio.to_thread(_inference_metrics)
