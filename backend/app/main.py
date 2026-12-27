from __future__ import annotations

import json
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from .agent import run_agent
from .evaluation import run_evaluation, export_report, maybe_future_agi_eval
from .knowledge import ARTICLES, search
from .models import SupportRequest, ReviewRequest

app = FastAPI(title="ResolveIQ API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(","), allow_methods=["*"], allow_headers=["*"])
REVIEWS: dict[str, dict] = {}


@app.get("/health")
def health(): return {"status": "ok", "mode": os.getenv("APP_ENV", "demo"), "future_agi_credentials_present": bool(os.getenv("FI_API_KEY") and os.getenv("FI_SECRET_KEY"))}


@app.get("/api/overview")
def overview():
    return {"total_requests": 48, "resolution_rate": 72, "escalated": 13, "avg_processing_ms": 842, "categories": {"defect": 16, "configuration": 11, "training": 7, "feature_request": 6, "unresolved": 8}, "reliability": {"grounding": 96, "hallucination_safety": 98, "ticket_completeness": 91}, "recent": ["Duplicate payment reported", "Tax region setting is blank", "Inventory count differs for SKU-204"]}


@app.post("/api/support", response_model=None)
def support(request: SupportRequest):
    result = run_agent(request.message)
    return result.model_dump()


@app.post("/api/reviews/{request_id}")
def review(request_id: str, request: ReviewRequest):
    REVIEWS[request_id] = request.model_dump()
    return {"request_id": request_id, **REVIEWS[request_id]}


@app.get("/api/knowledge")
def knowledge(q: str = ""):
    items = search(q) if q else ARTICLES
    return [{"source_id": a.source_id, "title": a.title, "text": a.text, "tags": a.tags} for a in items]


@app.get("/api/tickets/{request_id}/markdown", response_class=PlainTextResponse)
def ticket_markdown(request_id: str):
    raise HTTPException(404, "Ticket drafts are returned by /api/support and are not persisted in demo mode")


@app.post("/api/evaluations/run")
def evaluations_run():
    path = Path(__file__).resolve().parents[2] / "data" / "scenarios.json"
    cases = json.loads(path.read_text())
    improved = run_evaluation(cases, run_agent, baseline=False)
    baseline = run_evaluation(cases, run_agent, baseline=True)
    report = {"improved": improved, "baseline": baseline, "future_agi": maybe_future_agi_eval("Grounded response with source KB-001", "KB-001")}
    json_path, csv_path = export_report(report)
    return {"report": report, "artifacts": {"json": json_path, "csv": csv_path}}


@app.get("/api/evaluations/latest")
def evaluations_latest():
    files = sorted(Path("data").glob("evaluation-*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    return json.loads(files[0].read_text()) if files else {"status": "not_run", "message": "Run the local evaluation from Reliability Lab."}

