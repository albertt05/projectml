"""Inference API with privacy-conscious usage logging and Prometheus telemetry."""

from __future__ import annotations

import csv
import os
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

from code_tutor.coach import coach

LOG_DIR = Path(os.getenv("TUTOR_LOG_DIR", "logs"))
COACH_REQUESTS = Counter("tutor_requests_total", "Tutor requests", ["status", "backend"])
COACH_LATENCY = Histogram("tutor_request_seconds", "Tutor request duration")
FEEDBACK = Counter("tutor_feedback_total", "Tutor feedback", ["rating"])

app = FastAPI(title="Code Coach API", version="0.1.0")


class CoachRequest(BaseModel):
    language: str = Field(min_length=1, max_length=40)
    level: str = Field(min_length=1, max_length=40)
    question: str = Field(min_length=1, max_length=2000)
    code: str = Field(default="", max_length=12000)
    error: str = Field(default="", max_length=4000)
    stage: int = Field(default=1, ge=1, le=3)


class CoachResponse(BaseModel):
    request_id: str
    hint: str
    question: str
    next_step: str
    backend: str


class FeedbackRequest(BaseModel):
    request_id: str = Field(min_length=1, max_length=80)
    rating: str = Field(pattern="^(helpful|not_helpful)$")


def _append_csv(path: Path, fields: list[str], row: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        if is_new:
            writer.writeheader()
        writer.writerow(row)


@app.get("/health")
def health() -> dict[str, str]:
    backend = "configured" if os.getenv("TUTOR_API_KEY") else "offline-demo"
    return {"status": "ok", "backend": backend}


@app.post("/coach", response_model=CoachResponse)
def get_hint(payload: CoachRequest) -> CoachResponse:
    start = time.perf_counter()
    request_id = str(uuid.uuid4())
    try:
        answer, backend = coach(
            language=payload.language,
            level=payload.level,
            question=payload.question,
            code=payload.code,
            error=payload.error,
            stage=payload.stage,
        )
    except RuntimeError as exc:
        COACH_REQUESTS.labels(status="error", backend="configured-provider").inc()
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    finally:
        COACH_LATENCY.observe(time.perf_counter() - start)

    COACH_REQUESTS.labels(status="success", backend=backend).inc()
    # Do not persist source code, error text, or prompt content.
    _append_csv(
        LOG_DIR / "usage.csv",
        ["request_id", "language", "level", "stage", "backend", "timestamp_utc"],
        {
            "request_id": request_id,
            "language": payload.language,
            "level": payload.level,
            "stage": payload.stage,
            "backend": backend,
            "timestamp_utc": datetime.now(UTC).isoformat(),
        },
    )
    return CoachResponse(request_id=request_id, **answer, backend=backend)


@app.post("/feedback")
def give_feedback(payload: FeedbackRequest) -> dict[str, str]:
    FEEDBACK.labels(rating=payload.rating).inc()
    _append_csv(
        LOG_DIR / "feedback.csv",
        ["request_id", "rating", "timestamp_utc"],
        {
            "request_id": payload.request_id,
            "rating": payload.rating,
            "timestamp_utc": datetime.now(UTC).isoformat(),
        },
    )
    return {"status": "recorded"}


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
