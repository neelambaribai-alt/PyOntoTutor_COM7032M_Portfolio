"""FastAPI application serving the Python ITS API and interactive web UI."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.learner_service import LearnerService
from app.ontology_engine import OntologyEngine

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="PyOntoTutor — Python Control Flow & Functions ITS",
    description=(
        "COM7032M Intelligent Tutoring System backed by a Protégé-compatible OWL 2 "
        "ontology with ontology-driven explainable hints and misconception diagnosis."
    ),
    version="1.0.0",
)

engine = OntologyEngine()
learner_service = LearnerService(engine)


class AnswerSubmission(BaseModel):
    learner_id: str = Field(
        default="default-learner",
        min_length=1,
        max_length=64,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    item_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    selected_option: str = Field(..., min_length=1, max_length=4, pattern=r"^[A-D]$")


class HintRequest(BaseModel):
    learner_id: str = Field(
        default="default-learner",
        min_length=1,
        max_length=64,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    item_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")


@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    """Apply OWASP-recommended HTTP security headers across all responses."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; img-src 'self' data:;"
    )
    return response


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health_check() -> dict[str, object]:
    summary = engine.run_sparql_summary()
    return {
        "status": "healthy",
        "ontology_loaded": True,
        "ontology_iri": summary["ontology_iri"],
        "topics_count": summary["topics_count"],
        "items_count": summary["items_count"],
    }


@app.get("/api/topics")
async def list_topics() -> dict[str, object]:
    return {"topics": engine.get_topics()}


@app.get("/api/topics/{topic_id}/items")
async def list_topic_items(topic_id: str) -> dict[str, object]:
    topic = engine.get_topic(topic_id)
    if not topic:
        raise HTTPException(status_code=404, detail=f"Topic '{topic_id}' not found.")
    items = [
        engine.get_item_public(i["id"]) for i in engine.get_items(topic_id=topic_id)
    ]
    return {"topic": topic, "items": items}


@app.post("/api/submit")
async def submit_answer(payload: AnswerSubmission) -> dict[str, object]:
    try:
        return learner_service.evaluate_submission(
            learner_id=payload.learner_id,
            item_id=payload.item_id,
            selected_option=payload.selected_option,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/hint")
async def get_progressive_hint(payload: HintRequest) -> dict[str, object]:
    try:
        return learner_service.request_next_hint(
            learner_id=payload.learner_id, item_id=payload.item_id
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/dashboard/{learner_id}")
async def get_learner_dashboard(learner_id: str) -> dict[str, object]:
    if not learner_id.replace("-", "").replace("_", "").isalnum():
        raise HTTPException(status_code=400, detail="Invalid learner_id format.")
    return learner_service.get_dashboard(learner_id)


@app.post("/api/reset/{learner_id}")
async def reset_learner_progress(learner_id: str) -> dict[str, object]:
    if not learner_id.replace("-", "").replace("_", "").isalnum():
        raise HTTPException(status_code=400, detail="Invalid learner_id format.")
    return learner_service.reset_learner(learner_id)


@app.get("/api/ontology/summary")
async def get_ontology_summary() -> dict[str, object]:
    return engine.run_sparql_summary()
